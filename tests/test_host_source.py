"""Check both disclosures without reading any private media."""
import unittest

from PIL import Image

from fanfb import templates as T
from fanfb.episode import render


class HostSource(unittest.TestCase):
    def test_labels_follow_the_actual_sources(self):
        original = T.host_labels('synthetic', 'cloned')
        self.assertEqual(original, (T.DISCLOSURE, T.DISCLOSURE_FULL))
        recorded = T.host_labels('synthetic', 'host-performance')
        real = T.host_labels('camera', 'host-performance')
        for label in recorded:
            self.assertIn('AI LIKENESS', label.upper())
            self.assertIn('RECORDED VOICE', label.upper())
        for label in real:
            self.assertIn('NO AI LIKENESS', label.upper())
        for bottom, slate in (original, recorded, real):
            self.assertLess(T.font(24).getlength(bottom) + 80, T.W)
            img = Image.new('RGB', (T.W, T.H))
            T.disclosure(img, bottom)
            T.text(img, (540, 1800), slate, 24, T.IVORY, False, 920)

    def test_no_inferred_camera_claim(self):
        with self.assertRaisesRegex(ValueError, 'host video'):
            render(None, None, None, None, host_source='camera')
        for voice in ('cloned', 'scratch', None):
            with self.assertRaisesRegex(ValueError, 'recorded performance'):
                T.host_labels('camera', voice)
        with self.assertRaisesRegex(ValueError, 'Unknown'):
            T.host_labels('other', None)
