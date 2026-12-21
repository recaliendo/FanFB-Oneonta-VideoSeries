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
