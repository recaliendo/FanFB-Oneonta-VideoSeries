# Handoff to Codex: Episode 02 (state as of Dec 20, 2026, 10:31 PM ET)

**Owner update for the next sample.** Follow the [landmark replacement procedure](FACE_LANDMARKS.md) before running the host pipeline. The previous approval only covers the earlier take. Replace the restricted detector and dense landmark weights in every active stage, show the new 15-second sample locally, and wait for approval before the full render.

Brief: `episodes/2026-W15-regular-season-recap-wildcard-live/CODEX_PRODUCTION_PROMPT.md` (the master prompt; still governs).
Read `AGENTS.md`, `docs/ARCHITECTURE.md` (Phase 3 section) first.

## Hard rules (from Ricky)
- **Free, open-source tools only.** No HeyGen, ElevenLabs, paid cloud GPU, or any upload of Ricky's face or voice.
- **Repo is public.** Photos, crest, voice and face media stay in gitignored `private/`. Never commit them.
- Never use `Lyle 2.JPG` or `Lemdaddy 1.JPEG` (explicit composites). Strip EXIF/GPS. The child in the Ricky photo stays masked (already done in the cleaned copy).
- Wav2Lip is banned by the brief. Don't use CodeFormer (non-commercial license).
- Keep the AI-likeness label (`fanfb/templates.py: disclosure`, end slate line). Don't fake QA or sync scores.
- Ricky merges PRs quickly; keep each push tested and self-contained.

## Done (on `main`)
- Narration-timed renderer: `fanfb/narration.py` (per-line takes → `narration.wav` + `.align.json`), `fanfb/episode.py` (composite + FFmpeg encode + loudnorm −16 LUFS + SRT + manifest), `fanfb/templates.py` (all graphics), `timeline.yaml`, `narration.yaml` (locked dialogue, TTS spellings), `graphics.json`. Tests: `python3 -m unittest tests/test_episode.py tests/test_timeline.py` (13 pass).
- AI-likeness label and the "Onee-onta" TTS spelling (PR #5).
- Branch `claude/project-thread-wq31jd` has one unmerged commit (0b021df): the host video now fills the 1080×1200 band above the lower third (about 1.5× scale), not a 2.4× full-frame cover. Open a PR for it.

## Assets: where they are
On Ricky's laptop (Windows, RTX 4060 8 GB), repo clone at `C:\Users\Richa\code\FanFB-Oneonta-VideoSeries`:
- `private\narration.wav`: the final cloned voice. Chatterbox TTS, 46 lines, all transcript-verified, 201.59 s.
- `private\narration.align.json`: the word timings for that take.
- `private\takes\L01–L46.wav`: the individual line takes.
- `private\host\portrait.png`: the source face, 720×792, taken from the Flamboyant reference at 2 s.
- `private\host\HOST_NOTES.md`: pinned versions and licence notes.
- `OneDrive\FanFB_handoff\host_v3_test\`: the approved 15 s host test, plus stills.

Elsewhere:
- **Cleaned photos (EXIF stripped, child masked):** Ricky has `photos_clean.zip` in the Claude project files. Unzip it to `private/photos/`. Keys: Chad, Crest, EZ, Jay, Lyle, LyleJames, Nick, Rabbbb1, Rabbbb2, Ricky, Scott.
- **Draft cut with the scratch voice:** `Oneonta_E02_Draft_ScratchVoice_v01.mp4`, also in the project files.

## Approved host recipe (Ricky approved the 15 s test; full render NOT done)
1. **Head motion.** Run LivePortrait (KwaiVGI) on the portrait with synthetic calm sway only: about ±3° yaw, under 2° pitch and roll, and a blink every 3–5 s. Do not drive it with the webcam sample: every part of it has a hand near the chin. Keep the output at 720×792, 25 fps.
2. **Lips.** Run LatentSync 1.5 (bytedance; the weights are OpenRAIL++) with 25 steps, guidance 2.0 and DeepCache on. On 8 GB it peaks at about 7.3 GB, so render in ~20 s chunks. Generate the motion track once for the whole clip, then chunk it, and crossfade the joins.
3. **Composite.** Take only the lower face from LatentSync and lay it over the sharp LivePortrait frame, so the eyes stay sharp.
4. **Mouth pass.** Run GFPGAN v1.4 at 0.5 strength on the mouth only.
5. **Speed.** Expect about 31 s of processing per second of video, so the full 201.59 s takes about 1.7 h on the 4060.
6. **Output.** Write `private/host/host.mp4`: 720×792, 25 fps CFR, H.264, frame count = round(201.59 × 25), in sync with `narration.wav` from frame 0.
7. **Check it.** Confirm duration and frame count, A/V sync at the start, middle and end, and look for seams at each chunk boundary.

Known weak spot: the mouth stays a little softer than the beard up close. Ricky accepted that.

## Remaining steps
1. Render the full host track as above.
2. Render the episode:
   ```
   python -m fanfb.episode --episode episodes/2026-W15-regular-season-recap-wildcard-live \
     --narration private/narration.wav --photos private/photos --host private/host/host.mp4 \
     --output exports/Oneonta_Playoffs_After_Dark_Episode_02_2026_27_Recap_and_Wildcard_Update_v01.mp4
   ```
   The episode runs 3:22 plus the end slate. That is under the brief's 3:35 target, but the brief says to time the episode to the dialogue, so that's fine. You may lengthen the pauses in `narration.yaml`.
3. Run QA:
   - **Technical:** ffprobe must show 1080×1920, 25 fps, yuv420p, AAC 48 kHz stereo, and faststart. Loudness must be −16 LUFS ±1 with true peak at or below −1 dBTP.
   - **Visual:** make a contact sheet and check it.
   - **Facts:** check them against `snapshot.json`.
   - **Sync:** report a SyncNet score only if you actually run SyncNet. Otherwise say it was not measured.
   - **Write-up:** record the results in `episodes/.../QA.md`.
   - **Human review:** ask Ricky to watch and listen.
4. Commit the QA report, captions (SRT), manifest, and updates to `docs/EPISODE_INDEX.md` and the README. Do not commit the MP4 or any media. Then open a PR and assign it to `recaliendo`.
