# CODEX MASTER EXECUTION PROMPT — ONEONTA PLAYOFFS AFTER DARK
## Episode 2: 2026-27 Recap and Wildcard Status Update

You are the lead Codex production engineer, video editor, motion designer, fantasy-football analyst and supervising producer. **Execute the work**, not just describe it. Deliver the finished Episode 2 MP4 plus a tested, parameterized video pipeline reusable for the remaining playoffs.

**Canonical GitHub repository:** https://github.com/recaliendo/FanFB-Oneonta-VideoSeries  
**Canonical project rules:** https://github.com/recaliendo/FanFB-Oneonta-VideoSeries/blob/main/AGENTS.md  
**Episode ID:** `2026-W15-regular-season-recap-wildcard-live`  
**Episode title:** Episode 2: 2026-27 Recap and Wildcard Status Update  
**Brand:** Oneonta Degenerates · ZERO CLASS. MAXIMUM ANALYTICS.  
**Target:** 1080 × 1920, portrait 9:16, 25 fps CFR, H.264/yuv420p, stereo AAC 48 kHz, fast-start MP4, approximately 3:35–4:05 (working cut 3:51). Re-time to the dialogue, not an arbitrary deadline.

## 1. Preflight: trust the repository, not assumptions

- Read `AGENTS.md`, `README.md`, `docs/EPISODE_INDEX.md`, `docs/PROJECT_SCOPE.md`, `assets/brand/BRAND_GUIDE.md` and the reference manifest. Inspect and listen to both actual approved MP4s: `assets/references/Oneonta_Playoffs_Ricky_Flamboyant_Edition.mp4` and `assets/references/Shut_Up_Lyle_Corrected.mp4`. Match their brand, studio and authorized voice; do **not** copy the static-mouth technique of the former.
- Read `data/2026/Oneonta_2026_Record_Book.md`, `data/2026/Oneonta_2026_Season_Results_and_Playoff_Bracket.md`, and root `Standings 2026-27 with Names` (or current user-provided `Standings-2026-27-with-Names.txt`). Use the latest user-provided live data as source of truth. Check the December 20, 2026 ET snapshot before release; if no newer verified data, label this an archived in-progress snapshot, not live now. Refresh all dependent script numbers, captions, graphics and picks together if new data is supplied; if Round 1 is final, stop and request an editorial update rather than misstate the status.
- User's revised production brief `Oneonta_2026_W15_Regular_Season_Recap_and_Wildcard_Update_Production_Brief.md` v3.0 (Library revision 2) and this prompt contain the latest approved dialogue and editorial cues. Locate authorized project media by exact file name in repo or supplied local/project assets. The December 20 Git-tree check found the references/data but no committed reusable renderer or new photo/chart files. Record missing inputs; ask for affected authorized originals (especially the host image or clean voice reference) if not accessible. Do not silently substitute. This prompt is authorized for public commit; **not** new raw likeness/voice, archive photos, private screenshots, credentials or consent recordings.
- Audit actual environment: git status, branch/head, repo file tree, Python/FFmpeg/ffprobe, dependencies, available codecs, CUDA/PyTorch, GPU/VRAM, storage, network, installed skills/MCP connectors and auth. User's laptop has an RTX 4060 Laptop GPU (8 GB VRAM); verify where Codex is running before assuming it is available. Do not download arbitrary executables or weights without inspecting official source, licenses, fingerprints and disk requirements.
- Audit supplied prior pipeline: Python, FFmpeg, Pillow, NumPy, SciPy; inspect recoverable `face_v3.py`, `smooth_v4.py`, `build_synced.py`, `rebuild_dialogue.py`, `build_ricky.py`, `build_flamboyant.py`, `build_human_voice.py`. The audit reports manual keyframes/mesh warps/blinks and a static Flamboyant presenter. GitHub tree/README corroborate missing committed renderer; do not pretend those scripts are present/recovered until located. Remotion is mentioned but not implemented.

