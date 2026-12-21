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
  deepFilter --atten-lim 12 -o private/take rec48.wav      (then pass that file as --recording)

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


def build(script, recording, transcript, out):
    spec = yaml.safe_load(Path(script).read_text(encoding='utf-8'))
    require(spec.get('schema') == 1 and spec['lines'], 'Bad narration script')
    words = json.loads(Path(transcript).read_text()) if transcript else []
    pcm = decode(recording)
    sec = lambda x: int(round(x * RATE))
    tone = room_tone(pcm, spec['lines'])
    x = sec(XFADE)
    chunks, lines, t = [tone[:sec(LEAD_IN)]], [], LEAD_IN
    for line in spec['lines']:
        a, b = line['src']
        require(0 <= a - PAD and b + line['pause'] <= pcm.size / RATE, f"{line['id']}: src outside the recording")
        clip = pcm[sec(a - PAD) - x:sec(b + line['pause'])]
        start = t + PAD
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
    chunks.append(tone[:sec(TAIL) + x])
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    pcm_out = join(chunks, x)
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(RATE), '-ac', '1', '-i', '-',
                    '-c:a', 'pcm_s16le', str(out)], input=pcm_out.tobytes(), check=True)
    report = {'sample_rate': RATE, 'samples': int(pcm_out.size), 'duration': round(pcm_out.size / RATE, 3),
              'voice': 'host-performance', 'lines': lines}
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
