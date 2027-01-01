# Rising Waters acceptance checklist

## v0.4 RC1: Release Readiness

**Accepted:** The project owner accepted v0.4 RC1 on 2027-01-01.
Individual desktop checklist outcomes were not separately reported.
The corrected RC1 (commit `f4b6e02f74d4f50bfc344846304743682fc4f677`)
passed 321 local engine tests, 18 extracted-source save tests, an isolated
offscreen menu walkthrough, and both eight-job CI workflows
([develop](https://github.com/ThomasMacMullen/RisingWaters/actions/runs/52901250985),
[PR](https://github.com/ThomasMacMullen/RisingWaters/actions/runs/52901255521)).
The stable upgrade changes version identification and documentation only;
the checks below remain available for repeatable regression testing.
Keep your previous directory and back up existing local saves.

### Desktop acceptance

- [ ] Extract the exact RC1 ZIP into a new folder with spaces in its path.
- [ ] Create a clean Python 3.12 virtual environment per the [quick-start guide](quickstart.md), install requirements, run `python -m pip check`, and confirm `python main.py --version` prints Rising Waters v0.4 for stable (v0.4 RC1 for the candidate).
- [ ] Open the title menu on Windows. Test Settings, Controls & Help, Tutorial and New Game. Complete a tutorial lesson and cancel a pause. Check display adjustment and actual fullscreen; recover via `--safe-display` if needed.
- [ ] Load a copy of an Alpha 5 or Beta 1 saved match using a disposable `--save-dir`; verify exact round, phase, AP, crew, cargo, score and Expedition Log. Continue, save in an independent slot, exit, relaunch and load. Original save remains intact.
- [ ] Play a complete full-hazard expedition through its terminal results (including at least one shared vessel, artifact deposit and rescue if available); verify final scorecard, history and saved final results. Repeat key navigation with 2, 3 and 4 teams.
- [ ] Verify named save overwrite confirmation and recovery warnings with isolated test data; check recovery updates after committed actions, not inspection.
- [ ] Inspect the 960x540 and usual display; check shortcuts, title/menu version, tooltips, and labels. Return to menu, start a new match, and confirm no prior match leaks.
- [ ] Confirm the README, installation steps and release notes describe the actual build. Audio settings are placeholders; no standalone installer is included.

### Automated release gate

Source archive checks reject missing core files, corrupt ZIPs, unsafe paths,
case-insensitive duplicate filenames and local state/build artifacts. The
extracted-source job installs dependencies in a clean environment, checks
dependency consistency, runs launcher version/help and imports, then tests
save compatibility and deterministic continuation. Linux additionally runs
the real offscreen menu lifecycle; Windows clean installation is not an
interactive desktop or driver test. The full engine and 2–4-team graphical
matrices remain required.

Owner acceptance is recorded above. Final stable CI and version verification precede release publication. The acceptance checklist does not imply broader competitive human or macOS testing.

## v0.4 Beta 1: Player Experience Testing

**Milestone accepted:** The project owner accepted Beta 1 on 2026-12-29. All 314 engine tests, 2–4-team graphical gameplay and menu/settings/tutorial/history/save-load regressions, targeted 960x540 four-team checks and both six-job candidate CI workflows passed. Individual manual checklist items were not separately reported; the checklist remains available for repeatable regression testing. Feature freeze remains in effect. Use a disposable settings file and save directory for failure tests.

### Desktop checklist

- [ ] Run `python main.py --version`: Rising Waters v0.4 Beta 1. Launch normally, open Controls & Help, Settings, Tutorial and New Game.
- [ ] Complete all eight tutorial lessons; retry one lesson, cancel a pause and confirm exit. No save or log access in tutorial.
- [ ] Play full-hazard matches with 2, 3 and 4 teams to the Great Surge or other normal finish. Check deployment (manual and auto-fill), roles, movement, vessels, support, hidden artifacts, deposit/rescue, hazards, history and scoring.
- [ ] During each match, save at multiple phases, leave to title and load, continue, save another slot, exit the application and relaunch. Verify exact AP, round and active team, cargo, scores, hazards and history. Verify final results can be saved and reloaded.
- [ ] Copy an existing Alpha 5 save into a separate test save folder; load, continue and save under another slot. Confirm Alpha 5's original file is unchanged.
- [ ] Name a save before selecting a slot, then choose the slot. Check the typed label is preserved. Test a 32-character name and a long integer island seed; labels must not overlap the timestamp or row edges. Empty/unavailable Load Game actions must appear disabled.
- [ ] With a disposable save, corrupt the JSON after opening the load catalog. Attempt Load Game: the screen should refresh, mark the slot unavailable and refuse to load. Other saves remain available.
- [ ] To simulate an unwritable save destination safely, launch using `--save-dir beta-test-blocked` where beta-test-blocked is an ordinary disposable file (not a directory). Start a match, inspect, move and pause: the recovery warning remains visible; named save reports the write error without crashing. Exit, remove only this test file, and restart with the same flag to verify successful saving.
- [ ] When a failed recovery directory becomes writable during play, commit another action; the warning clears after the successful checkpoint. A named save does not silently mark recovery current.
- [ ] Verify normal 1280x720 and 960x540 windowed display, fullscreen and safe-display on your actual monitor. Confirm settings persistence after exit. Audio controls are still future placeholders.
- [ ] Review the final scorecard and Expedition Log, return to menu, and begin a new expedition with no leaked state from the previous match.

Automated verification includes the prior engine and graphical suites,
a genuine schema-1 Alpha 5 save, repeated disk-resume matches for all team
counts, simulated recovery failure/retry, stale catalog validation and
long-label rendering. Offscreen checks cannot replace real human play,
monitor/fullscreen verification or subjective balance testing.

## v0.4 Alpha 5: Save and Load Games

**Milestone accepted:** The project owner accepted Alpha 5 on 2026-12-29. All 312 engine tests, 2–4-team graphical gameplay and menu/settings/tutorial/history/save-load regressions, the 960x540 four-team save/load walkthrough and both six-job CI runs passed. Individual manual checklist items were not separately reported; the following checklist remains available for repeatable manual regression testing. Use a separate `--save-dir` for destructive tests.

- [ ] Run `python main.py --version` and confirm Rising Waters v0.4 Alpha 5.
- [ ] Begin a normal expedition; F5 before Enter explains saving starts after deployment. Start the match and verify Recovery appears in Load Game.
- [ ] Move and collect treasure, then F5. Choose Slot 1, name the save, and save. Use Back and Continue Playing; ensure AP, phase and actor state are unchanged.
- [ ] Save a distinct state to Slot 2. Attempt to replace Slot 1; cancel before the second press, then confirm a deliberate overwrite. Ensure the other slot remains untouched.
- [ ] Return to main menu and load Slot 1. Check original seed, teams, round, phase, AP, crew, vessels, treasure, scorecard and L history. Continue playing and compare with prior outcomes.
- [ ] Verify phase-specific controls after loading during Preparation, Maneuver, Coastal Collapse and Ocean Activity; repeat with 3 and 4 teams and custom gameplay settings.
- [ ] Save during Great Surge warning or final round and reload; verify deadline and final results. Completed matches can be saved and reloaded to the final scorecard.
- [ ] Return to menu and load Recovery. Check that it represents the last committed action, including private defense choice if applicable. Begin a different normal match; verify Recovery updates but named saves remain unchanged.
- [ ] Close and restart the application; verify named slots still appear and load. Verify that tutorial and settings do not change any slot.
- [ ] On a disposable save, truncate or alter the JSON; it must be marked unavailable. Do not edit real saves. Confirm other slots remain loadable.
- [ ] Verify controls at 960x540 and normal resolution, including F5 from the final scorecard. Camera and transient selections intentionally reset on load.

Automated: schema coverage, exact continuation and terminal state, private survey/defense, slot independence, confirmed overwrite, atomic write failure, checksum/format/semantic validation and graphical save/load workflow.


## v0.4 Alpha 4: Event History

**Milestone accepted:** The project owner accepted Alpha 4 on 2026-12-29. All 297 engine tests, the two-, three-, and four-team offscreen gameplay and menu/settings/tutorial/history regressions, and both six-job CI runs passed. Individual manual checklist items were not separately reported; the following checklist remains available for repeatable manual regression testing.

- [ ] Run `python main.py --version` and confirm Rising Waters v0.4 Alpha 4.
- [ ] Start a normal full-hazard expedition. Press L after deployment to verify opening and phase events. Before deployment, L explains when history becomes available.
- [ ] Move a crew member, board/sail a boat and discover or collect treasure. Press L to confirm entries show the correct round, team, phase, actor/action, AP cost and destinations.
- [ ] Try invalid movement or an unavailable action; confirm those attempts do not create successful-action entries.
- [ ] Open the log during a Maneuver; use its category buttons, round Newer/Older, round reset and team cycle. Confirm counts, World events, pagination and the no-matches state.
- [ ] Use the page buttons, Page Up/Page Down and mouse wheel. Close with L, Esc or Back to game; AP, phase, selected actor and camera must remain unchanged. Enter and reset commands must not affect play while the log is open.
- [ ] Recover equipment, use a specialty, deposit treasure and rescue a crew member if possible. Verify the actual outcomes; private Scout survey results and hidden sites must not be exposed.
- [ ] Resolve coastal stress, marine activity, and the end of a round. Confirm flooding, stranding, weather and drift entries are correctly attributed to the completed round.
- [ ] Play to the Great Surge (or a normal completed match), then press L from the final scorecard. Check that the catastrophe warnings and final scores remain accessible. Close the log and reopen O.
- [ ] Confirm a restart or new expedition begins with a clean log, and cancelling a menu confirmation preserves the same match history.
- [ ] Open the accepted Tutorial and complete a lesson; normal log access must not interrupt guided checkpoints. Change Settings and verify no game preferences are modified by the log.
- [ ] Verify legibility and controls at your usual window size and at 960 x 540.

Automated: fourteen history-specific tests in the headless engine suite; both
`--smoke-test` and `--menu-smoke-test` exercise the log, including terminal
scorecard access, filters, pagination, isolation, modal input and the tutorial.
At Alpha 4, history was session-only. Alpha 5 adds save/load persistence.

## v0.4 Alpha 3: Interactive Tutorial

**Milestone accepted:** The project owner accepted the tutorial on 2026-12-29. All 283 engine tests, the two-, three-, and four-team offscreen regressions, and both six-job CI runs passed. Individual manual checklist items were not separately reported; the following checklist remains available for repeatable manual regression testing.

- [ ] Run `python main.py --version` and confirm Rising Waters v0.4 Alpha 3.
- [ ] Launch with no parameters, select Tutorial, and check that lesson 1 begins on the fixed practice island (two teams, seed 6).
- [ ] Navigate with WASD, arrows, scroll and click; each real action advances the corresponding step. Next Lesson stays disabled before completion.
- [ ] Complete the crew guide, manual deployment, auto-fill and locking lesson. Try an invalid sea tile and unrelated gameplay commands; they must not advance the step or alter training.
- [ ] Complete movement, discovery, recovery, boarding and shared-vessel maneuver lessons; use Focus to center the target if needed. Verify hidden treasure only appears after exploration.
- [ ] Deposit treasure at the station and verify that the Scout remains aboard, then evacuate separately. Verify the actual score and AP changes.
- [ ] Select the ringed coast target, confirm the collapse, preview marine range and resolve ocean activity. The match advances to the next expedition's Preparation.
- [ ] Resolve the final ocean phase in the Great Surge lesson; examine the normal final scorecard and close it. Finish Tutorial returns to the main menu.
- [ ] Retry a partially completed lesson and verify its initial state returns; verify Next Lesson cannot be skipped.
- [ ] Press Esc during a lesson; cancel and verify exact progress is retained. Confirm leaving, reopen Tutorial and verify lesson 1 starts again.
- [ ] Verify saved preferences and any existing New Game choices remain unchanged after training. Start a regular four-team game with the desired seed and normal hazard settings.
- [ ] Review guide legibility and mouse targets at your normal display and at 960 x 540; confirm window resize, camera and display settings still work.

Automated: the engine suite includes eight tutorial tests; `--menu-smoke-test`
exercises all eight lessons with real view actions, retry and menu lifecycle.
The original `--smoke-test` remains the independent gameplay regression.
The tutorial is in-session practice, not persisted progress; advanced gear,
field notes and role abilities remain covered by the reference guide and
ordinary practice games.

## v0.4 Alpha 2: Settings and Preferences

**Milestone accepted:** The project owner reported all desktop acceptance checks passed on 2026-12-28. Both six-job CI runs passed. The unchecked checklist below remains a reusable regression template.

Use a separate settings file for repeatable testing, e.g. `python main.py --settings-file alpha2-test-settings.json`. The file should not exist on the first launch.

- [ ] Launch without gameplay parameters; Settings appears on the title menu, including when saved deployment is Auto-fill.
- [ ] Open Settings. Inspect Display & Camera, Game Defaults and Audio. Verify default windowed 1280 x 720, 100% pan/orbit and zoom, 80% audio volumes, Standard/Tuned/Rescue Fleet, 2 teams, seed 2026, full hazards and Manual.
- [ ] Change values on all tabs. Cancel or Esc; reopen Settings and verify the original preferences remain unchanged. No file should exist until the first explicit save.
- [ ] Select a different window size, 150% pan/orbit, 125% zoom, 3 teams, seed -731, Alpha 8 pace, both Original profiles, Calm Practice, Auto-fill and different audio volumes. Save Changes. New Game should use the new defaults and still wait for Begin Setup.
- [ ] Begin Setup; verify 18 deployed crew, calm hazards, selected pace and profiles. Confirm camera movement and scroll zoom respond at the new rates. Return to the menu and change individual New Game settings; the saved defaults must remain intact.
- [ ] Quit and relaunch using the same settings file. Verify the selected window size (or fit-to-screen reduction), saved defaults, camera and audio values survived the application restart.
- [ ] Save Fullscreen, then quit and relaunch. Verify native-resolution borderless fullscreen. Save Windowed and relaunch; verify normal window decorations return. If needed, use `--safe-display` to launch in a safe window without changing the stored preferences.
- [ ] Try an invalid default seed, switch tabs and select Save Changes; it must return to Game Defaults and reject the input without changing the file.
- [ ] Restore Defaults then Cancel, and verify persisted values remain. Restore Defaults then Save Changes; all settings should return to factory defaults.
- [ ] Quit, deliberately put invalid JSON into the separate test file, and relaunch; the title menu must remain usable with safe defaults and a warning. Explicit Save Changes repairs the settings file.
- [ ] Run with explicit `--players 4 --seed 42 --no-calm` and verify those values override stored defaults. Check `--direct`, `--auto-deploy`, and `--start` retain their Alpha 1 meanings.
- [ ] Re-run the accepted Alpha 1 navigation and gameplay regression below. Audio values are stored only; no music or sound effects are expected in this version.

Automated: `python -m unittest discover -s tests -v`, and `python main.py --players 2 --menu-smoke-test` (also 3 and 4), plus the existing `--smoke-test` suite. Offscreen smoke tests use isolated temporary preference files and do not touch real user settings. Real monitor/fullscreen behavior remains part of desktop acceptance.

## v0.4 Alpha 1: Main Menu

**Milestone accepted:** The project owner accepted v0.4 Alpha 1 on 2026-12-26. The automated engine and graphical CI suites passed. The following checklist remains available for repeatable manual regression testing; individual manual results were not separately reported.

Use the accepted source on a working Python 3.12/Ursina installation.

- [ ] Run `python main.py --version`; expect `Rising Waters v0.4 Alpha 1`.
- [ ] Run `python main.py` without parameters. Verify the title screen, version, New Game, Controls & Help and Quit. Resize the window and check readability.
- [ ] Open Controls & Help, read both columns, return using Back or Esc.
- [ ] Choose New Game. Verify the default 2 teams, island 2026, Standard pace, Tuned crew, Rescue Fleet, Full Hazards and Manual settings.
- [ ] Clear the seed field or enter invalid text; Begin Setup must remain on the configuration screen with a useful error. Random should replace the text. A signed integer is valid.
- [ ] Select four teams, seed 42 and manual deployment; Begin Setup must show an empty 24-crew placement board. Use F then Enter; confirm Standard 5 AP, six vessels and normal hazards.
- [ ] Open I, then Esc: it must close only the guide. Esc again requests return to menu. Continue Playing or Esc resumes the exact board and phase.
- [ ] Press Esc and choose Return to Menu. Check that no old HUD, crew labels or board entities remain visible. Open New Game again; previous configuration is retained.
- [ ] Change to three teams, seed -731, original balance profiles, Alpha 8 pace, Calm Practice and Auto-fill. Begin Setup must show all 18 crew placed; Enter starts a 4 AP calm practice match with the original fleet.
- [ ] Return to menu and launch another Standard full-hazard match; verify clean placements and no retained previous scores, tide, events, crew or artifact state.
- [ ] Verify `--direct` opens manual setup, `--auto-deploy` opens filled setup and `--start` begins immediate play. Quit from title screen exits normally.
- [ ] Play a complete v0.3-rules human match.

Automated: `python -m unittest discover -s tests -v`, then `python main.py --players 2 --menu-smoke-test` (also 3 and 4), plus the existing `--smoke-test` suite. The graphical tests use an offscreen renderer.

For historical sections that previously used a bare `python main.py` for manual placement, choose New Game / Begin Setup with the requested options or add `--direct`.

## Historical v0.3 regression checks

For historical checks below that specify legacy crew/treasure values, launch with
`--crew-balance beta1`. The default tuned values are tested in the Update 1
section below. Historical checks requiring the original fleet size, dispatch cost
or an activation on every turn should also use `--fleet-balance beta1`.

Open the ZIP with your working Python 3.12+ environment; run `python main.py --players 2 --start`.
The default seed is 2026. Use a separate test run for long loss/terminal testing. Use --no-catastrophe for earlier scenarios that require sailing after complete ordinary island flooding. Run the existing tide regression checklist with `--no-events` when exact calm-water positions are needed; then test the new ocean conditions without this flag.

The earlier acceptance sections are retained as regression cases: add `--pace alpha8` for historical AP budgets and tide intervals, including when exact steps expect a three-round tide. add `--no-artifacts` to isolate prior builds, and `--no-specializations` for the original uniform crew movement, flotation, repair and recovery costs where appropriate. Test the default expanded roster with the final section. Prior four-person scoring and roster checks are updated below.

## Shared vessel control acceptance (legacy role regression)

For a focused manual practice match, run
`python main.py --seed 2026 --start --players 4 --no-events --no-creatures`.
Boat capacity remains four. Use manual setup if needed to place crew near a
common vessel and board different teams during their Maneuver phases.

| ID | Procedure | Expected outcome |
|---|---|---|
| V01 | Inspect an empty boat | Neutral helm, pale pennant, any active team may dispatch for normal AP. |
| V02 | Board one team member | That team's helm flag appears; only it may voluntarily sail. |
| V03 | Board rival crew to create a 1/1 tie | Two helm pennants, both leading teams can steer on their respective turns. |
| V04 | Create 2/1 or 2/1/1 passenger split | Two-passenger team alone can steer; minority teams retain individual passenger actions. |
| V05 | Click a rival-controlled vessel containing your crew | Your passenger selected first; Tab selects the vessel for service only; no sail rings. |
| V06 | Create 2/2 or four-way 1/1/1/1 tie | All leading teams share helm; correct number of pennants and all passengers visible. |
| V07 | With rival helm, select vessel with your crew and press H if damaged | 1 AP repair; no command takeover. |
| V08 | Use appropriate anchor/storm gear or recover nearby supplies from a shared vessel | Service succeeds for any team represented aboard; ownership remains unchanged. |
| V09 | Select own passenger and click an adjacent boat with an open seat | 1 AP transfer, both rosters and pennants update immediately, boats stay in place. |
| V10 | Try transfer to a full/nonadjacent boat or with another team's crew | No illegal movement or AP spend. |
| V11 | Select passenger, click vacant water without B | Only inspection; no abandonment. |
| V12 | Select passenger, press B, click highlighted clear water | 1 AP, new swimmer with normal reserve; helm immediately recomputed. |
| V13 | Toggle B again, C, Tab or advance phase | Target mode cancels; no unintentional move. |
| V14 | Try B on empty, blocked, occupied or out-of-range destination | No illegal move; bad target leaves mode available for a valid choice. |
| V15 | Use a Life Jacket before abandoning ship | Jacket consumed for +1 flotation; mid-round grace prevents imminent tide drain. |
| V16 | Individual disembarks or evacuates; last passenger leaves | Helm recalculates instantly; empty craft becomes neutral. |
| V17 | Let shared craft drift or be pushed by Manta | All original passengers follow irrespective of helm rights. |
| V18 | Restart or use --legacy-vessels | Reset clears pennants and target mode; legacy rules allow all represented teams to steer, no new transfer/abandon actions. |

## Marine hazards acceptance (use --legacy-vessels for Alpha 3 isolation)

Run `python main.py --seed 2026 --start` for the new default rules. If testing
only mobile creatures, use `--no-events` to disable weather but keep marine
activations. Test the previous two structured checklists with `--no-creatures --legacy-vessels`.

| ID | Procedure | Expected outcome |
|---|---|---|
| M01 | Start match; inspect three creature hexes | Three unique original models, species and speed shown; no overlap with crew, boats, stations or dry land. |
| M02 | Observe Ocean Activity panel; press M then M again | Next creature named with white halo; small pink water range shown, then hidden; no AP or phase change. |
| M03 | Complete one turn through Ocean Activity | Exactly one predicted species moves up to its limit through clear water, and the next team begins. |
| M04 | Complete three consecutive turns | Each species activates once in seeded rotating order. |
| M05 | Let a Stalker reach an adjacent swimmer | One flotation lost; at zero the crew is lost. Crew in boats not attacked by Stalker. |
| M06 | Let a Leviathan reach an adjacent boat | One hull strain applied; amber ring and extra voluntary move AP. |
| M07 | Allow second hull strike | Strain 2, red ring, no voluntary sail/dispatch; passengers can still evacuate. |
| M08 | With own crew on damaged vessel, select boat and press H twice | Each repair costs 1 AP and removes one strain; two repairs restore normal costs. |
| M09 | Try H on empty, healthy or rival-only boat, outside Maneuver, or without AP | Rejected without changing hull or AP. |
| M10 | Use Storm Kit when Leviathan is next and it reaches selected boat | Strike prevented; no hull strain added. |
| M11 | Allow Manta near a swimmer or staffed vessel, then activate | One valid outward push; passengers follow boat; no direct damage or flotation loss. |
| M12 | Apply Sea Anchor before Manta attacks your boat | Push prevented. |
| M13 | Force creature or push path toward land, station, obstacle, occupied hex or board edge | Path skips illegal hexes; no overlap. |
| M14 | Try to sail/swim into creature hex | No legal movement ring; drift also blocked. |
| M15 | Submerge landscape while no eligible crew target is nearby | Next creature may investigate reachable latest flood location. |
| M16 | Reset or start with `--no-creatures`, `--classic-turns`, `--calm` | Seeded setup repeats; disabled modes have no marine pieces or activations. |
| M17 | Complete entire match, including final crew lost to Stalker | Results shown, no additional activation or score change. |

## Earlier structured-turn acceptance (use --no-creatures --legacy-vessels)

Use `python main.py --players 2 --start --no-creatures --no-discoveries --legacy-vessels` or manual deployment with the first two
crew on coastal hexes. Default structured mode is active unless `--classic-turns`
is supplied.

| ID | Procedure | Expected outcome |
|---|---|---|
| P01 | Start match | 1/4 Preparation, 4 AP ready, no movement highlights. |
| P02 | Click own crew; press gear key; press O, then Enter while scorecard open | Inspection only; equipment rejected; scorecard blocks phase advance. |
| P03 | Close scorecard, press Enter | 2/4 Maneuver, 4 AP; movement and gear work as in Alpha 4. |
| P04 | Spend some AP and press Enter | 3/4 Coastal Collapse; remaining AP discarded, no move/gear actions. |
| P05 | Inspect a cyan coastal hex | Eligible; inspector previews a loss of one integrity, but it will remain dry. |
| P06 | Inspect an orange coastal hex | Eligible, inspector previews 1 to 0 FLOODS; no damage merely from selection. |
| P07 | Select a station, sea, inland sheltered hex or cleared selection; press Enter | Rejected without changing integrity, phase or team. |
| P08 | Select a cyan hex, press Enter | One integrity removed; hex remains land; 4/4 Ocean Activity; no second coastal choice. |
| P09 | On a later turn select an orange hex holding friendly or rival crew, press Enter | Immediate flood, 2 flotation phases, crew visible in water; no automatic tide advancement. |
| P10 | Repeat P09 with a prepared Life Jacket | 3 flotation phases; jacket consumed. |
| P11 | In Ocean Activity try movement or gear, then press Enter | Actions blocked; next unresolved team starts Preparation with 4 AP. |
| P12 | Complete all active teams' Ocean Activity phases | Normal tide resolves once; forecast activates; new round begins. |
| P13 | Observe a crew stranded during player collapse at first round-end tide | Reserve unchanged at that first tide; following tide drains normally. |
| P14 | During next turn rescue, board, swim or clamber from player-flooded hex | Normal movement/gear/ownership rules, new floodwater navigable when vacant. |
| P15 | Play until rising tide exposes higher land | Coastal eligibility follows adjacent water and current tide level +1, not arbitrary inland targets. |
| P16 | Start with `--calm` or reach state with no eligible coast | 3/4 has no targets; Enter goes to Ocean Activity without erosion. |
| P17 | Rescue the last unresolved crew during Maneuver | Automatic results screen immediately; no forced collapse or ocean phases. |
| P18 | Reset twice with R or use New expedition after results | Fresh deployment, scores, tide and equipment; start match at Preparation. |
| P19 | Run with `--classic-turns` | Previous Alpha 4 single-phase flow with only automatic tide, for regression/practice. |

## Discoveries acceptance (--no-creatures --legacy-vessels)

Run `python main.py --seed 2026 --start --no-events --no-creatures --legacy-vessels`. With this repeatable
seed, fragile hex (-3,-1) has a cache, (-3,2) has an abandoned vessel,
(-4,1) has provisions, (1,2) has salvage, and (-1,5) has wreckage.
These are test spoilers, not information shown on unrevealed in-game tiles.

| ID | Procedure | Expected outcome |
|---|---|---|
| D01 | Inspect dry hexes in Preparation | No underlying discoveries shown. |
| D02 | Weaken a coast without submerging | No discovery revealed. |
| D03 | Submerge a cache hex | Gold pickup appears; inspector identifies item. |
| D04 | Select own crew or staffed boat at or adjacent to pickup during Maneuver; press G | Eligible pickups have gold targeting rims. |
| D05 | Click highlighted pickup | Item appears in team inventory, 1 AP consumed, crate removed. |
| D06 | Try again or with a full stock, out-of-range actor or empty vessel | No item consumed or AP spent. |
| D07 | Press G again or C | Recovery cancelled; normal navigation returns. |
| D08 | Reveal salvage; deplete one equipment type and recover | First depleted type restored to 1. |
| D09 | Reveal provisions under a crew member | New swimmer gains +1 flotation, subject to cap. |
| D10 | Reveal provisions on empty land | Turquoise pickup remains; an eligible swimmer can recover it. |
| D11 | Reveal abandoned vessel | Additional neutral boat appears in unoccupied navigable water; scout can board using existing rules. |
| D12 | Reveal wreckage | Crossed timbers and amber rim; boat/swim/drift entry blocked, departure allowed. |
| D13 | Complete the discovery round and following round | Wreckage persists during following round and clears after its ocean resolution. |
| D14 | Let automatic tide submerge several hexes | Each reveals one result; no repeats. |
| D15 | Reset and repeat seed; use --no-discoveries or --classic-turns | Identical per-hex discoveries on reset; disabled modes reveal none. |

For the earlier structured phase checklist above, add `--no-discoveries`
to isolate the prior collapse and flotation timing.

## Earlier milestone regression checklist (classic turns)

For the following T/O/E/S checklists, append `--classic-turns` to **every**
launch command so previously documented Enter cadence and tide timing remain
valid. These tests isolate the prior rule set from the new phase/erosion rules.

| ID | Procedure | Expected outcome |
|---|---|---|
| T01 | Start match | Current release version, tide 0, 61 dry land hexes; normal 4 AP and setup rules. |
| T02 | End the first player's turn | Next player's turn; tide has not advanced. |
| T03 | End turns until round 3 starts | Tide remains 0; vulnerable coastline shows pink forecast rims. |
| T04 | Inspect a pink coastal hex | Integrity, exposed coast and next-tide loss are displayed; if pressure exceeds or equals integrity, marked FLOODS. |
| T05 | End both turns of round 3 | Water level increases to 1; affected tiles lose integrity. Zero-integrity hexes visibly submerge and dry count decreases. |
| T06 | Inspect submerged hex | Submerged land / navigable floodwater; prior terrain name retained for context. |
| T07 | Inspect crew stranded by flooding | Crew remains on water with orange flotation ring and two tide phases left. |
| T08 | Select active-team swimmer; click an amber vacant sea hex | Swims one hex for 2 AP; reserve unchanged. |
| T09 | Select swimmer next to vacant dry land; click land | Climbs ashore for 2 AP; life ring and reserve disappear. |
| T10 | Select swimmer adjacent to a vessel with open berth | Board for 1 AP; reserve removed and swimmer visibly becomes passenger. |
| T11 | Sail or dispatch vessel into a vacant flooded hex | Vessel can navigate former land; no entry into occupied swimmer hex or station. |
| T12 | Leave one stranded crew in water through next complete round | Reserve drops to one, flotation ring turns red. |
| T13 | Leave that crew through another complete round | Crew lost and removed; lost tally increments. |
| T14 | Observe inland high ground | Erosion requires both exposure and sufficient tide level; no same-phase chain submergence. |
| T15 | Play or pass until all remaining crew rescued/lost | Evacuation complete, automatic results screen, per-team and total counts correct, no more legal moves. |
| T16 | Rescue crew in a boat adjacent to station | Existing rescue, costs and shared fleet rules remain functional. |
| T17 | Press R twice after flooding | Same seed restored fully, cleared tide, fresh deployment. |
| T18 | Run `python main.py --start --calm`; pass several rounds | No erosion, no flooding; normal maneuver and evacuation work. |
| T19 | Test pan, orbit, tilt, zoom, select, Tab and C | Previous camera and selection controls remain functional. |
| T20 | Run `python -m unittest discover -s tests -v` | 160 tests pass. |

## Ocean Events acceptance

Start fresh with `python main.py --players 2 --start --seed 2026`.
Two End Turns complete a round unless a team has no remaining active crew.

| ID | Procedure | Expected outcome |
|---|---|---|
| O01 | Inspect the Ocean Events panel in round 1 | Calm seas; next: strong current. |
| O02 | Press V | Pale lilac forecast overlay shows current's direction and area; legal moves unchanged. |
| O03 | End both round 1 turns | Round 2 activates exactly the forecast current; live cyan arrows; next: floating debris. |
| O04 | Position a boat or swimmer on a current hex; end the round | At round end, after tide, moves one hex in the arrow direction if legal; passengers follow boat. |
| O05 | Try a drift into an occupied hex, station, dry ground or off-board | Actor remains in place; no collision or damage. |
| O06 | In round 3, inspect orange crosses and try entering one with a vessel | No legal entry marker; no AP charged. An occupant can leave into clear water. |
| O07 | In round 4, select a boat near a storm-marked hex | Staffed entry costs 2 AP; empty dispatch costs 3 AP. Violet ring denotes 3 AP. |
| O08 | Inspect an unaffected water hex during the storm | Standard cost remains 1 AP for sail, 2 AP for empty dispatch. |
| O09 | In round 5, inspect water | Calm seas; forecast whirlpool. No storm/debris restrictions remain. |
| O10 | In round 6, inspect whirlpool and leave an actor inside its zone | Aqua spiral and inward arrows. At round end, eligible actors drift toward center if legal. |
| O11 | Press V, inspect a forecast hex, then press V again | Forecast label changes back to current hazard; no move is made. |
| O12 | End turns until a new round begins with forecast overlay active | Overlay automatically returns to live. |
| O13 | Press R twice, auto-fill and begin | Original island and round 1 calm/round 2 current forecast restored. |
| O14 | Start with a different seed | Event sequence and areas can differ; repeat the seed to reproduce. |
| O15 | Run with `--no-events` | Tide active; ocean panel says disabled; no hazards. |
| O16 | Run with `--calm` | Both tide and events disabled. |

## Rescue Equipment acceptance

Run with `python main.py --players 2 --seed 2026 --start`. For a controlled test of
flotation use `--no-events` and manually deploy the first Coral crew on a stability-1
lowland hex adjacent to ocean. Fill the rest with F. End both players' turns three
times to reach round 4, when the selected coastal crew should be stranded.

| ID | Procedure | Expected outcome |
|---|---|---|
| E01 | Start a new match | Right panel shows Coral's five items, x1 each, and 1 AP activation cost. |
| E02 | Select own land crew, press 5 | Life Jacket becomes x0 ON, AP reduced by 1; inspector identifies active jacket. |
| E03 | Try 5 again or activate item without a valid target | Reason displayed; AP and stock unchanged. |
| E04 | End turn | Azure has its own untouched inventory; Coral stock does not refill. |
| E05 | Let equipped crew become stranded | 3 tide phases of flotation, teal ring; jacket ON disappears and remains spent. |
| E06 | Select swimmer, activate Emergency Raft with button or key 7 | Reserve increases by 2 up to max 4, AP decreases 1, raft spent. |
| E07 | Try a Life Jacket on a swimmer already at 4 reserve (if still in stock) | Rejected, no cost or consumption. |
| E08 | Select swimmer, press 6 | Green 1 AP swim destination markers; clamber stays 2 AP. Swim Fins ON. |
| E09 | End turn with fins active | Fins expire; next turn shows standard swim costs. |
| E10 | Board or clamber with boosted reserve | Flotation reserve and ring removed; item remains consumed. |
| E11 | Start an event-enabled match, enter a live current or whirlpool | Select commandable vessel, activate 8. Anchor ON, 1 AP spent. |
| E12 | End all remaining turns with anchored boat in affected water | Boat and passengers remain in place; last ocean HUD reports hold; anchor expires. |
| E13 | Try anchor when only forecast predicts current/whirlpool | Rejected; no AP or stock spent. |
| E14 | Run `python main.py --players 2 --seed 6 --start` and enter round 2 | Live storm. Select empty vessel V2; toward affected water, entry costs 3 AP. |
| E15 | On V2 press 9 or click Storm Kit | 1 AP spent; storm entry now 2 AP for empty boat (1 AP if staffed); appropriate movement markers refresh. |
| E16 | End the turn | Kit expires even if the same storm is still active. |
| E17 | Try to target a rival's crew or rival-only boat | Rejected; inventory and AP unchanged. |
| E18 | Exhaust AP, then try to activate an unused item | Rejected; no inventory consumption. |
| E19 | Hover over equipment icons/buttons | Brief effect hint shown. Clicked button does not move a game piece. |
| E20 | Reset twice with R, deploy and start | All team inventories restored, no lingering gear effects. |
| E21 | Start with `--calm` | Inventory present, hazard/flotation activations unavailable. |

## Expedition Scoring acceptance

Start a fresh match. For controlled rescue experiments, launch with
`python main.py --players 2 --start --no-events` (tide enabled) or use
`--calm` to practice navigation without flooding. Scores remain active in both modes.

| ID | Procedure | Expected outcome |
|---|---|---|
| S01 | Start a new match | All teams have 0 points, 0 safe, 0 lost; no declared winner. |
| S02 | Inspect each crew role or occupied vessel | Scout 3, Engineer 4, Medic 5, Researcher 6 points. |
| S03 | Press O | Live scorecard with ranks, safe/lost, crew points, objective bonuses, total and progress per team. |
| S04 | Try Enter or clicking the board while scorecard is open | No turn or move occurs. O, Esc, or Back to game closes it. |
| S05 | Board a crew member onto a vessel | Score remains unchanged until they reach a rescue station. |
| S06 | Navigate to a station, select the Scout via Tab and evacuate | Scout disappears, team score +3, safe count +1; Survey 1/2 and Network 1/2. |
| S07 | Rescue Researcher of the same team | Base crew points +6; Survey completes and awards +3 once. |
| S08 | Rescue Engineer and Medic of same team | Response Team completes and awards +3 once. |
| S09 | Rescue members at two distinct stations | Network completes and awards +2 once. Reusing only one station does not qualify. |
| S10 | Rescue all six crew | Full Evacuation awards +4. Maximum 36 with all objectives, 34 if all use the same station (before artifact points). |
| S11 | Allow a stranded member's reserve to expire | Lost count increases; no rescue points or objective credit. |
| S12 | Keep opening and closing the scorecard after rescue | No score changes or duplicate bonuses. |
| S13 | Finish by rescuing the last unresolved member or let final stranded members be lost | Results automatically opens; finished state cannot be changed by movement/equipment/end turn. |
| S14 | Compare ranks | Highest total wins; equal totals ordered by safe count, then shared rank if still tied. |
| S15 | Rescue one Scout per team and allow remaining members to be lost | Tie at 3 points and 1 crew each; shared victory. |
| S16 | Let every crew member be lost without rescues or deposits | Zero scores, no winner. |
| S17 | Review board, then press O | Finished board remains inspectable; final results reopen unchanged. |
| S18 | Choose New expedition on final results | Same island seed, fresh setup; new match has zero scores, objective progress and full starting inventory. |

## Verification before delivery

- PASS: 146 engine tests (81 classic-rule regressions, 14 phase/erosion tests,
  15 discovery tests, 18 marine tests and 18 shared-vessel tests).
- PASS: ordered phases, no skip, one coastal choice, exposure/elevation validation,
  immediate player-selected flooding, grace, jacket reserve, and precise round wrap.
- PASS: structured full match with actual evacuation and correct final winner,
  and three mixed structured playthroughs with distinct seeds/player counts.
- PASS: offscreen graphical smoke tests for 2, 3 and 4 teams in both earlier
  regression scenarios, phase/selection/confirmation scenarios, and discovery
  scenarios (G targeting, pickup consumption, new vessel creation, wreckage),
  plus marine models, range, activation, damaged boats and H repair, shared helm,
  service-only selection, passenger transfer, explicit B targeting, and pennant refresh.
- PASS: rendered coastal-eligible, submerged, supply-targeting, marine-range, hull-damage, shared-helm, tied-helm and abandonment scenes reviewed at 1280x720.
- PENDING: manual desktop controls and gameplay balance feedback.

Discovery counts, stock cap of 2, recovery cost of 1 AP and wreckage duration are
provisional balance decisions. One integrity point per active team, elevation eligibility at tide level +1,
mandatory valid coastal choice, and initial flotation grace are provisional
balance choices. Ocean Activity preserves the existing round-end ocean cycle;
discoverable supplies and mobile marine hazards are implemented. Creature
movement, sensing, activation cadence, hull thresholds and repair costs are
provisional balance choices; test all three species during manual desktop play.
Plurality helm, tied command, minority servicing, 1 AP transfer/abandon, and
initial flotation grace are provisional shared-vessel design decisions.


## Alpha 5: Tactical field notes

| ID | Manual check | Expected result |
|---|---|---|
| N01 | Start a default match; press T in Preparation | Current team, 0/4 notes; no playable note. T or Esc closes. |
| N02 | Reveal a blue note crate by submerging its hex | Inspector names the note; hidden notes never appear on dry tiles. |
| N03 | Select own crew or staffed vessel within one hex in Maneuver; press G and click pickup | Note enters the active hand, costs 1 AP, blue crate disappears. |
| N04 | Press T in Maneuver | Inventory review only; no Preparation note can be played. |
| N05 | Next Preparation with Rally Orders, play it | 5 AP ready, then 5/5 AP in Maneuver; no second Preparation note. |
| N06 | Select Route Plan; click an invalid hex, then your highlighted crew | Invalid attempt costs nothing; valid target receives one costly-move discount. |
| N07 | Select Wreckage Clearance and a blue eligible wreckage hex | Wreckage and its entry restriction disappear; no AP cost. |
| N08 | Hold or arm a collected defensive note during Preparation | No AP or Preparation slot spent; held notes do not react. |
| N09 | Let Reef Stalker target your swimmer while Beacon is armed | One note protects the swimmer; attack is reported. |
| N10 | Let Leviathan target a staffed boat with armed Hull Brace | One hull hit is prevented; Storm Kit first if active. |
| N11 | End a turn with unused Rally or Route effect; observe next team | Standard 4 AP budget; no Route discount or used slot carried over. |
| N12 | Attempt recovery with full note hand; cancel a targeting mode | Crate remains; cancelled notes remain in hand. |
| N13 | Run with --no-tactics, --no-discoveries, --calm or --classic-turns | No field notes are available. |
| N14 | Restart with notes collected | Empty hands and default armed states; original board regenerated. |
| N15 | Run engine test suite | All 160 tests pass. |

The 14 tactical tests cover seeded distribution, unchanged legacy locations, recovery,
hand cap, wrong owner and wrong phase, Rally, Route, Clearance, arm/hold, Beacon,
shared-vessel Brace priority, disabled hulls and Storm Kit precedence. Manual
Windows desktop acceptance and gameplay balance remain pending.

- PASS: all 160 engine tests.
- PASS: 2-, 3-, and 4-team offscreen smoke tests with tactical note recovery and preparation abilities.
- PASS: final 1280x720 inventory and Route targeting screenshots; panel button callbacks.


## Alpha 6: Crew specialization and expanded movement

Previous Alpha 5 assertions about uniform crew costs, repair and recovery distance
are historical regressions; use --no-specializations to verify that old behavior.

| ID | Check | Expected result |
|---|---|---|
| R01 | Press I at setup or during a match | Crew guide opens, all four roles listed with rescue points. I or Esc closes. |
| R02 | Move Scout uphill | 1 AP; other crew still spend 2 AP without a discount. |
| R03 | During Maneuver select Scout on land; press K | Turquoise rings around adjacent unsurveyed dry tiles. Click one for 1 AP and see private result in inspector. |
| R04 | Advance to another team's turn, inspect surveyed tile | Private result is hidden from that team. Actual flooding still publicly reveals the same discovery. |
| R05 | Select Engineer ashore beside damaged dry land; K then click | Integrity increases by 1, capped at original stability, costs 1 AP. Flooded/full tiles cannot be restored. |
| R06 | Select damaged vessel carrying your Engineer; H | First repair costs 0 AP, next costs 1 AP. Minority helm also qualifies. |
| R07 | Select Medic beside friendly swimmer; K then click | +1 flotation for patient, capped at 4, costs 1 AP. Rival and full-reserve swimmers are ineligible. |
| R08 | Flood a Medic's tile or enter water voluntarily | Medic starts with 3 flotation; 4 with prepared Life Jacket. |
| R09 | Select Researcher two hexes from floating pickup; G then click | Item recovered for 1 AP. Other crew and vessel actors have range 1. |
| R10 | Select Researcher aboard using Tab; G | Range 2 only while Researcher is the selected actor. |
| R11 | Select coastal land crew; click clear adjacent water normally | No entry, no AP lost. |
| R12 | Select same crew; B, click clear coral-highlighted water | Costs 2 AP, crew becomes swimmer, flotation/incoming tide grace applies. |
| R13 | Cancel K or B targeting, or click invalid destination | No ability or movement performed; AP unchanged. |
| R14 | Launch with --no-specializations | Alpha 5 uniform roles, no shore entry, I still opens reference with disabled status. |
| R15 | Restart | Private survey knowledge and free repair use reset, no targeting or modal remains open. |
| R16 | Run the engine test suite | 179 tests pass, including 19 dedicated specialization tests. |

The 1 AP specialty costs, 2 AP shore entry, prohibition on restoring flooded land,
repair limit and two-hex Researcher pickup range are provisional balance
choices. Manual Windows testing is pending; Alpha 7 will introduce artifact scoring.

- PASS: all 179 engine tests (19 new role tests plus 160 existing cases).
- PASS: complete 2-, 3- and 4-team offscreen smoke tests including Alpha 6 survey, reinforcement, medical aid, extended recovery, free repair and shore entry.
- PASS: 1280x720 crew guide and specialty targeting previews reviewed.


## Alpha 6 Update 1: Crew identity

| ID | Check | Expected result |
|---|---|---|
| ID01 | Auto-fill a four-team deployment | Land pieces have SCT, ENG, MED or RES tags and team-colored strips; compact labels avoid excessive overlap. |
| ID02 | Hover and click each role | Hover expands to a full name when space permits. Selected role has a gold outline and full name; inspector heading shows exact team and role. |
| ID03 | Move, orbit and zoom | Labels stay near their pieces instead of drifting with projection. Board movement still uses tile clicks. |
| ID04 | Board two different roles and cycle Tab | Only selected passenger gets the full-name tag; selected role heading changes with Tab. |
| ID05 | Open I guide, field notes or scorecard | Board labels hide behind modal; close restores labels. |
| ID06 | Evacuate or lose crew, clear selection or restart | No stale full-name tag remains, resolved crew have no visible tags, new setup has no old tags. |
| ID07 | Run full engine test suite | All 179 tests pass; no rule changes. |

The compact role labels are presentation only; selected labels take priority
when labels would otherwise overlap, and tags outside the visible board lane
are not displayed. Manual desktop mouse testing and feedback remain pending.

- PASS: 179 engine tests, plus full 2-, 3- and 4-team offscreen regression smoke tests.
- PASS: selected roles, passenger cycling, projection after camera movement, modal hiding and reset.
- PASS: reviewed 1280x720 role selection and passenger screenshots.


## Alpha 7: Treasure and artifact recovery

Use `python main.py --seed 2026 --players 2 --start`. Enter Maneuver before
attempting recovery; use calm mode to practice without flooding.

| ID | Test | Expected result |
|---|---|---|
| A01 | Inspect initial sites and restart at same seed | 12 deterministic sites internally; no markers until deployment locks and then only discovered sites |
| A02 | Select own crew standing on an artifact; press J and click highlighted hex | Costs 1 AP; marker disappears, cargo count updates; no immediate score |
| A03 | Select crew with full cargo or no AP; J | Collection blocked; no AP or inventory change |
| A04 | Select Researcher adjacent to dry artifact; J and click | Adjacent excavation permitted; up to two cargo items |
| A05 | Board a vessel carrying cargo; Tab to select passenger | Cargo and identity tag preserved; vessel is not a collector |
| A06 | Apply final coastal stress to artifact hex | Artifact floats with expiry round, independent of supply discovery |
| A07 | Recover floating artifact from nearby swimmer, shore or passenger | Range 1 for ordinary crew, range 2 for Researcher; costs 1 AP |
| A08 | Leave floating artifact through end of following round | Marker disappears permanently; no points received |
| A09 | Evacuate carrier at a rescue station | Base rescue plus artifact points; Researcher +1 per artifact |
| A10 | Lose a carrier before evacuation | Carried artifacts score nothing |
| A11 | Open scorecard with O | Distinct ARTIFACT column; total includes secured artifacts only |
| A12 | Restart with R twice; or use --no-artifacts | Fresh sites and empty cargo; flag disables sites and artifact points |
| A13 | Run engine and graphical tests | 195 engine tests and complete graphical smoke scenarios |

Manual Windows interaction and multi-match game balance are pending.
Artifact distribution, carrying limits, recovery range, salvage duration and
point values are provisional design decisions for playtesting.

- PASS: 195 engine tests (16 new, 179 regression).
- PASS: complete offscreen graphical smoke tests for 2, 3 and 4 teams.
- PASS: targeted Alpha 7 artifact graphical scenario (collection, cargo, scoring, submergence and reset).


## Alpha 7 Update 1: Expanded six-person expeditions

| ID | Test | Expected result |
|---|---|---|
| X01 | Start 2-, 3- and 4-team setups; press F | 12, 18 and 24 distinct deployed crew; each team reads 6/6 |
| X02 | Inspect each of the three Scouts | SCT1, SCT2, SCT3 compact labels; selected names identify Scout 1/2/3 |
| X03 | Test each Scout uphill and via K survey | Same passive movement and active survey behavior; own AP budget |
| X04 | Board Scouts in a vessel and cycle passengers with Tab | Different Scout identities retained; maximum four passengers |
| X05 | Rescue three Scouts | 9 base points, no Field Survey completion from repeated Scout role alone |
| X06 | Rescue any Scout plus Researcher | Survey bonus +3 once |
| X07 | Rescue five, then six members | Full Evacuation triggers only on sixth member; 24 base, 36 maximum rescue score if all objectives complete |
| X08 | Collect/recover an artifact with new Scout | Standard one-item cargo and ordinary 1 AP recovery; points only when safe |
| X09 | Reset same/new seed and change team count | Fresh six-member teams; no prior cargo/score/labels |
| X10 | Check game balance | Four AP, four-seat fleet, tide, supplies and twelve artifact sites remain unchanged; evaluate rescue difficulty manually |

The team size changed at user request. Other parameters remain unchanged
for a baseline comparison; Windows desktop interaction and balance are pending.

- PASS: 199 engine tests, including four expanded-crew tests.
- PASS: full 2-, 3- and 4-team offscreen graphical regressions including all six numbered/role selections and artifact scoring.


## Alpha 7 Update 2: Hidden Treasures

| ID | Test | Expected result |
|---|---|---|
| H01 | Inspect tiles, place crew, undo, auto-fill before starting | No artifact marker, name or value anywhere during deployment |
| H02 | Press Enter to lock complete deployment | Reveal any treasure under every deployed crew member and adjacent to each Researcher |
| H03 | Move a Scout onto an undiscovered treasure hex | Marker and inspector value appear; discovery costs no additional AP and cargo remains empty |
| H04 | Move away from an uncovered site | The marker remains visible to all teams until recovery or expiry |
| H05 | Move a Researcher beside a hidden site | Adjacent treasure is revealed; J allows adjacent excavation under existing rules |
| H06 | Inspect, or attempt J recovery of, an undiscovered tile | No hidden site detail, highlight or recovery; no AP spent |
| H07 | Submerge an undiscovered artifact's coastal tile | Public floating salvage appears with existing expiry and recovery rules |
| H08 | Restart, disable specialties or disable artifacts | All treasure is concealed again on reset; ordinary discovery without specialties; no sites or cargo with --no-artifacts |

- PASS: 207 engine tests (8 new hidden-treasure cases; 199 regression).
- PASS: complete offscreen graphical smoke suite with 2, 3 and 4 teams, including hidden setup, actual Scout discovery, persistent marker and previously hidden site flooding.
- PENDING: manual Windows/PyCharm playtesting and balance feedback.


## Alpha 7 Update 3: Treasure Expeditions

| ID | Test | Expected result |
|---|---|---|
| D01 | Recover treasure; bring passenger on a vessel adjacent to rescue station; select passenger with Tab | P highlights the adjacent station; vessel selection alone cannot deposit |
| D02 | P, then click station | Costs 1 AP; banks all cargo, capacity clears, carrier and vessel stay in play; no rescue/bonus credit |
| D03 | P again with empty cargo, click an invalid target, or cancel with P/C/Tab | No score, AP or location change from invalid/cancelled deposit |
| D04 | Select the vessel and sail back, then disembark onto a vacant land hex | Deposited carrier remains active and may discover/recover new treasure |
| D05 | Deliver repeated cargo loads; then evacuate normally by clicking a station | Each artifact scores once; final evacuation scores remaining cargo and crew/objectives |
| D06 | Deposit with swimmer or minority passenger | Valid adjacent deposit; unchanged flotation/helm; no free movement |
| D07 | Lose a carrier after depositing, including with new cargo aboard | Deposited points persist; new undelivered cargo scores nothing |
| D08 | Complete with no survivors but positive deposits, or with no points | Highest score wins even without survivors; zero-point game has no winner |
| D09 | Restart/new seed; use --no-artifacts or --classic-turns | Deposits cleared on reset, disabled in legacy modes |
| D10 | Use Researcher with two artifacts, then repeat with --no-specializations | All carried artifacts deposit for 1 AP; +1 each only with specializations enabled |

- PASS: 215 engine tests (8 new treasure-expedition cases and 207 regression).
- PASS: offscreen graphical suite with 2, 3 and 4 teams, including deposit targeting, invalid selection, cancellation, scorecard, empty cargo and continued sailing.
- PENDING: Windows/PyCharm interaction and game balance.


## Alpha 8: The Great Surge

Run `python main.py --seed 2026 --players 4 --start --no-events --no-creatures` for
an isolated endgame test, then repeat with normal ocean events and creatures.
The default game starts with the surge enabled.

| ID | Procedure | Expected result |
|---|---|---|
| C01 | Start with a fresh board | Stable, 0% flooding, no countdown and no exposed exact threshold |
| C02 | Let ordinary erosion accumulate | Amber instability at 35%, critical at 45% if warning not already triggered |
| C03 | Cross the seed-specific threshold during coastal collapse | Warning appears immediately; upcoming final round number shown |
| C04 | Cross threshold during end-of-round tide | Next round is final; every unresolved team has the usual turn |
| C05 | Pass through warning round and inspect all remaining teams | Exactly one full additional round regardless of trigger order; resolved teams skipped |
| C06 | Deposit treasure or permanently evacuate in final round | Existing actions and AP costs remain valid; secure points update immediately |
| C07 | Leave crew on land, in water and aboard at final deadline | All unresolved crew become lost, all boats and remaining island tiles removed; stations intact |
| C08 | Review final results | Great Surge heading; correct rescue, loss, deposit, objective and tie-break scoring; no unsecured treasure credit |
| C09 | Close final scorecard, review board, reopen results | Flooded board has no live crew, vessels, creatures or salvage; stable final rankings |
| C10 | Finish all rescues before deadline | Match ends normally without forced surge |
| C11 | Reset or run --no-catastrophe, --calm or --classic-turns | Fresh countdown, no surge in disabled modes |

- PASS: 224 engine tests (9 new and 215 regression).
- PASS: full offscreen graphical tests for 2, 3 and 4 teams: warning, full final round, final-round rescue, terminal results and board reset.
- PENDING: manual Windows/PyCharm playtesting and threshold/fleet/pacing balance.

## Beta 1: Standard pacing

Run `python main.py --seed 2026 --players 2 --start` (Standard by default).
Repeat with 3 and 4 teams, then compare using `--pace alpha8`.

| ID | Procedure | Expected result |
|---|---|---|
| B01 | Start Standard match; inspect left HUD | v0.3 Beta 1, Standard, 5 AP ready, first rise in 4 rounds |
| B02 | Enter Maneuver and spend AP | Correct deductions from 5; actions that cost more than remaining AP stay illegal |
| B03 | Advance to next team | 5 AP restored; no unspent AP carries over |
| B04 | Acquire Rally Orders and play in Preparation | 6 AP ready, 6/6 in Maneuver, subsequent team has 5 |
| B05 | Play four complete rounds in isolated match | Countdown 4, 3, 2, 1, 4; tide remains level 0 through round 3 then rises to level 1; coastal stress and flotation still resolve normally |
| B06 | Reach Great Surge warning | Full next-round deadline and usual 5 AP on each surviving team's final turn |
| B07 | Reset, change seed, or change player count | Same pacing profile, fresh state and countdown |
| B08 | Launch with `--pace alpha8` or `--classic-turns` | 4 AP, 3-round tide interval |
| B09 | Launch with `--calm` | 5 AP in structured mode, no tide or surge |
| B10 | Complete paired human matches for a fixed seed | Record rounds, rescues, banked artifacts, score and perceived tension; compare profiles, not just winners |
| B11 | Run `python tools/playtest.py --seeds 42 --players 2 --json playtest.json` | Two complete deterministic results, one for each profile; resolved plus unresolved crew equals roster size |

- PASS: 231 engine tests (7 Beta 1 and 224 regression).
- PENDING: Windows/PyCharm manual acceptance and broader human match balancing.
- PASS: two-, three- and four-team offscreen graphical smoke tests (historical regressions plus Standard pacing, Great Surge, final-round rescue and reset).
- PASS: 72 completed scripted matches across 6 seeds, 3 player counts, 2 paces and 2 policies. See [balance report](beta1_balance.md).

## Beta 1 Update 1: Character and treasure balance

Use the default launch with Standard pacing and tuned crew balance. Repeat
with 2, 3 and 4 teams. For comparison repeat with `--crew-balance beta1`.

| ID | Procedure | Expected tuned result |
|---|---|---|
| U101 | Inspect deployed crew, match passengers and I guide | Scout 4, Engineer 4, Medic 5, Researcher 5; three Scouts per team |
| U102 | Open O scorecard | Rescue maximum 38, before artifacts; all objective rules unchanged |
| U103 | Discover and excavate each treasure type | Public prices 2, 3, 5; Researcher collects the same points |
| U104 | Use Medic K on a friendly swimmer at reserve 1 or 3 | Reserve rises to 3 or 4 respectively for 1 AP; rival and full reserves ineligible |
| U105 | Use Researcher discovery, J excavation, two-item carry, G/J floating recovery | All former range, detection and capacity advantages remain |
| U106 | Deposit two artifacts at a station, return to the island, recover more, then evacuate or lose the carrier | Deposits remain safe, cargo resets, no duplicate scores; only evacuation grants rescue points |
| U107 | Play through Great Surge | 5 AP (6 with Rally), 4-round tide, same warning and one complete final round |
| U108 | Reset and launch with alternate crew profile | Tuned persists through reset; beta1 profile restores 3/4/5/6 rescue points, relic 4, Researcher +1, aid +1, max 36 |
| U109 | Play matched human games with rescue-first and treasure-first strategies | Record whether both approaches remain competitive and whether every role feels valuable |

- PASS: 236 engine tests (231 regression plus five crew balance tests).
- PASS: two-, three- and four-team offscreen graphical smoke tests (including tuned endgame, reset, and role guide).
- PASS: 72 completed matched scripted games; see [balance report](beta1_update1_balance.md).
- ACCEPTED: Update 1 published for continued beta development; competing repeat-deposit strategies need broader playtesting.

## Beta 1 Update 2: Fleet and hazard balance

Launch default Standard/tuned with each player count. Compare with
`--fleet-balance beta1` for the original fleet and activation schedule.

| ID | Procedure | Expected tuned result |
|---|---|---|
| U201 | Start 2, 3 and 4 teams with identical seed; inspect deployment | 3, 5 and 6 boats, respectively; original boat positions and crew placement unchanged |
| U202 | Board shared boat to its limit, transfer passengers, change helm majority | Four seats; identical helm/transfer/ownership rules |
| U203 | Move an empty craft from exactly two hexes from a friendly swimmer to adjacent open water | 1 base AP (green ring in calm clear water); swimmer boards separately for 1 AP |
| U204 | Dispatch elsewhere, toward only rival swimmers, or when already adjacent to a friendly swimmer | Normal 2 base AP; no discount |
| U205 | Repeat U203 with hull strain/storm; try blocked/disabled craft | +1 AP each for applicable strain/storm; illegal movement remains illegal |
| U206 | Complete a four-team round | Marine activates after teams 1 and 3; teams 2 and 4 have quiet Ocean Activity. Next round the schedule shifts to teams 2 and 4 |
| U207 | Complete three-team rounds | Exactly two scheduled slots per round, shifting one team slot each round; range shown only on scheduled turns |
| U208 | Evacuate all crew for a scheduled team early | Its skipped slot is not reassigned; no extra creature activation |
| U209 | Play through weather, tide and Great Surge | Same four-phase turns, 5 AP (6 with Rally), 4-round rise and full final round |
| U210 | Reset and change player count or launch alternate profile | Retain selected profile; beta1 restores 3/4/5 boats, every active team activates one creature, general dispatch 2 AP |
| U211 | Play matched human games with 2, 3, 4 teams, comparing fleet profiles | Evaluate access to boats, emergency rescues, meaningful competition for helm, and tension without excessive creature pressure |

- PASS: 245 engine tests (236 regressions plus nine fleet balance tests).
- PASS: two-, three- and four-team offscreen graphical smoke tests, including actual emergency dispatch, tuned fleet setup and quiet/scheduled marine turns.
- PASS: 72 completed scripted matches with no unresolved crew; see [fleet balance report](beta1_update2_balance.md).
- ACCEPTED: Update 2 published; broader competitive human strategy evaluation remains pending.

## v0.3 RC1: Release readiness

Gameplay is frozen to the accepted Update 2 defaults. Complete the following
on a real Windows desktop, preferably from a clean extracted source ZIP.
Use [fresh setup instructions](quickstart.md).

| ID | Procedure | Expected result |
|---|---|---|
| RC01 | Create a clean Python 3.12 environment; install requirements; run `python main.py --version` | Prints Rising Waters v0.3 RC1 for RC1 or Rising Waters v0.3 for stable; normal launch opens a playable desktop window |
| RC02 | Start 2 teams manually; place, undo, autofill and begin | 6 crew per team, 3 boats; no treasure revealed before match start |
| RC03 | Repeat for 3 and 4 teams | 18/24 crew, 5/6 boats, clear numbered role labels and matching profile |
| RC04 | Pan, orbit, zoom, Home; select crew, vessel and Tab passengers | Camera returns to normal; selections and action targets stay synchronized |
| RC05 | Play through Preparation, Maneuver, Collapse and Ocean Activity | 5 AP (6 with Rally), correct movement costs, legal coast targeting and rotating marine slots; 4-round tide |
| RC06 | Recover supplies, use equipment/specialties, inspect shared helm, repair and transfer | Valid actions only, accurate labels, AP and inventory |
| RC07 | Find an artifact, collect, deposit at station and move away; later rescue or lose carrier | Hidden until discovered; banked treasure never lost or counted twice; crew remains active until rescued or lost |
| RC08 | Open I, T and O panels and close them; use R, open I, close I, press R again | Normal panel display; first R after closing opens confirmation rather than resetting |
| RC09 | Confirm R twice, N twice and a new team count twice | Match restarts, correct seed and fleet; all transient state cleared, selected profiles retained |
| RC10 | Play complete competitive match through Great Surge or evacuation | Warning and full final round if surge occurs; all crew resolved; final score, objectives, artifact points and winners reconcile |
| RC11 | Close result panel, restart, launch with alternate profiles and calm practice | No stale score/hazard/selection; options and expected mechanics retained |
| RC12 | Review CI and release documentation | Engine and graphical checks pass; new menu, save/load, AI, installer and networking are explicitly deferred |

RC1 is ready for stable publication only after manual desktop acceptance and
passing CI. Scripted matches and offscreen graphics are not substitutes for
interactive Windows testing or broad competitive human balance testing.

### RC1 local automated verification

- PASS: 251 engine tests (245 Update 2 regressions and 6 release checks).
  The new tests include 18 seeded complete matches, auditing legal actions
  individually for crew state, occupancy, flotation, hull strain, AP,
  equipment and note inventory, artifact conservation, rescue scores, permanent
  deposits, standings and surge cleanup.
- PASS: 2-, 3- and 4-team offscreen graphical smoke tests on Python 3.12 /
  Ursina 8.3.0, including reset-confirmation cancellation.
- PASS: reran both matched benchmark commands from
  [Update 2 balance report](beta1_update2_balance.md). All 72 matches completed
  and their parsed JSON results (including individual actions, scores and
  outcomes) were exactly identical to the accepted Update 2 reports.
- PASS: RC1 GitHub Actions push and pull-request workflows each completed
  successfully, including Windows/Python 3.12 engine tests, Ubuntu/Python
  3.12 and 3.13 engine tests, and all three offscreen graphical jobs.
- ACCEPTED: project owner approved RC1 and requested v0.3 publication on
  December 20, 2026. Individual manual desktop checklist outcomes were not
  independently recorded; broader competitive human playtesting remains ongoing.
- Version 0.3 changes only version identification and documentation after RC1;
  the default game rules and balance are unchanged.
