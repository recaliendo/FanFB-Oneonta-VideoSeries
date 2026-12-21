# Episode 02 handoff to Codex · Dec 21, 2026, 3:10 AM ET

This replaces the Dec 20 handoff. Read [AGENTS.md](../AGENTS.md), the [quality audit](AUDIT_EPISODE_02.md) and the
[production brief](../episodes/2026-W15-regular-season-recap-wildcard-live/CODEX_PRODUCTION_PROMPT.md), in that order.

## Where things stand

| Area | State |
|---|---|
| Script and graphics | Final on main. The narration is **Ricky's own recorded performance** (60 lines, [revision_v03.md](../episodes/2026-W15-regular-season-recap-wildcard-live/revision_v03.md)). Graphics show the Dec 21 snapshot (before MNF): James 163.34 vs Jay 124.62 FINAL; Nick 111.30 vs Scott 109.38, MNF pending. |
| Audio | **Fixed and tested** (PRs 17, 18). The narration is built, but Ricky has not yet signed off on the B clip. |
| Face / host | v02 rejected. **Dec 21, 8:18 AM ET: Ricky chose "Stay with the photo" (option 3), superseding the 3:50 AM camera plan.** Build the v01-recipe photo host, pass the host_qa gate, and get Ricky's approval on a 15 s A/B before the full render. The camera workflow below stays available if he changes his mind. |
| Episode render, QA, final MP4 | Not started for v03. The v01 MP4 (cloned voice) exists locally but is superseded. |

## Hard rules (from Ricky)

- **Free, open-source tools only.** No HeyGen, ElevenLabs, or paid APIs. The RunPod Pod below is Ricky's own and approved for GPU work.
- **Repo is public.** Recordings, photos, crest, voice and face media stay in gitignored `private/`. Never commit them.
- **GitHub-first:** the repo is the source of truth. Commit and push regularly, merge validated work, and never force-push. No OneDrive syncing or backups, and no redundant local copies.
- Never use `Lyle 2.JPG` or `Lemdaddy 1.JPEG`. Strip EXIF/GPS. The child in the Ricky photo stays masked.
- Wav2Lip is banned. Don't use CodeFormer. Keep the AI-likeness label. Never fake QA or SyncNet numbers.
- **Never include the "oven" line** from Ricky's take, in any form. It is cut and stays cut.
- InsightFace detector weights are non-commercial. That is fine for the private league, but they must be swapped ([FACE_LANDMARKS.md](FACE_LANDMARKS.md)) before any monetisation.
- **No full render without a 15 s A/B that Ricky approves.** If a card tap contradicts his written words, hold and ask.

## RunPod GPU Pod

- RTX A5000 24 GB, torch 2.8 cu129. It is reached only through its Jupyter REST API with [scripts/pod_run.py](../scripts/pod_run.py).
- Set `JUPYTER_URL` and `JUPYTER_TOKEN` as **environment variables only**. Ricky has the values. Never write them to a file or commit them.
- If the Pod is unreachable it may be stopped. Tell Ricky; don't create a new one.
- It bills hourly. Tell Ricky when the GPU work is done so he can stop it. Report GPU evidence (nvidia-smi output or the torch device).
- Private working folder on the Pod: `/workspace/fanfb_private/ricky_take/`. It holds `recording.m4a`, `rec48.wav`, `df_12.wav`, `transcript.json`, `narration.wav` and `narration.align.json`.
- DeepFilterNet env: `/workspace/dfenv311` (Python 3.11, torch 2.0.1, deepfilternet 0.5.6).

## Audio (done): how the narration is built

1. Transcribe the take (faster-whisper large-v3 on the Pod, word timestamps) into `private/take/transcript.json`.
2. Denoise with DeepFilterNet 3 at `--atten-lim 12`, after prepending 2.8 s of the take's own room tone (DeepFilterNet gates the first ~2 s while it warms up). Then trim the pre-roll to get `private/take/df_12.wav`.
3. Build the narration:
   `python -m fanfb.performance --script episodes/2026-W15-regular-season-recap-wildcard-live/narration.yaml --recording private/take/df_12.wav --transcript private/take/transcript.json --out private/narration.wav`
   - Output: 285.88 s, SHA-256 `3a1884db67d02cbc824b37f634737798c2901755fc56b96894f673b067d59746`.
   - Lines that follow each other in the take play as one continuous span, which gives 4 spans in all. The cuts remove only a stray "James." pickup, the oven line, an aborted retake and the end noise.
4. Mastering happens inside `fanfb.episode` (`voice.master_filter`): static gain, gentle peak compression and a −1.5 dBFS limiter, iterated to −16 LUFS. Measured: −16.2 LUFS, −1.5 dBFS peak, room tone −44.6 dBFS.
5. Guards: `tests/test_audio.py` checks for gain riding, loudness and peak, no replayed audio, line timing within 1 ms, and no digital silence.

Caption corrections from Ricky are already applied: L14 is "Jay gave us the lowest points scored week with 58.38 during Week 9." and L29 is "And yours truly lost by two hundredths of a point."

## Camera workflow (option 1(b), superseded by the photo decision at 8:18 AM)

