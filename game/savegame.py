"""Versioned, local JSON expedition snapshots. No pickle or executable data.

Schema 1 stores every mutable rule-engine field and checks the deterministic
board and starting deployment. Only the fixed types below are constructed.
The checksum catches accidental corruption, not intentional save editing.
"""
from dataclasses import dataclass, fields, is_dataclass
from datetime import datetime, timezone
from enum import Enum
from hashlib import sha256
from functools import lru_cache
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from types import UnionType
from typing import get_args, get_origin, get_type_hints

from game import VERSION
from game.board import Hex, Terrain, generate_board
from game.configuration import GameConfig
from game.deployment import Deployment, Team, Vessel
from game.balance import ALPHA8, BASELINE, FLEET_BASELINE
from game.maneuver import Match, CrewState, TideOutcome, CoastalOutcome, VESSEL_CAPACITY
from game.discoveries import Discovery, DiscoveryOutcome, MAX_STOCK
from game.equipment import EquipmentKind
from game.tactics import TacticKind, DefenseOutcome, HAND_LIMIT, DEFENSIVE_TACTICS
from game.artifacts import Artifact, ArtifactSite, generate_artifact_sites
from game.ocean import OceanEvent, OceanOutcome
from game.marine import Creature, CreatureKind, MarineOutcome, MAX_HULL_STRAIN
from game.catastrophe import SurgeOutcome
from game.history import HistoryEntry
from game.phases import TurnPhase
from game.preferences import settings_path

SCHEMA = 1
MAX_BYTES = 12 * 1024 * 1024
MANUAL_SLOTS = ("slot1", "slot2", "slot3", "slot4")
RECOVERY = "recovery"
SLOTS = (*MANUAL_SLOTS, RECOVERY)


class SaveError(ValueError):
    """A save is unavailable, damaged, incompatible or could not be written."""


# Fixed schema, not a generic object deserializer. Keys in engine dictionaries
# may be coordinates, enum members or teams. Preserve insertion order.
MATCH_FIELDS = {
    "_crew": dict[str, CrewState], "_vessels": dict[str, Vessel],
    "_team_index": int, "_round": int, "_points": int, "_turn_budget": int,
    "_phase": TurnPhase, "last_expired_artifacts": tuple[Artifact, ...],
    "_surveyed": dict[Team, dict[Hex, Discovery]], "_free_repair_used": bool,
    "last_collapse": CoastalOutcome | None, "_coastal_grace": set[str],
    "last_tide": TideOutcome | None, "last_ocean": OceanOutcome | None,
    "_inventory": dict[Team, dict[EquipmentKind, int]],
    "_jackets": set[str], "_fins": set[str], "_anchors": set[str], "_storm_kits": set[str],
    "_tactics": dict[Team, dict[TacticKind, int]], "_armed": dict[Team, set[TacticKind]],
    "_tactic_played": bool, "_route_target": str | None, "last_defense": DefenseOutcome | None,
    "_discoveries": dict[Hex, DiscoveryOutcome], "_pickups": dict[Hex, Discovery],
    "_wreckage": dict[Hex, int], "last_discoveries": tuple[DiscoveryOutcome, ...],
    "last_marine": MarineOutcome | None, "_latest_flood": Hex | None, "_history_completed": bool,
}
COMPONENTS = {
    "tide": {"_rounds": int, "_level": int, "_integrity": dict[Hex, int], "_flooded": set[Hex]},
    "ocean": {"_round": int, "_current": OceanEvent, "_forecast": OceanEvent},
    "marine": {"enabled": bool, "_creatures": dict[str, Creature], "_order": list[CreatureKind], "_index": int},
    "surge": {"final_round": int | None, "outcome": SurgeOutcome | None, "_threshold": int},
    "_artifacts": {"_sites": dict[Hex, ArtifactSite], "_revealed": set[Hex],
                   "_cargo": dict[str, tuple[Artifact, ...]], "_deposited": dict[str, tuple[Artifact, ...]],
                   "_expired": dict[Hex, Artifact]},
    "_history": {"_entries": list[HistoryEntry]},
}
# Static configuration is reconstructed from GameConfig; additional fields
# must be deliberately classified when rules evolve.
MATCH_STATIC = {"board", "teams", "pace", "crew_balance", "fleet_balance", "structured_turns",
                "shared_vessels", "specializations_enabled", "artifacts_enabled",
                "discoveries_enabled", "tactics_enabled"}
