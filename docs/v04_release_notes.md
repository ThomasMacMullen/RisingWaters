# Rising Waters v0.4: Player Experience release notes (draft)

Status: RC1 acceptance candidate. Stable v0.4 is not yet published.

Rising Waters v0.4 makes the original local island-evacuation strategy game
easier to start, learn and resume, while preserving the accepted v0.3 rules
and balance.

## Highlights

- New title menu with New Game, Load Game, Tutorial, Settings and Controls & Help.
- Seed, 2–4-team, deployment and gameplay-profile selection; calm practice.
- Persistent display, camera and game defaults.
- Eight interactive tutorial lessons with guided practice and retry.
- Read-only Expedition Log with category, round and team filters.
- Four named local save slots, a separate automatic recovery checkpoint,
  explicit overwrite confirmation and exact phase/state restoration.
- Reliable save-failure warnings, corruption handling and clear slot details.

## Upgrade

Extract the source ZIP into a new folder and follow the [quick-start
guide](quickstart.md). Python 3.12 and Ursina 8.3.0 are the graphics/installation
target. Existing Alpha 5 and Beta 1 save files use the same schema and remain
compatible. Back up the settings and saves; a new normal match replaces the
recovery checkpoint, not named slots. Previous v0.3 had no persisted matches.

## Verification and scope

RC1 keeps gameplay, balance, settings and save schema unchanged. The full
regression suite, 2–4-team offscreen graphics and clean source-install jobs
must pass. Windows desktop and fullscreen verification and release approval
remain with the project owner.

Distribution is source-only; no executable, installer, bundled dependency
wheels, online play, CPU opponents or music/sound effects. Audio volume
settings are placeholders for v0.5. The repository currently has no explicit
project license; this draft does not grant a new license or redistribute
third-party packages. Dependencies are installed separately with pip.

## Coming next

v0.5 is planned to focus on original graphics and audio, leaving the
accepted v0.4 game rules intact.
