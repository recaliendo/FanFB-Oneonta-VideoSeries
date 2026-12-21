"""Assemble the locked narration track and its timing map.

One take per line (takes/<id>.wav, any rate) is trimmed of edge silence, resampled to
48 kHz mono and laid end to end with the scripted pauses. The result is the single
WAV that lip sync and the edit both follow, plus an alignment JSON:

  {"sample_rate": 48000, "duration": s, "lines": [{"id", "text", "start", "end",
   "words": [{"w", "start", "end"}]}]}

Word times come from an aligner JSON when supplied (--words, a map of line id to
[{"w","start","end"}] relative to the take), else they are spread across the line by
character count and flagged "estimated".

  python -m fanfb.narration --script episodes/<id>/narration.yaml --takes private/takes \
      --out private/narration.wav [--words private/words.json] [--scratch]
"""
import argparse
import json
import re
import subprocess
import wave
from pathlib import Path

import numpy as np
import yaml

RATE = 48000
LEAD_IN = 0.5
TAIL = 0.6


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def decode(path):
    raw = subprocess.check_output(['ffmpeg', '-nostdin', '-v', 'error', '-i', str(path),
                                   '-ac', '1', '-ar', str(RATE), '-f', 's16le', '-'])
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


def scratch(text, path):
    # Temporary robotic guide voice for timing tests only. Never a release voice.
    txt = Path(path).with_suffix('.txt')
    txt.write_text(re.sub(r"[^A-Za-z0-9 ,.?!'-]", ' ', text))
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'lavfi', '-i',
                    f'flite=textfile={txt}:voice=rms', '-ar', str(RATE), '-ac', '1', str(path)],
                   check=True)
    txt.unlink()


def trim(x, db=-45, pad=0.04):
    level = 10 ** (db / 20)
    loud = np.flatnonzero(np.abs(x) > level)
    require(loud.size, 'Silent take')
    a = max(0, loud[0] - int(pad * RATE))
    z = min(x.size, loud[-1] + int(pad * RATE))
    return x[a:z], a / RATE


def spread(text, start, end):
    toks = text.split()
    weights = np.array([len(re.sub(r'\W', '', t)) + 1 for t in toks], float)
    edges = start + (end - start) * np.concatenate([[0], np.cumsum(weights)]) / weights.sum()
    return [{'w': t, 'start': round(float(a), 3), 'end': round(float(b), 3)}
            for t, a, b in zip(toks, edges[:-1], edges[1:])]


def build(script, takes, out, words=None, use_scratch=False):
    spec = yaml.safe_load(Path(script).read_text(encoding='utf-8'))
    require(spec.get('schema') == 1 and spec['lines'], 'Bad narration script')
    takes = Path(takes)
    takes.mkdir(parents=True, exist_ok=True)
    aligned = json.loads(Path(words).read_text()) if words else {}
    chunks = [np.zeros(int(LEAD_IN * RATE), np.float32)]
    t = LEAD_IN
    lines = []
    for line in spec['lines']:
        take = takes / f"{line['id']}.wav"
        if use_scratch and not take.exists():
            scratch(line.get('tts', line['text']), take)
        require(take.exists(), f'Missing take {take}')
        audio, cut = trim(decode(take))
        dur = audio.size / RATE
        if line['id'] in aligned:
            ws = [{'w': w['w'], 'start': round(t + max(0, w['start'] - cut), 3),
                   'end': round(t + min(dur, w['end'] - cut), 3)} for w in aligned[line['id']]]
            how = 'aligned'
        else:
            ws, how = spread(line['text'], t, t + dur), 'estimated'
        lines.append({'id': line['id'], 'text': line['text'], 'start': round(t, 3),
                      'end': round(t + dur, 3), 'timing': how, 'words': ws})
        pause = float(line.get('pause', 0.4))
        chunks += [audio, np.zeros(int(pause * RATE), np.float32)]
        t += dur + pause
    chunks.append(np.zeros(int(TAIL * RATE), np.float32))
    pcm = np.concatenate(chunks)
    peak = np.abs(pcm).max()
    require(peak < 1.0, 'Clipped take')
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out), 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes((pcm * 32767).astype('<i2').tobytes())
    report = {'sample_rate': RATE, 'samples': int(pcm.size), 'duration': round(pcm.size / RATE, 3),
              'voice': 'scratch-flite' if use_scratch else 'takes', 'lines': lines}
    out.with_suffix('.align.json').write_text(json.dumps(report, indent=1) + '\n')
    return report


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--script', required=True)
    p.add_argument('--takes', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--words')
    p.add_argument('--scratch', action='store_true')
    a = p.parse_args()
    r = build(a.script, a.takes, a.out, a.words, a.scratch)
    print(f"{a.out}: {r['duration']:.2f}s, {len(r['lines'])} lines")