COMPONENT_STATIC = {"tide": {"board", "enabled", "interval"},
                    "ocean": {"board", "enabled", "_coastal_sea"},
                    "marine": {"seed"}, "surge": {"enabled", "land_count"},
                    "_artifacts": set(), "_history": set()}


def require(test, detail="Invalid expedition data."):
    if not test:
        raise SaveError(detail)


def _canonical(value):
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _digest(value):
    return sha256(_canonical(value).encode("ascii")).hexdigest()


def _keys(raw, names):
    require(type(raw) is dict and raw.keys() == set(names), "Save fields do not match this format.")


def _encode(value, spec):
    origin, args = get_origin(spec), get_args(spec)
    if origin is UnionType:
        return None if value is None else _encode(value, next(t for t in args if t is not type(None)))
    if origin is dict:
        return [[_encode(k, args[0]), _encode(v, args[1])] for k, v in value.items()]
    if origin in (set, frozenset, list, tuple):
        if origin is tuple and args[-1] is not Ellipsis:
            return [_encode(v, t) for v, t in zip(value, args, strict=True)]
        items = [_encode(v, args[0]) for v in value]
        return sorted(items, key=_canonical) if origin in (set, frozenset) else items
    if isinstance(spec, type) and issubclass(spec, Enum):
        return value.name
    if is_dataclass(spec):
        return {f.name: _encode(getattr(value, f.name), _hints(spec)[f.name]) for f in fields(spec)}
    return value


@lru_cache(maxsize=None)
def _hints(spec):
    hints = get_type_hints(spec)
    if spec is SurgeOutcome:
        hints["submerged"] = tuple[Hex, ...]
    return hints


def _decode(raw, spec):
    origin, args = get_origin(spec), get_args(spec)
    if origin is UnionType:
        return None if raw is None else _decode(raw, next(t for t in args if t is not type(None)))
    if origin is dict:
        require(type(raw) is list)
        result = {}
        for row in raw:
            require(type(row) is list and len(row) == 2)
            key = _decode(row[0], args[0])
            require(key not in result, "Duplicate save key.")
            result[key] = _decode(row[1], args[1])
        return result
    if origin in (set, frozenset, list, tuple):
        require(type(raw) is list)
        if origin is tuple and args[-1] is not Ellipsis:
            require(len(raw) == len(args))
            return tuple(_decode(v, t) for v, t in zip(raw, args))
        result = origin(_decode(v, args[0]) for v in raw)
        require(len(result) == len(raw), "Duplicate save item.")
        return result
    if isinstance(spec, type) and issubclass(spec, Enum):
        require(type(raw) is str and raw in spec.__members__, "Unknown save enumeration.")
        return spec[raw]
    if is_dataclass(spec):
        _keys(raw, (f.name for f in fields(spec)))
        hints = _hints(spec)
        return spec(**{f.name: _decode(raw[f.name], hints[f.name]) for f in fields(spec)})
    require(spec in (str, bool, int) and type(raw) is spec, "Invalid save value type.")
    return raw


def _dump(obj, schema):
    return {name: _encode(getattr(obj, name), spec) for name, spec in schema.items()}


def _restore(obj, raw, schema):
    _keys(raw, schema)
    for name, spec in schema.items():
        setattr(obj, name, _decode(raw[name], spec))


def _board_signature(board):
    return _digest([[t.coord.q, t.coord.r, t.terrain.name, t.coastal_depth, t.stability, t.station_name]
                    for t in board.tiles.values()])


def _start(config, placements, signature):
    board = generate_board(config.seed)
    require(_board_signature(board) == signature, "Island generation is incompatible with this save.")
    kwargs = config.scene_kwargs()
    deployment = Deployment(board, config.players,
                            fleet_balance=kwargs["fleet_balance"] if kwargs["structured_turns"] else FLEET_BASELINE)
    require(len(placements) == len(deployment.crew), "Incomplete saved deployment.")
    for coord in placements:
        deployment.deploy(coord)
    deployment.lock()
    for key in ("seed", "players", "fleet_balance"):
        kwargs.pop(key)
    return deployment, Match(deployment, **kwargs)


def _coverage(match):
    require(set(vars(match)) == set(MATCH_FIELDS) | MATCH_STATIC | set(COMPONENTS) | {"_deck"},
            "Match state changed; the save format needs an update.")
    for name, schema in COMPONENTS.items():
        require(set(vars(getattr(match, name))) == set(schema) | COMPONENT_STATIC[name],
                f"Save format needs an update for {name}.")
    if match._deck is not None:
        require(set(vars(match._deck)) == {"_hidden"}, "Discovery format needs an update.")


