# Runtime audit · 2026-12-20

## Historical Phase 0 and Phase 1 checks

Debian 13 x86-64 CPU workspace, Python 3.12.16, roughly 19 GiB free at preflight. No NVIDIA device, CUDA runtime exposed to PyTorch or usable GPU memory here. No inference or GPU spend. Network access is restricted. GitHub connector used for remote trees and commits.

| Component | Local evidence and use |
|---|---|
| [Python](https://docs.python.org/3/license.html) | 3.12.16, PSF, standard library |
| [FFmpeg](https://ffmpeg.org/legal.html) and ffprobe | 7.1.6-0+deb13u1 external Debian tools, GPL build with libx264, AAC and loudnorm. Checked Debian copyright file. No binaries distributed. |
| [Pillow](https://github.com/python-pillow/Pillow/blob/main/LICENSE) and [PyYAML](https://github.com/yaml/pyyaml/blob/main/LICENSE) | Installed metadata 13.0.0 MIT-CMU, 6.0.3 MIT respectively |
| [DejaVu](https://dejavu-fonts.github.io/License.html) | System fonts only. Checked Debian fonts-dejavu-core copyright, Bitstream Vera terms and public domain changes. |
| Optional prior stack | NumPy 2.3.5 and SciPy 1.17.0 installed. Neither required by the codec gate. |

No HyperFrames or Remotion skill was exposed. Use deterministic Python composition. Recheck [Remotion terms](https://www.remotion.dev/pricing) before adoption, including company licensing outside free eligibility. No external SFX, checkpoint, avatar, or font downloads. PyTorch, WhisperX and SyncNet unavailable. No tested model, model license clearance, VRAM estimate or lip-sync score. Verify code and weights separately before enabling any backend. HeyGen returned zero private avatar groups and voices. Adobe available but unused. No dedicated ElevenLabs, Modal or RunPod connector exposed. See the [backend candidates and licensing checklist](../episodes/2026-W15-regular-season-recap-wildcard-live/CODEX_PRODUCTION_PROMPT.md) for the next gate.

Phase 1 uses Debian's bundled [CMU Flite](https://github.com/festvox/flite) rms test voice via FFmpeg for internal timing only. Installed libflite1 copyright grants software use under its included notices. No voice model or software is redistributed. No production voice clearance is inferred. Audio mastering uses FFmpeg loudnorm. No separate noise reduction was needed for these test excerpts. The manifest includes system font checksums. Reproduce on the Debian 13 runtime above with ffmpeg, fonts-dejavu-core and Python 3.12. Confirm flite, loudnorm, libx264, AAC and the rms voice in the installed build. The current renderer and test suite also import NumPy for narration and landmark geometry. Use Python 3.12 and install the three pinned packages in `requirements.lock`. Keep the separate landmark worker environment isolated.

## Episode 02 landmark worker

[MediaPipe 0.10.33](https://github.com/google-ai-edge/mediapipe/blob/v0.10.33/LICENSE) uses Apache-2.0. The [BlazeFace short-range card](https://storage.googleapis.com/mediapipe-assets/MediaPipe%20BlazeFace%20Model%20Card%20%28Short%20Range%29.pdf) and [Face Mesh V2 card](https://storage.googleapis.com/mediapipe-assets/Model%20Card%20MediaPipe%20Face%20Mesh%20V2.pdf) separately identify Apache-2.0 for the two models. This permits the local entertainment use here, including commercial use. Use geometry only. There is no identity recognition. Preserve licenses, notices and change attribution if redistributing. This review covers these two networks only.

| Artifact | SHA-256 |
|---|---|
| [Google Face Landmarker float16 v1](https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task) | `64184e229b263107bc2b804c6625db1341ff2bb731874b0bcc2fe6544e0bc9ff` |
| face_detector.tflite | `b4578f35940bf5a1a655214a1cce5cab13eba73c1297cd78e1a04c2380b0152f` |
| face_landmarks_detector.tflite | `c7d54204ce0448474c7f3fa9af494787c0965cbdd6f20fc72867e43046bd43d5` |

The CPU trial read a [mirror](https://github.com/Giskard-AI/giskard-vision-demo/blob/main/face_landmarker.task) with Git blob `c50c845d113e02ac6e3627b8121db7fb9a35bb4b` matching the pinned bundle SHA-256. Setup downloads from Google. Only the two verified TFLite files enter the in-memory runtime bundle. No other networks, model downloads during inference or distributed weights. [Worker requirements](../requirements-landmarks.lock) pin the top-level environment separately from the GPU tools.

Verification used Python 3.12.16 on Linux CPU with no GPU allocation or paid inference. Windows x64 Python 3.12 wheels resolved in a pip dry run. See the [integration and results](FACE_LANDMARKS.md) for coverage and remaining checks.

## Remote GPU Pod runner (Dec 21, 2026)

`scripts/pod_run.py` runs code and moves files on Ricky's RunPod GPU Pod (RTX A5000, 24 GB) through the Jupyter REST API. Install with `pip install -r requirements-pod.lock`. Credentials come only from `JUPYTER_URL` and `JUPYTER_TOKEN` in the environment; never write them into a file or commit. The Pod bills hourly: use it only for GPU work (lip sync, talking-head animation, voice generation, encoding) and tell Ricky when GPU work is done so he can stop it.
