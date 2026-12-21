"""Prepare reviewable patches in private/. Never modify the GPU checkouts here."""
import argparse
import difflib
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen

from .landmarks import MODEL, ROOT, checked_models

URL = ('https://storage.googleapis.com/mediapipe-models/face_landmarker/'
       'face_landmarker/float16/1/face_landmarker.task')
LP = 'src/utils/cropper.py'
LS = 'latentsync/utils/image_processor.py'
PIN = {
    LP: 'fdcad351e002cc0383d1a9972e2edfcc6a9edc5498f07a6c7dbac016f81ca1e4',
    LS: '003cc7370e2b9724e23b3d498b4c2dd9c11f1c4c31ec3c4e23b9c662d89a17aa',
}


def prepare_model():
    if MODEL.exists():
        checked_models(MODEL.read_bytes())
        return
    with urlopen(URL, timeout=60) as response:
        data = response.read(4_000_000)
    checked_models(data)
    MODEL.parent.mkdir(parents=True, exist_ok=True)
    with MODEL.open('xb') as f:
        f.write(data)


def adapt(path, src):
    # Line numbers are valid only after an exact match to the pinned UTF-8 source.
    if sha256(src.encode()).hexdigest() != PIN[path]:
        raise ValueError(f'Unknown or modified {path}. Review before adapting.')
    lines = src.splitlines(keepends=True)
    if path == LP:
        # All five cropper entry points seed the native 203-point runner.
        for start, end, frame, indent in (
                (292, 303, 'frame_rgb_crop', 16), (231, 242, 'frame_rgb', 16),
                (178, 190, 'frame_rgb', 16), (155, 166, 'img_rgb_', 8), (99, 114, 'img_rgb', 12)):
            lines[start-1:end] = [' '*indent + f'lmk = detect_rgb({frame}).crop68\n']
        del lines[62:69]  # old analysis object, prepare and warmup
        src = ''.join(line for line in lines if not line.strip().startswith((
            'face_analysis_wrapper_provider =', 'direction = kwargs.get', 'img_bgr =',
            'from .io import contiguous', 'from .rprint import rlog', '# TODO: support skipping frame')))
        src = src.replace('from .face_analysis_diy import FaceAnalysisDIY',
                          '# FanFB modification: MediaPipe crop seeds\nfrom fanfb.landmarks import detect_rgb')
        src = src.replace('106x2 or Nx2', '68x2 or Nx2')
    else:
        lines[53:65] = [
            '    def affine_transform(self, image: np.ndarray) -> np.ndarray:\n',
            '        landmarks3 = np.round(detect_rgb(image).anchors3)\n']
        del lines[48:53]  # old detector init
        src = ''.join(lines).replace('from .face_detector import FaceDetector',
                                     '# FanFB modification: MediaPipe anchors\nfrom fanfb.landmarks import detect_rgb')
    if any(token in src.lower() for token in ('insightface', 'buffalo_l', 'face_analysis', 'face_detector', '2d_106')):
        raise ValueError('Old detector still referenced')
    compile(src, path, 'exec')
    return src


def patch(root, path):
    src = (root / path).read_text(encoding='utf-8')
    after = adapt(path, src)
    return ''.join(difflib.unified_diff(src.splitlines(True), after.splitlines(True),
                                        fromfile='a/'+path, tofile='b/'+path))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--download', action='store_true', help='Fetch the pinned Google model if absent')
    parser.add_argument('--liveportrait', type=Path)
    parser.add_argument('--latentsync', type=Path)
    args = parser.parse_args()
    if bool(args.liveportrait) != bool(args.latentsync):
        parser.error('Supply both upstream roots together')
    if args.download:
        prepare_model()
    checked_models(MODEL.read_bytes())
    print('Verified the bundle and both weight hashes.')
    if args.liveportrait:
        lp, ls = patch(args.liveportrait, LP), patch(args.latentsync, LS)
        out = ROOT / 'private/face-patches'
        out.mkdir(parents=True, exist_ok=True)
        for name, diff in [('LivePortrait', lp), ('LatentSync', ls)]:
            dest = out / (name + '.patch')
            if dest.exists() and dest.read_bytes() != diff.encode():
                raise FileExistsError(dest)
            if not dest.exists():
                with dest.open('xb') as f:
                    f.write(diff.encode())
            print('Prepared', dest)


if __name__ == '__main__':
    main()
