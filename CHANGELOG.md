# Changelog

## v0.4: Player Experience (stable build)

- Promote RC1, accepted by the project owner on 2027-01-01, to stable version
  identification. Gameplay, balance, saves, settings, graphics and dependencies
  are unchanged.
- Include the title menu, settings, guided tutorial, Expedition Log and local
  save/load and recovery from the accepted v0.4 milestones.
- RC1 verification: 321 engine tests, 18 extracted-source save tests, 2–4-team
  graphical checks and all 16 Windows/Linux CI jobs passed.
- Distribution remains source-only. Broader competitive human playtesting,
  macOS desktop testing and standalone packaging are not part of this release.

## v0.4 RC1: Release Readiness (accepted 2027-01-01)

- Advance version identification to v0.4 RC1, with no gameplay, balance,
  settings schema, save schema, graphics or dependency changes.
- Add clean source-archive validation and installation checks on Windows and
  Linux using a fresh Python 3.12 environment, dependency consistency check,
  launcher diagnostics and extracted-source save tests.
- Verify a genuine Beta 1 four-team save continues deterministically to final
  results, without changing the original file. Retain the Alpha 5 fixture.
- Correct obsolete quick-start references to unsaved matches and Alpha 2;
  prepare the v0.4 release notes and RC1 desktop checklist. Source-only release,
  owner acceptance subsequently reported on 2027-01-01. No gameplay changes
  after RC1.

## v0.4 Beta 1: Player Experience Testing (accepted 2026-12-29)

- Freeze gameplay and retain all accepted v0.4 alpha features and v0.3 balance profiles.
- Keep failed recovery warnings visible across ordinary actions and on pause, save and final results screens. Retry at the next committed action without writing on inspection.
- Reuse the validated slot catalog for navigation, but always revalidate on load; refresh unavailable slots, preserve pre-selection name edits, fit long row labels, and visibly disable unavailable actions.
- Show save/log shortcuts only where supported. Add a real Alpha 5 compatibility fixture, repeated disk-resume full-match regression and graphical recovery-failure checks for the 2–4-team matrix.
- Project owner accepted Beta 1 on 2026-12-29. Validation: 314 engine tests, 2–4-team graphical regressions, targeted 960x540 walkthrough and both six-job CI workflows passed. Leave v0.3 as the stable public release; next milestone is v0.4 RC1.

## v0.4 Alpha 5: Save and Load Games (accepted 2026-12-29)

- Add four named manual slots, a separate automatic recovery slot, explicit overwrite confirmation, and the F5 / pause-menu save and title-menu load workflow.
- Add a strict versioned local JSON snapshot including complete rule-engine state, private discoveries, permanent artifact deposits, deterministic future hazards, terminal results and public event history.
- Check schema, checksum, known types, field coverage, board signature and game invariants before creating a loaded scene; use atomic writes and leave previous saves intact on failure.
- Keep preferences and tutorial independent; saving requires a locked normal expedition, and loading resets transient camera and targeting state. No gameplay or balance changes. Project owner accepted Alpha 5 on 2026-12-29. Validation: 312 engine tests (including 15 save-system tests), 2–4-team graphical regressions, the 960x540 four-team save/load walkthrough, and both six-job CI runs passed. v0.3 remains stable.

## v0.4 Alpha 4: Event History (accepted 2026-12-29)

- Add an engine-owned, append-only public expedition log with deterministic sequence numbers, rounds, phases, teams and event categories.
- Record successful maneuvers, public treasure discoveries and scoring, support actions, coastal/tidal erosion, weather/drift, creature activity, crew rescues/losses, catastrophe stages and final results. Invalid operations and private information do not produce public entries.
- Add the L-key Expedition Log with category, round and team filters, pagination, empty states and access from live/final scorecards. A new expedition clears the old log; no disk persistence or tutorial checkpoint history in the normal match viewer.
- Add fourteen headless history tests and extend the menu/tutorial and terminal graphical regressions. Preserve normal gameplay rules, balance, controls, settings and tutorial objectives. Project owner accepted Alpha 4 on 2026-12-29. Validation: 297 engine tests (including fourteen new history tests), 2–4-team graphical smoke tests and both six-job CI runs passed. v0.3 remains the stable public release.

## v0.4 Alpha 3: Interactive Tutorial (accepted 2026-12-29)

- Add a Tutorial button to the main menu and eight action-validated lessons teaching navigation, deployment, movement, hidden artifacts, shared vessels, rescue, coastal and marine hazards, and the Great Surge.
- Use repeatable practice checkpoints constructed with the actual rule engine; target highlights, camera focus and Retry support independent practice. The real scorecard concludes the tutorial.
- Keep training separate from New Game configuration and saved preferences; use the existing confirmed menu exit and resume behavior.
- Add eight headless checkpoint and progression tests, plus a complete offscreen interactive walkthrough and lifecycle regression.
- Preserve normal gameplay rules, balances, settings and CLI behavior. Project owner accepted the tutorial on 2026-12-29. Validation: 283 engine tests (including eight tutorial tests), 2–4-team graphical and menu/settings/tutorial regressions, and both six-job CI runs passed. v0.3 remains the stable public release.

