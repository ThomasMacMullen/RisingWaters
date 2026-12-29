"""Application-level screen and match ownership; gameplay stays in IslandScene."""
from ursina import application
from graphics.island_scene import IslandScene
from graphics.main_menu import MainMenu
from dataclasses import replace


class ApplicationFlow:
    def __init__(self, config, store, preferences, *, warning=""):
        self.view = None
        self.in_tutorial = False
        self.store = store
        self.preferences = preferences
        self.settings_warning = warning
        self.menu = MainMenu(config, self.start, application.quit,
                             self.return_to_menu, self.resume,
                             settings=self.open_settings, tutorial=self.start_tutorial, warning=warning)

    def open_settings(self):
        from graphics.settings_screen import SettingsScreen
        self.settings = SettingsScreen(self.menu, self.preferences, self.save_settings,
                                       self.settings_warning)
        self.settings.show()

    def save_settings(self, preferences):
        # Do not update the running state unless persistence succeeded.
        self.store.save(preferences)
        previous = self.preferences
        self.preferences = preferences
        self.settings_warning = ""
        display_changed = (previous.resolution, previous.fullscreen) != (preferences.resolution, preferences.fullscreen)
        self.menu.warning = ("Settings saved. Display changes apply next launch." if display_changed
                             else "Settings saved.")
        if previous.game_defaults() != preferences.game_defaults():
            self.menu.config = preferences.apply_game_defaults(self.menu.config)

    def start(self, config, *, start_match=False):
        if self.view is not None:
            raise RuntimeError("Discard the current expedition before launching another.")
        self.menu.config = config
        self.menu.hide()
        self.view = IslandScene(**config.scene_kwargs(), on_menu=self.request_menu,
                                camera_speed=self.preferences.camera_speed,
                                zoom_speed=self.preferences.zoom_speed)
        if config.auto_deploy or start_match:
            self.view.input("f")
        if start_match:
            self.view.input("enter")
        return self.view

    def start_tutorial(self):
        from graphics.tutorial_view import TutorialView
        if self.view is not None:
            raise RuntimeError("Discard the current expedition before training.")
        self.menu.hide()
        self.in_tutorial = True
        self.view = TutorialView(on_menu=self.request_menu, on_finish=self.return_to_menu,
                                 camera_speed=self.preferences.camera_speed,
                                 zoom_speed=self.preferences.zoom_speed)
        return self.view

    def request_menu(self):
        if self.view is None or self.menu.enabled:
            return
        # Hide both scene graphs and pause every gameplay input handler.
        self.view.enabled = False
        self.view.ui_root.enabled = False
        self.menu.show_confirmation(tutorial=self.in_tutorial)
        self.menu.enabled = True

    def resume(self):
        if self.view is None:
            return
        self.menu.hide()
        self.view.ui_root.enabled = True
        self.view.enabled = True

    def return_to_menu(self):
        if self.view is None:
            return
        # Setup keyboard shortcuts may have changed the team count or seed.
        # Keep those choices for convenience, never retain the old match.
        if not self.in_tutorial:
            self.menu.config = replace(self.menu.config, players=self.view.players,
                                       seed=self.view.board.seed)
        self.in_tutorial = False
        self.view.dispose()
        self.view = None
        self.menu.show_home()
        self.menu.enabled = True