## 2. Technology and connector decisions

Open-source/local-first, modular, reproducible. Choose **one** composition workflow and one validated performance backend for the episode; do not install every alternative or claim that a named model works until tested. Verify model **code, checkpoints, dependency, font, SFX, commercial-use and likeness/voice permissions** at pinned revisions. Record license URLs/checks, compatible versions, actual cost/VRAM and results in `docs/ARCHITECTURE.md` and `docs/DEPENDENCIES.md`. Never assume a code license also covers weights. Missing license/permission means reject that component.

| Layer | Preferred approach / official upstream |
|---|---|
| Orchestration and motion graphics | [HyperFrames](https://github.com/heygen-com/hyperframes) skills and templates if compatible with Codex, or [Remotion](https://github.com/remotion-dev/remotion) skills if licensed/appropriate. Remotion requires a company license outside its free-license eligibility; recheck [official terms](https://www.remotion.dev/pricing). If neither is practical, deterministic Python + FFmpeg/Pillow is the fallback compositor. |
| Voice | Authorized Ricky human recording preferred; otherwise [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS) or [Chatterbox](https://github.com/resemble-ai/chatterbox) with explicitly authorized Ricky voice samples. Verify model weights/license and cloning rights. Clean gently with [DeepFilterNet](https://github.com/Rikorose/DeepFilterNet), then [ffmpeg-normalize](https://github.com/slhck/ffmpeg-normalize) or FFmpeg loudnorm. Lock 48-kHz narration before facial generation; final mix target −16 LUFS integrated ±1 LU and ≤ −1 dBTP. Preserve breaths and dynamic delivery; no destructive noise gating. |
| Local host performance | [LivePortrait](https://github.com/KlingAIResearch/LivePortrait) for expressions and natural head motion (authorized real driving footage if needed; it is not a complete audio-to-video model), followed by [MuseTalk](https://github.com/TMElyralab/MuseTalk) **or** [LatentSync](https://github.com/bytedance/LatentSync) for speech-driven lip sync. Test short chunks at suitable inference resolution, stable face crops and mixed precision; benchmark actual 8 GB feasibility instead of promising it. No hand-built mouth sprites or mesh-warp loops as final host. |
| Hero-quality alternative | If local quality fails, benchmark [LongCat-Video-Avatar 1.5](https://github.com/meituan-longcat/LongCat-Video), [InfiniteTalk](https://github.com/MeiGen-AI/InfiniteTalk), or Wan-S2V from [Wan2.2](https://github.com/Wan-Video/Wan2.2). Verify official checkpoints, prerequisites and identity/scene continuity. Rent A100-class or appropriate GPU on Modal/RunPod only with user-approved spend and media-processing authorization; meter runtime, terminate GPU jobs, do not require paid cloud by default. |
| Managed performance fallback | HeyGen connector or authorized API, using consented Ricky avatar/digital twin and **exact final audio**. Test a short phrase first, compare against local render and canonical references; preserve set, identity, orientation and voice. No automatic paid generation or unauthorized uploads. |
| Alignment/captions | [WhisperX](https://github.com/m-bain/whisperX) for word-level alignment against the locked script/audio; correct fantasy names, scores and religious/cultural words manually against narration. Export SRT/ASS and timed JSON. |
| Mastering and QA | FFmpeg/ffprobe, reproducible Python tests, contact sheets and [SyncNet](https://github.com/joonson/syncnet_python) or equivalent licensed evaluation. **Do not use Wav2Lip**: excluded from this production for licensing and visual-quality reasons. Do not confuse SyncNet evaluation with using Wav2Lip for synthesis. |

### Codex connector scope and priority

Prefer Codex's shell, local files and Git/GitHub connector for reproducible code, asset retrieval from authorized sources, reviews, repository commits and CI. Discover which tools/skills the active Codex environment actually exposes before invoking them; use their documented workflows (do not assume Claude-specific connector names or capabilities).

1. **GitHub — mandatory:** inspect current tree, branches, history, file SHAs, issues/PRs; commit scoped changes and verify the remote. Prefer native git for local repo and GitHub connector for remote operations.
2. **HeyGen — managed fallback:** consented avatar/voice, talking-photo/digital-twin video or precise audio-driven presenter shots. Use connector asset-import and consent flows, poll for completion, retrieve output and include in local FFmpeg edit. Do not use generic stock host or unconstrained video generation for exact speech.
3. **Adobe — optional:** authorized photo cleanup/crop, audio cleanup, timeline compositing or visual polish if materially better than local tools. Use exact script/time-coded cue sheet; do not use automatic highlight selection as the final editor.
4. **ElevenLabs — optional if actually connected:** authorized Ricky voice only; audio sample approval, script exactness and consent required. If no such connector exposed, use local TTS/human voice or another authorized service; do not assume ElevenLabs is available. A generic voiceover connector is not a substitute for an approved host likeness/voice. Never clone another league member.
5. **Modal/RunPod — optional authorized GPU execution:** not required connectors; use official APIs/CLI only where configured and approved. Keep account credentials in environment secrets, not git.

Do not move private assets to a service merely because that connector exists. Document which backend was chosen, alternatives tested/not tested and why. If an essential connector is absent, use a viable local path or state the blocker; never fabricate availability or an output.

## 3. Phase-gated engineering execution

Create a scoped branch; preserve user changes and originals. Each phase ends with a test artifact, QA report and meaningful git commit. Do not advance when its gate fails; repair and rerun. A compositing smoke test may use non-identifying fixtures, whereas the final episode must pass real host performance checks.

**Phase 0 — Recover, audit, stabilize.** Locate actual legacy scripts and any authoritative dependencies, recover unchanged sources into `legacy/` with provenance, don't synthesize missing legacy files or assert recovery. Document architecture honestly, update README, record installed tools/GPU/licenses/consent boundary, get a deterministic FFmpeg smoke render of fixture assets. Commit the recovered code and audit/QA.

**Phase 1 — Parameterized renderer.** Create a runnable CLI, e.g.:
```bash
python -m fanfb.render --config episodes/2026-W15-regular-season-recap-wildcard-live/episode.yaml --backend local --output exports/Oneonta_Episode_02_v01.mp4
python -m fanfb.qa --manifest exports/Oneonta_Episode_02_v01.manifest.json
```
Implement actual CLI flags/entry points, not placeholder commands; add dependency lock and installation instructions for Linux/Windows or explicit supported environment. YAML config drives title, script, authorized voice path, host reference, shots, asset paths/checksums, timed captions, statistics, brand tokens, render settings and backend selection. Validate missing/invalid assets, input schema, durations, data, and output path. Separate deterministic compositor, voice/aligner, performance adapter and QA. Test a short sample with score graphics and synthetic or authorized voice. Commit CLI/tests/config/manifest and smoke QA.

**Phase 2 — Audio-driven host module.** One common interface, e.g. `render_performance(audio_wav, host_ref, driving_ref=None, config=..., out_dir=...) -> PerformanceArtifact`, with local/remote/HeyGen adapters. Open with a 10–15s representative test (opening + Lyle catchphrase, numbers, pauses). Benchmark local candidate first, then test cloud or managed only if needed and authorized. Match final recorded audio sample-for-sample, no downstream speed manipulation. Preserve temporal consistency across chunks, overlap handles and consistent crop/color, teeth, beard, wardrobe and lighting. Select the best passing backend. Control gaze, natural head pose, brows, blinks, breath, coarticulation, resting mouth and gestures—not lips alone. Use genuine host footage where superior. Commit adapter, tests, selected settings, sample artifact reference/QA and measured findings. A static portrait with motion graphics/voice-over is only an explicitly labeled draft/fallback, never a passing final host.

**Phase 3 — Templates and editorial assembly.** Create reusable, editable scoreboard, ranked schedule chart, lower-third, historical comparison, portrait cutaway, end slate, caption, prediction bar and status templates. Compose the complete Episode 2 timeline with the approved narration/cues below. Use exact numeric inputs and programmatic text rather than image-generated typography. Test a segment containing an A-roll-to-photo cut, chart, live score and caption; fix mobile clipping, mix and timing. Commit templates/EDL/tests/QA.

**Phase 4 — Final master and release gate.** Render full episode, validate via section 7, fix and repeat until all gates pass. Commit the episode config, script, provenance, caption file, QA, render manifest and approved output or retrievable release pointer. Update README and episode index. Do not mark released or make a public media upload without authorization; deliver playable MP4 privately if that is the approved distribution path.

## 4. Creative canon / edit direction

Use Ricky Caliendo's authorized likeness, established shaved head, short beard, mischievous smirk, expressive eyebrows, burgundy velvet blazer, cream shirt, patterned gold tie, silver vintage microphone, wood desk, amber lamps and retro CRT sports set. Visual continuity: burgundy #621627, antique gold #E4B55E, navy #0B1527, ivory #FFF3D8, supporting slate #52647B; classic serif titles, high-contrast legible sans-serif captions and data. Match source frames and actual approved crest, not an invented logo. The Flamboyant Edition supplies the look and pacing, not its static mouth.

Deadpan, flamboyant, sarcastic, polished sports authority with deliberate comedic pauses and adult friend-group banter. Do not copy a specific celebrity voice. Pronounce Oneonta “oh-nee-ON-tuh”; LIE as L-I-E. Pronounce names, Shema, Hanukkah and numbers carefully and naturally. Use the locked exact dialogue below; only normalize punctuation and pronounce numeric tokens. Mark absurd scenarios as satire; don't fabricate evidence or real footage of jokes, use religious caricatures, or attribute actual personal allegations. Don't invent extra unapproved lines. Keep user voice and photography authorized.

Build a true edited broadcast, not a talking-head slideshow. A-roll carries authentic host performance. Purposeful B-roll, named archive portraits, footage, J/L cuts, two-up comparison cards, restrained push-ins and score animations enhance words. Match cuts to name/stat/beat; do not cover bad sync with random B-roll. Portraits do not speak or receive synthetic facial animations. Crop or mask children and unrelated bystanders; archival jokes remain visibly satirical. Use actual audience-ready footage, not stock substitutions, when authorized. Maintain captions 1–2 lines, gold-outlined dark box, mobile-safe zones, unobstructed faces/stats; cleared score/ambience/SFX below speech. Allow pauses, no synthetic robotic delivery.

## 5. Locked Episode 2 dialogue and edit cues
### 0:00–0:10 — 1. Opening

**Narration (verbatim):**

“Good evening, Oneonta. Let's do a regular season recap. I have the numbers, and frankly, several of you need a refund.”

**Edit:** Anchor at desk; very short branded title slate **EPISODE 2: 2026-27 RECAP AND WILDCARD STATUS UPDATE** (comfortable portrait wrapping). Lower third **THE REGULAR SEASON AUDIT**. Eyes to camera, skeptical eyebrow.

### 0:10–0:28 — 2. Regular-Season Royalty

**Narration (verbatim):**

“Lyle and EZ went twelve and two. Lyle led the league in scoring against its easiest schedule. Outstanding numbers. A lovely little velvet-rope schedule.

Shut up, Lyle.”

**Edit:** Two 12–2 bye cards: #1 Lyle 2,208.66 PF; #2 EZ 2,191.60 PF. On “led the league in scoring,” reveal the top PF number; on “easiest schedule,” cut to **Oneonta_Episode_2_Lyle_Strength_of_Schedule.png** (full-screen, hold for ~8–10s across the velvet-rope line). Highlight Lyle's 126.57 vs league average 139.18. Return to host on “Shut up, Lyle,” then fade in **Lyle(2).webp** (required) with the signature gold-outlined **SHUT UP, LYLE!** lower third. Let the joke land before the cut.

### 0:28–0:55 — 3. James — The Offensive Weapon

**Narration (verbatim):**

“James posted the season's biggest score: two hundred ten point seven eight.

Sixteen touchdowns in Week Fourteen, one shy of the league record from 2014.

James, you're not a top team, you're Josh Allen with a dumb team name. Even Hailee Steinfeld doesn't depend on Josh as much as your roster does.”

**Edit:** Show 210.78 W5 vs Jay and 16 TD W14; compare with 17 by MANziel UP ! in 2014. Return to anchor for the Josh Allen roster roast; optional verified James archive crop, no unsupported season contribution statistic. Do not imply statements about Hailee Steinfeld's actual relationship or private life; this is the sports-roster joke.

### 0:55–1:25 — 4. The Statistical Basement

**Narration (verbatim):**

“Jay gave us the lowest points scored week with 58.38 during Week 9... Somewhere a Florida Man read that box score and said, 'Damn, and I thought *my* week was bad.' He'd just been arrested for fighting a mailbox.

Chad had the lowest season total. Dude's been yanking on the wrong udder all season and wondering why nothing's coming out.”

**Edit:** Show Jay's Week 9 58.38 and 0 TD. Use a neutral comedic visual (e.g., simple mailbox graphic) only if useful; never present the fictional Florida Man anecdote as actual news. For Chad, show 1,651.00 lowest season PF, then **fade in Chad(1).webp** on “wrong udder” and hold through the punchline. The prior 2019 Benjamins historical card is optional graphic-only; not voiced in the revised script.

### 1:25–1:55 — 5. The Schedule Strikes Back

**Narration (verbatim):**

“Rabbbb outscored two playoff teams and still only won four games. That's not bad luck, that's the Ricky Curse. You put a cocky-ass bet against Ricky in Week 1, and the fantasy gods have been keying your car every Sunday since.

LemDaddy faced the toughest schedule and lost eleven. James beat him by one hundred twelve point eight two.”

**Edit:** Rabbbb's 1,912.78 PF (4–10) vs playoff Nick 1,875.62 and Jay 1,876.56. Use labeled Rabbbb archive shot, then playful gold **THE RICKY CURSE** graphic to establish the recurring joke; no fabricated footage of a real vandalism event or wager. LemDaddy 3–11, 147.80 opponent points/week; W1 James 203.34 vs LemDaddy 90.52, margin 112.82.

### 1:55–2:12 — 6. Ricky Makes History

**Narration (verbatim):**

“And yours truly lost by two hundredths of a point. The smallest victory margin in league history.

I finally made the record book.

Unfortunately, it was the obituary section.”

**Edit:** Week 10: EZ 160.22, Ricky 160.20; dramatize **0.02** / **SMALLEST MARGIN IN LEAGUE HISTORY**. Return to Ricky on “I finally made the record book.” Fade in **Ricky(1).webp** on “obituary section,” cropped/masked to exclude the child in the background while preserving the adult subject. Treat this as self-deprecating archive humor, not an actual obituary.

### 2:12–2:23 — 7. Bye-Week Luxury

**Narration (verbatim):**

“While Lyle and EZ get pedicures during their bye week… two actual playoff matchups are fighting for their lives.”

**Edit:** Fade in **Lyle(2).webp** on “Lyle” and **EZ(2).webp** on “EZ,” then ease into a gold-framed two-up portrait for “pedicures.” **BYE WEEK LUXURY · SATIRICAL CUTAWAY**. Both photos required; not documented pedicure footage. Transition to **WEEK 15 · WILDCARD STATUS · DEC 20, 2026 · IN PROGRESS** on “two actual playoff matchups.”

### 2:23–2:59 — 8. Wildcard Update — Nick vs. Scott

**Narration (verbatim):**

“Nick leads Scott by 4.32, but Scott is the 53% favorite, projected to win by 1.89.

Three players left each.

That's not a matchup. That's a coin flip that's been sitting in traffic on the LIE for three hours, kvetching the whole way.

And Scott has Mahomes on Monday night. Nick, I'd start saying the Shema now. Mahomes has broken more hearts in December than a Long Island dentist who said he'd 'definitely call after Hanukkah.'”

**Edit:** #5 Nick 97.70 actual / 130.94 projected / 47%; #4 Scott 93.38 actual / 132.83 projected / 53%. Actual gap 4.32, Scott projected edge 1.89, 3 starters left each. Mahomes Monday-night spotlight, remaining-player strip. Return to host for the user's Long Island traffic and holiday jokes; use only generic traffic imagery if an insert adds value, no religious caricatures or fabricated real-person scenes.

### 2:59–3:35 — 9. Wildcard Update — James vs. Jay

**Narration (verbatim):**

“James leads Jay by 25.9. Yahoo gives James an 83% chance.

Josh Allen's 42.54 did the heavy lifting again. At this point James should be listing Josh as a dependent on his taxes.

Jay needs Goff and the Vikings defense to pull off a small biblical miracle. We're talking water into wine, Oneonta booty call into housewife, and Jared Goff not throwing a pick in a big game. Only one of those has actually happened.”

**Edit:** #3 James 140.94 actual / 164.34 projected / 83%; #6 Jay 115.04 actual / 143.75 projected / 17%. Actual gap 25.90, projected advantage 20.59. Josh Allen 42.54 already scored. Two starters each: Jefferson + Bowers vs Goff + Vikings D/ST. Return to anchor for tax-dependent and miracle jokes. Do not present the hyperbole about Goff as a literal player statistic.

### 3:35–3:51 — 10. Closing Predictions

**Narration (verbatim):**

“My picks: Scott, reluctantly. James, convincingly. Jay, spiritually.

See you after Round One.

Zero class. Maximum analytics. And Rabbbb, the curse is still active, motherfucker.”

**Edit:** Show **RICKY'S PICKS**: Scott 53% (razor thin), James 83% (clear favorite); Jay “spiritually” is a comic aside, not a third pick. Return to anchor for sign-off and final curse callback; deliver the approved crest/tagline after the final spoken line. Next update: End of Playoff Round 1, only if still accurate.

## 6. Data, required graphics and exact asset mapping

Numbers are from supplied Yahoo/standings for the 14 completed regular-season weeks and the Dec 20 2026 ET Week 15 in-progress snapshot. Historical records are as reported in the Record Book, not independently validated. Use manager mapping: #1 Lyle (Baby Got Dak), #2 EZ (Welcome2thadick), #3 James, #4 Scott, #5 Nick (I HATE LEMBO), #6 Jay; Ricky #7, Rabbbb #8, Chad #9, LemDaddy #10. Never conflate EZ with Nick.

**Required Lyle strength-of-schedule graphic:** `Oneonta_Episode_2_Lyle_Strength_of_Schedule.png`. On “Lyle led the league in scoring” display 2,208.66 PF; on “easiest schedule” reveal the complete chart, 126.57 opponent points/game (1,772.02 PA ÷ 14), below 139.18 league average by 12.61; hold through “velvet-rope schedule.” Show all teams ranked easiest → hardest, not a fabricated schedule estimate. Use the saved actual 1080×1920 chart when available. If missing, recreate programmatically using this exact table, brand and formula (per-14-week actual PA, not predicted strength).

| Rank | Manager | Opponent pts/game |
|---:|---|---:|
| 1 | Lyle | 126.57 |
| 2 | James | 131.35 |
| 3 | Chad | 132.71 |
| 4 | EZ | 134.30 |
| 5 | Scott | 138.66 |
| 6 | Nick | 141.06 |
| 7 | Rabbbb | 145.60 |
| 8 | Ricky | 146.09 |
| 9 | Jay | 147.71 |
| 10 | LemDaddy | 147.80 |

**Other verified graphics:** EZ scored 2,191.60, both bye teams 12–2, Lyle's PF lead 17.06; James W5 210.78 vs Jay; W14 16 TD vs record 17 (MANziel UP !, 2014 Week 10). Jay W9 58.38 and 0 TD, Chad 1,651.00 lowest PF (optional 279.50 historical Benjamins 2019 team-name record only, don't attribute to Chad personally); Rabbbb 1,912.78 PF, 4–10 vs Nick 1,875.62 and Jay 1,876.56; LemDaddy 3–11/147.80 PA per week, W1 James 203.34 vs 90.52 = 112.82. Week 10 EZ 160.22 vs Ricky 160.20, 0.02 smallest all-time margin as reported; not proof of playoff-elimination causality.

**Wildcard data:** in-progress, not confirmed winners; probabilities are Yahoo snapshot estimates, not independent model confidence.

| Manager | Seed | R/S record | Actual | Projected | Yahoo odds | Remaining starters |
|---|---:|---|---:|---:|---:|---:|
| Nick | 5 | 7–7 | 97.70 | 130.94 | 47% | 3 |
| Scott | 4 | 7–7 | 93.38 | 132.83 | 53% | 3 |
| James | 3 | 10–4 | 140.94 | 164.34 | 83% | 2 |
| Jay | 6 | 6–8 | 115.04 | 143.75 | 17% | 2 |

Nick leads 4.32; Scott projected edge 1.89. Nick remaining St. Brown/Lamb/Jones Sr.; Scott Mahomes (Monday)/Williams/Coleman. James leads 25.90 and projected edge 20.59; Josh Allen already 42.54 points; James Jefferson/Bowers versus Jay Goff/Vikings D/ST. Picks Scott narrowly, James strongly; “Jay, spiritually” is a joke.

**Locked media cues:** 
- `Lyle(2).webp`: fade in only after “Shut up, Lyle” with iconic graphic; also during bye-week bridge.
- `Chad(1).webp`: fade in at “wrong udder”; original farmer photo, not invented documentary.
- `Ricky(1).webp`: fade in at “obituary section”; crop/mask/blur the child in background, no fabricated obituary.
- `EZ(2).webp` + `Lyle(2).webp`: individual fade-ins on spoken names, then balanced two-up BYE WEEK LUXURY satire frame held during pedicure gag; no invented actual pedicure footage; switch to live-status card on “two actual playoff matchups.”
- The exact new files are duplicates of earlier `Lyle.webp`, `Chad.webp`, `Ricky.webp`, `EZ.webp`; verify checksums if resolving via originals. Prefer latest labels. Optional verified photos: `Lyle and James.webp`, `James and Chad.webp`, `James and Rabbb.webp`, `Jay.webp` / `Jay(1).webp`, `Rabbbb 1.webp` / `Rabbbb 2.webp`, `Lemdaddy 2.webp`, `Nick.webp`, `Scott.webp`, `Draft Group.webp`. Optional `EZ 1.mp4` / `Peacock dance.gif`: inspect and select only relevant non-sensitive reaction seconds; preserve aspect and source context. Never use the explicit `Lemdaddy 1.webp` composite. No invented private activity or unrelated people in shots.

Check every number and graphic against sources. Use exact supplied values when no newer verified source, marked “Dec 20, 2026 · In progress”.

## 7. Non-negotiable QA and definition of done

- **Face/voice:** Lock the final voice WAV first. Keep dialogue synchronized at phoneme, jaw, cheeks and head/eye level. Deliver natural breath, authentic gaze/blinks, stable facial geometry, teeth, beard, subtle emotional reactions and consistent pose. Visually inspect every A-roll phrase at normal speed and selected phonemes at 0.5×/frame-by-frame; target no discernible offset and ≤1 frame (40 ms at 25 fps) on clear sync landmarks. Avoid drifting geometry, flicker, frozen eyes, repeated mouth flaps, stilted pauses and unrelated speaking footage dubbed over new audio.
- **Objective sync:** Pin evaluator revision and compute SyncNet/LSE-D and LSE-C per active speaking window on face-tracked A-roll, not B-roll, cuts, silence or stills. Start with provisional screening thresholds LSE-D ≤8.0 and LSE-C ≥5.0 only if compatible with the chosen evaluator; calibrate against an authorized authentic synchronized clip and known ±2–4 frame offsets; record actual calibrated thresholds and scores before hero render. Objective metric is not proof of naturalness, and a calibrated threshold may differ. Report scores, offsets, failures and manual review. Fail/re-render if a voiced shot violates calibrated gate or looks uncanny; do not fake a score or waive validation. If no licensed evaluator works, mark metric unavailable, do not claim passed.
- **Technical:** ffprobe/FFmpeg decode all video/audio; 1080×1920 unless justified, correct duration/CFR/codecs/stream mapping, no silence gaps/clipping or missing dialogue/end tail; −16 LUFS ±1 LU and ≤−1 dBTP; burn-in caption alignment; test seeking and playback. Phone-sized visual review, contact sheet across shots, detailed frames at cuts, picture/graphic QA. Full uninterrupted watch AND listen of the exact exported MP4; if tools cannot perform manual audio/visual review, report that limitation and request human verification before release.
- **Facts/editorial:** Verify all standings, rank, arithmetic, historical attributions, actual vs projected vs final, labeled date and percentages, player status and correct names. Required source graphics/photo fades pass, satire is contextually clear, captions readable. Closing tagline appears only after final line.
- **Acceptance:** A phase passes only with actual generated test artifact and recorded results. A final episode requires all applicable QA gates, including real speech, natural human-looking host performance, synchronized captions, finished audiovisual editing, source mapping and retrievable playable MP4. If the required inputs, compute or approvals are unavailable, stop at the highest passing stage, save outputs and state blocker explicitly rather than delivering a fake “final.”

## 8. Reproducible repository and delivery

Use `AGENTS.md` and existing structure. Create/update `src/` (adapters/renderers), `templates/`, `scripts/`, `tests/`, dependency lock/README/docs, `episodes/2026-W15-regular-season-recap-wildcard-live/` (episode.yaml, script.md, EDL/timed cues, sources/data snapshot, asset manifest, captions.srt/ASS, render-manifest.json, QA report, phase logs), and `exports/` or approved LFS/release/private-delivery reference. Include exact repo/model versions, hashes, commands, backend, cost, source ownership/permission summary, license links and all verification results; no secrets, model binaries, caches, unrelated intermediate assets or raw consent recording. Record that likeness/voice use is for Ricky's own authorized assets; keep consent proof in private storage. New identifiable source media, voice and video exports require specific approval for public upload. User explicitly authorized public commit of this prompt, including dialogue and photo filenames; that is not authorization of media itself.

Commit after each phase, preferably on scoped branch/PR for significant changes; never force-push or overwrite approved references. Verify remote commits/tree/PR and update README and `docs/EPISODE_INDEX.md`. If a completed episode is approved for public release, verify retrievable artifact; otherwise use approved private delivery with version/checksum and repository manifest. Ensure future episodes can use the same renderer by changing config and supplying authorized assets—not rebuilding animation from scratch.

**Deliver:** `Oneonta_Playoffs_After_Dark_Episode_02_2026_27_Recap_and_Wildcard_Update_v01.mp4` (or next version), captions, manifest, QA report, and verified commit/PR links. Explicitly report completed vs failed checks and any unverified items. Do not present the planning document, test render or legacy still-face fallback as finished.

**ZERO CLASS. MAXIMUM ANALYTICS.**
