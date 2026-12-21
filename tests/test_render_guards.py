"""No private assets needed. Use the locked words and a synthetic H.264 source."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import unittest
import wave

from fanfb.episode import check_host, HostReader
from fanfb import templates as T


class HostGuard(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.host = Path(tmp.name) / 'host.mp4'
        self.wav = Path(tmp.name) / 'audio.wav'
        with wave.open(str(self.wav), 'wb') as w:
            w.setparams((1, 2, 48000, 0, 'NONE', 'NONE'))
            w.writeframes(bytes(2 * 19200))
        self.align = dict(duration=0.4, samples=19200)

    def fixture(self, frames=10, offset='0', size='720x792'):
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-f', 'lavfi',
                        '-i', f'color=white:size={size}:rate=25', '-output_ts_offset', offset,
                        '-frames:v', str(frames), '-c:v', 'libx264', '-pix_fmt', 'yuv420p',
                        '-preset', 'ultrafast', str(self.host)], check=True)

    def test_band_and_short_read(self):
        self.fixture()
        check_host(self.host, self.wav, self.align)
        reader = HostReader(self.host)
        try:
            img = reader.frame(9)
            self.assertEqual(img.size, (1080, 1920))
            self.assertGreater(min(img.getpixel((540, 1199))), 240)
            self.assertLess(max(img.getpixel((540, 1200))), 60)
            with self.assertRaisesRegex(ValueError, 'decode ended'):
                reader.frame(10)
        finally:
            reader.proc.stdout.close()
            reader.proc.wait(timeout=10)

    def test_short_host_only_for_explicit_preview(self):
        self.fixture(5)
        with self.assertRaisesRegex(ValueError, 'Expected 10 host frames'):
            check_host(self.host, self.wav, self.align)
        check_host(self.host, self.wav, self.align, limit=0.2)
        with self.assertRaisesRegex(ValueError, 'too short'):
            check_host(self.host, self.wav, self.align, limit=0.24)

    def test_hd_host_accepted_other_sizes_rejected(self):
        self.fixture(size='1080x1188')
        check_host(self.host, self.wav, self.align)
        reader = HostReader(self.host)
        try:
            img = reader.frame(9)
            self.assertGreater(min(img.getpixel((540, 1199))), 240)
            self.assertLess(max(img.getpixel((540, 1200))), 60)
        finally:
            reader.proc.stdout.close()
            reader.proc.wait(timeout=10)
        self.host.unlink()
        self.fixture(size='1080x1080')
        with self.assertRaisesRegex(ValueError, '1080x1188'):
            check_host(self.host, self.wav, self.align)

    def test_offset_rejected(self):
        self.fixture(offset='0.08')
        with self.assertRaisesRegex(ValueError, 'start at zero'):
            check_host(self.host, self.wav, self.align)

    def test_wrong_narration_clock(self):
        with self.assertRaisesRegex(ValueError, 'alignment disagree'):
            check_host(self.host, self.wav, dict(duration=0.5))

    def test_oversize_cue_does_not_drop_words(self):
        with self.assertRaisesRegex(ValueError, 'Split'):
            T.caption_layout(('W' * 80,))
