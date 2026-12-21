# Episode 02 production handoff · December 20, 2026

**Owner update for the next sample.** Follow the [landmark replacement procedure](FACE_LANDMARKS.md) before running the host pipeline. The previous approval only covers the earlier take. Replace the restricted detector and dense landmark weights in every active stage, show the new 15-second sample locally, and wait for approval before the full render.

**Superseded Dec 21, 2026 ET.** Ricky chose to keep the approved InsightFace-based take rather than wait for a replacement sample. The full host and the v01 episode are rendered; see the [Episode 02 final QA](../episodes/2026-W15-regular-season-recap-wildcard-live/QA.md). The landmark replacement is still required before any monetisation.


Read [AGENTS.md](../AGENTS.md), the [architecture log](ARCHITECTURE.md) and the [governing production brief](../episodes/2026-W15-regular-season-recap-wildcard-live/CODEX_PRODUCTION_PROMPT.md) in that order.

## Hard rules (from Ricky)

- **Free, open-source tools only.** No HeyGen, ElevenLabs, paid cloud GPU, or any upload of Ricky's face or voice.
- **Repo is public.** Photos, crest, voice and face media stay in gitignored `private/`. Never commit them.
- Never use `Lyle 2.JPG` or `Lemdaddy 1.JPEG` (explicit composites). Strip EXIF/GPS. The child in the Ricky photo stays masked (already done in the cleaned copy).
- Wav2Lip is banned by the brief. Don't use CodeFormer (non-commercial license).
- Keep the AI-likeness label (`fanfb/templates.py: disclosure`, end slate line). Don't fake QA or sync scores.
- Ricky merges PRs quickly; keep each push tested and self-contained.

## Confirmed on main