Use [the local prompter](../README.md#episode-02-status) for the full read. Match the 60 lines of the existing take. The page checks the WAV fingerprint, alignment, text and sample count locally. Silent rehearsal has estimated timings only. Keep the new camera mic as a guide for syncing the footage line by line. Do not synthesize facial motion or replace the narration.

When the Jupyter contents root is `/workspace`, the following commands fetch the fixed pair to a fresh directory from a configured checkout with `requirements-pod.lock` installed. Keep the original files and all new video private.

```sh
python -c "from pathlib import Path; Path('private/v03').mkdir(parents=True)"
python scripts/pod_run.py get fanfb_private/ricky_take/narration.wav private/v03/narration.wav
python scripts/pod_run.py get fanfb_private/ricky_take/narration.align.json private/v03/narration.align.json
```

Frame the head and shoulders in front light. Keep hands clear of the face. Use one earbud and read along at the recorded pace. Save the camera original privately. The short recording mode includes handles around 00:25–00:40. Trim by the master audio clock after alignment. Check picture against the matching unmodified camera frames, with the approved v01 and rejected v02 clips as separate references. Retain the measured gate below.

### Original options for reference

1. **Film himself reading the script** (recommended). Phone video, head and shoulders, front-lit, hands away from the face. No AI on the face at all. Then either:
   - (a) use his new audio, running the same steps 1–3 above on the new file with a new `narration.yaml` `src` map; or
   - (b) keep the current take and sync the video to it by line.

   Edit it as the A-roll, at 1080×1188 or 720×792 (both are accepted by `check_host`).
2. **A 90 s base video plus lip sync.** Ricky films 90 s facing the camera. Loop or extend it to 285.88 s with natural cuts. Run LatentSync on the mouth only. This is LatentSync's intended video-to-video use.
3. **Still photo.** Use the v01 recipe and nothing more:
   - LivePortrait calm sway and blinks only. **No jaw drive, no smirk, no stress-keyed nods.**
   - LatentSync 1.6 at 512 px on the native 720×792 portrait. **No Real-ESRGAN upscale.**
   - Lower-face-only feathered composite back onto the sharp LivePortrait frame.
   - GFPGAN v1.4 at 0.5 on the mouth only.

The v02 regressions, as measured on Ricky's laptop with the same `host_qa.py`:

| Metric | v01 | v02 |
|---|---|---|
| Eye sharpness | 116.5 | 36.3 |
| Mouth sharpness (× idle) | 0.48 | 0.32 |
| Upper-face PSNR | 40.3 dB | 37.2 dB |
| Mouth-height std | baseline | +75% |

The v02 mouth followed loudness instead of the sounds being made.

**host_qa gate** (enforce it before showing Ricky anything):

- eyes ≥ 0.9× source
- mouth ≥ 0.45× idle
- sync lag within ±1 frame with r ≥ 0.2
- mouth-height std within 0.7–1.3× v01
- upper-face PSNR ≥ 39 dB

The GPU scripts are in [`gpu/`](../gpu/README.md) (PR 20). They include `host_qa.py`, `idle_synth.py` (v01 calm track), `talk_synth.py` (jaw drive off by default), `gfpgan_mouth.py`, `host_v3_full.py` (resumable full run) and `pod/ls_run.sh` (LatentSync 1.6 at 512). The README lists pinned commits and Pod gotchas.

The 15 s A/B for the photo path has **not** been made yet. It failed at word alignment because `HF_HUB_ENABLE_HF_TRANSFER=1` is set on the Pod without the package installed. Unset it.

## Local files (Ricky's laptop, `C:\Users\Richa\code\FanFB-Oneonta-VideoSeries`)

- `private/host/portrait.png` (720×792)
- `private/host/host.mp4` (v01, superseded)
- `private/host/test_latentsync_GFPGAN05.mp4` (the approved v01 15 s test, used as the A/B reference)
- `private/host/HOST_NOTES.md`
- `private/photos/` (cleaned)
- `exports/Episode_02_v02_host_sample_0025-0040.mp4` (rejected)
- Webcam sample: `private/video audio sample.mp4`. Not usable as a base, because his hand is at his chin throughout.
- `private/narration.wav` on the laptop is the **old** cut (SHA `efc87fe5…`). Fetch the fixed pair from the Pod first.
- GPU tools: `C:\Users\Richa\code\fanfb-gpu` (LatentSync, LivePortrait and GFPGAN venvs and weights).
- On the Pod, `/workspace/fanfb_private/host/` holds the portrait, GFPGAN weights and the rejected sample's stages. `/workspace/tools/` holds LatentSync 1.6, LivePortrait and the HF cache.
- **Privacy:** the Pod holds Ricky's face, voice and recording. When the episode is done, delete `/workspace/fanfb_private`, then tell Ricky to stop the Pod.

## Remaining steps

1. Verify the v03 pair. Build the mastered 00:25–00:40 comparison with v01, rejected v02 and the new camera cut. Pass the host_qa gate before showing Ricky.
2. After approval, render the full host at 285.88 s (7147 frames at 25 fps), in sync from frame 0.
3. Render the episode:
   ```
   python -X utf8 -m fanfb.episode --episode episodes/2026-W15-regular-season-recap-wildcard-live \
     --narration private/v03/narration.wav --photos private/photos --host private/v03/host.mp4 --host-source camera \
     --output exports/Oneonta_Playoffs_After_Dark_Episode_02_2026_27_Recap_and_Wildcard_Update_v03.mp4
   ```
4. QA:
   - 1080×1920, 25 fps, yuv420p, AAC 48 kHz stereo, faststart
   - −16 ±1 LUFS, true peak ≤ −1 dBTP
   - contact sheet; facts checked against `snapshot_2026-12-21.json`
   - SyncNet only if actually run
   - write the results to `QA.md`
   - Ricky watches it
5. Commit QA, SRT, manifest and the `EPISODE_INDEX.md` update (no media). Open a PR, merge it, and tell Ricky to stop the Pod.

Run all tests with `python -m unittest discover -s tests` (28 run, 1 skipped, as of PR 18).
