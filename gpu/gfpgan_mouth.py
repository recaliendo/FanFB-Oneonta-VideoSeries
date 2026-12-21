"""Post pass for LatentSync output: lower-face composite onto the sharp idle base, then optional
GFPGAN v1.4 restore blended on the mouth only.

Why the composite: LatentSync decodes the whole 256 px face crop through the SD VAE and pastes it back,
so even the eyes/brow come back softer (measured ~55% less Laplacian detail). Its lips only change the
lower face, so we keep the idle base (native LivePortrait render) everywhere except a feathered
lower-face ellipse taken from LatentSync. Geometry is identical (same frames), so no warping is needed.

Then (if --alpha > 0) GFPGAN restores the face and a smaller feathered mouth ellipse mixes it in at --alpha.

Usage (GFPGAN venv python):
  python gfpgan_mouth.py ls.mp4 out.mp4 --base idle.mp4 [--alpha 0.5] [--mask-debug mask.mp4]
Audio is copied from ls.mp4. Masks come from the 5-point landmarks of each frame.
"""
import argparse, json, os, subprocess, time
from pathlib import Path

import cv2
import numpy as np
import torch
from gfpgan import GFPGANer

ap = argparse.ArgumentParser()
ap.add_argument("inp"); ap.add_argument("out")
ap.add_argument("--base", help="idle base video (same frames, same size); omit to skip the composite")
ap.add_argument("--alpha", type=float, default=0.5)
ap.add_argument("--weights", default=os.environ.get("GFPGAN_WEIGHTS", "GFPGANv1.4.pth"))
ap.add_argument("--mask-debug")
a = ap.parse_args()

g = GFPGANer(model_path=a.weights, upscale=1, arch="clean", channel_multiplier=2, bg_upsampler=None)
cap = cv2.VideoCapture(a.inp)
bcap = cv2.VideoCapture(a.base) if a.base else None
fps = cap.get(cv2.CAP_PROP_FPS); W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
tmp = Path(a.out).with_suffix(".noaudio.mp4")


def pipe(path, fmt, crf):
    return subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", fmt, "-s", f"{W}x{H}", "-r", str(fps),
                             "-i", "-", "-c:v", "libx264", "-crf", str(crf), "-preset", "slow", "-pix_fmt", "yuv420p", str(path)], stdin=subprocess.PIPE)


enc = pipe(tmp, "bgr24", 12)
dbg = pipe(a.mask_debug, "gray", 18) if a.mask_debug else None
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)


def ellipse(lm, dy, ax, ay, core, ed_blur):
    le, re_, nose, ml, mr = [np.asarray(p, np.float32) for p in lm]
    ed = np.linalg.norm(re_ - le)
    c = (ml + mr) / 2 + np.array([0, dy * ed], np.float32)
    ang = np.arctan2(mr[1] - ml[1], mr[0] - ml[0])
    dx, dyy = xx - c[0], yy - c[1]
    u = (dx * np.cos(ang) + dyy * np.sin(ang)) / (ax * ed)
    v = (-dx * np.sin(ang) + dyy * np.cos(ang)) / (ay * ed)
    m = np.clip(1.0 - (np.sqrt(u * u + v * v) - core) / (1 - core), 0, 1)
    return cv2.GaussianBlur(m, (0, 0), ed_blur * ed)[..., None]


def landmarks(img):
    g.face_helper.clean_all(); g.face_helper.read_image(img)
    g.face_helper.get_face_landmarks_5(only_center_face=True, eye_dist_threshold=5)
    return g.face_helper.all_landmarks_5[0] if g.face_helper.all_landmarks_5 else None


n, miss, last = 0, 0, None
t0 = time.time(); torch.cuda.reset_peak_memory_stats()
while True:
    ok, fr = cap.read()
    if not ok:
        break
    base = None
    if bcap is not None:
        okb, base = bcap.read()
        if not okb:
            break
    lm = landmarks(fr)
    if lm is None:
        miss += 1; lm = last
    last = lm
    out = fr.astype(np.float32); dm = np.zeros((H, W), np.float32)
    if lm is not None:
        if base is not None:
            # lower face: nose base to under the chin, wide enough for the jaw LatentSync redraws
            ml = ellipse(lm, 0.25, 1.15, 0.95, 0.72, 0.05)
            out = base.astype(np.float32) * (1 - ml) + out * ml
            dm = ml[..., 0] * 0.5
        if a.alpha > 0:
            comp = out.round().clip(0, 255).astype(np.uint8)
            _, _, rest = g.enhance(comp, has_aligned=False, only_center_face=True, paste_back=True, weight=1.0)
            if rest is not None:
                mm = ellipse(lm, 0.10, 0.95, 0.62, 0.70, 0.04) * a.alpha
                out = out * (1 - mm) + rest.astype(np.float32) * mm
                dm = np.maximum(dm, mm[..., 0])
    elif base is not None:
        out = base.astype(np.float32)
    enc.stdin.write(out.round().clip(0, 255).astype(np.uint8).tobytes())
    if dbg:
        dbg.stdin.write((dm * 255).astype(np.uint8).tobytes())
    n += 1
for p in (enc, dbg):
    if p:
        p.stdin.close(); p.wait()
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(tmp), "-i", a.inp, "-map", "0:v", "-map", "1:a?", "-c:v", "copy",
                "-c:a", "copy", a.out], check=True)
tmp.unlink()
info = {"frames": n, "missed_faces": miss, "base": a.base, "alpha": a.alpha, "sec": round(time.time() - t0, 1),
        "torch_peak_mib": round(torch.cuda.max_memory_allocated() / 2**20)}
Path(a.out + ".json").write_text(json.dumps(info, indent=1)); print(json.dumps(info))