def snapshot(config, deployment, match):
    """Capture a locked normal expedition, including private and terminal state."""
    require(isinstance(match, Match) and deployment.locked and deployment.complete,
            "Start an expedition before saving.")
    require(config.seed == match.board.seed and config.players == len(match.teams))
    require(deployment.board == match.board and deployment.teams == match.teams)
    k = config.scene_kwargs()
    structured, tide = k["structured_turns"], k["rising_tide"]
    require(match.structured_turns == structured and match.tide.enabled == tide and
            match.ocean.enabled == k["ocean_events"] and
            match.pace == (k["pace"] if structured else ALPHA8) and
            match.crew_balance == (k["crew_balance"] if structured else BASELINE) and
            match.fleet_balance == (k["fleet_balance"] if structured else FLEET_BASELINE) and
            match.shared_vessels == (structured and k["shared_vessels"]) and
            match.specializations_enabled == (structured and k["specializations"]) and
            match.artifacts_enabled == (structured and k["artifacts"]) and
            match.discoveries_enabled == (structured and tide and k["discoveries"]) and
            match.tactics_enabled == (structured and tide and k["discoveries"] and k["tactics"]) and
            match.surge.enabled == (structured and tide and k["catastrophe"]) and
            match.marine.enabled == (structured and tide and k["creatures"] and not match.last_surge),
            "Save configuration does not match the expedition.")
    _coverage(match)
    return {"config": _encode(config, GameConfig),
            "board": _board_signature(match.board),
            "placements": _encode(tuple(p.coord for p in deployment.placements), tuple[Hex, ...]),
            "match": _dump(match, MATCH_FIELDS),
            "components": {k: _dump(getattr(match, k), schema) for k, schema in COMPONENTS.items()},
            "deck": None if match._deck is None else _encode(match._deck._hidden, dict[Hex, Discovery])}


@dataclass(frozen=True)
class RestoredExpedition:
    config: GameConfig
    deployment: Deployment
    match: Match


def restore(raw):
    """Validate into a detached expedition; callers replace the scene only on success."""
    try:
        _keys(raw, ("config", "board", "placements", "match", "components", "deck"))
        config = _decode(raw["config"], GameConfig)
        placements = _decode(raw["placements"], tuple[Hex, ...])
        deployment, match = _start(config, placements, raw["board"])
        _coverage(match)
        initial = {s.crew.id: s.crew for s in match.crew.values()}
        initial_deck = {} if match._deck is None else dict(match._deck._hidden)
        threshold = match.surge._threshold
        _restore(match, raw["match"], MATCH_FIELDS)
        _keys(raw["components"], COMPONENTS)
        for name, schema in COMPONENTS.items():
            _restore(getattr(match, name), raw["components"][name], schema)
        if match._deck is None:
            require(raw["deck"] is None)
        else:
            match._deck._hidden = _decode(raw["deck"], dict[Hex, Discovery])
        _validate(match, initial, initial_deck, threshold)
        return RestoredExpedition(config, deployment, match)
    except SaveError:
        raise
    except (ValueError, TypeError, KeyError, IndexError, AttributeError, OverflowError, RecursionError) as exc:
        raise SaveError("Save contains invalid expedition data.") from exc