- [PR #5](https://github.com/recaliendo/FanFB-Oneonta-VideoSeries/pull/5) added the likeness disclosure and approved pronunciation. Keep the locked script, TTS spellings, graphics and timeline.
- [PR #6](https://github.com/recaliendo/FanFB-Oneonta-VideoSeries/pull/6) merged the host framing fix. The host fills the 1080 × 1200 band above the lower third.
- [PR #7](https://github.com/recaliendo/FanFB-Oneonta-VideoSeries/pull/7) added checks for truncated or offset footage, caption fit and preview labeling.
- [PR #8](https://github.com/recaliendo/FanFB-Oneonta-VideoSeries/pull/8) added the offline worker and patch generator. Its merge does not install the patches on the production machine.

## Source comparison

At [main e31bc04](https://github.com/recaliendo/FanFB-Oneonta-VideoSeries/commit/e31bc04e2f737918981dcc883dab5984af8e37a3), all 54 tracked files matched the OneDrive project copy by byte size and OneDrive checksum after accounting for Windows line endings. Six older copies were updated and six missing files were added. The 16 handoff and export files stayed separate and unchanged. This comparison excludes the virtual environment and does not establish the state of the local production checkout.

## Inputs and evidence

Use the local production checkout for rendering. The OneDrive project folder is a separate copy. Keep new face, voice and render inputs outside the synced source tree. Git ignore rules cannot control cloud synchronization.

| Location relative to its root | Evidence and action |
|---|---|
| Local `private/narration.wav`, `private/narration.align.json`, `private/takes/L01.wav` through `L46.wav` | The owner reports a locked 201.59-second Chatterbox track. Check the files locally, including 48 kHz audio, sample count, line order and actual word timing. Preserve the approved track. |
| Local `private/host/portrait.png` and `private/host/HOST_NOTES.md` | Verify the 720 × 792 portrait and compare the pinned host setup with the approved test. |
| OneDrive `FanFB_handoff/host_v3_test/` | Earlier 15-second test, comparison versions, notes and six stills. The recommended GFPGAN 0.5 version and the two copies named `test_latentsync.mp4` share a SHA-256. Retain all versions. |
| OneDrive `FanFB_handoff/photos_clean.zip` | Archive present. Check extraction, EXIF/GPS removal and masking locally before using the cleaned copies in `private/photos/`. Keep the originals out of the edit. |
| OneDrive `exports/_draft_test.manifest.json` | Identifies the 20-second still-host draft. See [episode QA](../episodes/2026-W15-regular-season-recap-wildcard-live/QA.md). |

The photo inventory lists Chad, Crest, EZ, Jay, Lyle, LyleJames, Nick, Rabbbb1, Rabbbb2, Ricky and Scott. The current edit needs Chad, Crest, EZ, Lyle, Rabbbb2 and Ricky. The older proof has its own source mapping in `assets.json`. The earlier scratch-voice cut was reported separately and was not part of the OneDrive comparison.

## Host settings for the comparison

1. **Head motion.** Run the pinned LivePortrait revision on the portrait with synthetic calm sway only: about ±3° yaw, under 2° pitch and roll, and a blink every 3–5 s. Do not drive it with the webcam sample: every part of it has a hand near the chin. Keep the output at 720×792, 25 fps.
2. **Lips.** Run LatentSync 1.5 (bytedance; the weights are OpenRAIL++) with 25 steps, guidance 2.0, seed 1247 and DeepCache on. The earlier test notes report a 6.6 GB whole-GPU peak at these settings and 7.3 GB in a separate 20-step trial. Recheck memory with the replacement and use approximately 20-second chunks for the approved full run. Generate the motion track once for the whole clip, then chunk it, and crossfade the joins.
3. **Composite.** Take only the lower face from LatentSync and lay it over the sharp LivePortrait frame, so the eyes stay sharp.
4. **Mouth pass.** Run GFPGAN v1.4 at 0.5 strength on the mouth only.
5. **Speed.** Expect about 31 s of processing per second of video, so the full 201.59 s takes about 1.7 h on the 4060.
6. **Output.** Write `private/host/host.mp4`: 720×792, 25 fps CFR, H.264, frame count = round(201.59 × 25), in sync with `narration.wav` from frame 0.
7. **Check it.** Confirm duration and frame count, A/V sync at the start, middle and end, and look for seams at each chunk boundary.

Known weak spot: the mouth stays a little softer than the beard up close. Ricky accepted that.

## Local checks before the sample

Start in the local production checkout. Compare the branch and revision with GitHub. Preserve local changes. Confirm the available GPU and run the tests with the renderer environment active. Set up the separate landmark worker as documented before relying on the model test.

```powershell
git status --short --branch
git rev-parse HEAD
nvidia-smi --query-gpu=name,memory.total,memory.free --format=csv
python -X utf8 -m unittest discover -s tests -v
```

## Remaining steps

1. Verify the local inputs and GPU scripts. Complete the [replacement procedure](FACE_LANDMARKS.md) for cropping, lip sync, mouth compositing and QA. Check the 375-frame sample against the approved test on the same narration. Stop for owner review. Only after approval, render the full host track with the verified setup.
2. Render the episode:
   ```powershell
   python -X utf8 -m fanfb.episode --episode episodes/2026-W15-regular-season-recap-wildcard-live `
     --narration private/narration.wav --photos private/photos --host private/host/host.mp4 `
     --output exports/Oneonta_Playoffs_After_Dark_Episode_02_2026_27_Recap_and_Wildcard_Update_v01.mp4
   ```
   The estimated duration is 3:24 including the tail. Preserve the approved pauses and measure the resulting export.
3. Run QA:
   - **Technical:** ffprobe must show 1080×1920, 25 fps, yuv420p, AAC 48 kHz stereo, and faststart. Loudness must be −16 LUFS ±1 with true peak at or below −1 dBTP.
   - **Visual:** make a contact sheet and check it.
   - **Facts:** check them against `snapshot.json`.
   - **Sync:** report a SyncNet score only if you actually run SyncNet. Otherwise say it was not measured.
   - **Write-up:** record the results in `episodes/.../QA.md`.
   - **Human review:** ask Ricky to watch and listen.
4. Commit the QA report, captions (SRT), manifest, and updates to `docs/EPISODE_INDEX.md` and the README. Do not commit the MP4 or any media. Then open a PR and assign it to `recaliendo`.
