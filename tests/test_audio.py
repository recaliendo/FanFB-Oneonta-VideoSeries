"""Audio regression guards (no private assets): mastering must not ride the gain, and the
performance cut must keep the take's timing and room tone untouched."""
import json
import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import yaml

from fanfb import performance as P
from fanfb.voice import master_filter, loudness

RATE = 48000


def write(path, x):
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(RATE), '-ac', '1', '-i', '-',
                    '-c:a', 'pcm_s16le', str(path)], input=x.astype(np.float32).tobytes(), check=True)


def read(path, af=None):
    cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-i', str(path)] + (['-af', af] if af else []) + \
          ['-ac', '1', '-ar', str(RATE), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32)


def take(seconds=12.0, seed=1):
    """Speech-like bursts (voiced harmonics with syllable envelopes) over steady room noise."""
    rng = np.random.default_rng(seed)
    t = np.arange(int(seconds * RATE)) / RATE
    x = 0.004 * rng.standard_normal(t.size)
    words = []
    for k, a in enumerate(np.arange(0.5, seconds - 1.0, 1.5)):
        b = a + 0.9
        m = (t >= a) & (t < b)
        env = np.sin(np.pi * (t[m] - a) / 0.9) * (0.25 + 0.15 * (k % 3))
        f0 = 110 + 15 * (k % 4)
        x[m] += env * sum(np.sin(2 * np.pi * f0 * h * t[m]) / h for h in range(1, 8))
        words.append((round(float(a), 2), round(float(b), 2)))
    return x, words


def rms_db(x):
    return 20 * np.log10(np.sqrt(np.mean(x.astype(np.float64) ** 2)) + 1e-12)


class Mastering(unittest.TestCase):
    def test_static_gain_hits_target_without_riding_room_tone(self):
        x, words = take()
        with TemporaryDirectory() as d:
            src, out = Path(d) / 'in.wav', Path(d) / 'out.wav'
            write(src, x)
            chain = master_filter(src)
            self.assertNotIn('loudnorm', chain)   # loudnorm 'linear' falls back to dynamic gain riding
            subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', str(src), '-af', chain, str(out)], check=True)
            m = loudness(out)
            self.assertAlmostEqual(float(m['input_i']), -16.0, delta=0.5)
            self.assertLessEqual(float(m['input_tp']), -1.0)
            y = read(out)
            # Every pause gets the same gain: room tone is not pumped up between words.
            gains = []
            for (_, b), (c, _) in zip(words, words[1:]):
                s = slice(int((b + 0.15) * RATE), int((c - 0.15) * RATE))
                gains.append(rms_db(y[s]) - rms_db(x[s]))
            self.assertLess(max(gains) - min(gains), 1.0)


class Performance(unittest.TestCase):
    def test_cut_keeps_timing_room_tone_and_no_digital_silence(self):
        for f in ('afftdn', 'acompressor', 'alimiter', 'loudnorm', 'dynaudnorm'):
            self.assertNotIn(f, P.CLEAN)
        x, words = take(seconds=15.0, seed=2)
        keep = [words[i] for i in (0, 1, 3, 4, 6)]          # drop two "lines", like cut retakes
        with TemporaryDirectory() as d:
            d = Path(d)
            write(d / 'rec.wav', x)
            spec = {'schema': 1, 'lines': [{'id': f'L{i+1:02d}', 'text': 'la la', 'src': [a, b], 'pause': 0.4}
                                           for i, (a, b) in enumerate(keep)]}
            (d / 'n.yaml').write_text(yaml.safe_dump(spec))
            rep = P.build(d / 'n.yaml', d / 'rec.wav', None, d / 'narr.wav')
            y = read(d / 'narr.wav')
            src = read(d / 'rec.wav', P.CLEAN)
            self.assertAlmostEqual(rep['duration'], y.size / RATE, delta=0.002)
            frames = y[:y.size // 480 * 480].reshape(-1, 480)
            self.assertEqual(int((np.sqrt((frames ** 2).mean(1)) < 1e-5).sum()), 0)
            for line, (a, _) in zip(rep['lines'], keep):
                ref = src[int(a * RATE):int((a + 0.5) * RATE)]
                o = int(line['start'] * RATE)
                seg = y[o - 2400:o + ref.size + 2400]
                err = [np.sum((seg[k:k + ref.size] - ref) ** 2) for k in range(4801)]
                lag = int(np.argmin(err)) - 2400
                self.assertLessEqual(abs(lag), 48, line['id'])   # within 1 ms
            # Lead-in is the take's room tone, at the take's level (not silence, not boosted).
            self.assertAlmostEqual(rms_db(y[:int(0.3 * RATE)]), rms_db(src[int(13.6 * RATE):int(14.2 * RATE)]), delta=3)


class Continuity(unittest.TestCase):
    def test_no_replayed_audio_and_real_pauses_kept(self):
        # Lines 1-3 follow each other in the take; a retake sits between 3 and 4.
        lines = [{'id': 'L01', 'text': 'a', 'src': [1.0, 2.0], 'pause': 0.4},
                 {'id': 'L02', 'text': 'b', 'src': [2.9, 4.0], 'pause': 0.4},
                 {'id': 'L03', 'text': 'c', 'src': [4.1, 5.0], 'pause': 0.4},
                 {'id': 'L04', 'text': 'd', 'src': [7.0, 8.0], 'pause': 0.5}]
        words = [{'words': [{'w': w, 's': s, 'e': s + 0.3} for w, s in
                            [('a', 1.1), ('b', 3.0), ('c', 4.2), ('oops', 5.6), ('d', 7.1)]]}]
        spans = P.plan({'lines': lines}, words, 10.0)
        self.assertEqual([[l['id'] for l in s['lines']] for s in spans], [['L01', 'L02', 'L03'], ['L04']])
        # The 0.9 s natural pause between L01 and L02 is played as recorded (one continuous span).
        self.assertLess(spans[0]['src0'], 1.0)
        # The first span stops before the dropped retake and never reaches into the next span.
        self.assertLessEqual(spans[0]['src1'], 5.6 - 0.05)
        for s0, s1 in zip(spans, spans[1:]):
            self.assertLessEqual(s0['src1'], s1['src0'])
        # Real narration: source spans strictly increase, so no audio is ever replayed.
        spec = yaml.safe_load(Path('episodes/2026-W15-regular-season-recap-wildcard-live/narration.yaml').read_text())
        src = [l['src'] for l in spec['lines']]
        self.assertEqual(src, sorted(src))
        for (a0, b0), (a1, b1) in zip(src, src[1:]):
            self.assertLessEqual(b0, a1)
