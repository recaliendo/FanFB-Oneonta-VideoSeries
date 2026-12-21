# Episode 2 engineering log

## Phase 0 · December 20, 2026

Base f752a6d60b85b7f86bb1d5804c22d0d28c07d222. The reconstructed local index matched the upstream tree abc4b703c99ba11482792e1d186f96fbf24240a7. Checked all seven main history trees, project files and Library filename results. No exact source for face_v3.py, smooth_v4.py, build_synced.py, rebuild_dialogue.py, build_ricky.py, build_flamboyant.py or build_human_voice.py surfaced. The prior Python/NumPy/SciPy mesh and blink workflow is owner-reported. Leave legacy recovery open until original sources can be identified. No Remotion project surfaced.

Both [reference checksums](../assets/references/README.md) matched. Reviewed contact sheets and listened through the source tracks. The 30-second edit alternates a static smiling portrait, scoreboard graphics and crest. The four-second reaction has a tightly spaced three-word read and a separate end slate. Both are finished AAC mixes. Neither establishes a naturally synchronized camera control or an isolated authorized cloning sample.

Reproduce the CPU gate with `python scripts/smoke.py` from the root. Two independent libx264 encodes of a generated test pattern and tone matched byte for byte and decoded, with the expected streams and 50 frames. [Results](../episodes/2026-W15-regular-season-recap-wildcard-live/phase0-qa.json). Scope is codec stability on this build. The tone is intentionally outside dialogue mastering.

## Source boundaries

Use only Ricky’s own authorized performance for the host. Private consent documentation stays with the owner. Authorization covers the two published references and approved production text. New raw images, training, cloning, third-party uploads, paid processing and publishing exports require applicable separate clearance. Keep local inputs under private/ and drafts under exports/. No such remote processing ran. Preserve the original season tables and mark the later Week 15 projections as a dated in-progress snapshot.

## Phase 1 · parameterized compositor

Run from the repository root. The proof is a montage of the greeting and scene 2. The other scenes are source material for later work. The YAML references the full approved dialogue, a snapshot, keyed source checksums, frame ranges, colors and speech cues. All cuts are half-open frame ranges. The 25 fps timeline uses 1,920 audio samples per frame.

- fanfb.config validates repository paths, selected inputs and sample data. The 70 results and playoff arithmetic have independent regression tests.
- fanfb.voice assembles the scratch WAV from original archive audio and temporary Flite speech, then supplies two-pass loudnorm settings. To exercise private locked audio, set voice.mode to wav, supply voice.wav and voice.sha256, and conform the proof timings to exactly that many samples. Use an authorized PCM recording. A new WAV does not generate a new speaking face.
- fanfb.alignment exports the manually timed proof captions. No automated word alignment has run.
- fanfb.performance decodes the original archived reaction at playback speed. This adapter cannot synthesize speech or qualify the presenter.
- fanfb.composite draws proof cards and uses FFmpeg to fit original stills. fanfb.render streams frames to FFmpeg, writes a sidecar SRT and records hashes. fanfb.qa verifies the manifest against the matching source checkout and export directory, then tests packet timestamps, decode, seeking and mastered audio.

Use a new output version for each run. The renderer rejects release mode. Do not use the proof as an approved master.

## Phase 3 · narration-timed episode renderer (in progress)

The locked narration and alignment determine the full edit. Episode 02 already has approved takes. Verify the local WAV and timing map before use. Step 1 documents how the files were built and is unnecessary when they are intact.

1. `python -m fanfb.narration --script episodes/<id>/narration.yaml --takes <dir of L01.wav…> --out private/narration.wav [--words words.json]`
   lays one take per locked line end to end with the scripted pauses and writes `narration.align.json` (line and word times). `--scratch` makes a robotic Flite guide for timing tests only.
2. The lip-synced host is rendered against that exact WAV (Phase 2, laptop GPU).
3. `python -m fanfb.episode --episode episodes/<id> --narration private/narration.wav --photos private/photos [--host private/host/host.mp4] --output exports/<name>.mp4`
   reads `timeline.yaml` (shots and overlays anchored to lines/words, e.g. `L05@easiest`), draws `fanfb/templates.py` graphics from `snapshot.json` and `graphics.json`, burns captions, masters to −16 LUFS and writes SRT plus a manifest. Without `--host` the export is watermarked DRAFT.

The strength-of-schedule chart is drawn from snapshot.json points against ÷ 14; `tests/test_timeline.py` checks it, the locked dialogue, caption coverage and every graphics fact against the repository data. Photos stay in gitignored `private/photos` with EXIF/GPS stripped; the child in the Ricky archive photo is blurred and desaturated.

### Episode 02 face tracking change for review

Use the [offline landmark worker](FACE_LANDMARKS.md) for the replacement sample. It runs two Google networks on the CPU in an isolated Python environment. A local pipe takes RGB pixels and returns 478 pairs of image coordinates. No image is saved by the worker. Each frame is independent. Reject a missing or ambiguous host and stop on a bad model hash. The worker has no fallback to InsightFace.

The two generated patches change the LivePortrait crop seed and LatentSync alignment inputs. Existing LivePortrait motion, its 203-point refinement, LatentSync synthesis and mouth restoration remain separate stages. The private Windows compositing and QA scripts must use the same worker. Keep the full render on hold for review of the replacement sample.
