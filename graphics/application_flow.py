"""Application-level screen and match ownership; gameplay stays in IslandScene."""
from ursina import application
from graphics.island_scene import IslandScene
from graphics.main_menu import MainMenu
from dataclasses import replace
from game.configuration import GameConfig
from game.savegame import SaveStore, SaveError, SLOTS, RECOVERY


class ApplicationFlow:
    def __init__(self, config, store, preferences, *, warning="", save_store=None):
        self.view = None
        self.in_tutorial = False
        self.store = store
        self.preferences = preferences
        self.settings_warning = warning
        self.save_store = save_store if save_store is not None else SaveStore(store.path.parent / "saves")
        self._recovery_stamp = None
        self.recovery_warning = ""
        self.menu = MainMenu(config, self.start, application.quit,
                             self.return_to_menu, self.resume,
                             settings=self.open_settings, tutorial=self.start_tutorial, warning=warning,
                             save_slots=self.slot_infos, save_game=self.save_slot, load_game=self.load_slot)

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
        self.recovery_warning = ""
        self._recovery_stamp = None
        self.menu.recovery_warning = ""
        self.menu.hide()
        self.view = IslandScene(**config.scene_kwargs(), on_menu=self.request_menu, on_save=self.request_save,
                                on_checkpoint=self.checkpoint, camera_speed=self.preferences.camera_speed,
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
        self.menu.recovery_warning = (self.recovery_warning if not self.in_tutorial
                                      and self.view.match is not None else "")
        self.menu.show_confirmation(tutorial=self.in_tutorial,
                                    can_save=not self.in_tutorial and self.view.match is not None)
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
        self._recovery_stamp = None
        self.recovery_warning = self.menu.recovery_warning = ""
        self.menu.show_home()
        self.menu.enabled = True

    def current_config(self):
        """Capture actual scene options, including keyboard seed/team changes."""
        v = self.view
        return GameConfig(players=v.players, seed=v.board.seed, pace=v.pace.key,
                          crew_balance=v.crew_balance.key, fleet_balance=v.fleet_balance.key,
                          auto_deploy=self.menu.config.auto_deploy, calm=not v.rising_tide,
                          no_events=self.menu.config.no_events if not v.rising_tide else not v.ocean_events, legacy_vessels=not v.shared_vessels,
                          no_creatures=not v.creatures_enabled, no_catastrophe=not v.catastrophe_enabled,
                          no_artifacts=not v.artifacts_enabled, no_specializations=not v.specializations_enabled,
                          no_tactics=not v.tactics_enabled, no_discoveries=not v.discoveries,
                          classic_turns=not v.structured_turns)

    def slot_infos(self):
        return tuple(self.save_store.info(slot) for slot in SLOTS)

    def save_slot(self, slot, name, overwrite=False):
        if self.in_tutorial or self.view is None or self.view.match is None:
            raise SaveError("Start a normal expedition before saving.")
        return self.save_store.save(slot,name,self.current_config(),self.view.deployment,
                                    self.view.match,overwrite=overwrite)

    def request_save(self):
        if self.view is None or self.in_tutorial or self.menu.enabled or self.view.match is None:
            return
        self.request_menu()
        self.menu.show_saves("save")

    @staticmethod
    def checkpoint_stamp(match):
        # Every committed public action has a history entry. Holding or arming
        # a private defensive note is intentionally absent from the log.
        return (match, len(match.history), tuple(tuple(sorted(k.name for k in kinds))
                                                  for kinds in match._armed.values()))

    def checkpoint(self, view):
        if self.in_tutorial or self.view is not view or view.match is None:
            return
        stamp = self.checkpoint_stamp(view.match)
        if stamp == self._recovery_stamp:
            return
        # Remember attempted stamps too: inspection must not repeatedly retry
        # a broken directory. The next committed action attempts recovery again.
        self._recovery_stamp = stamp
        try:
            self.save_slot(RECOVERY,"Recovery autosave",overwrite=True)
            self.recovery_warning = ""
        except SaveError:
            self.recovery_warning = "Recovery autosave failed. Save a named slot."
        self.menu.recovery_warning = self.recovery_warning
        view.set_recovery_warning(self.recovery_warning)

    def load_slot(self, slot):
        if self.view is not None:
            raise SaveError("Return to the main menu before loading.")
        # Parse and validate before any change to the visible scene.
        restored = self.save_store.load(slot)
        config = restored.config
        view = IslandScene(**config.scene_kwargs(), on_menu=self.request_menu,
                           on_save=self.request_save,
                           camera_speed=self.preferences.camera_speed,
                           zoom_speed=self.preferences.zoom_speed)
        try:
            view.restore_expedition(restored)
        except Exception:
            view.dispose()
            raise
        self.view = view
        view.on_checkpoint = self.checkpoint
        self._recovery_stamp = self.checkpoint_stamp(view.match)
        self.recovery_warning = self.menu.recovery_warning = ""
        self.menu.config = config
        self.menu.hide()
        return view
