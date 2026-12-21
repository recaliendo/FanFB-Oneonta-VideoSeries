"""Build the narration track from a recorded host performance.

Each narration line names its span in the recording (src: [start, end], seconds) and the
room-tone pause kept after it. Lines are cut from the recording in script order, so retakes
and dropped lines simply have no line pointing at them. The take is kept as recorded: no
denoiser, compressor or limiter (those caused the watery, pumping sound in earlier cuts), only
a high-pass below the voice. Cuts land inside room tone and are joined with short equal-power
crossfades, and lead-in and tail use the take's own room tone, so there is never digital
silence. Loudness is mastered later by fanfb.episode with a static gain.

Background noise is removed before this step with DeepFilterNet 3 (MIT/Apache-2.0), a
speech-trained model, limited to 12 dB of attenuation so the room still sounds like a room:
  deepFilter --atten-lim 12 -o private/take rec48_pre.wav  (then trim the pre-roll, pass as --recording)
The take gets 2.8 s of its own room tone prepended first: DeepFilterNet gates the first ~2 s
of a file while it warms up, which would otherwise mute the opening words.

Lines that follow each other in the take play as one continuous span (Ricky's real pauses, no
seams); cuts happen only where unused material (retakes, dropped lines) is removed.

  python -m fanfb.performance --script episodes/<id>/narration.yaml \
      --recording private/take/recording.m4a --transcript private/take/transcript.json \
      --out private/narration.wav

Writes narration.wav (48 kHz mono) and narration.align.json in the same schema as
fanfb.narration. Word times come from the transcript (faster-whisper word timestamps)
when the caption has the same word count as the words spoken in the span; otherwise they
are spread across the spoken span and marked 'spread'.
"""
import argparse
import json
import subprocess
from pathlib import Path

import numpy as np
import yaml

from .config import require
from .narration import spread

RATE = 48000
LEAD_IN = 0.4
TAIL = 0.6
PAD = 0.08          # keep breath onsets and release tails
XFADE = 0.03        # equal-power crossfade between cuts (inside room tone)
CLEAN = 'highpass=f=80:poles=2'


def decode(path):
    raw = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', str(path), '-af', CLEAN,
                          '-ac', '1', '-ar', str(RATE), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


def room_tone(pcm, lines, need=2.0):
    """The take's own quiet between lines, concatenated (with crossfades) to `need` seconds."""
    sec = lambda v: int(round(v * RATE))
    spans = sorted(l['src'] for l in lines)
    gaps = [(b + 0.15, c - 0.15) for (_, b), (c, _) in zip(spans, spans[1:]) if c - b > 0.6]
    pieces = [pcm[sec(a):sec(b)] for a, b in gaps]
    require(pieces, 'No room tone between lines')
    pieces.sort(key=lambda p: float(np.sqrt(np.mean(p ** 2))))
    out, x = pieces[0], sec(XFADE)
    i = 1
    while out.size < sec(need) + 4 * x:
        out = join([out, pieces[i % len(pieces)]], x)
        i += 1
    return out


def join(chunks, x):
    """Concatenate with an equal-power crossfade of x samples at every seam."""
    ramp = np.sin(np.linspace(0, np.pi / 2, x, dtype=np.float32)) ** 2
    out = chunks[0].astype(np.float32).copy()
    for c in chunks[1:]:
        seam = out[-x:] * np.sqrt(1 - ramp) + c[:x] * np.sqrt(ramp)
        out = np.concatenate([out[:-x], seam, c[x:]])
    return out


def spoken(transcript, a, b):
    return [w for seg in transcript for w in seg['words'] if w['s'] >= a - 0.05 and w['e'] <= b + 0.05]


def unused(words, lines, a, b):
    """Transcript words spoken in (a, b) that no script line uses: retakes, dropped lines, noise."""
    used = [l['src'] for l in lines]
    return [w for seg in words for w in seg['words']
            if a < w['s'] < b and not any(u0 - 0.05 <= w['s'] <= u1 + 0.05 for u0, u1 in used)]


