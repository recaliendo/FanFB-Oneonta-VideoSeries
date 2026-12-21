# Episode 2 verification record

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

## Next review

Follow the [production handoff](../../docs/HANDOFF_CODEX_EPISODE_02.md). Verify the approved narration and word timings locally. Compare the new 20–35 second sample with the earlier host take before requesting approval. SyncNet score was not measured. A calibrated evaluation requires an authorized synchronized control. Final episode playback, mixing, continuity and owner approval are outstanding.

[Full source script](script.md) · [editorial cues](cues.json) · [standings and dated scores](snapshot.json) · [private asset mapping](assets.json) · [proof configuration](episode.yaml)
