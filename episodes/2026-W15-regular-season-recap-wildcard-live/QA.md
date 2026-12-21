# Episode 2 verification record

## v03 camera preparation · December 21, 2026 ET

**Awaiting the private files.** The next review is 00:25–00:40, frames 625 through 999 at 25 fps. The recorded v03 audio remains the master. Use the mic on the new camera take only to align the picture.

| Check | Evidence |
|---|---|
| CPU and references | Both original SHA-256 values match the reference manifest. FFmpeg decoded both originals. Visual spot checks covered the opening, cards, reactions and end slates. No listening or voice-match certification in this run. |
| Regression suite | 32 tests passed with the pinned CPU landmark worker enabled. Its probe covered 69 frames from the published references. The two-second CPU smoke test encoded identically twice. |
| Reading page | All 60 lines matched at 1280×760, 390×844, 320×640 and 844×390 in headless Chromium. Tested via a local browser test origin. A wrong WAV and altered line text were rejected. A simulated camera, mic and silent test WAV exercised local sample capture, playback, saving and decoding. |
| Graphics | Inspected the schedule, lows, Rabbbb, 0.02 margin, status, two matchups, Mahomes and picks at phone scale. The [Dec 21 capture](snapshot_2026-12-21.json) shows James 163.34 vs. Jay 124.62 final (+38.72). Nick leads Scott 111.30 to 109.38 (+1.92). Scott is projected ahead by 19.81 with Mahomes left. |
| Pending | Private WAV and alignment verification, camera take, v01 and v02 comparisons, host metrics, listening, sign-off and full episode checks. No v03 host sample or episode was rendered. No SyncNet score. |

## Phase 1 · private compositor proof v01

**Phase 1 passed for a 19-second excerpt. Episode release remains blocked.** No new media has been published. Source files and test results apply to the Dec 20, 2026 ET production run.

