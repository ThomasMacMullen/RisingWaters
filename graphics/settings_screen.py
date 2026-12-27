"""Settings page presentation and a transactional draft.

All values are edited in a draft; only Save Changes writes persistent settings.
The title menu owns the page lifecycle and the application owns the committed
preferences. This module contains no rules or match state.
"""
from dataclasses import replace
from random import SystemRandom
from ursina import InputField

from game.preferences import Preferences, RESOLUTIONS, CAMERA_MIN, CAMERA_MAX, CAMERA_STEP, VOLUME_STEP
from graphics.main_menu import DARK, FIELD, CREAM, HOVER, GOLD, MUTED, TEAL


class SettingsScreen:
    def __init__(self, menu, preferences, save, warning=""):
        self.menu = menu
        self.draft = preferences
        self.save = save
        self.warning = warning
        self.tab = "display"
        self.seed_text = str(preferences.seed)

    def show(self, tab=None):
        m = self.menu
        # Preserve the seed field's raw value while switching tabs. Invalid
        # input is handled on Save Changes rather than being silently ignored.
        if m.screen == "settings" and m.seed_field is not None:
            self.seed_text = m.seed_field.text
        if tab is not None:
            self.tab = tab
        m._page("settings")
        m._frame("Settings", "Edit preferences, then choose Save Changes. Settings are stored locally.")
        self.choices = {}
        self.values = {}
        self.tabs = {}
        for i, (key, label) in enumerate((("display", "Display & Camera"), ("game", "Game Defaults"), ("audio", "Audio"))):
            button = m._button(label, -.4+i*.4, .267, .38, lambda k=key: self.show(k), height=.052, size=.91)
            self.tabs[key] = button
            self._paint(button, key == self.tab)
        if self.tab == "display":
            self._choice("fullscreen", "Display mode", .166, [(False,"Windowed"),(True,"Fullscreen")])
            self._choice("resolution", "Window size", .088, [(r,r.replace("x"," x ")) for r in RESOLUTIONS])
            self._stepper("camera_speed", "Pan / orbit speed", .003, CAMERA_MIN, CAMERA_MAX, CAMERA_STEP)
            self._stepper("zoom_speed", "Zoom speed", -.075, CAMERA_MIN, CAMERA_MAX, CAMERA_STEP)
            m._text("Window size is used in windowed mode. Fullscreen fills the monitor.\nDisplay changes take effect next launch; camera speed takes effect next expedition.",
                    -.60, -.180, .79, MUTED)
        elif self.tab == "game":
            self._choice("players", "Default teams", .184, [(2,"2"),(3,"3"),(4,"4")], height=.046)
            m._text("Default seed", -.60, .125, .94)
            m.seed_field = InputField(parent=m.page, default_value=self.seed_text,
                                      position=(.035,.125,-.035), scale=(.48,.046),
                                      color=FIELD, text_color=CREAM, character_limit=20)
            self.random_button = m._button("Random", .435, .125, .25, self._random_seed, height=.046, size=.85)
            self._choice("pace", "Pace", .066, [("standard","Standard"),("alpha8","Alpha 8")], height=.046)
            self._choice("crew_balance", "Crew balance", .007, [("tuned","Tuned"),("beta1","Original")], height=.046)
            self._choice("fleet_balance", "Fleet balance", -.052, [("tuned","Rescue fleet"),("beta1","Original")], height=.046)
            self._choice("calm", "Scenario", -.111, [(False,"Full hazards"),(True,"Calm practice")], height=.046)
            self._choice("auto_deploy", "Deployment", -.170, [(False,"Manual"),(True,"Auto-fill")], height=.046)
            m._text("Defaults initialize New Game; per-match choices remain independent.", -.60, -.224, .78, MUTED)
        else:
            m._text("Audio preferences", -.60, .174, 1.13, TEAL)
            self._stepper("music_volume", "Music volume", .091, 0, 100, VOLUME_STEP)
            self._stepper("sfx_volume", "Sound effects volume", .007, 0, 100, VOLUME_STEP)
            m._text("Volume controls are stored now. Music and sound effects\nwill be introduced in a later update; no audio is played in Alpha 2.",
                    -.60, -.147, .88, MUTED)
        self.message = m._text(self.warning, -.60, -.283, .80, GOLD)
        self.cancel_button = m._button("Cancel", -.46, -.375, .27, m.show_home, height=.060)
        self.restore_button = m._button("Restore Defaults", -.105, -.375, .39, self.restore, height=.060)
        self.save_button = m._button("Save Changes", .38, -.375, .38, self.commit, primary=True, height=.060)
        self._refresh()

    @staticmethod
    def _paint(button, selected):
        button.color = TEAL if selected else FIELD
        button.text_color = DARK if selected else CREAM
        button.highlight_text_color = DARK if selected else CREAM
        button.highlight_color = GOLD if selected else HOVER

    def _choice(self, name, label, y, options, height=.052):
        m = self.menu
        m._text(label, -.60, y, .94)
        for i, (value, title) in enumerate(options):
            width = .78/len(options)-.012
            x = -.205 + .78/len(options)*(i+.5)
            button = m._button(title, x, y, width, lambda n=name,v=value: self._set(n,v),
                               height=height, size=.84 if len(options) == 4 else .89)
            self.choices[name,value] = button

    def _stepper(self, name, label, y, low, high, step):
        m = self.menu
        m._text(label, -.60, y, .94)
        minus = m._button("-", -.125, y, .13, lambda: self._set(name,max(low,getattr(self.draft,name)-step)), height=.052)
        plus = m._button("+", .495, y, .13, lambda: self._set(name,min(high,getattr(self.draft,name)+step)), height=.052)
        m._rect(.185, y, .45, .052, FIELD, .06)
        value = m._text("", .185, y, 1.02, CREAM, centered=True)
        self.values[name] = (value, minus, plus, low, high)

    def _set(self, name, value):
        self.draft = replace(self.draft, **{name:value})
        self.warning = ""
        self._refresh()

    def _refresh(self):
        for (name,value), button in self.choices.items():
            self._paint(button, getattr(self.draft,name)==value)
        for name,(label,minus,plus,low,high) in self.values.items():
            n = getattr(self.draft,name)
            label.text = f"{n}%"
            minus.disabled = n <= low
            plus.disabled = n >= high
        if hasattr(self,"message"):
            self.message.text = self.warning

    def _random_seed(self):
        self.menu.seed_field.text = str(SystemRandom().randrange(1_000_000_000))
        self.seed_text = self.menu.seed_field.text

    def restore(self):
        self.draft = Preferences()
        self.seed_text = str(self.draft.seed)
        # Do not let show() capture the pre-restore value from the old input.
        if self.menu.seed_field is not None:
            self.menu.seed_field.text = self.seed_text
        self.warning = "Factory defaults restored in the draft. Save to keep them."
        self.show()

    def commit(self):
        if self.menu.seed_field is not None:
            self.seed_text = self.menu.seed_field.text
        try:
            self.draft = self.draft.with_seed_text(self.seed_text)
        except ValueError as exc:
            self.warning = str(exc)
            self.show("game")
            return
        try:
            self.save(self.draft)
        except (OSError, ValueError):
            self.warning = "Could not save settings. Check file permissions and try again."
            self._refresh()
            return
        # save() commits preferences; leaving this page disposes of draft entities.
        self.menu.show_home()
