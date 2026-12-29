"""Append-only public expedition history, independent of the desktop view.

Entries use game rounds and sequence numbers rather than wall-clock times.
Store public facts only; never expose hidden sites, private hands or surveys.
"""
from dataclasses import dataclass
from enum import Enum

from game.board import Hex
from game.phases import TurnPhase


class EventCategory(Enum):
    TURN = "Turn"
    MOVEMENT = "Movement"
    TREASURE = "Treasure"
    RESCUE = "Rescue"
    HAZARD = "Hazards"
    SUPPORT = "Support"
    SURGE = "Surge"


@dataclass(frozen=True)
class HistoryEntry:
    sequence: int
    round: int
    phase: TurnPhase
    category: EventCategory
    team: str | None
    message: str
    actor_id: str | None = None
    coord: Hex | None = None


def filter_history(entries, category=None, round_number=None):
    """Return matching events in original chronological order."""
    return tuple(e for e in entries
                 if (category is None or e.category is category)
                 and (round_number is None or e.round == round_number))


class EventHistory:
    def __init__(self):
        self._entries: list[HistoryEntry] = []

    @property
    def entries(self):
        return tuple(self._entries)

    def record(self, round_number, phase, category, team, message, *, actor_id=None, coord=None):
        entry = HistoryEntry(len(self._entries)+1, round_number, phase, category,
                             team, message, actor_id, coord)
        self._entries.append(entry)
        return entry


class HistoryBrowser:
    """A read-only, newest-first paged view of a history snapshot."""
    def __init__(self, entries, page_size=6):
        if page_size < 1:
            raise ValueError("Page size must be positive.")
        self.entries = tuple(entries)
        self.page_size = page_size
        self.category = None
        self.round_number = None
        self.team = ...  # Ellipsis means all; None means world events.
        self.page = 0

    @property
    def rounds(self):
        return (None, *sorted({e.round for e in self.entries}, reverse=True))

    @property
    def matching(self):
        return tuple(e for e in reversed(filter_history(self.entries, self.category, self.round_number))
                     if self.team is ... or self.team == e.team)

    @property
    def page_count(self):
        return max(1, (len(self.matching)+self.page_size-1)//self.page_size)

    @property
    def visible(self):
        start = self.page*self.page_size
        return self.matching[start:start+self.page_size]

    def set_category(self, category):
        self.category, self.page = category, 0

    def set_team(self, team):
        self.team, self.page = team, 0

    def step_round(self, direction):
        index = self.rounds.index(self.round_number)+direction
        self.round_number = self.rounds[max(0, min(len(self.rounds)-1, index))]
        self.page = 0

    def reset_round(self):
        self.round_number, self.page = None, 0

    def step_page(self, direction):
        self.page = max(0, min(self.page_count-1, self.page+direction))
