"""Single-host geometry. Frames travel only over a local pipe to an isolated CPU worker."""
import atexit
from dataclasses import dataclass
from hashlib import sha256
from io import BytesIO
import os
from pathlib import Path
import struct
import subprocess
import sys
import threading
import zipfile

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / 'private/face-models/face_landmarker.task'
BUNDLE_SHA = '64184e229b263107bc2b804c6625db1341ff2bb731874b0bcc2fe6544e0bc9ff'
WEIGHTS = {
    'face_detector.tflite': 'b4578f35940bf5a1a655214a1cce5cab13eba73c1297cd78e1a04c2380b0152f',
    'face_landmarks_detector.tflite': 'c7d54204ce0448474c7f3fa9af494787c0965cbdd6f20fc72867e43046bd43d5',
}

# Image-left to image-right. Native 68-point topology consumed by LivePortrait.
# Jaw, brows, nose, eyes, outer lip, inner lip.
CROP = [
    234, 93, 132, 58, 172, 136, 150, 176, 152, 400, 379, 365, 397, 288, 361, 323, 454,
    70, 63, 105, 66, 107, 336, 296, 334, 293, 300,
    168, 6, 197, 195, 98, 97, 2, 326, 327,
    33, 160, 158, 133, 153, 144, 362, 385, 387, 263, 373, 380,
    61, 40, 37, 0, 267, 270, 291, 321, 314, 17, 84, 91,
    78, 81, 13, 311, 308, 402, 14, 178,
]


def checked_models(data):
    """Load only the two reviewed networks. No blendshapes or geometry metadata."""
    if sha256(data).hexdigest() != BUNDLE_SHA:
        raise ValueError('Unexpected Face Landmarker bundle SHA-256')
    buf = BytesIO()
    with zipfile.ZipFile(BytesIO(data)) as source, zipfile.ZipFile(buf, 'w') as out:
        for name, digest in WEIGHTS.items():
            raw = source.read(name)
            if sha256(raw).hexdigest() != digest:
                raise ValueError(f'Unexpected weights for {name}')
            out.writestr(name, raw)
    return buf.getvalue()


@dataclass(frozen=True)
class Face:
    xy: np.ndarray

    def __post_init__(self):
        if self.xy.shape != (478, 2) or not np.isfinite(self.xy).all():
            raise ValueError('Invalid face mesh')
        left, right, nose, a, b = self.kps
        if not (left[0] < right[0] and a[0] < b[0] and
                (left[1] + right[1]) / 2 < nose[1] < (a[1] + b[1]) / 2):
            raise ValueError('Unexpected geometry for near-frontal host')

    @property
    def crop68(self):
        return self.xy[CROP]

    @property
    def anchors3(self):
        # LatentSync uses eyebrow centers and the central nose, not eye centers.
        return np.stack([self.xy[ids].mean(0) for ids in
                         ([70, 63, 105, 66, 107], [336, 296, 334, 293, 300], [197, 195, 5, 4])])

    @property
    def kps(self):
        """Five points for compositing in the original pixel grid."""
        return np.stack([self.xy[[33, 133]].mean(0), self.xy[[362, 263]].mean(0),
                         self.xy[1], self.xy[61], self.xy[291]])

    @property
    def mouth_gap(self):
        return float(np.linalg.norm(self.xy[13] - self.xy[14]))


def _worker():
    import mediapipe as mp
    if mp.__version__ != '0.10.33':
        raise RuntimeError('Use the pinned MediaPipe 0.10.33 worker')
    vision = mp.tasks.vision
    options = vision.FaceLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_buffer=checked_models(MODEL.read_bytes())),
        running_mode=vision.RunningMode.IMAGE, num_faces=2,
        output_face_blendshapes=False, output_facial_transformation_matrixes=False)
    src, dst = sys.stdin.buffer, sys.stdout.buffer
    with vision.FaceLandmarker.create_from_options(options) as runner:
        while header := src.read(8):
            h, w = struct.unpack('<II', header)
            rgb = np.frombuffer(src.read(h*w*3), np.uint8).reshape(h, w, 3)
            result = runner.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb))
            faces = result.face_landmarks
            dst.write(bytes([len(faces)]))
            if len(faces) == 1:
                points = np.asarray([(p.x*w, p.y*h) for p in faces[0]], dtype='<f4')
                dst.write(points.reshape(478, 2).tobytes())
            dst.flush()


_lock = threading.Lock()
_proc = None


def _close():
    global _proc
    if _proc is not None:
        proc, _proc = _proc, None
        try:
            proc.stdin.close()
        except BrokenPipeError:
            pass
        proc.stdout.close()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()


atexit.register(_close)


def detect_rgb(frame):
    """Fail on ambiguity or a missed frame. Never substitute old landmarks."""
    global _proc
    if not isinstance(frame, np.ndarray) or frame.dtype != np.uint8 or frame.ndim != 3 or frame.shape[2] != 3:
        raise ValueError('Expected H×W×3 RGB uint8')
    h, w = frame.shape[:2]
    if min(h, w) < 1:
        raise ValueError('Empty image')
    with _lock:
        if _proc is None:
            python = os.environ.get('FANFB_MP_PYTHON', sys.executable)
            _proc = subprocess.Popen([python, '-I', str(Path(__file__).resolve()), '--worker'],
                                     stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        try:
            _proc.stdin.write(struct.pack('<II', h, w))
            _proc.stdin.write(frame.tobytes())
            _proc.stdin.flush()
            count = _proc.stdout.read(1)
            if not count:
                raise EOFError()
            if count != b'\x01':
                raise ValueError(f'Expected one host, found {count[0]}')
            data = _proc.stdout.read(478 * 2 * 4)
            if len(data) != 478 * 2 * 4:
                raise EOFError()
        except (OSError, EOFError) as exc:
            _close()
            raise RuntimeError('Face worker failed. Check the pinned environment and model hash.') from exc
    return Face(np.frombuffer(data, '<f4').reshape(478, 2))


def detect_bgr(frame):
    return detect_rgb(frame[..., ::-1])


if __name__ == '__main__':
    if sys.argv[1:] != ['--worker']:
        raise SystemExit('Use python -m unittest discover -s tests -p test_landmarks.py')
    _worker()