def _validate(m, initial, initial_deck, threshold):
    """Check semantic invariants before any loaded state reaches graphics."""
    board, tide = m.board, m.tide
    land = {t.coord for t in board.land}
    ids = set(initial)
    require(m._crew.keys() == initial.keys() and all(s.crew == initial[k] for k, s in m.crew.items()))
    require(1 <= m.round and 0 <= m._team_index < len(m.teams))
    require(0 <= m.points <= m.turn_budget and m.turn_budget in (m.pace.action_points, m.pace.action_points+1))
    require(m._phase is not TurnPhase.COMPLETE or m.finished)
    require(m.finished or any(not s.resolved and s.crew.team == m.active_team for s in m.crew.values()))
    require(tide._integrity.keys() == land and all(0 <= v <= board.tiles[h].stability for h,v in tide.integrity.items()))
    require(tide.flooded == {h for h,v in tide.integrity.items() if not v})
    require(tide.completed_rounds == m.round-1 and m.ocean._round == m.round and tide.level >= 0)
    require(m.ocean.current == m.ocean.event_for_round(m.round) and
            m.ocean.forecast == m.ocean.event_for_round(m.round+1))
    require(m.surge._threshold == threshold and (m.surge.final_round is None or 1 <= m.surge.final_round <= m.round+1))
    if m.last_surge:
        require(m.finished and not m.vessels and not m.marine.creatures and tide.flooded == land)
    require(set(m.marine._order) == set(CreatureKind) and len(m.marine._order) == len(CreatureKind) and m.marine.activations >= 0)
    require((m.marine.enabled and len(m.marine.creatures) == len(CreatureKind) and
             {c.kind for c in m.marine.creatures.values()} == set(CreatureKind)) or
            (not m.marine.enabled and not m.marine.creatures))
    require(all(c.id == k and tide.is_water(c.coord) and c.coord.distance(c.facing) == 1
                for k,c in m.marine.creatures.items()))
    require(all(v.id == k and tide.is_water(v.coord) and v.coord.distance(v.facing) == 1
                and 0 <= v.hull_strain <= MAX_HULL_STRAIN and len(m.passengers(k)) <= VESSEL_CAPACITY
                for k,v in m.vessels.items()))
    occupied = [v.coord for v in m.vessels.values()] + [c.coord for c in m.marine.creatures.values()]
    for s in m.crew.values():
        if s.land is not None:
            require(tide.is_land(s.land))
            occupied.append(s.land)
        elif s.water is not None:
            require(tide.is_water(s.water))
            occupied.append(s.water)
        elif s.vessel_id is not None:
            require(s.vessel_id in m.vessels)
        elif s.evacuated_at is not None:
            require(s.evacuated_at in board.tiles and board.tiles[s.evacuated_at].terrain is Terrain.STATION)
        else:
            require(s.lost_at in board.tiles)
    require(len(set(occupied)) == len(occupied), "Overlapping saved actors.")
    teams = set(m.teams)
    require(m._inventory.keys() == m._tactics.keys() == m._armed.keys() == m._surveyed.keys() == teams)
    require(all(v.keys() == set(EquipmentKind) and all(0 <= n <= MAX_STOCK for n in v.values()) for v in m._inventory.values()))
    require(all(v.keys() == set(TacticKind) and all(n >= 0 for n in v.values()) and sum(v.values()) <= HAND_LIMIT for v in m._tactics.values()))
    require(all(v <= set(DEFENSIVE_TACTICS) for v in m._armed.values()))
    require(all(getattr(m,k) <= ids for k in ("_jackets","_fins","_coastal_grace")))
    require(m._anchors | m._storm_kits <= set(m.vessels))
    require(m._route_target is None or m._route_target in ids)
    require(m._latest_flood is None or m._latest_flood in land)
    require(all(h in tide.flooded and n > 0 for h,n in m._wreckage.items()))
    require(m._pickups.keys() <= m._discoveries.keys() and
            all(card == m._discoveries[h].discovery for h,card in m._pickups.items()))
    require(all(h in tide.flooded and d.coord == h and d.discovery == initial_deck.get(h)
                for h,d in m._discoveries.items()))
    if m._deck:
        require(m._deck._hidden.keys() | m._discoveries.keys() == initial_deck.keys())
        require(not (m._deck._hidden.keys() & m._discoveries.keys()))
        require(all(initial_deck.get(h) == v for h,v in m._deck._hidden.items()))
    require(all(initial_deck.get(h) == card for survey in m._surveyed.values() for h,card in survey.items()))
    ledger = m._artifacts
    require(ledger._revealed <= ledger._sites.keys())
    require(all(h == s.artifact.origin and h in land and (s.floating == (h in tide.flooded))
                for h,s in ledger._sites.items()))
    require(ledger._cargo.keys() <= ids and ledger._deposited.keys() <= ids)
    require(all(len(c) <= m.artifact_capacity(cid) for cid,c in ledger._cargo.items()))
    expected = {s.artifact for s in generate_artifact_sites(board).values()} if m.artifacts_enabled else set()
    items = [s.artifact for s in ledger._sites.values()] + list(ledger._expired.values())
    items += [a for group in (ledger._cargo, ledger._deposited) for cargo in group.values() for a in cargo]
    require(len(items) == len(expected) and set(items) == expected, "Saved artifact ledger is inconsistent.")
    require(all(h == a.origin for h,a in ledger._expired.items()))
    require(bool(m.history) and all(e.sequence == i and 1 <= e.round <= m.round and
            (e.team is None or e.team in {t.name for t in m.teams}) and
            (e.coord is None or e.coord in board.tiles) for i,e in enumerate(m.history,1)))
    require(all(a.round <= b.round for a,b in zip(m.history,m.history[1:])))
    require(m._history_completed == m.finished)


