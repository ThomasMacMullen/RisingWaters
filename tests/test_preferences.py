"""Engine-independent tests for durable settings and preference precedence."""
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from game.configuration import GameConfig
from game.preferences import (PreferenceStore, Preferences, DisplayPlan, display_plan,
                              settings_path, SCHEMA_VERSION)


class PreferenceTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "nested" / "settings.json"
        self.store = PreferenceStore(self.path)

    def test_factory_defaults_match_accepted_configuration(self):
        prefs = Preferences()
        self.assertEqual(prefs.game_defaults(), GameConfig())
        self.assertEqual((prefs.resolution, prefs.fullscreen), ("1280x720",False))
        self.assertEqual((prefs.camera_speed,prefs.zoom_speed),(100,100))
        self.assertEqual(prefs.to_dict()["schema_version"],SCHEMA_VERSION)

    def test_missing_file_does_not_create_anything(self):
        loaded = self.store.load()
        self.assertEqual(loaded.preferences, Preferences())
        self.assertEqual(loaded.warning, "")
        self.assertFalse(self.path.parent.exists())

    def test_round_trip_and_atomic_replace(self):
        prefs = Preferences(resolution="1600x900", fullscreen=True,
                            camera_speed=150, zoom_speed=75, music_volume=20,
                            sfx_volume=0, players=4, seed=-731, pace="alpha8",
                            crew_balance="beta1", fleet_balance="beta1", calm=True,
                            auto_deploy=True)
        self.store.save(prefs)
        self.assertEqual(PreferenceStore(self.path).load().preferences,prefs)
        self.assertEqual(json.loads(self.path.read_text()),prefs.to_dict())
        self.store.save(Preferences())
        self.assertEqual(self.store.load().preferences,Preferences())
        self.assertEqual(list(self.path.parent.iterdir()),[self.path])

    def test_invalid_fields_recover_independently(self):
        raw = Preferences().to_dict()
        raw.update(players=3, seed=True, camera_speed=999, fullscreen="yes",
                   music_volume=0, resolution="0x0", pace=[], calm=1, fleet_balance="beta1")
        self.path.parent.mkdir()
        self.path.write_text(json.dumps(raw))
        result = self.store.load()
        self.assertTrue(result.warning)
        self.assertEqual(result.preferences,Preferences(players=3,music_volume=0,fleet_balance="beta1"))
        self.assertEqual(json.loads(self.path.read_text()),raw)

    def test_partial_and_unknown_fields(self):
        self.path.parent.mkdir()
        self.path.write_text(json.dumps({"schema_version":SCHEMA_VERSION,"players":4,"future":13}))
        self.assertEqual(self.store.load().preferences,Preferences(players=4))
        self.assertEqual(self.store.load().warning,"")

    def test_bad_json_and_unsupported_schema_untouched(self):
        self.path.parent.mkdir()
        for contents in (b'not-json',b'\xff',b'[]',b'{"schema_version":2}', b'{"schema_version":true}', b'{}'):
            with self.subTest(contents=contents):
                self.path.write_bytes(contents)
                result=self.store.load()
                self.assertEqual(result.preferences,Preferences())
                self.assertTrue(result.warning)
                self.assertEqual(self.path.read_bytes(),contents)

    def test_unreadable_file_uses_defaults(self):
        self.path.mkdir(parents=True)
        self.assertEqual(self.store.load().preferences,Preferences())
        self.assertTrue(self.store.load().warning)

    def test_atomic_failure_preserves_previous_file(self):
        self.store.save(Preferences(players=3))
        previous=self.path.read_bytes()
        with patch("game.preferences.os.replace",side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                self.store.save(Preferences(players=4))
        self.assertEqual(self.path.read_bytes(),previous)
        self.assertEqual(list(self.path.parent.iterdir()),[self.path])

    def test_save_parent_is_a_file(self):
        self.path.parent.write_text("not a directory")
        with self.assertRaises(OSError):
            self.store.save(Preferences())
        self.assertEqual(self.path.parent.read_text(),"not a directory")

    def test_invalid_in_memory_values(self):
        for value in ({"resolution":"2x2"},{"fullscreen":1},{"players":True},
                      {"camera_speed":49},{"zoom_speed":201},{"music_volume":101},
                      {"sfx_volume":-1},{"seed":"42"},{"seed":10**20},
                      {"pace":"bad"},{"crew_balance":[]},{"calm":0}):
            with self.subTest(value=value), self.assertRaises(ValueError):
                Preferences(**value)

    def test_preference_seed_validation(self):
        self.assertEqual(Preferences().with_seed_text(" -731 ").seed,-731)
        for value in ("", "invalid", "1.5","-10000000000000000000", "100000000000000000000"):
            with self.subTest(value=value),self.assertRaises(ValueError):
                Preferences().with_seed_text(value)

    def test_default_location_platform(self):
        with patch("game.preferences.sys.platform","win32"),patch.dict(os.environ,{"APPDATA":self.temp.name}):
            self.assertEqual(settings_path(),Path(self.temp.name)/"RisingWaters"/"settings.json")
        with patch("game.preferences.sys.platform","linux"),patch.dict(os.environ,{"XDG_CONFIG_HOME":self.temp.name}):
            self.assertEqual(settings_path(),Path(self.temp.name)/"rising-waters"/"settings.json")
        with patch("game.preferences.sys.platform","darwin"),patch("game.preferences.Path.home",return_value=Path(self.temp.name)):
            self.assertEqual(settings_path(),Path(self.temp.name)/"Library"/"Application Support"/"RisingWaters"/"settings.json")

    def args(self, **changes):
        # None means no CLI override for persisted fields.
        data=vars(GameConfig()).copy()
        for key in ("players","seed","pace","crew_balance","fleet_balance","calm","auto_deploy"):
            data[key]=None
        data.update(start=False,direct=False)
        data.update(changes)
        return SimpleNamespace(**data)

    def test_cli_defaults_and_explicit_overrides(self):
        defaults=Preferences(players=4,seed=-731,pace="alpha8",crew_balance="beta1",
                             fleet_balance="beta1",calm=True,auto_deploy=True).game_defaults()
        self.assertEqual(GameConfig.from_args(self.args(),defaults),defaults)
        args=self.args(players=2,seed=42,pace="standard",calm=False,no_events=True)
        result=GameConfig.from_args(args,defaults)
        self.assertEqual((result.players,result.seed,result.pace,result.calm),(2,42,"standard",False))
        self.assertEqual((result.crew_balance,result.fleet_balance),("beta1","beta1"))
        self.assertTrue(result.no_events)
        self.assertTrue(result.auto_deploy)
        self.assertIsNone(args.auto_deploy)  # no explicit bypass flag

    def test_cli_direct_manual_even_with_saved_auto(self):
        defaults=Preferences(auto_deploy=True).game_defaults()
        self.assertFalse(GameConfig.from_args(self.args(direct=True),defaults).auto_deploy)
        self.assertTrue(GameConfig.from_args(self.args(direct=True,auto_deploy=True),defaults).auto_deploy)
        self.assertTrue(GameConfig.from_args(self.args(start=True),GameConfig()).auto_deploy)

    def test_default_config_diagnostic_flags_preserved(self):
        current=GameConfig(no_catastrophe=True,no_events=True,classic_turns=True)
        result=Preferences(players=3,pace="alpha8",seed=42).apply_game_defaults(current)
        self.assertEqual((result.players,result.pace,result.seed),(3,"alpha8",42))
        self.assertTrue(result.no_catastrophe and result.no_events and result.classic_turns)

    def test_display_plan_normal_and_native_fullscreen(self):
        self.assertEqual(display_plan(Preferences(),(1920,1080)),DisplayPlan((1280,720),False))
        fullscreen = Preferences(fullscreen=True,resolution="960x540")
        self.assertEqual(display_plan(fullscreen,(2560,1440)),DisplayPlan((2560,1440),True))
        self.assertTrue(display_plan(fullscreen).warning)
        self.assertFalse(display_plan(fullscreen).fullscreen)

    def test_safe_display_ignores_saved_resolution_and_fullscreen(self):
        prefs=Preferences(fullscreen=True,resolution="1920x1080")
        self.assertEqual(display_plan(prefs,(2560,1440),safe=True),DisplayPlan((1280,720),False))
        self.assertEqual(display_plan(prefs,safe=True),DisplayPlan((1280,720),False))
        self.assertTrue(prefs.fullscreen)  # no mutation

    def test_display_fit_preserves_aspect_ratio(self):
        result=display_plan(Preferences(resolution="1920x1080"),(1366,768))
        self.assertTrue(result.warning)
        self.assertFalse(result.fullscreen)
        width,height=result.size
        self.assertLessEqual(width,1366-32)
        self.assertLessEqual(height,768-80)
        self.assertEqual(width*9,height*16)
