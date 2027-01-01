# Getting started with Rising Waters v0.4

Version 0.4 is the stable player-experience build. It integrates Save and Load Games, the Expedition Log, interactive tutorial, Settings and Preferences, menu and stable v0.3 rules of the original Rising Waters local strategy game. It uses Python and
Ursina; no standalone installer yet.

## Fresh Windows installation

1. Download the source ZIP for the intended version, then extract it to a new directory; do not overwrite your existing working game. Open the inner folder containing `main.py`.
2. Open PowerShell in the extracted directory that contains `main.py` and
   `requirements.txt`. Python 3.12 is the recommended interpreter.
3. Create a local environment, install the pinned engine and identify the build:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe main.py --version
.\.venv\Scripts\python.exe main.py
```

The version command prints `Rising Waters v0.4`. Version 0.4 uses the pinned Ursina requirement; pip resolves its transitive dependencies. If `py -3.12` is not
available, install Python 3.12 or use the full path to your existing Python
3.12 executable. If already using a working virtual environment, install and
run using that same interpreter rather than creating another environment.

### Linux (source installation)

Use Python 3.12 and a graphical desktop with working graphics drivers.
The offscreen CI environment is not a substitute for a real desktop.

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pip check
.venv/bin/python main.py --version
.venv/bin/python main.py
```

Python 3.13 is covered by engine-only automated tests; Python 3.12 is the
documented graphics/install target. macOS desktop installation has not been
verified for v0.4.

### PyCharm

Open the extracted project directory as a project. In Settings > Project >
Python Interpreter, select your existing working interpreter, or the
`.venv\Scripts\python.exe` created above. In a Python run configuration, choose
`main.py` as the script, the project directory as working directory, and
leave parameters blank for the main menu, or use `--players 2 --start` for
immediate play. Use `--direct` to bypass the menu and deploy manually. If a missing Ursina error appears, install requirements with
the **same** Python interpreter selected by the run configuration.

## Settings and preferences

Open Settings from the title menu. Choose Display & Camera, Game Defaults,
or Audio. Save Changes writes preferences; Cancel or Esc discards the draft.
Restore Defaults resets the draft on every tab but does not save until you
select Save Changes.

The Windowed/Fullscreen choice and window size take effect next launch.
Fullscreen fills the detected monitor at its native resolution. Windowed
size may be reduced to fit the screen. Camera speed affects the next
expedition. Audio values are preparation for a later update, not playback
in v0.4.

Settings live in `%APPDATA%/RisingWaters/settings.json` on Windows,
`~/.config/rising-waters/settings.json` on Linux (or the XDG config directory),
and `~/Library/Application Support/RisingWaters/settings.json` on macOS.
Use `--settings-file my-settings.json` for an alternate preferences file, or
`--safe-display` to bypass saved display mode/size for a single launch. A
missing or damaged file loads safe defaults.

Explicit command-line options override saved game defaults. `--no-calm`
selects full hazards even if Calm Practice is saved. Without an explicit
bypass option, the menu always opens, including when Auto-fill is saved.

## Interactive tutorial

From the main menu choose **Tutorial**. Follow the top-center guide, using
the actual camera, deployment controls, crew and vessels. Gold outer rings
indicate specific practice targets; Focus centers the camera on the relevant
area. Each lesson unlocks Next Lesson when its objectives are complete;
Retry restores that lesson's initial checkpoint. The final lesson shows
the regular results screen, then Finish Tutorial returns to the menu.
Esc closes an open guide or scorecard first; otherwise it requests
confirmation to leave the tutorial. Training begins at lesson one each
launch and does not alter New Game choices or stored preferences.

## Expedition Log

After deployment, press **L** in a regular game or while viewing the scorecard.
The newest six matching public events appear first. Click a category button
to filter; the round Newer/Older controls step through rounds (from All
rounds, Older selects the latest recorded round). Click the round label to
return to All rounds. Click the team button to cycle participating teams,
World events and all teams. Browse pages with the bottom Newer/Older
buttons, Page Up/Page Down or the mouse wheel. L, Esc or Back to game closes
the log and resumes the same board state. O reopens scores.

The complete log is available after the match and is restored with each save.
A new expedition starts a separate log. It records public actions and results,
not private survey answers, held defenses or unrevealed treasure. Guided
tutorial lessons still use their own independent checkpoints.

## Save and load

