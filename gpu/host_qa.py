"""Objective QA for a lip-synced host clip vs its idle base.

Reports per clip:
  sync    - mouth height (insightface 106-pt outer lip, / eye distance) cross-correlated with the
            audio RMS envelope at 25 fps; best lag in frames (+ = mouth late) and peak r.
  sharp   - Laplacian variance in the mouth box and in an eye box; mouth/eye ratio, and mouth
            sharpness relative to the untouched idle base (1.0 = as sharp as the source portrait).
  drift   - PSNR of the upper face (eyes/brow box) against the idle base (identity/texture drift
            outside the mouth), and mean colour shift of the lower face.
Usage (LatentSync venv, PYTHONPATH=shims): python host_qa.py --idle idle.mp4 --audio a.wav clip1.mp4 [clip2.mp4 ...]
"""
import argparse, json, os, subprocess
import cv2
import numpy as np
from insightface.app import FaceAnalysis

ap = argparse.ArgumentParser()
ap.add_argument("--idle", required=True); ap.add_argument("--audio", required=True); ap.add_argument("clips", nargs="+")
ap.add_argument("--fps", type=int, default=25)
a = ap.parse_args()

fa = FaceAnalysis(allowed_modules=["detection", "landmark_2d_106"], root=os.environ.get("INSIGHTFACE_ROOT", "checkpoints/auxiliary"),
                  providers=["CUDAExecutionProvider", "CPUExecutionProvider"])
fa.prepare(ctx_id=0, det_size=(512, 512))


def frames(p):
    cap = cv2.VideoCapture(p); out = []
    while True:
        ok, f = cap.read()
        if not ok: break
        out.append(f)
    return out


def audio_env(p, n):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"])
    x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    spf = 16000 // a.fps
    e = np.array([np.sqrt(np.mean(x[i * spf:(i + 1) * spf] ** 2) + 1e-12) for i in range(n)])
    return e


def lap(img):
    return float(cv2.Laplacian(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), cv2.CV_64F).var())


def boxes(lmk):
    le, re_ = lmk[35:43].mean(0), lmk[89:97].mean(0)     # approx eye centres (2d106)
    mouth = lmk[52:72]
    ed = np.linalg.norm(re_ - le)
    mx0, my0 = mouth.min(0); mx1, my1 = mouth.max(0)
    mb = (int(mx0 - 0.1 * ed), int(my0 - 0.1 * ed), int(mx1 + 0.1 * ed), int(my1 + 0.15 * ed))
    ex0, ey0 = np.minimum(le, re_) - [0.35 * ed, 0.3 * ed]; ex1, ey1 = np.maximum(le, re_) + [0.35 * ed, 0.25 * ed]
    eb = (int(ex0), int(ey0), int(ex1), int(ey1))
    return mb, eb, ed, mouth


def crop(f, b):
    return f[max(0, b[1]):b[3], max(0, b[0]):b[2]]


idle = frames(a.idle)
res = {}
for clip in [a.idle] + a.clips:
    fr = frames(clip); n = min(len(fr), len(idle))
    mh, lm_m, lm_e, idl_m, psnr, dcol = [], [], [], [], [], []
    for i in range(n):
        faces = fa.get(fr[i])
        if not faces: mh.append(np.nan); continue
        f = max(faces, key=lambda z: (z.bbox[2] - z.bbox[0]) * (z.bbox[3] - z.bbox[1]))
        lmk = f.landmark_2d_106
        mb, eb, ed, mouth = boxes(lmk)
        mh.append((mouth[:, 1].max() - mouth[:, 1].min()) / ed)
        lm_m.append(lap(crop(fr[i], mb))); lm_e.append(lap(crop(fr[i], eb))); idl_m.append(lap(crop(idle[i], mb)))
        u0, u1 = crop(idle[i], eb).astype(np.float32), crop(fr[i], eb).astype(np.float32)
        mse = np.mean((u0 - u1) ** 2); psnr.append(99.0 if mse == 0 else 10 * np.log10(255 ** 2 / mse))
        dcol.append(np.abs(crop(fr[i], mb).reshape(-1, 3).mean(0) - crop(idle[i], mb).reshape(-1, 3).mean(0)).mean())
    mh = np.array(mh); mh = np.where(np.isnan(mh), np.nanmean(mh), mh)
    env = audio_env(a.audio, n)
    zm = (mh - mh.mean()) / (mh.std() + 1e-9); ze = (env - env.mean()) / (env.std() + 1e-9)
    cc = {L: float(np.mean(zm[max(0, L):n + min(0, L)] * ze[max(0, -L):n - max(0, L)])) for L in range(-8, 9)}
    best = max(cc, key=cc.get)
    res[clip.split("\\")[-1]] = {
        "frames": n, "sync_best_lag_frames": best, "sync_r_at_best": round(cc[best], 3), "sync_r_at_0": round(cc[0], 3),
        "mouth_height_std": round(float(mh.std()), 4),
        "sharp_mouth": round(float(np.mean(lm_m)), 1), "sharp_eyes": round(float(np.mean(lm_e)), 1),
        "mouth_vs_idle_mouth": round(float(np.mean(lm_m) / np.mean(idl_m)), 3),
        "upper_face_psnr_vs_idle_db": round(float(np.mean(psnr)), 2), "lower_face_mean_colour_shift": round(float(np.mean(dcol)), 2)}
print(json.dumps(res, indent=1))
