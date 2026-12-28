"""Validated, versioned local player preferences (independent of Ursina).

Only explicit Settings saves write a file. No match data or diagnostic launch
flags are persisted. Bad or unreadable settings never prevent startup.
"""
from dataclasses import dataclass, fields, replace
import json
import os
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile

from game.configuration import GameConfig, parse_seed
from game.balance import PACES, CREW_BALANCES, FLEET_BALANCES
from game.board import DEFAULT_SEED

SCHEMA_VERSION = 1
RESOLUTIONS = ("960x540", "1280x720", "1600x900", "1920x1080")
GAME_FIELDS = ("players", "seed", "pace", "crew_balance", "fleet_balance", "calm", "auto_deploy")
CAMERA_MIN, CAMERA_MAX, CAMERA_STEP = 50, 200, 25
VOLUME_STEP = 10


def settings_path():
    """Use the platform's ordinary per-user configuration directory."""
    if sys.platform == "win32":
        root = Path(os.environ.get("APPDATA") or (Path.home() / "AppData" / "Roaming"))
        return root / "RisingWaters" / "settings.json"
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "RisingWaters" / "settings.json"
    root = Path(os.environ.get("XDG_CONFIG_HOME") or (Path.home() / ".config"))
    return root / "rising-waters" / "settings.json"


def _integer(value, low, high):
    return type(value) is int and low <= value <= high


def _valid(name, value):
    if name == "resolution":
        return isinstance(value, str) and value in RESOLUTIONS
    if name in ("fullscreen", "calm", "auto_deploy"):
        return type(value) is bool
    if name in ("camera_speed", "zoom_speed"):
        return _integer(value, CAMERA_MIN, CAMERA_MAX)
    if name in ("music_volume", "sfx_volume"):
        return _integer(value, 0, 100)
    if name == "players":
        return _integer(value, 2, 4)
    if name == "seed":
        # The Settings field holds at most 20 decimal characters (including sign).
        return type(value) is int and -(10**19 - 1) <= value <= 10**20 - 1
    if name in ("pace", "crew_balance", "fleet_balance"):
        profiles = {"pace": PACES, "crew_balance": CREW_BALANCES, "fleet_balance": FLEET_BALANCES}[name]
        return isinstance(value, str) and value in profiles
    return False


@dataclass(frozen=True)
class Preferences:
    resolution: str = "1280x720"
    fullscreen: bool = False
    camera_speed: int = 100
    zoom_speed: int = 100
    music_volume: int = 80
    sfx_volume: int = 80
    players: int = 2
    seed: int = DEFAULT_SEED
    pace: str = "standard"
    crew_balance: str = "tuned"
    fleet_balance: str = "tuned"
    calm: bool = False
    auto_deploy: bool = False

    def __post_init__(self):
        for field in fields(self):
            if not _valid(field.name, getattr(self, field.name)):
                raise ValueError(f"Invalid preference: {field.name}")

    def game_defaults(self):
        return GameConfig(**{key: getattr(self, key) for key in GAME_FIELDS})

    def apply_game_defaults(self, config):
        """Replace menu choices while retaining diagnostic CLI-only switches."""
        return replace(config, **{key: getattr(self, key) for key in GAME_FIELDS})

    def with_seed_text(self, text):
        seed = parse_seed(text)
        if not _valid("seed", seed):
            raise ValueError("Default seed must fit in 20 signed decimal characters.")
        return replace(self, seed=seed)

    def to_dict(self):
        return {"schema_version": SCHEMA_VERSION,
                **{field.name: getattr(self, field.name) for field in fields(self)}}


@dataclass(frozen=True)
class LoadResult:
    preferences: Preferences
    warning: str = ""


class PreferenceStore:
    def __init__(self, path=None):
        self.path = Path(path) if path is not None else settings_path()

    def load(self):
        default = Preferences()
        try:
            with self.path.open(encoding="utf-8") as stream:
                raw = json.load(stream)
        except FileNotFoundError:
            return LoadResult(default)
        except (OSError, UnicodeError, ValueError, RecursionError):
            return LoadResult(default, "Settings could not be read; defaults loaded.")
        if not isinstance(raw, dict) or type(raw.get("schema_version")) is not int or raw["schema_version"] != SCHEMA_VERSION:
            return LoadResult(default, "Unsupported settings format; defaults loaded.")
        values = {}
        invalid = []
        for field in fields(default):
            if field.name not in raw:
                continue  # New settings use defaults when missing.
            if _valid(field.name, raw[field.name]):
                values[field.name] = raw[field.name]
            else:
                invalid.append(field.name)
        message = "Some settings were invalid; defaults used for those fields." if invalid else ""
        return LoadResult(Preferences(**values), message)

    def save(self, preferences):
        """Atomically replace the file; on failure keep the old file intact."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = None
        try:
            with NamedTemporaryFile(mode="w", encoding="utf-8", dir=self.path.parent,
                                    prefix=".settings-", suffix=".tmp", delete=False) as stream:
                temporary = Path(stream.name)
                json.dump(preferences.to_dict(), stream, indent=2, ensure_ascii=True)
                stream.write("\n")
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, self.path)
        finally:
            if temporary is not None:
                try:
                    temporary.unlink(missing_ok=True)
                except OSError:
                    pass


@dataclass(frozen=True)
class DisplayPlan:
    size: tuple[int, int]
    fullscreen: bool
    warning: str = ""


def display_plan(preferences, monitor_size=None, *, safe=False):
    """Choose a fit-to-screen window or native borderless fullscreen.

    Without a detected monitor, fullscreen falls back to safe windowed mode.
    Manual/offscreen tests use safe=True and never request fullscreen.
    """
    resolution = Preferences().resolution if safe else preferences.resolution
    requested = tuple(map(int, resolution.split("x")))
    if not safe and preferences.fullscreen:
        if monitor_size is not None:
            return DisplayPlan(tuple(monitor_size), True)
        return DisplayPlan((1280, 720), False, "Display not detected; using safe windowed mode.")
    if monitor_size is None:
        return DisplayPlan(requested, False)
    # Allow space for ordinary desktop window decorations. Keep 16:9 for HUD layout.
    width, height = monitor_size
    limit_width, limit_height = max(1, width - 32), max(1, height - 80)
    if requested[0] <= limit_width and requested[1] <= limit_height:
        return DisplayPlan(requested, False)
    scale = min(limit_width / requested[0], limit_height / requested[1])
    # 16:9, with sensible even pixel dimensions, even on smaller monitors.
    units = max(1, int(requested[0] * scale / 16))
    return DisplayPlan((16*units, 9*units), False, "Window size reduced to fit the monitor.")
