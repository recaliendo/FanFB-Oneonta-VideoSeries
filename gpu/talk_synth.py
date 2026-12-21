"""Speech-driven host motion with LivePortrait (no driving video). v02 for Episode 02.

Extends idle_synth.py: the same calm multi-sine sway, but its amplitude follows the speech, plus
  - nods: a short head dip on stressed words (word energy in the top third, 4+ letters, or before punctuation)
  - emphasis: a small brow lift at the start of each line
  - punchlines (pause >= 0.8 s after the line): brows rise over the last part of the line, then a smirk and
    a slight head tilt hold through the pause, like a beat to camera
  - blinks every 3-5 s, plus a blink at phrase ends
Motion is a pure function of the global frame index (a test range renders identically inside the full render).
Expression offsets follow ComfyUI-AdvancedLivePortrait's keypoint conventions (eyebrow, smile).

Usage (LivePortrait venv, cwd = LivePortrait repo):
  python talk_synth.py --source portrait.png --align narration.align.json --wav narration.wav --out o.mp4 --start 0 --frames N
"""
import argparse, json, math, subprocess, sys, time, wave
from pathlib import Path

import cv2
import numpy as np
import torch

sys.path.insert(0, ".")
from src.config.inference_config import InferenceConfig  # noqa: E402
from src.config.crop_config import CropConfig  # noqa: E402
from src.live_portrait_wrapper import LivePortraitWrapper  # noqa: E402
from src.utils.cropper import Cropper  # noqa: E402
from src.utils.camera import get_rotation_matrix  # noqa: E402
from src.utils.crop import prepare_paste_back, paste_back  # noqa: E402
from src.utils.retargeting_utils import calc_eye_close_ratio  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--source", required=True); ap.add_argument("--out", required=True)
ap.add_argument("--align", required=True); ap.add_argument("--wav", required=True)
ap.add_argument("--start", type=int, default=0); ap.add_argument("--frames", type=int, required=True)
ap.add_argument("--fps", type=int, default=25); ap.add_argument("--seed", type=int, default=2026)
ap.add_argument("--amp", type=float, default=1.0); ap.add_argument("--nod", type=float, default=1.0)
ap.add_argument("--brow", type=float, default=3.5); ap.add_argument("--smile", type=float, default=0.0)
ap.add_argument("--blink-gain", type=float, default=1.6)
ap.add_argument("--jaw", type=float, default=0.0, help="EXPERIMENTAL, keep 0: loudness-driven jaw fights LatentSync visemes (Dec 21 audit R3)")
a = ap.parse_args()
FPS = a.fps
rng = np.random.default_rng(a.seed)
total = a.start + a.frames
T = np.arange(total) / FPS

# ---------------- speech analysis ----------------
al = json.loads(Path(a.align).read_text())
with wave.open(a.wav) as w:
    sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
