# Rising Waters development roadmap

Stable build: **v0.4** (Player Experience), promoted from RC1 accepted on 2027-01-01. Next development milestone: **v0.5 Alpha 1** (Terrain, Ocean and Lighting).

## Core gameplay

- [x] Procedural island and terrain
- [x] Two- to four-team setup, six crew per team
- [x] Four-phase turns, erosion and rising tide
- [x] Movement, swimming, shared vessels and hull damage
- [x] Equipment, discoveries, marine hazards and tactical notes
- [x] Crew specializations and numbered Scout identities
- [x] Artifact excavation, floating salvage and secured scoring
- [x] Hidden treasure during deployment, exploration-based discovery and Researcher detection
- [x] Permanent treasure deposits without evacuating; repeat exploration trips
- [x] Expedition objectives and scorecard
- [x] **v0.3 Alpha 8: Catastrophic Endgame**: original, escalating island-wide emergency, clear warnings and terminal resolution
- [x] **v0.3 Beta 1: Gameplay Balancing**: Standard pacing accepted; Alpha 8 comparison available.
- [x] **Beta 1 Update 1: Character and Treasure Balance**: revised public rewards and medical aid accepted and published.
- [x] **Beta 1 Update 2: Fleet and Hazard Balance**: additional large-match rescue craft, emergency dispatch, rotating marine cadence and matched-seed comparison; accepted and published.
- [x] **v0.3 RC1**: accepted for stable publication; release regression checks passed
- [x] **v0.3**: stable core gameplay release; no rule or balance changes after RC1

## v0.4: Player experience

- [x] **Alpha 1:** Original title menu, controls/help, 2–4 team and seed configuration, independent gameplay profiles, deployment preferences, calm practice, exit and confirmed return to menu. Existing CLI retained.
- [x] **Alpha 1 acceptance:** Project owner accepted the build on 2026-12-26; 257 engine tests and both six-job CI runs passed.
- [x] **Alpha 2:** Persistent settings screen, validated per-user JSON, display mode and window size, camera sensitivity, game defaults and future audio volumes.
- [x] **Alpha 2 acceptance:** Project owner confirmed all desktop acceptance checks passed on 2026-12-28; 275 engine tests and both six-job CI runs passed.
- [x] **Alpha 3: Interactive Tutorial.** Eight guided lessons with repeatable rule-engine checkpoints, highlighted targets, retry, safe exit and final scoring.
- [x] **Alpha 3 acceptance:** Project owner accepted the tutorial on 2026-12-29; 283 engine tests and both six-job CI runs passed.
- [x] **Alpha 4: Event History.** Read-only engine-owned expedition history, category/round/team filters, final log, and lifecycle tests.
- [x] **Alpha 4 acceptance:** Project owner accepted the build on 2026-12-29; 297 engine tests, 2–4-team graphical regressions and both six-job CI runs passed.
- [x] **Alpha 5: Save and Load Games.** Four named slots, recovery autosave, exact versioned match state including history, safe validation and atomic writes.
- [x] **Alpha 5 acceptance:** Project owner accepted the build on 2026-12-29; 312 engine tests, 2–4-team graphical regressions, the 960x540 save/load walkthrough and both six-job CI runs passed.
- [x] **Beta 1: Player Experience Testing.** Feature freeze: recovery failure visibility, save menu refinement, Alpha 5 compatibility, repeated disk-resume matches and integrated regression testing.
- [x] **Beta 1 acceptance:** Project owner accepted Beta 1 on 2026-12-29; 314 engine tests, 2–4-team graphical regressions, targeted 960x540 walkthrough and both six-job CI workflows passed.
- [x] **RC1:** Source-package installation validation, final regression, Alpha 5 and Beta 1 save compatibility, and release documentation. 321 engine tests and all 16 CI jobs passed; project owner accepted RC1 on 2027-01-01.
- [x] **v0.4 stable build:** Promote accepted RC1 with unchanged gameplay; publish the source-only GitHub release after final version verification.

## Proposed subsequent releases

| Release | Goal |
|---|---|
| v0.4 | Player experience: menu, configuration, tutorial, event history, save/load |
| v0.5 | Graphics and audio: original miniatures, terrain, environmental effects and sound |
| v0.6 | AI opponents, single-player play and simulation-based balancing |
| v0.7 | Expanded islands, artifacts, environmental conditions and game modes |
| v0.8 | Network multiplayer, synchronized state and reconnection |
| v0.9 | Performance, accessibility, documentation, standalone packaging and acceptance |
| v1.0 | Complete public release |

v0.4 is the stable player-experience build. v0.5 graphics and audio development should preserve this gameplay baseline.

Later milestones are proposals, not commitments. Prioritize a complete and enjoyable gameplay loop before major presentation or networking work.

## Development workflow

- `main`: tested release baselines.
- `develop`: upcoming development.
- Use focused feature branches and pull requests for reviewable changes.
- Run `python -m unittest discover -s tests -v` before merging.
- Record rule changes, balance assumptions and desktop acceptance results.
- Mark alpha, beta and RC releases as prereleases.
