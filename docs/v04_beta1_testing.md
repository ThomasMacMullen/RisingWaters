# v0.4 Beta 1 validation notes

Candidate date: 2026-12-29. Baseline: accepted Alpha 5,
`f04f78d438c987d4e9c03a748b12239ec1143380`.

## Scope

Feature freeze. No engine rule, scoring, hazard cadence, artifact reward,
save schema, third-party dependency or tutorial content changes. Beta 1
changes version identification, recovery failure presentation, save catalog
navigation/refresh, and long-label layout.

## Local verification

- Syntax compilation and version command.
- 314 engine tests: 312 previously accepted tests and two new integration
  tests. The new tests load a genuine Alpha 5 save produced before the beta
  version bump and repeatedly save/read/resume full seeded matches with
  2, 3 and 4 teams. The final snapshots and scoring must match uninterrupted
  controls. No private game state is included in the fixture from real user
  files: it is generated from the public procedural seed and scripted moves.
- Menu, Settings, Tutorial, Expedition Log, save/load, pause and lifecycle
  matrix for 2, 3 and 4 teams, supplemented by failure injection, named-slot
  independence, retry on a committed action, stale catalog corruption,
  and long-label assertions.
- Targeted 960x540 four-team render: board, recovery warning, scorecard,
  pause, save and load screens. A long seed initially extended outside the
  left panel; the final rendering fits it within the panel. The long
  save name stays separate from the timestamp.

## Save performance and safety

On this test machine, an initial four-team recovery write took about 44 ms;
a late completed-match save with 395 history entries took about 66 ms.
These are illustrative single observations, not a Windows performance
guarantee. The beta retains the full semantic validation and atomic write
rather than weakening the save path. Choosing a different displayed slot
now avoids revalidating all five files; loading revalidates the chosen
file and writing still validates the snapshot. The prior recovery is
preserved on failed writes; the next committed action retries, while
ordinary inspection does not retry.

## Acceptance and next milestone

The project owner accepted Beta 1 on 2026-12-29. Candidate CI: all 12 jobs
passed ([branch run](https://github.com/ThomasMacMullen/RisingWaters/actions/runs/52589100371),
[pull request run](https://github.com/ThomasMacMullen/RisingWaters/actions/runs/52589135502)).
Individual desktop checklist items were not separately reported. The automated
match policy checks rules and persistence, not subjective fun or competitive
balance. The [Beta 1 desktop checklist](acceptance.md#v04-beta-1-player-experience-testing)
remains reusable. The stable public release remains v0.3; next is RC1 validation.