After pressing Enter to lock deployment and start the expedition, press
**F5** (also available from the scorecard) or Esc > Save Game. Select one
of four slots, enter a name (1-32 letters, digits, spaces, or - _ . '), and
choose Save Game. Confirm before replacing an occupied slot. Back returns
to the pause menu; Continue Playing resumes the same match. Return to Menu
leaves the named saves and recovery intact.

Choose **Load Game** from the title screen, select a named or Recovery
slot, then Load Game. The board, turn phase, AP, exact rule state and event
history are restored. Camera, selected pieces, overlays and unfinished
targeting are reset. Recovery automatically updates after successful
actions and phase changes, not after invalid actions or merely opening
panels. Starting a new match replaces the recovery slot. Merely loading
a match does not overwrite the existing recovery. If an autosave fails, a
persistent warning appears on the board and in the pause/save menus and
results screen; the prior recovery stays intact. Save an independent named
slot if possible, and check the save folder's permissions. The next committed
action retries recovery. Alpha 5 and Beta 1 saves remain compatible; the save schema is unchanged.

Save files are local JSON in the `saves` folder beside the settings file
(Windows: `%APPDATA%/RisingWaters/saves`). Use `--save-dir my-saves` for an
isolated folder. Named saves are never automatically overwritten. Corrupt
or incompatible files are unavailable for loading; explicitly replacing a
named slot is allowed. Back up the folder for portability between computers
running the same compatible build. The files contain hidden game state;
do not inspect them during competitive play. There is no encryption.
Setup before Enter and guided tutorial checkpoints cannot be saved.

## Start and play

- Choose New Game, then your number of teams, island seed (or Random),
  gameplay profiles, hazard scenario and manual/auto-fill deployment.
  Begin Setup opens the board. Controls & Help explains the keys before play.
  Esc returns from the configuration or help screen.

- In setup, click an eligible tile then press Space to deploy the current
  crew member; Backspace undoes the last placement. F fills remaining slots.
  Enter starts once all crew have been placed.
- **Preparation:** T opens field notes; Enter proceeds.
- **Maneuver:** select crew or boat, then click a highlighted destination.
  AP cost is shown; use Tab to cycle a vessel and own passengers.
- **Coastal Collapse:** choose a highlighted coastal hex and press Enter.
- **Ocean Activity:** Enter resolves the scheduled creature action and ends
  the turn. Tide and drift resolve at the round boundary.
- J recovers discovered artifacts; P deposits carried cargo at an adjacent
  rescue station without retiring the carrier. Entering the station instead
  evacuates the crew permanently. O opens the scorecard; L opens the Expedition Log.
- I opens the crew guide; K targets a crew specialty, G targets supply
  recovery, H repairs a staffed vessel, B targets voluntary water entry.
  Equipment uses 5 through 9. V shows forecast, M shows next creature range
  when scheduled. C clears targeting.
- WASD pans, arrows orbit and tilt, mouse wheel zooms, Home restores the camera.
- Esc closes an open panel or requests a return to the main menu. Choose
  Continue Playing (or Esc) to resume; Return to Menu discards the match.
  In a match press R twice consecutively
  to reset, N twice for a new seed, or 2/3/4 twice to change team count.
  An intervening gameplay, camera or panel command cancels confirmation.

Default settings: 2 teams, 6 crew per team, Standard 5 AP, four-round tide,
tuned crew and fleet. There are 3, 5 or 6 starting boats for 2, 3 or 4 teams.

Use `--help` for all launch settings. For practice, `--calm` disables
flooding, marine creatures and weather, but voluntary swimming still uses
flotation. Players share the same computer; online sessions and CPU opponents
are not implemented. Exit or restart discards uncommitted UI state, but named
saves and the latest successful recovery file remain available. Starting
another normal match replaces the recovery file.

## Troubleshooting and regression checks

Use the [release acceptance checklist](acceptance.md#v04-rc1-release-readiness)
to reproduce behaviors. Confirm `Rising Waters v0.4` with `--version`.
If the window opens offscreen or fullscreen fails, launch with `--safe-display`.
For a clean acceptance session without touching your normal preferences or saves:

```powershell
.\.venv\Scripts\python.exe main.py --safe-display --settings-file v04-test/settings.json --save-dir v04-test/saves
```

Back up existing named saves before testing, and keep the old game folder.
Report unexpected behavior with the version, operating system, Python
version, seed, team count, profiles, phase, and exact steps. If installing
dependencies fails, include the pip error and the interpreter path.

Version 0.4 is local play only and requires Python/Ursina. No installer, network play,
CPU opponent, or audio playback is provided.
