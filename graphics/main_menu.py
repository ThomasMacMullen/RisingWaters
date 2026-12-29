"""Original title screen, expedition setup and controls for Rising Waters."""
from dataclasses import replace
from random import SystemRandom
from math import cos, sin, pi, sqrt

from ursina import Entity, Text, Button, InputField, Mesh, camera, color, window, destroy
from game import VERSION
from game.board import generate_board, Terrain
from game.savegame import SaveError, RECOVERY, validate_name


def rgb(*values):
    return color.rgb32(*values)


PANEL = rgb(15, 40, 53)
FIELD = rgb(24, 55, 68)
HOVER = rgb(40, 91, 104)
CREAM = rgb(239, 246, 240)
MUTED = rgb(164, 196, 201)
TEAL = rgb(105, 219, 203)
GOLD = rgb(241, 199, 124)
DARK = rgb(11, 35, 46)


class MainMenu(Entity):
    def __init__(self, config, launch, quit_game, discard, resume, *, settings, tutorial, save_slots, save_game, load_game, warning=''):
        super().__init__(parent=camera.ui, name="main_menu")
        self.config = config
        self.launch = launch
        self.quit_game = quit_game
        self.discard = discard
        self.resume = resume
        self.settings = settings
        self.tutorial = tutorial
        self.save_slots = save_slots
        self.save_game = save_game
        self.load_game = load_game
        self.save_name_field = None
        self.save_mode = None
        self.selected_slot = None
        self.overwrite_pending = None
        self.warning = warning
        self.recovery_warning = ""
        self.page = None
        self.seed_field = None
        self.screen = None
        self.backdrop = Entity(parent=self, model="quad", scale=(50, 50), z=.5,
                               color=rgb(9, 32, 47))
        self.show_home()

    def _page(self, name):
        if self.save_name_field is not None:
            self.save_name_field.active = False
            self.save_name_field = None
        if self.seed_field is not None:
            self.seed_field.active = False
            self.seed_field = None
        if self.page is not None:
            destroy(self.page)
        self.screen = name
        self.page = Entity(parent=self, name=name)
        self.update()

    def update(self):
        if self.page is not None:
            self.page.scale = min(1, window.aspect_ratio / 1.44)

    def _rect(self, x, y, w, h, shade, z=.12):
        return Entity(parent=self.page, model="quad", position=(x, y, z),
                      scale=(w, h), color=shade)

    def _text(self, value, x, y, size=1, shade=CREAM, centered=False):
        return Text(parent=self.page, text=value, x=x, y=y, z=-.04,
                    scale=size, color=shade, origin=(0, 0) if centered else (-.5, 0))

    def _fit_text(self, value, x, y, width, size=1, shade=CREAM):
        # Text.width measures font glyphs rather than assuming fixed-width
        # characters. Truncate the display only; names and seeds stay intact.
        item = self._text(value, x, y, size, shade)
        if item.width * size > width:
            while len(value) > 1 and item.width * size > width:
                value = value[:-1]
                item.text = value.rstrip() + "..."
        return item

    def _button(self, label, x, y, width, action, *, height=.064, primary=False, size=1.0):
        button = Button(parent=self.page, text=label, position=(x, y, -.025),
                        scale=(width, height), color=TEAL if primary else FIELD,
                        highlight_color=GOLD if primary else HOVER, pressed_color=HOVER,
                        text_color=DARK if primary else CREAM, text_size=size, radius=.09)
        button.on_click = action
        return button

    def _frame(self, title, subheading=None):
        self._rect(0, 0, 1.34, .91, PANEL, .2)
        self._rect(0, .448, 1.34, .006, TEAL)
        self._text(title, -.60, .392, 1.65)
        if subheading:
            self._text(subheading, -.60, .333, .86, MUTED)
        self._text(f"v{VERSION}", .565, .392, .75, MUTED, centered=True)

    def _island_art(self):
        # A small stylized hex chart, built from our own procedural terrain.
        # This is decorative and not a preview of the selected game seed.
        palette = {
            Terrain.SEA: rgb(18, 67, 86), Terrain.LOWLAND: rgb(219, 181, 113),
            Terrain.GRASSLAND: rgb(107, 154, 94), Terrain.HIGHLAND: rgb(51, 111, 92),
            Terrain.PEAK: rgb(178, 194, 188), Terrain.STATION: TEAL,
        }
        vertices, faces, colors = [], [], []
        board = generate_board(2026)
        for tile in board.tiles.values():
            q, r = tile.coord.q, tile.coord.r
            if max(abs(q), abs(r), abs(q+r)) > 5:
                continue
            x = -.34+.034*sqrt(3)*(q+r/2)
            y = .015+.034*1.5*r
            offset = len(vertices)
            vertices.extend((x+.0315*cos(pi/3*i+pi/6), y+.0315*sin(pi/3*i+pi/6), 0)
                            for i in range(6))
            faces.extend((offset, offset+i, offset+i+1) for i in range(1, 5))
            colors.extend([palette[tile.terrain]]*6)
        Entity(parent=self.page, model=Mesh(vertices=vertices, triangles=faces, colors=colors),
               z=.015, double_sided=True)
        self._text("EXPEDITION STRATEGY", -.34, -.298, .80, TEAL, centered=True)

    def show_home(self):
        if self.screen == 'setup' and self.seed_field is not None:
            try:
                self.config = self.config.with_seed_text(self.seed_field.text)
            except ValueError:
                pass  # Back discards invalid input, not the last valid seed.
        self._page("home")
        self._rect(0, 0, 1.34, .81, PANEL, .2)
        self._rect(0, .402, 1.34, .006, TEAL)
        self._island_art()
        self._rect(0, 0, .003, .66, rgb(38, 78, 91))
        self._text("RISING", .325, .269, 2.65, CREAM, centered=True)
        self._text("WATERS", .325, .181, 2.65, TEAL, centered=True)
        self._text("Evacuate. Recover. Survive.", .325, .088, .91, MUTED, centered=True)
        self.new_game_button = self._button("New Game", .325, .023, .50, self.show_setup, primary=True, height=.045)
        self.load_button = self._button("Load Game", .325, -.032, .50, lambda: self.show_saves("load"), height=.045)
        self.tutorial_button = self._button("Tutorial", .325, -.087, .50, self.tutorial, height=.045)
        self.settings_button = self._button("Settings", .325, -.142, .50, self.settings, height=.045)
        self.controls_button = self._button("Controls & Help", .325, -.197, .50, self.show_help, height=.045)
        self.quit_button = self._button("Quit", .325, -.252, .50, self.quit_game, height=.045)
        self._text(f"v{VERSION}  |  Local 2-4 players", .325, -.338, .77, MUTED, centered=True)
        if self.warning:
            self._text(self.warning, 0, -.452, .79, GOLD, centered=True)

    def _choice(self, name, label, y, choices):
        self._text(label, -.60, y, 1.0, CREAM)
        width = .78 / len(choices) - .012
        for i, (value, title) in enumerate(choices):
            x = -.205 + (.78 / len(choices)) * (i+.5)
            button = self._button(title, x, y, width,
                                  lambda name=name, value=value: self._select(name, value),
                                  height=.052, size=.89)
            self.choices[name, value] = button
        self._paint_choices()

    def _paint_choices(self):
        for (name, value), button in self.choices.items():
            selected = getattr(self.config, name) == value
            button.color = TEAL if selected else FIELD
            button.text_color = DARK if selected else CREAM
            button.highlight_text_color = DARK if selected else CREAM
            button.highlight_color = GOLD if selected else HOVER

    def _select(self, name, value):
        self.config = replace(self.config, **{name: value})
        self._paint_choices()

    def show_setup(self):
        self._page("setup")
        self._frame("New expedition", "Choose a local match and island configuration.")
        self.choices = {}
        self._choice("players", "Expedition teams", .257, [(2, "2"), (3, "3"), (4, "4")])
        self._text("Island seed", -.60, .184)
        self.seed_field = InputField(parent=self.page, default_value=str(self.config.seed),
                                     position=(.035, .184, -.035), scale=(.48,.052),
                                     color=FIELD, text_color=CREAM, character_limit=20)
        self.random_button = self._button("Random", .435, .184, .25, self.randomize_seed,
                                          height=.052, size=.89)
        self._choice("pace", "Pace", .111, [("standard", "Standard"), ("alpha8", "Alpha 8")])
        self._choice("crew_balance", "Crew balance", .038, [("tuned", "Tuned"), ("beta1", "Original")])
        self._choice("fleet_balance", "Fleet balance", -.035, [("tuned", "Rescue fleet"), ("beta1", "Original")])
        self._choice("calm", "Scenario", -.108, [(False, "Full hazards"), (True, "Calm practice")])
        self._choice("auto_deploy", "Deployment", -.181, [(False, "Manual"), (True, "Auto-fill")])
        message = ("Custom command-line rules are active." if self.config.custom_rules else
                   "Standard + Tuned + Rescue fleet match v0.3.")
        self.config_hint = self._text(message, -.60, -.246, .80, MUTED)
        self.error = self._text("", -.60, -.291, .84, GOLD)
        self.back_button = self._button("Back", -.435, -.375, .32, self.show_home)
        self.start_button = self._button("Begin Setup", .265, -.375, .64, self.begin, primary=True)

    def randomize_seed(self):
        self.seed_field.text = str(SystemRandom().randrange(1_000_000_000))
        self.error.text = ""

    def begin(self):
        try:
            self.config = self.config.with_seed_text(self.seed_field.text)
        except ValueError as exc:
            self.error.text = str(exc)
            return
        self.seed_field.active = False
        self.launch(self.config)

    def show_help(self):
        self._page("help")
        self._frame("Controls & Help", "Shared-screen play. Each expedition takes turns at the same computer.")
        self._text("DEPLOY & NAVIGATE", -.60, .252, 1.1, TEAL)
        self._text("Click a hex\nSpace\nF\nBackspace\nEnter\nWASD\nArrow keys\nScroll / Home\nR / N / 2-4", -.60, .060, .84, TEAL)
        self._text("Inspect / select / move\nDeploy selected crew\nAuto-fill remaining crew\nUndo placement\nStart / advance phase\nPan camera\nOrbit / tilt\nZoom / reset camera\nRestart / seed / teams", -.407, .060, .84)
        self._text("EXPEDITION ACTIONS", .035, .252, 1.1, TEAL)
        self._text("Tab\nI\nK\nJ / P\nG / H\nT/O/L\nV / M\nB / C\n5-9", .035, .060, .84, TEAL)
        self._text("Cycle boat / passengers\nCrew roles and specialties\nUse role specialty\nRecover / deposit treasure\nRecover supplies / repair\nNotes / scores / log\nForecast / creature range\nEnter water / cancel targeting\nUse selected equipment", .145, .060, .84)
        self._rect(0, -.116, 1.20, .003, rgb(40, 77, 90))
        self._text("Turn order", -.60, -.163, 1.08, TEAL)
        self._text("Preparation  >  Maneuver  >  Coastal Collapse  >  Ocean Activity", -.60, -.212, .88)
        self._text("Deliver artifacts and rescue crew before the Great Surge.\nF5 saves; Esc closes panels or opens the pause menu.",
                   -.60, -.284, .84, MUTED)
        self.back_button = self._button("Back", -.435, -.376, .32, self.show_home)

    def show_confirmation(self, *, tutorial=False, can_save=False):
        self._page("confirm")
        self.pause_save_button = None
        self._rect(0, 0, 1.13, .47, PANEL, .2)
        self._rect(0, .231, 1.13, .006, GOLD)
        self._text("Leave the tutorial?" if tutorial else "Expedition paused", 0, .143, 1.65, CREAM, centered=True)
        self._text("Tutorial progress will be discarded." if tutorial else "Return to the menu or continue playing.", 0, .065, 1.03, MUTED, centered=True)
        self._text("Continue to keep your current lesson." if tutorial else
                   (self.recovery_warning or "Recovery autosave is separate from named saves.") if can_save else
                   "Deployment is not saved until the expedition starts.", 0, .009, .88,
                   GOLD if can_save and self.recovery_warning else MUTED, centered=True)
        if can_save:
            self.cancel_button = self._button("Continue Playing", -.295, -.077, .49, self.resume, primary=True, height=.052)
            self.pause_save_button = self._button("Save Game", .295, -.077, .49, lambda: self.show_saves("save"), height=.052)
            self.confirm_button = self._button("Return to Menu", 0, -.157, .49, self.discard, height=.052)
        else:
            self.cancel_button = self._button("Continue Playing", -.266, -.129, .47, self.resume, primary=True)
            self.confirm_button = self._button("Return to Menu", .266, -.129, .47, self.discard)

    def show_saves(self, mode, *, selected=None, status="", name=None, infos=None):
        self._page("saves")
        self.save_mode = mode
        self.selected_slot = selected
        self.overwrite_pending = None
        self._frame("Save expedition" if mode == "save" else "Load expedition",
                    "Choose a named slot." if mode == "save" else "Choose a named expedition or recovery autosave.")
        self.save_infos = {info.slot:info for info in (self.save_slots() if infos is None else infos)
                           if mode == "load" or info.slot != RECOVERY}
        self.slot_buttons = {}
        for i, info in enumerate(self.save_infos.values()):
            y = .254 - i*.084
            label = "Recovery" if info.slot == RECOVERY else "Slot " + info.slot[-1]
            selected_here = selected == info.slot
            button = self._button(label, -.51, y, .19,
                                  lambda slot=info.slot: self.select_save_slot(slot),
                                  height=.063, primary=selected_here, size=.86)
            self.slot_buttons[info.slot] = button
            self._rect(.15, y, .95, .073, FIELD if not selected_here else HOVER, .08)
            if info.error:
                self._text("Unavailable save", -.305, y+.016, .87, GOLD)
                self._fit_text(info.error, -.305, y-.016, .91, .68, MUTED)
            elif not info.occupied:
                self._text("Empty slot", -.305, y, .87, MUTED)
            else:
                self._fit_text(info.name, -.305, y+.017, .68, .91, CREAM)
                details = f"R{info.round} | {info.active_team} | {info.phase} | {info.teams} teams | seed {info.seed}"
                self._fit_text(details, -.305, y-.014, .91, .68, MUTED)
                # Localized wall-clock interpretation is not required for a
                # fixed UTC timestamp; show compact recorded UTC date/time.
                self._text(info.saved_at[:16].replace("T"," ")+" UTC", .515, y+.018, .62, MUTED, centered=True)
        if mode == "save":
            self._text("Name", -.60, -.142, .86, TEAL)
            info = self.save_infos.get(selected)
            default = name if name is not None else (info.name if info and info.name else f"Expedition {self.config.seed}"[:32])
            self.save_name_field = InputField(parent=self.page, default_value=default,
                                              position=(.125,-.142,-.04),scale=(.93,.048),
                                              color=FIELD,text_color=CREAM,character_limit=32)
            self._text(self.recovery_warning or "Recovery is updated automatically after committed actions.",
                       -.60, -.208, .76, GOLD if self.recovery_warning else MUTED)
        else:
            self._text("Save files are local to this computer.", -.60, -.208, .76, MUTED)
        self.save_status = self._text(status, -.60, -.287, .81, GOLD)
        self.back_button = self._button("Back", -.435, -.376, .32, self.back_from_saves)
        self.save_action = self._button("Save Game" if mode == "save" else "Load Game",
                                        .265, -.376, .64, self.commit_save_choice, primary=True)
        usable = selected in self.save_infos and (mode == "save" or
                 (self.save_infos[selected].occupied and not self.save_infos[selected].error))
        self.save_action.disabled = not usable
        if not usable:
            self.save_action.color = FIELD
            self.save_action.text_color = MUTED

    def select_save_slot(self, slot):
        if slot == self.selected_slot:
            return
        # The catalog was validated when opened. Reuse only for navigation;
        # actual load always reads and validates the file again.
        name = None
        if self.save_mode == "save" and self.selected_slot is None:
            typed = self.save_name_field.text
            if typed != f"Expedition {self.config.seed}"[:32]:
                name = typed
        self.show_saves(self.save_mode, selected=slot, name=name, infos=tuple(self.save_infos.values()))

    def commit_save_choice(self):
        slot = self.selected_slot
        info = self.save_infos.get(slot)
        if info is None:
            return
        try:
            if self.save_mode == "load":
                if info.error or not info.occupied:
                    return
                self.load_game(slot)
                return
            name = validate_name(self.save_name_field.text)
            pending = (slot,name)
            if info.occupied and self.overwrite_pending != pending:
                self.overwrite_pending = pending
                self.save_status.text = "Press Replace Save to confirm overwriting this slot."
                self.save_action.text = "Replace Save"
                return
            self.save_game(slot,name,overwrite=self.overwrite_pending == pending)
            self.show_saves("save",selected=slot,status="Expedition saved. Back returns to the pause menu.",name=name)
        except SaveError as exc:
            # Refresh changed/corrupted files and reset overwrite consent.
            name = self.save_name_field.text if self.save_mode == "save" else None
            self.show_saves(self.save_mode, selected=slot, status=str(exc), name=name)

    def back_from_saves(self):
        if self.save_mode == "save":
            self.show_confirmation(can_save=True)
        else:
            self.show_home()

    def input(self, key):
        if key != "escape":
            return
        if self.screen == "confirm":
            self.resume()
            return True  # Consume Esc so the resumed board cannot reopen the dialog.
        if self.screen == "saves":
            self.back_from_saves()
            return True
        if self.screen in ("setup", "help", "settings"):
            self.show_home()
            return True

    def hide(self):
        if self.save_name_field is not None:
            self.save_name_field.active = False
        if self.seed_field is not None:
            self.seed_field.active = False
        self.enabled = False
