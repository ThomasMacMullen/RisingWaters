"""Modal expedition log with public event filters and page navigation."""
from textwrap import wrap

from ursina import Entity, Text, Button, camera, color, window

from game.history import EventCategory, HistoryBrowser


def rgb(*values):
    return color.rgb32(*values)


INK = rgb(235, 246, 241)
MUTED = rgb(164, 196, 201)
ACCENT = rgb(105, 219, 203)
GOLD = rgb(241, 199, 124)
PANEL = rgb(13, 32, 44)
ROW = rgb(23, 47, 59)
BUTTON = rgb(30, 65, 77)
HOVER = rgb(50, 102, 111)
DARK = rgb(10, 31, 42)

FILTERS = ((None, "All"), (EventCategory.TURN, "Turns"), (EventCategory.MOVEMENT, "Moves"),
           (EventCategory.TREASURE, "Treasure"), (EventCategory.RESCUE, "Rescue"),
           (EventCategory.HAZARD, "Hazards"), (EventCategory.SUPPORT, "Support"),
           (EventCategory.SURGE, "Surge"))
CATEGORY_COLORS = {
    EventCategory.TURN: ACCENT, EventCategory.MOVEMENT: INK,
    EventCategory.TREASURE: GOLD, EventCategory.RESCUE: rgb(165, 231, 164),
    EventCategory.HAZARD: rgb(250, 164, 117), EventCategory.SUPPORT: rgb(151, 203, 247),
    EventCategory.SURGE: rgb(255, 121, 130),
}


class HistoryPanel(Entity):
    def __init__(self, close, parent=None):
        super().__init__(parent=camera.ui if parent is None else parent, z=-.14, enabled=False)
        self.close = close
        self.shade = Entity(parent=self, model="quad", scale=(2, 1.1),
                            color=color.rgba32(4, 16, 25, 220), z=.08)
        Entity(parent=self, model="quad", scale=(1.35, .91), color=PANEL, z=.035)
        Entity(parent=self, model="quad", position=(0, .452, .025), scale=(1.35, .006), color=ACCENT)
        Text(parent=self, text="EXPEDITION LOG", position=(-.625, .411, -.01),
             scale=1.35, color=ACCENT)
        self.count = Text(parent=self, position=(.625, .404, -.01),
                          origin=(.5, 0), scale=.82, color=MUTED)
        Text(parent=self, text="Public events  |  Newest first", position=(-.625, .356, -.01),
             scale=.83, color=MUTED)
        self.category_buttons = {}
        for index, (category, label) in enumerate(FILTERS):
            self.category_buttons[category] = self._button(
                label, -.546+index*.156, .306, .145, lambda c=category: self.set_category(c), .042)
        self.newer_round = self._button("Newer", -.548, .239, .146, lambda: self.step_round(-1))
        self.round_button = self._button("All rounds", -.351, .239, .225, self.all_rounds)
        self.older_round = self._button("Older", -.154, .239, .146, lambda: self.step_round(1))
        self.team_button = self._button("Team: All", .214, .239, .49, self.cycle_team)
        self.rows = []
        for i in range(6):
            root = Entity(parent=self, y=.173-i*.088)
            Entity(parent=root, model="quad", position=(0, -.024, .025),
                   scale=(1.25, .081), color=ROW)
            header = Text(parent=root, position=(-.605, .007, -.01),
                          scale=.73, color=ACCENT)
            message = Text(parent=root, position=(-.605, -.020, -.01),
                           scale=.84, color=INK, line_height=1.02)
            self.rows.append((root, header, message))
        self.empty = Text(parent=self, text="No events match these filters.",
                          origin=(0, 0), y=.02, scale=1.03, color=MUTED, enabled=False)
        self.newer = self._button("Newer", -.487, -.382, .257, lambda: self.step_page(-1), .051)
        self.page_label = Text(parent=self, position=(-.238, -.382, -.01),
                               origin=(0, 0), scale=.82, color=MUTED)
        self.older = self._button("Older", .008, -.382, .217, lambda: self.step_page(1), .051)
        self.close_button = self._button("Back to game", .438, -.382, .36, close, .051)
        Text(parent=self, text="L / Esc: close    |    PgUp / PgDn or scroll: page    |    Click round label to clear round filter",
             position=(0, -.432, -.01), origin=(0, 0), scale=.72, color=MUTED)
        self.browser = None

    def _button(self, label, x, y, width, action, height=.041):
        return Button(parent=self, text=label, position=(x, y, -.025), scale=(width, height),
                      color=BUTTON, highlight_color=HOVER, pressed_color=HOVER,
                      text_color=INK, text_size=.83, radius=.06, on_click=action)

    def resize(self):
        self.scale = min(1, (window.aspect_ratio-.035)/1.35)
        self.shade.scale = (window.aspect_ratio/self.scale_x+.03, 1/self.scale_y+.03)

    def show(self, match):
        self.browser = HistoryBrowser(match.history)
        self.teams = (..., *(t.name for t in match.teams), None)
        self.refresh()
        self.resize()
        self.enabled = True

    def _paint(self, button, selected=False, disabled=False):
        button.disabled = disabled
        button.color = ACCENT if selected else (ROW if disabled else BUTTON)
        button.text_color = DARK if selected else (MUTED if disabled else INK)
        button.highlight_color = GOLD if selected else HOVER

    def refresh(self):
        b = self.browser
        self.count.text = f"{len(b.matching)} / {len(b.entries)} events"
        self.round_button.text = "All rounds" if b.round_number is None else f"Round {b.round_number}"
        self.team_button.text = ("Team: All" if b.team is ... else
                                 "Team: World events" if b.team is None else f"Team: {b.team}") + "  (cycle)"
        for category, button in self.category_buttons.items():
            self._paint(button, selected=category is b.category)
        self._paint(self.newer_round, disabled=b.round_number is None)
        self._paint(self.older_round, disabled=b.rounds.index(b.round_number)==len(b.rounds)-1)
        self._paint(self.newer, disabled=b.page==0)
        self._paint(self.older, disabled=b.page==b.page_count-1)
        self.page_label.text = f"{b.page+1} / {b.page_count}"
        self.empty.enabled = not b.visible
        for index, (root, header, message) in enumerate(self.rows):
            root.enabled = index < len(b.visible)
            if root.enabled:
                entry = b.visible[index]
                header.text = (f"#{entry.sequence:04}  |  R{entry.round}  |  {entry.team or 'World'}"
                               f"  |  {entry.phase.value}  |  {entry.category.value}")
                header.color = CATEGORY_COLORS[entry.category]
                message.text = "\n".join(wrap(entry.message, width=100))

    def set_category(self, category):
        self.browser.set_category(category)
        self.refresh()

    def step_round(self, direction):
        self.browser.step_round(direction)
        self.refresh()

    def all_rounds(self):
        self.browser.reset_round()
        self.refresh()

    def cycle_team(self):
        b = self.browser
        b.set_team(self.teams[(self.teams.index(b.team)+1) % len(self.teams)])
        self.refresh()

    def step_page(self, direction):
        self.browser.step_page(direction)
        self.refresh()