## v0.4 Alpha 2: Settings and Preferences (accepted 2026-12-28)

- Add a Settings option to the title screen, with Display & Camera, Game Defaults and Audio tabs.
- Store versioned preferences in a per-user JSON file; validate individual fields, recover missing/malformed files safely, and atomically replace files on explicit Save Changes.
- Add native borderless fullscreen or four window-size presets (restart required), fit window size to the detected monitor, and introduce `--safe-display` recovery and `--settings-file` alternate settings paths.
- Add independently adjustable pan/orbit and zoom rates, default expedition configuration and independent future music/sound-effect volumes.
- Preserve draft settings across tabs; Cancel/Esc discards changes, Restore Defaults resets the draft, and failed saves leave committed preferences unchanged. CLI launch overrides and the original direct-launch behavior are retained.
- No new audio playback or changes to game rules, balance, turn sequence or scoring. The project owner confirmed all desktop acceptance checks passed on 2026-12-28. Validation: 275 engine tests (including 18 preference tests), graphical and menu/settings regressions with 2–4 teams, and both six-job CI runs. v0.3 remains the stable public release.

## v0.4 Alpha 1: Main Menu (accepted 2026-12-26)

- Add an original title screen, New Game, Controls & Help, and Quit.
- Configure team count, signed integer or random island seed, independent pace, crew and fleet profiles, full hazards or calm practice, and manual or automatic deployment.
- Start through the menu by default; retain `--direct`, `--auto-deploy`, `--start` and other command-line launch switches.
- Request return to menu with Esc and explicitly confirm discarding the expedition; cancel preserves the exact match. New games do not reuse board or match entities.
- Share validated, engine-independent launch configuration between CLI and menu; add offscreen menu lifecycle and configuration regressions.
- Preserve v0.3 turn rules, scores, tide, fleet, artifacts, crew and marine hazards. Owner accepted Alpha 1 on 2026-12-26. Validation: 257 engine tests, two-, three-, and four-team offscreen menu and graphical regressions; both six-job CI runs passed. v0.3 remains the stable public release.

## v0.3: Core Gameplay (2026-12-20)

- Promote accepted RC1 to the stable gameplay baseline, with no gameplay rule
  or balance changes.
- Confirm the release identifier, setup guide and development roadmap; prepare
  the source distribution for local two- to four-team play.
- RC1 validation: 251 engine tests, 18 seeded legal-action stress matches,
  two-, three- and four-team graphical smoke tests, and 72 scripted benchmark
  matches with results identical to Beta 1 Update 2. All six CI jobs passed.
- The project owner accepted RC1 and requested stable publication. Broader
  competitive human playtesting continues; menus, saved games, AI, networking
  and standalone packaging are future work.

## v0.3-rc1: Release Readiness

- Freeze Standard pacing and tuned crew/fleet rules from the accepted Update 2.
- Add `--version` and a clear dependency-install message before graphics initialization.
- Cancel pending destructive restarts when a different gameplay, camera or modal command intervenes; retain normal consecutive-key confirmation.
- Document fresh Windows/PyCharm installation, practice-mode limits and the final acceptance checklist.
- Add seeded legal-action stress tests and clean-interpreter launch regressions; automate offscreen graphics smoke tests in a separate CI job.
- At RC1 creation, interactive desktop acceptance and competitive human balance evaluation remained pending. The owner subsequently accepted RC1 for stable publication.

## v0.3-beta1-update2: Fleet and Hazard Balance

- Add a seeded reserve vessel to three- and four-team matches without moving original boats or crew. Four seats and shared helms are unchanged.
- Discount the final approach of an empty rescue craft toward a friendly swimmer to 1 base AP; all blocking and storm/hull surcharges still apply.
- Schedule two rotating marine activation slots per round, independent of team count. Quiet turns retain Ocean Activity and ordinary tide/weather resolution.
- Display quiet turns and upcoming creatures; suppress unavailable marine range and preserve the original profile via `--fleet-balance beta1`.
- Add fleet and marine outcome telemetry, paired comparisons and targeted engine/graphics regressions.
- Validation: 245 engine tests, 2-/3-/4-team offscreen graphical tests, and 72 completed scripted matches. Accepted and published. Human competitive playtesting remains pending.

## v0.3-beta1-update1: Character and Treasure Balance

