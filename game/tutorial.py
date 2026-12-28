"""Deterministic, repeatable practice checkpoints using the live rule engine."""
from dataclasses import dataclass

from game.balance import STANDARD, TUNED, FLEET_TUNED
from game.board import Hex, generate_board
from game.catastrophe import SurgeStage
from game.deployment import Deployment
from game.maneuver import Match
from game.phases import TurnPhase

SEED = 6
SCOUT, BOAT = "T1-1", "V3"
START, SITE = Hex(5, -2), Hex(5, -1)
BOAT_HEX, SAIL_HEX, STATION = Hex(6, -1), Hex(7, -1), Hex(7, 0)


@dataclass(frozen=True)
class Step:
    id: str
    instruction: str
    key: str = ""
    target: Hex | None = None


@dataclass(frozen=True)
class Lesson:
    title: str
    steps: tuple[Step, ...]
    recap: str


LESSONS = (
    Lesson("Navigate the island", (
        Step("pan", "Hold W, A, S or D to pan the camera."),
        Step("orbit", "Hold an arrow key to rotate or tilt the view."),
        Step("zoom", "Scroll to zoom in or out.", "scroll up|scroll down"),
        Step("inspect", "Click any visible hex to inspect its terrain.", "click"),
    ), "The camera and tile inspector are your map tools."),
    Lesson("Deploy your crew", (
        Step("roles_open", "Press I to explore the four crew roles.", "i"),
        Step("roles_close", "Close the crew guide with I, Esc or its Back button.", "i|escape"),
        Step("deploy_select", "Choose an empty land hex for Coral Scout 1.", "click"),
        Step("deploy_one", "Press Space to deploy the selected Scout.", "space"),
        Step("deploy_fill", "Press F to fill the remaining crew positions.", "f"),
        Step("start_match", "Press Enter to lock deployment and start.", "enter"),
    ), "Each team has three Scouts and one of each specialist."),
    Lesson("Move and discover", (
        Step("select_scout", "Click the marked Coral Scout 1.", "click", START),
        Step("walk_site", "Click the marked neighboring hex. Watch AP and treasure.", "click", SITE),
    ), "Movement spends AP. Hidden treasure is revealed by exploration."),
    Lesson("Recover an artifact", (
        Step("select_scout", "Select the Scout on the revealed treasure site.", "click", SITE),
        Step("target_artifact", "Press J to target artifact recovery (1 AP).", "j"),
        Step("recover", "Click the marked artifact site to collect the Bronze Seal.", "click", SITE),
    ), "Carried treasure is unsecured until deposited or evacuated."),
    Lesson("Board and steer", (
        Step("select_scout", "Select the Coral Scout carrying the artifact.", "click", SITE),
        Step("board", "Click the marked adjacent boat to board it.", "click", BOAT_HEX),
        Step("select_helm", "Press Tab to switch from passenger to vessel.", "tab"),
        Step("sail", "Click the marked water hex beside the rescue station.", "click", SAIL_HEX),
    ), "Shared vessels carry crew. Select the helm to sail."),
    Lesson("Secure treasure and rescue", (
        Step("select_helm", "Select the marked boat next to the station.", "click", SAIL_HEX),
        Step("select_passenger", "Press Tab to select the passenger.", "tab"),
        Step("deposit_mode", "Press P to target a treasure deposit (1 AP).", "p"),
        Step("deposit", "Click the marked station to secure the cargo.", "click", STATION),
        Step("evacuate", "The Scout stays aboard. Click the station again to rescue them.", "click", STATION),
    ), "Deposits bank treasure; evacuation also scores the crew."),
    Lesson("Coastal and marine hazards", (
        Step("coast_select", "Select the marked exposed coastal hex.", "click"),
        Step("coast_confirm", "Press Enter to apply coastal stress.", "enter"),
        Step("marine_preview", "Press M to preview the upcoming creature's range.", "m"),
        Step("marine_resolve", "Press Enter to resolve ocean activity and pass the turn.", "enter"),
    ), "Coasts collapse and creatures act on scheduled ocean phases."),
    Lesson("The Great Surge", (
        Step("surge", "This is the final ocean phase. Press Enter to resolve the surge.", "enter"),
        Step("review", "Review the final scores, then close the scorecard.", "o|escape"),
    ), "Only secured artifacts and rescued crew score. Training complete!"),
)


@dataclass(frozen=True)
class Checkpoint:
    deployment: Deployment
    match: Match | None = None
    collapse_target: Hex | None = None


