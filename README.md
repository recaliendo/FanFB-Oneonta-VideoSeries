# FanFB — Oneonta Playoffs After Dark

**ZERO CLASS. MAXIMUM ANALYTICS.**

An ongoing mobile-first satirical fantasy football sports broadcast for the Oneonta league, spanning the 2026 playoffs and championship. Ricky Caliendo, a theatrical vintage sports commentator, combines credible fantasy analytics with mock-serious commentary, rivalries, punchlines, and league banter.

## Start here

| Resource | Purpose |
|---|---|
| [AGENTS.md](AGENTS.md) | Canonical project instructions, creative standards, production workflow, data integrity, repository policy and quality gate |
| [Project scope](docs/PROJECT_SCOPE.md) | Series purpose, editorial scope, episode types and definition of done |
| [Brand and style guide](assets/brand/BRAND_GUIDE.md) | Recurring character, visual identity, tone, audio and motion guidance |
| [Reference asset manifest](assets/references/README.md) | Approved reference videos, technical specifications, checksums and usage |
| [Episode index](docs/EPISODE_INDEX.md) | Canonical reference releases and ongoing episode tracking |
| [Episode 2 — Codex execution prompt](episodes/2026-W15-regular-season-recap-wildcard-live/CODEX_PRODUCTION_PROMPT.md) | Original production script, editorial cue sheet, open-source-first performance stack, connector policies, phase gates and renderer implementation plan |
| [2026 season results and bracket](data/2026/Oneonta_2026_Season_Results_and_Playoff_Bracket.md) | 70 verified regular-season results, standings and dated playoff snapshot |
| [2026 record book](data/2026/Oneonta_2026_Record_Book.md) | 26 Yahoo record tables and source links, including historical records |

## Canonical creative references

- [Oneonta_Playoffs_Ricky_Flamboyant_Edition.mp4](assets/references/Oneonta_Playoffs_Ricky_Flamboyant_Edition.mp4): full-episode canon.
- [Shut_Up_Lyle_Corrected.mp4](assets/references/Shut_Up_Lyle_Corrected.mp4): short reaction canon.

Study the actual files before producing a new episode; do not substitute a generic host, voice or visual template. Future episode data must be time-stamped, validated against current league sources, and kept distinct from forecasts.

The repository is public. Richard explicitly approved publication of the two named reference renders and two Markdown snapshots, including their league data and recognizable likeness/voice, on December 20, 2026. This authorization is specific to those files, not blanket permission for future private material or new likeness/voice assets. The archival data files retain their original text; any earlier publication-status note reflects their pre-authorization state.

## Episode 02 status

**Ricky will perform the v03 script on camera to his existing recording.** Keep the original audio and sync the new footage line by line. The next review covers 00:25–00:40 only. Hold the full render for approval.

Build the offline reading and recording page from the repository root.

```sh
python -m fanfb.prompter --episode episodes/2026-W15-regular-season-recap-wildcard-live --output exports/Oneonta_E02_v03_Camera.html
```

Open the HTML locally. Rehearse with the arrow keys, or load the fixed WAV and timing JSON together. The camera option becomes available after verification. Save the take privately.

- [Production handoff](docs/HANDOFF_CODEX_EPISODE_02.md) covers local inputs, the host recipe and the review order.
- [Landmark setup](docs/FACE_LANDMARKS.md) covers the CPU worker and the two upstream patches. Keep the GPU tools and private media on the production machine.
- [Episode QA](episodes/2026-W15-regular-season-recap-wildcard-live/QA.md) distinguishes the earlier tests, the draft and the dated score snapshots. No final episode has passed review.

## Renderer status

Read the [architecture and recovery audit](docs/ARCHITECTURE.md) and [runtime requirements](docs/DEPENDENCIES.md). Run `python scripts/smoke.py` to verify the local CPU encoder with a generated two-second fixture. Phase 0 passed. Episode 2 remains in production. Original photos, consent records, voice samples and new renders stay private.

### Episode 2 • Phase 1 test

From the root on [supported Linux](docs/DEPENDENCIES.md), create a virtual environment and use its Python. The first three checks use only committed files.

```sh
python -m pip install -r requirements.lock
python scripts/smoke.py
python -m unittest discover -s tests -v
```

For the private excerpt, place the original schedule PNG and Lyle(2).webp at the exact paths listed in [assets.json](episodes/2026-W15-regular-season-recap-wildcard-live/assets.json). The files are matched by SHA-256. No photo uploads are needed. Run `sh scripts/phase1.sh v02` with a fresh version, or invoke the CLI directly.

```sh
python -m fanfb.render --config episodes/2026-W15-regular-season-recap-wildcard-live/episode.yaml --backend local --output exports/Oneonta_E02_Phase1_Test_v02.mp4
python -m fanfb.qa --manifest exports/Oneonta_E02_Phase1_Test_v02.manifest.json
```

The [episode folder](episodes/2026-W15-regular-season-recap-wildcard-live/) includes all ten locked scenes, editorial cues and the archived Week 15 snapshot. The 19-second test exercises two scenes with scratch narration. Host performance and release QA remain open.
