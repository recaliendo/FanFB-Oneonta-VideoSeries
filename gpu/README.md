# GPU host pipeline (talking-head A-roll)

Scripts that turn the approved studio portrait plus `narration.wav` into `host.mp4` (720x792, 25 fps CFR),
which `fanfb.episode --host` cuts into the episode. No media, weights or credentials live here. Face, voice and
photos stay in gitignored `private/`. The GPU tools (venvs, weights) live in a sibling checkout named
`fanfb-gpu` (override with env `FANFB_GPU`).

## Approved recipe (v01, approved Dec 21, 2026; restore this before trying anything new)

1. **Portrait**: `private/host/portrait.png`, 720x792, native resolution. Do **not** upscale it (Real-ESRGAN x2 then
   downscale made the skin plastic; Dec 21 audit R4).
2. **Motion**: LivePortrait, no driving video, one continuous track that is a pure function of frame index.
   - `idle_synth.py`: the v01 calm sway (pitch ±1.7°, yaw ±3.2°, roll ±1.0°, blinks every 3–5 s, seed 2026).
   - `talk_synth.py`: the same sway, scaled by speech, plus small nods on stressed words, brow lifts on line
     openings and punchlines, and phrase-end blinks. Defaults are the audit-corrected values: nod 1.0°, brow
     3.5, smile 0, **jaw 0**. Keep `--jaw 0`. A loudness-driven jaw opens the mouth on volume rather than
     phonemes and fights LatentSync's visemes (audit R3). Keep `--smile 0`: the portrait already smirks (R5).
3. **Lips**: LatentSync, 25 steps, guidance 2.0, DeepCache, seed 1247.
   - v01 used 1.5 (`configs/unet/stage2.yaml`, 256 px), via `run_latentsync.ps1` (laptop) or `host_v3_full.py`.
   - 1.6 (`configs/unet/stage2_512.yaml`, 512 px) runs on the Pod via `pod/ls_run.sh`. Not yet A/B-approved.
   - Local patch in the LatentSync checkout: intermediate and output encodes CRF 18 → 12 (see `pod/ls_run.sh` notes below).
4. **Post (required)**: `gfpgan_mouth.py ls.mp4 out.mp4 --base motion.mp4 --alpha 0.5`.
   - LatentSync sends the whole face crop through the SD VAE, so the eyes come back about 3x softer. The script
     keeps the motion frame everywhere except a feathered lower-face ellipse (audit R1), then blends
     GFPGAN v1.4 on the mouth at 0.5 (R2). Skipping this step is what made the Dec 21 v02 sample look fake.
5. **Long renders**: `host_v3_full.py` (resumable): motion → LatentSync in 500-frame chunks with 16-frame
   padding, crossfaded (half-width 8) → post → final x264 CRF 16, narration muxed from frame 0.

## Regression gate (run on every 15 s test and on the full host)

`host_qa.py --idle motion.mp4 --audio clip.wav host.mp4` (insightface 106-point mouth height vs audio RMS,
Laplacian sharpness, upper-face PSNR). Pass only if all of these hold:

| metric | v01 approved test | gate |
|---|---|---|
| sync best lag (frames) | +1 | within ±1 |
| sync r at best lag | 0.26 | ≥ 0.20 |
| eye sharpness vs source (117) | 116.5 | ≥ 0.9x source |
| mouth sharpness vs idle | 0.48 | ≥ 0.45 |
| mouth-height std | 0.033 | 0.7–1.3x v01 |
| upper-face PSNR vs idle | 40.3 dB | ≥ 39 dB |

The rejected Dec 21 v02 sample failed this gate: eyes 36.3, mouth 0.32x idle, mouth-height std 0.058 (+75%),
PSNR 37.2 dB. Its r of 0.68 came from the loudness-driven jaw, so a high r alone is not proof of good sync.
SyncNet was never measured; say so in QA unless it is run.

## Pod (Runpod, Jupyter REST via `scripts/pod_run.py`, creds only in env `JUPYTER_URL` / `JUPYTER_TOKEN`)

- `pod/setup.sh`, `pod/setup2.sh`: one-time setup under `/workspace/fanfb_private/tools`.
  - Before running, set `HF_HUB_ENABLE_HF_TRANSFER=0` (the Pod image sets it to 1 without the package).
  - `huggingface-cli` is not on PATH, so use `huggingface_hub.hf_hub_download` / `snapshot_download` from Python.
  - LatentSync's `requirements.txt` pins mediapipe 0.10.11, which has no wheel for this image, so
    `setup2.sh` drops mediapipe, gradio, lpips and scenedetect (not used for inference).
  - Run LatentSync with `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True`.
  - In system python, patch basicsr's `functional_tensor` import to `functional` before importing gfpgan.
- `pod/ls_run.sh <video> <audio16k> <out> [steps] [guidance]`: LatentSync 1.6 at 512, logs nvidia-smi every 2 s.
  Measured on an RTX A5000 for a 15 s 1440x1584 clip: 555–618 s, 9.2–9.4 GB peak.
- `pod/fix_words.py`: faster-whisper word alignment for a short clip, in the narration align schema.
- After a job, delete `/workspace/fanfb_private` (face, voice, photos) and tell Ricky the Pod can be stopped.

## Pinned versions

- LivePortrait `KlingAIResearch/LivePortrait` @ 9b294b3d0536135442ea73cb01e6cb3ca7029dd3; weights
  `KlingTeam/LivePortrait` @ 82a4fa6735ca58432b6ce39301b4b9ee066dea47. Laptop: torch 2.3.0+cu121, Python 3.10.
  Pod: same, plus onnxruntime-gpu 1.18.0.
- LatentSync `bytedance/LatentSync` @ a229c3948406bc2cf6eaf4873e662e70c6a04746.
  - Weights `ByteDance/LatentSync-1.5` @ 32a20d29aead0498e3e885e90dbbe8027da1b61b (laptop, v01) and
    `ByteDance/LatentSync-1.6` (Pod).
  - VAE `stabilityai/sd-vae-ft-mse` @ 31f26fdeee1355a5c34592e401dd41e45d25a493.
  - torch 2.5.1+cu121, diffusers 0.32.2, transformers 4.48.0, DeepCache 0.1.1, Python 3.10.
  - Windows: the pure-Python insightface 0.7.3 vendored by LivePortrait, via `fanfb-gpu/shims` on PYTHONPATH.
- GFPGAN: gfpgan 1.3.8, basicsr 1.4.2, facexlib 0.3.0. Weights GFPGANv1.4.pth (TencentARC release v1.3.4).

## Licences

LivePortrait MIT; LatentSync code Apache 2.0, weights CreativeML Open RAIL++-M (keep the AI-likeness label);
GFPGAN Apache 2.0; facexlib MIT; Whisper MIT. **InsightFace buffalo_l weights are non-commercial only.** They are
used by the LivePortrait cropper, the LatentSync face detector and host_qa.py, so swap them before any
monetisation. Wav2Lip and CodeFormer are banned in this project.