def plan(spec, words, total):
    """Group lines into source spans that play continuously; cut only where material is dropped.

    Two neighbouring lines stay one continuous span (Ricky's real pause kept, no seam) when the
    next line follows in the take and nothing unused is spoken between them. Otherwise the span
    ends at most `pause` after the line, never reaching into dropped material or the next line,
    and room tone fills up to `pause`.
    """
    lines = spec['lines']
    spans, cur = [], None
    for i, line in enumerate(lines):
        a, b = line['src']
        require(0 <= a - PAD and b <= total, f"{line['id']}: src outside the recording")
        if cur is None:
            cur = {'src0': a - PAD, 'lines': []}
        cur['lines'].append(line)
        nxt = lines[i + 1] if i + 1 < len(lines) else None
        gap_words = unused(words, lines, b, nxt['src'][0] if nxt else total)
        cont = nxt is not None and nxt['src'][0] >= b and not gap_words and (words or nxt['src'][0] - b <= 3.0)
        if cont:
            continue
        end = b + line['pause']
        if gap_words:
            end = min(end, gap_words[0]['s'] - 0.05)
        if nxt is not None and nxt['src'][0] > b:
            end = min(end, nxt['src'][0] - PAD)
        end = max(min(end, total), b + 0.05)
        cur['src1'], cur['fill'] = end, max(0.0, b + line['pause'] - end)
        spans.append(cur)
        cur = None
    return spans


def build(script, recording, transcript, out):
    spec = yaml.safe_load(Path(script).read_text(encoding='utf-8'))
    require(spec.get('schema') == 1 and spec['lines'], 'Bad narration script')
    words = json.loads(Path(transcript).read_text()) if transcript else []
    pcm = decode(recording)
    sec = lambda v: int(round(v * RATE))
    tone = room_tone(pcm, spec['lines'])
    x = sec(XFADE)
    spans = plan(spec, words, pcm.size / RATE)
    # Every seam is a cut in room tone: chunk k overlaps chunk k-1 by x samples (equal-power fade).
    chunks, lines, t = [tone[:sec(LEAD_IN)]], [], LEAD_IN
    for span in spans:
        s0 = span['src0']
        clip = pcm[sec(s0) - x:sec(span['src1'])]
        for line in span['lines']:
            a, b = line['src']
            start = t + (a - s0)
            said = spoken(words, a, b)
            toks = line['text'].split()
            if said and len(said) == len(toks):
                ws = [{'w': tok, 'start': round(start + w['s'] - a, 3), 'end': round(start + w['e'] - a, 3)}
                      for tok, w in zip(toks, said)]
                how = 'aligned'
            else:
                ws, how = spread(line['text'], start, start + (b - a)), 'spread'
            lines.append({'id': line['id'], 'text': line['text'], 'start': round(start, 3),
                          'end': round(start + b - a, 3), 'timing': how, 'words': ws})
        chunks.append(clip)
        t += (clip.size - x) / RATE
        if span['fill'] > 0.02:
            fill = tone[:sec(span['fill']) + x]
            chunks.append(fill)
            t += (fill.size - x) / RATE
    chunks.append(tone[:sec(TAIL) + x])
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    pcm_out = join(chunks, x)
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(RATE), '-ac', '1', '-i', '-',
                    '-c:a', 'pcm_s16le', str(out)], input=pcm_out.tobytes(), check=True)
    report = {'sample_rate': RATE, 'samples': int(pcm_out.size), 'duration': round(pcm_out.size / RATE, 3),
              'voice': 'host-performance', 'seams': len(spans) + 1, 'lines': lines}
    out.with_suffix('.align.json').write_text(json.dumps(report, indent=1) + '\n')
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--script', required=True)
    p.add_argument('--recording', required=True)
    p.add_argument('--transcript')
    p.add_argument('--out', required=True)
    a = p.parse_args()
    r = build(a.script, a.recording, a.transcript, a.out)
    n = sum(l['timing'] == 'aligned' for l in r['lines'])
    print(f"{a.out}: {r['duration']:.2f}s, {len(r['lines'])} lines, {n} word-aligned")


if __name__ == '__main__':
    main()