def _deploy(board):
    d = Deployment(board, 2, fleet_balance=FLEET_TUNED)
    d.deploy(START)
    # Keep the practice site unexplored, even by the Researcher's nearby survey.
    for tile in sorted(board.land, key=lambda t: (-t.elevation, t.coord)):
        if d.complete:
            break
        if tile.coord.distance(SITE) > 1 and d.valid_target(tile.coord):
            d.deploy(tile.coord)
    d.lock()
    return d


def _finish_turn(match):
    """Only legitimate phase transitions and eligible collapse choices."""
    if match.phase is TurnPhase.PREPARATION:
        match.advance_phase()
    if match.phase is TurnPhase.MANEUVER:
        match.advance_phase()
    if match.phase is TurnPhase.COASTAL_COLLAPSE:
        if match.collapse_targets:
            match.collapse(min(match.collapse_targets,
                               key=lambda h: (match.crew_at(h) is not None,
                                              match.tide.integrity[h], h)))
        else:
            match.advance_phase()
    if match.phase is TurnPhase.OCEAN_ACTIVITY:
        match.end_turn()


def build_checkpoint(index, board=None):
    if not 0 <= index < len(LESSONS):
        raise ValueError("Unknown tutorial lesson")
    board = generate_board(SEED) if board is None else board
    if board.seed != SEED:
        raise ValueError("Tutorial requires the practice island")
    if index < 2:
        return Checkpoint(Deployment(board, 2, fleet_balance=FLEET_TUNED))
    d = _deploy(board)
    m = Match(d, rising_tide=index >= 6, ocean_events=index == 6,
              creatures=index == 6, pace=STANDARD, crew_balance=TUNED)
    m.advance_phase()
    if index in (3, 4, 5, 7):
        m.perform(SCOUT, SITE)
    if index in (4, 5, 7):
        m.recover_artifact(SCOUT, SITE)
    if index in (5, 7):
        m.perform(SCOUT, BOAT_HEX)
        m.perform(BOAT, SAIL_HEX)
        # Return to Coral with a full budget; crew and cargo remain aboard.
        _finish_turn(m)
        _finish_turn(m)
        m.advance_phase()
    if index == 6:
        m.advance_phase()
        h = min(m.collapse_targets, key=lambda h: (m.crew_at(h) is not None,
                                                   m.tide.integrity[h], h))
        return Checkpoint(d, m, h)
    if index == 7:
        m.deposit_artifacts(SCOUT, STATION)
        m.perform(SCOUT, STATION)
        # Age the practice expedition via normal turns to the last ocean phase.
        # Weather/creatures off here to isolate the catastrophe lesson.
        for _ in range(200):
            if m.finished:
                break
            if m.phase is TurnPhase.PREPARATION:
                m.advance_phase()
            elif m.phase is TurnPhase.MANEUVER:
                m.advance_phase()
            elif m.phase is TurnPhase.COASTAL_COLLAPSE:
                if m.collapse_targets:
                    m.collapse(min(m.collapse_targets, key=lambda h: (
                        m.crew_at(h) is not None, m.tide.integrity[h], h)))
                else:
                    m.advance_phase()
            elif m.phase is TurnPhase.OCEAN_ACTIVITY:
                unresolved = [t for t in m.teams if any(
                    not c.resolved and c.crew.team == t for c in m.crew.values())]
                if m.surge_stage is SurgeStage.FINAL_ROUND and m.active_team == unresolved[-1]:
                    return Checkpoint(d, m)
                m.end_turn()
        raise RuntimeError("Practice expedition failed to reach the final ocean phase")
    return Checkpoint(d, m)


class TutorialSession:
    """Progress is local to this tutorial, never the menu or regular match."""
    def __init__(self):
        self.lesson_index = 0
        self.step_index = 0

    @property
    def lesson(self):
        return LESSONS[self.lesson_index]

    @property
    def step(self):
        return None if self.complete else self.lesson.steps[self.step_index]

    @property
    def complete(self):
        return self.step_index == len(self.lesson.steps)

    @property
    def finished(self):
        return self.complete and self.lesson_index == len(LESSONS) - 1

    def advance(self):
        if not self.complete:
            self.step_index += 1

    def retry(self):
        self.step_index = 0

    def next_lesson(self):
        if not self.complete or self.finished:
            return False
        self.lesson_index += 1
        self.step_index = 0
        return True
