# Oneonta Playoffs After Dark — Episode and reference index

## Established canon

| ID | Title | Type | Runtime | Status | Reference |
|---|---|---|---:|---|---|
| REF-001 | Oneonta Playoffs — Ricky Flamboyant Edition | Full broadcast reference | 30 s | User-approved reference; technically verified original | [MP4](../assets/references/Oneonta_Playoffs_Ricky_Flamboyant_Edition.mp4) |
| REF-002 | Shut Up Lyle — Corrected | Short reaction reference | 4 s | User-approved reference; technically verified original | [MP4](../assets/references/Shut_Up_Lyle_Corrected.mp4) |

Historical episode timestamps and editable render source for these reference files are not part of the supplied materials. Do not infer them.

## Episode 2 — v06 private review

Week 15 results and Week 16 preview, December 23, 2026 editorial snapshot. The private picture review runs 4:31.52 at 25 fps. New voice pickups and final performance review remain outstanding. This edit is incomplete.

[Timeline and caption checks](../fanfb/review_timeline.py) use a continuous frame clock while allowing deleted shot IDs. [Synthetic tests](../tests/test_review_timeline.py) cover safe wrapping, exact margins, timing and dialogue preservation. The script, recordings, pictures, edit manifest, playback checks and render remain private.

## 2026 data snapshots

| Date | Scope | File | Status |
|---|---|---|---|
| 2026-12-20 | Regular season, final standings, Week 15 live playoff snapshot, conditional championship paths | [Season results and bracket](../data/2026/Oneonta_2026_Season_Results_and_Playoff_Bracket.md) | 70 results reconciled; live results not final |
| 2026-12-20 | Team statistics, team points, head-to-head and all-time record book | [Record book](../data/2026/Oneonta_2026_Record_Book.md) | Supplied Yahoo transcription; historical values not independently verified |

## Episode 2 — v03 camera preparation

**Week 15 · 2026-27 Recap and Wildcard Status Update**
[December 21, 2026 at 2 AM ET](../episodes/2026-W15-regular-season-recap-wildcard-live/snapshot_2026-12-21.json) · James vs. Jay final, Nick vs. Scott pending Monday night.
The [60-line performance](../episodes/2026-W15-regular-season-recap-wildcard-live/revision_v03.md) runs 285.88 seconds according to the [handoff](HANDOFF_CODEX_EPISODE_02.md).
Use the [camera prompter](../README.md#episode-02-status) and align the new footage to that recording.
[Preparation checks](../episodes/2026-W15-regular-season-recap-wildcard-live/QA.md) are complete. The 15-second comparison, approval and v03 export are pending.

## Episode 2 — v01 archive (superseded)

| Episode ID | Title | Round | Data snapshot | Estimated runtime | Status | Source |
|---|---|---|---|---:|---|---|
| 2026-W15-regular-season-recap-wildcard-live | 2026-27 Recap and Wildcard Status Update | Week 15 wildcard | Dec 20, 2026 ET, in progress (exact time not supplied) | 3:24.2 (204.20 s, 5,105 frames) | v01 release candidate rendered Dec 21, 2026 ET with the owner-approved host recipe · technical QA passed (−16.8 LUFS, −4.9 dBTP) · awaiting owner playback sign-off · MP4 private (gitignored `exports/`) | [Handoff](HANDOFF_CODEX_EPISODE_02.md) · [QA and source](../episodes/2026-W15-regular-season-recap-wildcard-live/QA.md) · [Locked brief](../episodes/2026-W15-regular-season-recap-wildcard-live/CODEX_PRODUCTION_PROMPT.md) · [Landmark integration](https://github.com/recaliendo/FanFB-Oneonta-VideoSeries/pull/8) |

The 3:51 cue sheet is the original editorial plan. The measured v01 export is 204.20 seconds (201.59 s narration plus the 2.60 s tail), 5,105 frames at 25 fps. Output: `exports/Oneonta_Playoffs_After_Dark_Episode_02_2026_27_Recap_and_Wildcard_Update_v01.mp4`, SHA-256 `fbc3d5e028b0537e9f04ea2da74134100cabf8ca3a325d10bd192e29294abc5c`; captions and manifest are in the episode folder.

## Future episodes

Append each episode as a new row with episode ID, title, round, data snapshot time in America/New_York, runtime, status, path to reproducible source, QA record, final playable output and version/commit. Preserve prior versions. See [AGENTS.md](../AGENTS.md) for required production and verification.
