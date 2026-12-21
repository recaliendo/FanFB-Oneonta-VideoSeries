"""Calm idle host motion synthesised with LivePortrait (no driving video).

The studio portrait is animated only by LivePortrait's own pose + eye retargeting:
slow multi-sine head sway (pitch / yaw / roll, a degree or two), scripted blinks every
3-5 s, mouth expression untouched (stays as in the source, closed). Output is pasted back
at the portrait's native size (no upscaling).

Motion is a pure function of the global frame index, so any frame range renders identically
to the same range of a full-length render (test clips match the final episode).

Usage (LivePortrait venv python, cwd = LivePortrait repo):
  python idle_synth.py --source portrait.png --out idle.mp4 --start 500 --frames 375 [--seed 2026]
"""
import argparse, json, math, os, subprocess, sys, time
from pathlib import Path

import cv2
import numpy as np
import torch

LP = Path(os.environ.get("FANFB_GPU", Path(__file__).resolve().parents[2] / "fanfb-gpu")) / "LivePortrait"
sys.path.insert(0, str(LP))
from src.config.inference_config import InferenceConfig  # noqa: E402
from src.config.crop_config import CropConfig  # noqa: E402
from src.live_portrait_wrapper import LivePortraitWrapper  # noqa: E402
from src.utils.cropper import Cropper  # noqa: E402
from src.utils.camera import get_rotation_matrix  # noqa: E402
from src.utils.crop import prepare_paste_back, paste_back  # noqa: E402
from src.utils.retargeting_utils import calc_eye_close_ratio  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--source", required=True); ap.add_argument("--out", required=True)
ap.add_argument("--start", type=int, default=0); ap.add_argument("--frames", type=int, required=True)
ap.add_argument("--fps", type=int, default=25); ap.add_argument("--seed", type=int, default=2026)
ap.add_argument("--amp", type=float, default=1.0, help="global sway amplitude multiplier")
ap.add_argument("--blink-gain", type=float, default=1.6)
a = ap.parse_args()

rng = np.random.default_rng(a.seed)
FPS = a.fps

# ---- motion curves (degrees). Incommensurate periods so the loop never visibly repeats. ----
def sines(n_terms, amp, pmin, pmax):
    return [(amp * rng.uniform(0.5, 1.0), rng.uniform(pmin, pmax), rng.uniform(0, 2 * math.pi)) for _ in range(n_terms)]

CURVES = {
    "pitch": sines(3, 0.9, 4.0, 11.0),   # gentle nods
    "yaw": sines(3, 1.4, 6.0, 15.0),     # slow side-to-side
    "roll": sines(2, 0.7, 7.0, 13.0),    # slight tilt
}


def curve(name, t):
    return a.amp * sum(A * math.sin(2 * math.pi * t / P + ph) for A, P, ph in CURVES[name])


# ---- blink schedule over the whole range [0, start+frames): every 3-5 s, 5-frame shape ----
SHAPE = [0.55, 0.12, 0.0, 0.2, 0.65]
total = a.start + a.frames
blink = np.ones(total, np.float32)
brng = np.random.default_rng(a.seed + 1)
t = brng.uniform(1.0, 2.5); starts = []
while t < total / FPS - 0.3:
    f0 = int(round(t * FPS)); starts.append(round(t, 2))
    for k, v in enumerate(SHAPE):
        if f0 + k < total:
            blink[f0 + k] = min(blink[f0 + k], v)
    t += brng.uniform(3.0, 5.0)

# ---- LivePortrait setup ----
inf = InferenceConfig(); crop = CropConfig()
W = LivePortraitWrapper(inference_cfg=inf); C = Cropper(crop_cfg=crop)
src = cv2.cvtColor(cv2.imread(a.source), cv2.COLOR_BGR2RGB)
H0, W0 = src.shape[:2]
ci = C.crop_source_image(src, crop)
assert ci is not None, "no face in source"
lmk = ci["lmk_crop"]
I_s = W.prepare_source(ci["img_crop_256x256"])
info = W.get_kp_info(I_s)
f_s = W.extract_feature_3d(I_s)
x_s = W.transform_keypoint(info)
mask = prepare_paste_back(inf.mask_crop, ci["M_c2o"], dsize=(W0, H0))
p0, y0, r0 = (info[k] for k in ("pitch", "yaw", "roll"))
kp, exp, sc, tr = info["kp"], info["exp"], info["scale"], info["t"]
cs = float(np.mean(calc_eye_close_ratio(lmk[None])))
d0 = W.retarget_eye(x_s, W.calc_combined_eye_ratio([[cs]], lmk))

out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
ff = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                       "-s", f"{W0}x{H0}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "12",
                       "-preset", "slow", "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
t0 = time.time(); torch.cuda.reset_peak_memory_stats()
with torch.no_grad():
    for i in range(a.start, total):
        ts = i / FPS
        R = get_rotation_matrix(p0 + curve("pitch", ts), y0 + curve("yaw", ts), r0 + curve("roll", ts))
        x_d = (kp.view(1, -1, 3) @ R + exp.view(1, -1, 3)) * sc[..., None]
        x_d[:, :, 0:2] += tr[:, None, 0:2]
        x_d = W.stitching(x_s, x_d)
        m = float(blink[i])
        if m < 0.999:
            x_d = x_d + a.blink_gain * (W.retarget_eye(x_s, W.calc_combined_eye_ratio([[cs * m]], lmk)) - d0)
        o = W.warp_decode(f_s, x_s, x_d)
        crop_img = W.parse_output(o["out"])[0]
        frame = paste_back(crop_img, ci["M_c2o"], src, mask)
        ff.stdin.write(np.ascontiguousarray(frame).tobytes())
ff.stdin.close(); ff.wait()
log = {"source": a.source, "start": a.start, "frames": a.frames, "fps": FPS, "seed": a.seed, "amp": a.amp,
       "curves_deg": CURVES, "blinks_s": [s for s in starts if a.start / FPS <= s < total / FPS],
       "sec": round(time.time() - t0, 1), "torch_peak_mib": round(torch.cuda.max_memory_allocated() / 2**20)}
Path(str(out) + ".json").write_text(json.dumps(log, indent=1))
print(json.dumps({k: log[k] for k in ("frames", "sec", "torch_peak_mib")}))