hop = sr // FPS
env = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2) + 1e-9) for i in range(len(x) // hop + 1)])
env = np.pad(env, (0, max(0, total - len(env))))[:total]


def smooth(v, sec):
    k = max(1, int(sec * FPS)); ker = np.hanning(2 * k + 1); ker /= ker.sum()
    return np.convolve(v, ker, mode="same")


speaking = np.zeros(total)
for ln in al["lines"]:
    speaking[int(ln["start"] * FPS):int(ln["end"] * FPS) + 1] = 1
speaking = smooth(speaking, 0.4)


def pulse(t0, attack, decay):
    d = T - t0
    return np.where(d < 0, 0.0, np.where(d < attack, d / attack, np.exp(-(d - attack) / decay)))


def ramp(t0, t1, up, down):
    """1 between t0 and t1 with smooth up/down edges."""
    r = np.clip((T - (t0 - up)) / up, 0, 1) * np.clip(((t1 + down) - T) / down, 0, 1)
    return 0.5 - 0.5 * np.cos(np.pi * r)


nod = np.zeros(total); brow = np.zeros(total); smile = np.zeros(total); tilt = np.zeros(total)
lines = al["lines"]
words = [(w, ln) for ln in lines for w in ln["words"]]
wen = np.array([env[int(w["start"] * FPS):max(int(w["start"] * FPS) + 1, int(w["end"] * FPS))].mean() for w, _ in words])
thr = np.quantile(wen, 0.66) if len(wen) else 1
last_nod = -9
for (w, ln), e in zip(words, wen):
    core = "".join(c for c in w["w"] if c.isalnum())
    if (e >= thr and len(core) >= 4) or w["w"][-1:] in ",.!?…":
        if w["start"] - last_nod > 0.55:
            nod += pulse(w["start"] - 0.04, 0.12, 0.32) * (1.0 if e >= thr else 0.6)
            last_nod = w["start"]
for i, ln in enumerate(lines):
    brow += 0.45 * pulse(ln["start"] - 0.05, 0.15, 0.45)
    nxt = lines[i + 1]["start"] if i + 1 < len(lines) else al["duration"]
    gap = nxt - ln["end"]
    if gap >= 0.75:  # punchline beat
        dur = ln["end"] - ln["start"]
        brow += ramp(ln["end"] - 0.35 * dur, ln["end"] + 0.6 * gap, 0.35, 0.35)
        smile += ramp(ln["end"] + 0.05, nxt - 0.15, 0.25, 0.3)
        tilt += rng.choice([-1, 1]) * ramp(ln["end"], nxt - 0.1, 0.4, 0.4)
brow = np.clip(brow, 0, 1.1); smile = np.clip(smile, 0, 1)
# jaw: speech envelope in dB -> 0..1, light smoothing (keeps syllable rhythm), gated to speech
edb = 20 * np.log10(env + 1e-6)
lo, hi = np.quantile(edb[speaking > 0.5], [0.15, 0.95]) if (speaking > 0.5).any() else (-60, -20)
jaw = np.clip((edb - lo) / (hi - lo), 0, 1) ** 1.3
jaw = np.convolve(jaw, [0.25, 0.5, 0.25], mode="same") * (speaking > 0.3)


def sines(n, amp, pmin, pmax):
    return [(amp * rng.uniform(0.5, 1.0), rng.uniform(pmin, pmax), rng.uniform(0, 2 * math.pi)) for _ in range(n)]


CURVES = {"pitch": sines(3, 0.9, 3.0, 9.0), "yaw": sines(3, 1.5, 5.0, 13.0), "roll": sines(2, 0.7, 6.0, 12.0)}
gain = a.amp * (0.55 + 0.65 * speaking)


def curve(name, i):
    return gain[i] * sum(A * math.sin(2 * math.pi * T[i] / P + ph) for A, P, ph in CURVES[name])


# blinks: every 3-5 s plus phrase-end blinks
SHAPE = [0.55, 0.12, 0.0, 0.2, 0.65]
blink = np.ones(total, np.float32); brng = np.random.default_rng(a.seed + 1)
starts = []
t = brng.uniform(1.0, 2.5)
while t < total / FPS - 0.3:
    starts.append(t); t += brng.uniform(3.0, 5.0)
for ln in lines:
    if not any(abs(s - (ln["end"] + 0.12)) < 1.2 for s in starts) and brng.random() < 0.6:
        starts.append(ln["end"] + 0.12)
for s in starts:
    f0 = int(round(s * FPS))
    for k, v in enumerate(SHAPE):
        if 0 <= f0 + k < total:
            blink[f0 + k] = min(blink[f0 + k], v)

# ---------------- LivePortrait ----------------
inf = InferenceConfig(); crop = CropConfig()
W = LivePortraitWrapper(inference_cfg=inf); C = Cropper(crop_cfg=crop)
src = cv2.cvtColor(cv2.imread(a.source), cv2.COLOR_BGR2RGB)
H0, W0 = src.shape[:2]
ci = C.crop_source_image(src, crop); assert ci is not None, "no face in source"
lmk = ci["lmk_crop"]
I_s = W.prepare_source(ci["img_crop_256x256"])
info = W.get_kp_info(I_s); f_s = W.extract_feature_3d(I_s); x_s = W.transform_keypoint(info)
mask = prepare_paste_back(inf.mask_crop, ci["M_c2o"], dsize=(W0, H0))
p0, y0, r0 = (info[k] for k in ("pitch", "yaw", "roll"))
kp, exp0, sc, tr = info["kp"], info["exp"], info["scale"], info["t"]
cs = float(np.mean(calc_eye_close_ratio(lmk[None])))
lip0 = W.retarget_lip(x_s, W.calc_combined_lip_ratio([[0.0]], lmk))
d0 = W.retarget_eye(x_s, W.calc_combined_eye_ratio([[cs]], lmk))


def expression(b, s):
    e = exp0.clone().view(1, -1, 3)
    eb = a.brow * b
    e[0, 1, 1] += eb * 0.001; e[0, 2, 1] -= eb * 0.001          # brow raise
    sm = a.smile * s
    for idx, ax, k in ((20, 1, -0.01), (14, 1, -0.02), (17, 1, 0.0065), (17, 2, 0.003),
                       (13, 1, -0.00275), (16, 1, -0.00275), (3, 1, -0.0035), (7, 1, -0.0035)):
        e[0, idx, ax] += sm * k                                     # closed-mouth smirk
    return e


out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
ff = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W0}x{H0}",
                       "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "10", "-preset", "slow", "-pix_fmt", "yuv420p", str(out)],
                      stdin=subprocess.PIPE)
t0 = time.time()
with torch.no_grad():
    for i in range(a.start, total):
        R = get_rotation_matrix(p0 + curve("pitch", i) + a.nod * nod[i], y0 + curve("yaw", i), r0 + curve("roll", i) + 1.6 * tilt[i])
        x_d = (kp.view(1, -1, 3) @ R + expression(brow[i], smile[i])) * sc[..., None]
        x_d[:, :, 0:2] += tr[:, None, 0:2]
        x_d = W.stitching(x_s, x_d)
        m = float(blink[i])
        if m < 0.999:
            x_d = x_d + a.blink_gain * (W.retarget_eye(x_s, W.calc_combined_eye_ratio([[cs * m]], lmk)) - d0)
        if a.jaw > 0 and jaw[i] > 0.02:
            x_d = x_d + (W.retarget_lip(x_s, W.calc_combined_lip_ratio([[a.jaw * jaw[i]]], lmk)) - lip0).view(1, -1, 3)
        o = W.warp_decode(f_s, x_s, x_d)
        frame = paste_back(W.parse_output(o["out"])[0], ci["M_c2o"], src, mask)
        ff.stdin.write(np.ascontiguousarray(frame).tobytes())
ff.stdin.close(); ff.wait()
log = {"frames": a.frames, "start": a.start, "sec": round(time.time() - t0, 1), "device": str(f_s.device),
       "params": {k: getattr(a, k) for k in ("amp", "nod", "brow", "smile", "seed", "jaw")},
       "nods": int((np.diff((nod > 0.5).astype(int)) == 1).sum()), "punch_beats": int((np.diff((smile > 0.5).astype(int)) == 1).sum())}
Path(str(out) + ".json").write_text(json.dumps(log, indent=1)); print(json.dumps(log))
