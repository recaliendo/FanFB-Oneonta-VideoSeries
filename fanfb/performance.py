"""Build the narration track from a recorded host performance.

Each narration line names its span in the recording (src: [start, end], seconds) and the
room-tone pause kept after it. Lines are cut from the recording in script order, so retakes
and dropped lines simply have no line pointing at them. The audio is lightly cleaned
(high-pass, gentle denoise and compression); loudness is mastered later by fanfb.episode.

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
CLEAN = 'highpass=f=70,afftdn=nr=10:nf=-45,acompressor=threshold=-22dB:ratio=2.5:attack=8:release=120:makeup=1,alimiter=limit=0.89:level=false'


def decode(path):
    raw = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', str(path), '-af', CLEAN,
                          '-ac', '1', '-ar', str(RATE), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


def spoken(transcript, a, b):
    return [w for seg in transcript for w in seg['words'] if w['s'] >= a - 0.05 and w['e'] <= b + 0.05]


def build(script, recording, transcript, out):
    spec = yaml.safe_load(Path(script).read_text(encoding='utf-8'))
    require(spec.get('schema') == 1 and spec['lines'], 'Bad narration script')
    words = json.loads(Path(transcript).read_text()) if transcript else []
    pcm = decode(recording)
    sec = lambda x: int(round(x * RATE))
    chunks, lines, t = [np.zeros(sec(LEAD_IN), np.float32)], [], LEAD_IN
    for line in spec['lines']:
        a, b = line['src']
        require(0 <= a < b <= pcm.size / RATE, f"{line['id']}: src outside the recording")
        clip = pcm[sec(a - PAD):sec(b + line['pause'])]
        fade = min(sec(0.01), clip.size // 4)
        clip = clip.copy()
        clip[:fade] *= np.linspace(0, 1, fade, dtype=np.float32)
        clip[-fade:] *= np.linspace(1, 0, fade, dtype=np.float32)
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
        t += clip.size / RATE
    chunks.append(np.zeros(sec(TAIL), np.float32))
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    pcm_out = np.concatenate(chunks)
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