| Check | Result |
|---|---|
| Phase 0 | Two matching CPU fixture encodes, [metrics](phase0-qa.json), [commit](https://github.com/recaliendo/FanFB-Oneonta-VideoSeries/commit/13e7fa7fcdebd27845b714fc4d51c6571ec84ac0) |
| Test artifact | Oneonta_E02_Phase1_Test_v01.mp4, private delivery. [Manifest](Oneonta_E02_Phase1_Test_v01.manifest.json), [captions](Oneonta_E02_Phase1_Test_v01.srt), [QA](Oneonta_E02_Phase1_Test_v01.qa.json) |
| CLI | sh scripts/phase1.sh v01 on an empty exports destination, 8/8 tests passed |
| Picture | 475 frames, 1080 × 1920 H.264 yuv420p, each PTS checked at 25 fps. Fast start, 3 seeks and full decode passed. |
| Sound | 48 kHz stereo AAC, −16.04 LUFS integrated, −5.31 dBTP. Reference greeting and catchphrase plus a deliberately temporary Flite rms guide. The guide voice sounds synthetic. |
| Review | Heard the exported track in two contiguous excerpts. Inspected a phone-scale sheet of six shots and eight boundary frames. The chart holds for 8 s, with captions below the source. The photo fades after the archive line. No continuous human playback sign-off. |
| Facts | All 70 games recomputed by team, PF, PA, wins and margins. Checked 10 schedule ranks, bye-team PF lead, Weeks 1, 5, 9 and 10, touchdown comparison and four wildcard rows. Season data comes from the two repository tables and named standings. Historical records follow supplied Yahoo transcription. |
| Wildcard scope | Dec 20 archived in-progress snapshot. Later Nick projection 130.94 supersedes 131.07. Nick leads by 4.32, Scott projects ahead by 1.89. James leads by 25.90 and projects ahead by 20.59. Neither pick is final. No wildcard scenes in the proof. |

## December 20 reconciliation

| Evidence | What it establishes |
|---|---|
| Approved 15-second host test | The earlier detector was used. OneDrive reports matching SHA-256 values for the two named test copies and the GFPGAN 0.5 version. This approval applies only to that take. |
| 20-second still-host draft | The manifest identifies 500 frames at 25 fps and 1080 × 1920. Its output SHA-256 matches OneDrive metadata. The 11 code, 10 episode and two font hashes match the [PR #6 source](https://github.com/recaliendo/FanFB-Oneonta-VideoSeries/commit/4c39881047cce929dfdb5c0a12cfca34b1088a42) after accounting for Windows line endings. Playback and private source media were outside this comparison. |
| Replacement tracking | The [CPU probe](../../docs/FACE_LANDMARKS.md) covers 69 selected reference frames. The new talking sample, GPU integration, SyncNet evaluation and completed episode remain pending. |

### Week 15 source precedence

All 10 standings rows agree with the season results. The four running scores match both captures. Use the later [episode snapshot](snapshot.json) for the locked edit and preserve the [earlier season table](../../data/2026/Oneonta_2026_Season_Results_and_Playoff_Bracket.md) as an archive. Neither capture shows final scores.

| Manager | Running score | Earlier projection | Episode projection |
|---|---:|---:|---:|
| Nick | 97.70 | 131.48 | 130.94 |
| Scott | 93.38 | 132.98 | 132.83 |
| James | 140.94 | 166.49 | 164.34 |
| Jay | 115.04 | 143.75 | 143.75 |

The later projected margins are 1.89 for Scott and 20.59 for James. Verify new data separately for later episodes.

## Earlier review plan (superseded)

Follow the [production handoff](../../docs/HANDOFF_CODEX_EPISODE_02.md). Verify the approved narration and word timings locally. Compare the new 20–35 second sample with the earlier host take before requesting approval. SyncNet score was not measured. A calibrated evaluation requires an authorized synchronized control. Final episode playback, mixing, continuity and owner approval are outstanding.

[Full source script](script.md) · [editorial cues](cues.json) · [standings and dated scores](snapshot.json) · [private asset mapping](assets.json) · [proof configuration](episode.yaml)

## Episode 02 archive · v01 (Dec 21, 2026 ET)

**Release candidate rendered and checked. Owner playback sign-off is still outstanding.** The MP4 is private: it stays in the gitignored `exports/` folder because the repo is public. Captions and manifest are committed here.

| Check | Result |
|---|---|
| Output | `exports/Oneonta_Playoffs_After_Dark_Episode_02_2026_27_Recap_and_Wildcard_Update_v01.mp4`, 46,613,954 bytes, SHA-256 `fbc3d5e0…294abc5c`. [Manifest](Oneonta_Playoffs_After_Dark_Episode_02_2026_27_Recap_and_Wildcard_Update_v01.manifest.json) (status `candidate`), [captions](Oneonta_Playoffs_After_Dark_Episode_02_2026_27_Recap_and_Wildcard_Update_v01.srt) (65 cues) |
| Picture | 1080 × 1920 H.264 High, yuv420p, 25/1 CFR, 5,105 frames, 204.20 s (201.59 s narration + 2.60 s tail). `moov` before `mdat` (fast start). |
| Sound | AAC LC 48 kHz stereo. EBU R128: **−16.8 LUFS** integrated (target −16 ±1), **−4.9 dBTP** true peak (limit −1), LRA 3.3 LU. |
| Host track | `private/host/host.mp4`, 720 × 792, 25 fps, **5,040 frames** = round(201.59 × 25), narration muxed from frame 0, SHA-256 `d6b5a75a…82a43c21`. |
| Host recipe | The approved recipe, by owner decision on Dec 21: LivePortrait synthetic sway with blinks (one continuous motion track), LatentSync 1.5 at 25 steps, guidance 2.0, DeepCache and seed 1247, in ten 500-frame chunks with 16-frame padding and crossfaded joins, then the lower-face composite and GFPGAN v1.4 at 0.5 on the mouth. Motion track and LatentSync ran on the laptop RTX 4060. The GFPGAN pass ran on the owner's RunPod RTX A5000 (torch 2.8.0+cu129, `cuda`), taking 1,657 s, with 5,040 frames, 0 missed faces and 328 nvidia-smi samples averaging 26% utilization (max 61%). Pod files were deleted afterwards. |
| Detector licence | This take uses InsightFace buffalo_l detection and landmarks, which are **non-commercial only**. That is acceptable for the private league video. Swap to the [MediaPipe replacement](../../docs/FACE_LANDMARKS.md) and re-render before any monetisation. |
| Seams | Face-region frame-to-frame difference at the nine chunk joins: max 0.93–1.55 against a whole-clip p99 of 1.24 (0.75–1.25 × p99). The joins sit within normal head motion and blinks, with no visible jump. |
| Visual | 16-frame contact sheet, evenly spaced. All photo cutaways rendered (Lyle, Chad, Rabbbb2, Ricky, EZ, Crest hashed in manifest; none missing). Captions sit in the lower band, well below the mouth, with no clipped text. The AI-likeness label shows on host shots. |
| Facts | Graphics match `snapshot.json` (Week 15 in progress, Dec 20 Yahoo snapshot): Nick 97.70 vs Scott 93.38 (proj 130.94 / 132.83, 47 / 53 %), James 140.94 vs Jay 115.04 (proj 164.34 / 143.75, 83 / 17 %). These are live projections, not final results, and are labelled as such. |
| Sync | **SyncNet not measured.** Proxy (`host_qa.py`: 106-point mouth height against audio RMS over all 5,040 frames): best lag +1 frame (40 ms), r = 0.32 (0.31 at lag 0). The idle base without lips scores r = 0.05, and the approved 15 s test scored 0.26. Mouth sharpness is 0.43× the idle mouth (test 0.48×) and eye sharpness is 109 (source 118). The lower face shifts 5 colour levels against the idle frame. Upper-face PSNR against idle is 39.1 dB. |
| Tests | `python -X utf8 -m unittest discover -s tests`: 23 run, 22 pass, 1 skipped (the landmark model test needs the optional worker). |

Known weak spot (accepted earlier): the mouth stays a little softer than the beard up close.
