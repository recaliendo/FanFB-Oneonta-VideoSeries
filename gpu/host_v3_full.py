"""Full-length host v3 (approved from the 15 s test 2026-12-21).

LivePortrait synthetic idle (one continuous motion track) -> LatentSync 1.5 in ~20 s chunks with
16-frame padding, cross-faded over 16 frames at each join -> lower-face composite onto the idle frame
+ GFPGAN v1.4 at 0.5 on the mouth -> host.mp4 (720x792, 25 fps CFR, CRF 16, narration.wav muxed).
Resumable: each stage is skipped when its output exists.

Usage (LatentSync venv python): python host_v3_full.py --portrait portrait.png --wav narration.wav --work dir --out host.mp4
"""
import argparse, json, math, os, shutil, subprocess, time, wave
from pathlib import Path

import cv2
import numpy as np

GPU = Path(os.environ.get("FANFB_GPU", Path(__file__).resolve().parents[2] / "fanfb-gpu"))  # GPU tools checkout (venvs, weights)
HERE = Path(__file__).resolve().parent  # this gpu/ folder
LP_PY, GF_PY = GPU / "LivePortrait/.venv/Scripts/python.exe", GPU / "GFPGAN/.venv/Scripts/python.exe"
FPS, SR, SPF = 25, 48000, 1920

ap = argparse.ArgumentParser()
ap.add_argument("--portrait", required=True); ap.add_argument("--wav", required=True)
ap.add_argument("--work", required=True); ap.add_argument("--out", required=True)
ap.add_argument("--chunk", type=int, default=500); ap.add_argument("--pad", type=int, default=16)
ap.add_argument("--fade", type=int, default=8, help="half-width of the cross-fade at each join")
a = ap.parse_args()
a.portrait, a.wav, a.work, a.out = (str(Path(x).resolve()) for x in (a.portrait, a.wav, a.work, a.out))
W = Path(a.work); W.mkdir(parents=True, exist_ok=True)
logp = W / "log.json"; LOG = json.loads(logp.read_text()) if logp.exists() else {}


def save(): logp.write_text(json.dumps(LOG, indent=1))


def run(cmd, **kw): return subprocess.run([str(c) for c in cmd], **kw)


def ff(*args): subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *map(str, args)], check=True)


with wave.open(a.wav) as wf:
    assert wf.getframerate() == SR and wf.getnchannels() == 1
    NS = wf.getnframes()
N = round(NS / SR * FPS)
LOG.update(wav_samples=NS, wav_s=NS / SR, frames=N); save()
print(f"{NS / SR:.3f} s -> {N} frames", flush=True)

# 1. idle base, one continuous motion track
idle = W / "idle_full.mp4"
if not idle.exists():
    t0 = time.time()
    run([LP_PY, HERE / "idle_synth.py", "--source", a.portrait, "--out", idle, "--start", 0, "--frames", N],
                   cwd=GPU / "LivePortrait", check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    LOG["idle_sec"] = round(time.time() - t0, 1); save()

# 2. LatentSync chunks
cd = W / "ls_chunks"; cd.mkdir(exist_ok=True)
bounds = [(s, min(N, s + a.chunk)) for s in range(0, N, a.chunk)]
if N - bounds[-1][0] < 100 and len(bounds) > 1:  # fold a tiny tail into the previous chunk
    bounds[-2] = (bounds[-2][0], N); bounds.pop()
LOG["chunks"] = bounds; save()
for c, (s, e) in enumerate(bounds):
    ps, pe = max(0, s - a.pad), min(N, e + a.pad)
    out = cd / f"ls_{c:02d}.mp4"
    if out.exists():
        continue
    v, au = cd / f"in_{c:02d}.mp4", cd / f"in_{c:02d}.wav"
    ff("-i", idle, "-vf", f"select='between(n\\,{ps}\\,{pe - 1})',setpts=N/25/TB", "-an", "-c:v", "libx264", "-crf", 10, "-pix_fmt", "yuv420p", v)
    ff("-i", a.wav, "-af", f"atrim=start_sample={ps * SPF}:end_sample={pe * SPF},apad=whole_len={(pe - ps) * SPF}", "-ar", SR, "-ac", 1, "-c:a", "pcm_s16le", au)
    r = run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", HERE / "run_latentsync.ps1", "-Video", v, "-Audio", au,
                        "-Out", out, "-Steps", "25", "-Guidance", "2.0"], capture_output=True, text=True)
    res = [l for l in r.stdout.splitlines() if l.startswith("RESULT")]
    if r.returncode or not out.exists():
        print(r.stdout[-3000:], r.stderr[-3000:]); raise SystemExit(f"LatentSync chunk {c} failed")
    LOG.setdefault("latentsync", {})[str(c)] = {"padded": [ps, pe], "core": [s, e], "result": res[-1] if res else ""}; save()
    print(f"chunk {c}: {res[-1] if res else ''}", flush=True)

# 3. assemble with cross-fades
ls_full = W / "ls_full.mp4"
if not ls_full.exists():
    H_, W_ = 792, 720
    enc = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W_}x{H_}", "-r", str(FPS),
                            "-i", "-", "-c:v", "libx264", "-crf", "10", "-preset", "slow", "-pix_fmt", "yuv420p", str(ls_full)], stdin=subprocess.PIPE)
    caps = {}

    def weight(c, f):
        s, e = bounds[c]
        lo = 1.0 if c == 0 else np.clip((f - (s - a.fade) + 0.5) / (2 * a.fade), 0, 1)
        hi = 1.0 if c == len(bounds) - 1 else np.clip(((e + a.fade) - f - 0.5) / (2 * a.fade), 0, 1)
        return float(lo * hi)

    nxt = {}  # next frame index each open reader will return
    for f in range(N):
        acc, wsum = None, 0.0
        for c, (s, e) in enumerate(bounds):
            ps, pe = max(0, s - a.pad), min(N, e + a.pad)
            if not (ps <= f < pe):
                continue
            w = weight(c, f)
            if c not in caps:
                caps[c] = cv2.VideoCapture(str(cd / f"ls_{c:02d}.mp4")); nxt[c] = ps
            ok, img = caps[c].read(); nxt[c] += 1
            assert ok, (c, f)
            if w > 0:
                acc = img.astype(np.float32) * w if acc is None else acc + img.astype(np.float32) * w
                wsum += w
        for c in [c for c in caps if f + 1 >= min(N, bounds[c][1] + a.pad)]:
            caps.pop(c).release()
        enc.stdin.write((acc / wsum).round().clip(0, 255).astype(np.uint8).tobytes())
    enc.stdin.close(); enc.wait()

# 4. lower-face composite + GFPGAN mouth (writes CRF 12, audio from ls_full = none)
post = W / "host_post.mp4"
if not post.exists():
    t0 = time.time()
    run([GF_PY, HERE / "gfpgan_mouth.py", ls_full, post, "--base", idle, "--alpha", "0.5"], cwd=GPU / "GFPGAN", check=True,
                   stderr=subprocess.DEVNULL)
    LOG["post_sec"] = round(time.time() - t0, 1); save()

# 5. final: CRF 16, CFR 25, exactly N frames, narration muxed from frame 0
ff("-i", post, "-i", a.wav, "-map", "0:v", "-map", "1:a", "-frames:v", N, "-r", FPS, "-fps_mode", "cfr", "-c:v", "libx264", "-crf", 16,
   "-preset", "slow", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", SR, "-movflags", "+faststart", a.out)
LOG["out"] = a.out; save(); print("done", a.out)
