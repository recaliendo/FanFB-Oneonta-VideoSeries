# Runtime audit · 2026-12-20

Debian 13 x86-64 CPU workspace, Python 3.12.16, roughly 19 GiB free at preflight. No NVIDIA device, CUDA runtime exposed to PyTorch or usable GPU memory here. No inference or GPU spend. Network access is restricted. GitHub connector used for remote trees and commits.

| Component | Local evidence and use |
|---|---|
| [Python](https://docs.python.org/3/license.html) | 3.12.16, PSF, standard library |
| [FFmpeg](https://ffmpeg.org/legal.html) and ffprobe | 7.1.6-0+deb13u1 external Debian tools, GPL build with libx264, AAC and loudnorm. Checked Debian copyright file. No binaries distributed. |
| [Pillow](https://github.com/python-pillow/Pillow/blob/main/LICENSE) and [PyYAML](https://github.com/yaml/pyyaml/blob/main/LICENSE) | Installed metadata 13.0.0 MIT-CMU, 6.0.3 MIT respectively |
| [DejaVu](https://dejavu-fonts.github.io/License.html) | System fonts only. Checked Debian fonts-dejavu-core copyright, Bitstream Vera terms and public domain changes. |
| Optional prior stack | NumPy 2.3.5 and SciPy 1.17.0 installed. Neither required by the codec gate. |

No HyperFrames or Remotion skill was exposed. Use deterministic Python composition. Recheck [Remotion terms](https://www.remotion.dev/pricing) before adoption, including company licensing outside free eligibility. No external SFX, checkpoint, avatar, or font downloads. PyTorch, WhisperX and SyncNet unavailable. No tested model, model license clearance, VRAM estimate or lip-sync score. Verify code and weights separately before enabling any backend. HeyGen returned zero private avatar groups and voices. Adobe available but unused. No dedicated ElevenLabs, Modal or RunPod connector exposed. See the [backend candidates and licensing checklist](../episodes/2026-W15-regular-season-recap-wildcard-live/CODEX_PRODUCTION_PROMPT.md) for the next gate.

Phase 1 uses Debian's bundled [CMU Flite](https://github.com/festvox/flite) rms test voice via FFmpeg for internal timing only. Installed libflite1 copyright grants software use under its included notices. No voice model or software is redistributed. No production voice clearance is inferred. Audio mastering uses FFmpeg loudnorm. No separate noise reduction was needed for these test excerpts. The manifest includes system font checksums. Reproduce on the Debian 13 runtime above with ffmpeg, fonts-dejavu-core and Python 3.12. Confirm flite, loudnorm, libx264, AAC and the rms voice in the installed build. A clean environment needs only the two Python packages in requirements.lock.