@dataclass(frozen=True)
class SlotInfo:
    slot: str
    name: str = ""
    saved_at: str = ""
    seed: int = 0
    teams: int = 0
    round: int = 0
    phase: str = ""
    active_team: str = ""
    error: str = ""

    @property
    def occupied(self):
        return bool(self.name or self.error)


def validate_name(name):
    name = name.strip()
    require(1 <= len(name) <= 32 and all(c.isascii() and (c.isalnum() or c in " _-.'") for c in name),
            "Use 1-32 letters, digits, spaces, or - _ . ' for the name.")
    return name


def _unique_object(pairs):
    result = {}
    for key,value in pairs:
        require(key not in result, "Duplicate JSON key.")
        result[key] = value
    return result


class SaveStore:
    def __init__(self, directory=None):
        self.directory = Path(directory) if directory is not None else settings_path().parent / "saves"

    def path(self, slot):
        require(slot in SLOTS, "Unknown save slot.")
        return self.directory / (slot + ".json")

    def _read(self, slot):
        path = self.path(slot)
        try:
            with path.open("rb") as stream:
                data = stream.read(MAX_BYTES+1)
            require(len(data) <= MAX_BYTES, "Save exceeds the supported size.")
            envelope = json.loads(data, object_pairs_hook=_unique_object)
            _keys(envelope, ("format","schema_version","payload","sha256"))
            require(envelope["format"] == "Rising Waters" and type(envelope["schema_version"]) is int
                    and envelope["schema_version"] == SCHEMA, "Incompatible save format.")
            require(_digest(envelope["payload"]) == envelope["sha256"], "Save checksum failed.")
            payload = envelope["payload"]
            _keys(payload, ("name","saved_at","game_version","expedition"))
            require(type(payload["name"]) is str and validate_name(payload["name"]) == payload["name"])
            require(type(payload["saved_at"]) is str and type(payload["game_version"]) is str)
            datetime.fromisoformat(payload["saved_at"])
            return payload, restore(payload["expedition"])
        except FileNotFoundError:
            raise
        except SaveError:
            raise
        except (OSError, UnicodeError, ValueError, TypeError, RecursionError, OverflowError) as exc:
            raise SaveError("Could not read this save.") from exc

    def info(self, slot):
        try:
            p, restored = self._read(slot)
            m = restored.match
            return SlotInfo(slot,p["name"],p["saved_at"],m.board.seed,len(m.teams),m.round,m.phase.value,
                            m.active_team.name if m.active_team else "Complete")
        except FileNotFoundError:
            return SlotInfo(slot)
        except SaveError as exc:
            return SlotInfo(slot,error=str(exc))

    def load(self, slot):
        try:
            return self._read(slot)[1]
        except FileNotFoundError as exc:
            raise SaveError("This save slot is empty.") from exc

    def save(self, slot, name, config, deployment, match, *, overwrite=False):
        path = self.path(slot)
        name = validate_name(name)
        require(overwrite or not path.exists(), "Confirm before replacing this save.")
        captured = snapshot(config, deployment, match)
        # Refuse to create an unreadable snapshot, even if a rule invariant changes.
        restore(captured)
        payload = {"name":name, "saved_at":datetime.now(timezone.utc).isoformat(timespec="seconds"),
                   "game_version":VERSION, "expedition":captured}
        envelope = {"format":"Rising Waters","schema_version":SCHEMA,
                    "payload":payload,"sha256":_digest(payload)}
        data = (_canonical(envelope)+"\n").encode("ascii")
        require(len(data) <= MAX_BYTES, "Expedition history is too large to save.")
        temporary = None
        try:
            self.directory.mkdir(parents=True, exist_ok=True)
            with NamedTemporaryFile(mode="wb", dir=self.directory, prefix=".save-", suffix=".tmp", delete=False) as stream:
                temporary = Path(stream.name)
                stream.write(data)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, path)
        except OSError as exc:
            raise SaveError("Could not write the save. Previous save kept.") from exc
        finally:
            if temporary is not None:
                try:
                    temporary.unlink(missing_ok=True)
                except OSError:
                    pass
        return SlotInfo(slot,name,payload["saved_at"],match.board.seed,len(match.teams),
                        match.round,match.phase.value,match.active_team.name if match.active_team else "Complete")
