"""Set FANFB_MP_PYTHON to run actual CPU inference on the public references."""
import os
from pathlib import Path
import subprocess
import unittest

import numpy as np

from fanfb import landmarks as lm
from fanfb.prepare_landmarks import LP, LS, adapt


class Landmarks(unittest.TestCase):
    def test_unknown_inputs_refused(self):
        with self.assertRaisesRegex(ValueError, 'SHA-256'):
            lm.checked_models(b'wrong model')
        for path in (LP, LS):
            with self.assertRaisesRegex(ValueError, 'Unknown or modified'):
                adapt(path, '# locally modified')
        for frame in [np.zeros((50, 50), np.uint8), np.zeros((2, 2, 3)), np.zeros((0, 0, 3), np.uint8)]:
            with self.assertRaises(ValueError):
                lm.detect_rgb(frame)

    def test_bad_landmarks(self):
        for xy in [np.zeros((106, 2)), np.zeros((478, 2)), np.full((478, 2), np.nan)]:
            with self.assertRaises(ValueError):
                lm.Face(xy)

    def test_pixel_conventions(self):
        xy = np.zeros((478, 2), dtype=np.float32)
        xy[[33, 133, 362, 263, 1, 61, 291, 13, 14]] = [
            [1, 3], [3, 3], [7, 3], [9, 3], [5, 6], [2, 9], [8, 9], [4, 8], [7, 12]]
        xy[[70, 63, 105, 66, 107]] = [2, 1]
        xy[[336, 296, 334, 293, 300]] = [8, 1]
        xy[[197, 195, 5, 4]] = [5, 5]
        f = lm.Face(xy)
        np.testing.assert_array_equal(f.anchors3, [[2, 1], [8, 1], [5, 5]])
        np.testing.assert_array_equal(f.kps, [[2, 3], [8, 3], [5, 6], [2, 9], [8, 9]])
        self.assertEqual(f.crop68.shape, (68, 2))
        np.testing.assert_array_equal(f.crop68[[36, 39, 42, 45, 48, 54, 62, 66]],
                                      xy[[33, 133, 362, 263, 61, 291, 13, 14]])
        self.assertEqual(f.mouth_gap, 5)


def frames(name, offset, count):
    src = Path(lm.ROOT, 'assets', 'references', name)
    cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-ss', str(offset), '-i', str(src),
           '-vf', 'crop=720:792:0:0', '-frames:v', str(count), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
        for _ in range(count):
            yield np.frombuffer(proc.stdout.read(792*720*3), np.uint8).reshape(792, 720, 3)
        if proc.wait() != 0:
            raise RuntimeError('Reference decode failed')


@unittest.skipUnless(os.environ.get('FANFB_MP_PYTHON'), 'Set FANFB_MP_PYTHON for model checks')
class ReferenceProbe(unittest.TestCase):
    def test_references(self):
        portrait, = frames('Oneonta_Playoffs_Ricky_Flamboyant_Edition.mp4', 2, 1)
        f = lm.detect_rgb(portrait)
        np.testing.assert_allclose(f.xy, lm.detect_bgr(portrait[..., ::-1]).xy, atol=0.05)
        for image, count in [(np.zeros_like(portrait), 0), (np.hstack([portrait, portrait]), 2)]:
            with self.assertRaisesRegex(ValueError, f'found {count}'):
                lm.detect_rgb(image)
        gaps = []
        for rgb in frames('Shut_Up_Lyle_Corrected.mp4', 0, 68):
            face = lm.detect_rgb(rgb)
            self.assertTrue(((face.xy >= 0) & (face.xy < (720, 792))).all())
            self.assertTrue((face.anchors3[:2, 1] < face.kps[:2, 1]).all())
            self.assertLess(face.anchors3[0, 0], face.anchors3[1, 0])
            self.assertTrue((face.kps[:2, 1] < face.anchors3[2, 1]).all())
            gaps.append(face.mouth_gap)
        self.assertGreater(np.ptp(gaps), 5, 'Mouth gap is nearly static')
        print(f'69 single-face frames. Inner lip gap range on reaction {np.ptp(gaps):.2f} px.')


if __name__ == '__main__':
    unittest.main()