- Tune Scout rescue to 4 and Researcher rescue to 5. Engineer and Medic remain 4 and 5. Rescue-only maximum rises to 38.
- Observatory Relics are worth 5; remove the automatic Researcher artifact premium while keeping all discovery, recovery and cargo advantages.
- Medical aid restores up to 2 flotation for 1 AP, capped at 4; personal flotation is unchanged.
- Preserve original Beta 1 balance via `--crew-balance beta1`; retain Standard pacing and the Great Surge.
- Display profile-aware rescue and artifact prices and specialty descriptions.
- Compare roles and scripted rescue/treasure policies on matched seeds, including mixed-policy teams.
- Validation: 236 engine tests, 2-/3-/4-team offscreen graphical smoke tests and 72 completed scripted matches. Accepted for publication; broader competitive balance testing remains ongoing.

## v0.3-beta1: Gameplay Balancing

- Introduce Standard pacing: 5 AP per team turn (6 with Rally Orders) and a tide rise every four rounds. Preserve Alpha 8 pacing with `--pace alpha8` and classic-turn compatibility.
- Use the profile for the visible countdown, AP replenishment, Rally notes and reset. Keep roles, treasure scores, vessel capacity, hazards and Great Surge threshold unchanged.
- Add a deterministic headless scripted playtest CLI with rescue and nearby-treasure policies, per-team scoring, per-match outcomes and JSON comparison reporting.
- Include benchmark results across two-, three- and four-team games. Human balance, repeat delivery strategy, role and fleet tuning remain pending.
- Validation: 231 engine tests including seven new pacing and benchmark tests; 2-, 3-, and 4-team graphical smoke tests; 72 scripted matches.

## v0.3-alpha8: Catastrophic Endgame

- Introduce the Great Surge with a seeded hidden 45–60% flooding threshold and public stable, unstable and critical stages.
- Trigger on either coastal collapse or natural flooding, then guarantee every unresolved expedition one complete final round.
- Add prominent countdown warnings, terminal board transformation and result heading.
- At the deadline, submerge remaining land, destroy boats, lose unresolved crew and invalidate unsecured treasure and supply pickups; preserve rescued crew, stations and deposits.
- Add --no-catastrophe for gradual-flood practice; calm and classic modes disable the surge.
- Validation: 224 engine tests; 2-, 3- and 4-team graphical tests. Desktop acceptance and balance evaluation remain pending. Cinematic effects are deferred.

## v0.3-alpha7-update3: Treasure Expeditions

- P highlights adjacent rescue stations for a selected carrier. Clicking a station deposits all cargo for 1 AP, leaving the carrier aboard or swimming.
- Deposits permanently bank treasure and free cargo capacity without granting crew or objective points; ordinary station movement still evacuates.
- Repeated collection and delivery trips are possible. Deposits survive later crew loss; deposited points can determine victory even without survivors.
- Retain Researcher bonuses, capacity, hidden treasure rules and existing movement, fleet and tide mechanics.
- Update the HUD, crew guide, documentation and acceptance checklist.
- Validation: 215 engine tests and 2-, 3- and 4-team offscreen graphical smoke tests. Desktop playtesting and full balance acceptance remain pending.

## v0.3-alpha7-update2: Hidden Treasures

- Conceal all twelve seeded treasure sites throughout deployment, including tile inspection.
- Reveal sites at all starting positions after deployment locks. Moving onto a site discovers it without spending additional AP.
- Researchers additionally reveal adjacent sites. Discovered treasure remains public until recovered or lost.
- Unclaimed treasure surfaces as visible floating salvage when its hex submerges, even if still hidden.
- J recovery targets only known treasure; cargo capacity, costs, values and tide timing are unchanged.
- Update the Researcher guide, discovery feedback, tests and acceptance checklist.
- Validation: 207 engine tests and 2-, 3- and 4-team offscreen graphical smoke tests. Windows interactive playtesting remains pending.

## v0.3-alpha7-update1: Expanded Expeditions

Initial GitHub prerelease baseline.

### Highlights

- Original procedurally generated 3D hex island with erosion and rising tides.
- Two to four expedition teams; six members per team (three Scouts, Engineer, Medic, Researcher).
- Distinct Scout 1, Scout 2 and Scout 3 tags and inspector identities.
- Four-phase strategy turns, swimming and shared four-seat rescue vessels.
- Marine threats, hull repair, tactical field notes, gear and hidden discoveries.
- Twelve seeded artifact sites; dry excavation, floating salvage, personal cargo and safe-delivery scoring.
- Crew rescue points, objectives and live/final scorecards. Maximum 36 rescue points per team before artifacts.

### Validation

- 199 engine tests passed.
- Offscreen Ursina graphical smoke tests passed for two, three and four teams.
- Windows interactive playtesting and larger-team balance remain pending.
- Four AP, four-seat vessels, tide timing, supplies and artifact distribution unchanged for six-crew balance evaluation.

### Next milestone

v0.3 Alpha 8: Catastrophic Endgame.

See [README](README.md), [roadmap](ROADMAP.md), and [acceptance checklist](docs/acceptance.md).
