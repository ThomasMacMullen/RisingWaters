"""Exact save/restore, deterministic continuation and local storage safety."""
import copy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from game.board import generate_board
from game.configuration import GameConfig
from game.deployment import Deployment
from game.balance import FLEET_BALANCES, FLEET_BASELINE
from game.maneuver import Match
from game.phases import TurnPhase
from game.equipment import EquipmentKind
from game.tactics import TacticKind
from game.savegame import SaveStore, SaveError, RECOVERY, snapshot, restore, _digest
from game.playtest import choose_move


def make(config=GameConfig()):
    kwargs = config.scene_kwargs()
    d = Deployment(generate_board(config.seed), config.players,
                   fleet_balance=kwargs["fleet_balance"] if kwargs["structured_turns"] else FLEET_BASELINE)
    d.auto_fill()
    d.lock()
    for k in ("seed","players","fleet_balance"):
        kwargs.pop(k)
    return config,d,Match(d,**kwargs)


def step(m):
    if m.phase is TurnPhase.MANEUVER and m.points:
        action = choose_move(m, treasure=True)
        if action:
            kind, actor, h = action
            if kind == "move": m.perform(actor,h)
            elif kind == "artifact": m.recover_artifact(actor,h)
            elif kind == "aid": m.use_specialty(actor,h)
            elif kind == "repair": m.repair(actor)
            else: m.use_equipment(EquipmentKind.RAFT,actor)
            return
    if m.phase is TurnPhase.COASTAL_COLLAPSE and m.collapse_targets:
        m.collapse(min(m.collapse_targets,key=lambda h:(m.tide.integrity[h],h)))
    else:
        m.advance_phase()


class SaveGameTests(TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.store = SaveStore(Path(self.temp.name)/"saves")

    def roundtrip(self,c,d,m):
        state = snapshot(c,d,m)
        loaded = restore(json.loads(json.dumps(state)))
        self.assertEqual(snapshot(loaded.config,loaded.deployment,loaded.match),state)
        self.assertEqual(loaded.match.history,m.history)
        self.assertEqual(loaded.match.standings,m.standings)
        self.assertEqual(loaded.match.results,m.results)
        self.assertEqual(loaded.match.artifact_sites,m.artifact_sites)
        self.assertIsNot(loaded.match,m)
        return loaded.match

    def test_initial_all_team_counts_and_profiles(self):
        for n in (2,3,4):
            for classic in (False,True):
                with self.subTest(n=n,classic=classic):
                    c,d,m = make(GameConfig(seed=-731,players=n,classic_turns=classic,
                                            calm=classic,pace="alpha8",crew_balance="beta1"))
                    self.roundtrip(c,d,m)

    def test_all_four_phases_and_partial_maneuver(self):
        c,d,m = make()
        self.roundtrip(c,d,m)
        m.advance_phase()
        step(m)
        loaded = self.roundtrip(c,d,m)
        self.assertEqual(m.points,loaded.points)
        m.advance_phase()
        self.roundtrip(c,d,m)
        step(m)
        self.assertEqual(m.phase,TurnPhase.OCEAN_ACTIVITY)
        self.roundtrip(c,d,m)

    def test_exact_future_continuation_and_terminal_results(self):
        for seed,players in ((6,2),(42,3),(2026,4)):
            with self.subTest(seed=seed,players=players):
                c,d,m = make(GameConfig(seed=seed,players=players))
                while m.round < 4 and not m.finished:
                    step(m)
                restored = self.roundtrip(c,d,m)
                for i in range(1400):
                    if m.finished:
                        break
                    step(m)
                    step(restored)
                    if i%13==0 or m.finished:
                        self.assertEqual(snapshot(c,d,m),snapshot(c,d,restored))
                        self.roundtrip(c,d,m)
                self.assertTrue(m.finished)
                self.assertEqual(m.results,restored.results)
                self.assertEqual(m.history,restored.history)
                self.assertEqual(m.surge.outcome,restored.surge.outcome)

    def test_private_scout_and_equipment(self):
        c,d,m=make()
        m.advance_phase()
        scout=next(s.crew.id for s in m.crew.values() if s.crew.role=="Scout" and m.specialty_targets(s.crew.id))
        site=m.specialty_targets(scout)[0]
        m.use_specialty(scout,site)
        m.use_equipment(EquipmentKind.JACKET,scout)
        loaded=self.roundtrip(c,d,m)
        self.assertEqual(loaded.surveyed_discovery(site),m.surveyed_discovery(site))
        self.assertEqual(loaded.equipment_status(scout),m.equipment_status(scout))
        self.assertEqual(loaded.inventory(),m.inventory())

    def test_private_defense_and_rally(self):
        c,d,m=make()
        # Use a controlled legal hand fixture to test private state precisely.
        m._tactics[m.active_team][TacticKind.RALLY]=1
        m._tactics[m.active_team][TacticKind.BRACE]=1
        m.toggle_defense(TacticKind.BRACE)
        m.play_tactic(TacticKind.RALLY)
        loaded=self.roundtrip(c,d,m)
        self.assertFalse(loaded.defense_armed(TacticKind.BRACE))
        self.assertEqual(loaded.turn_budget,6)
        self.assertTrue(loaded.tactic_played)

    def test_independent_manual_slots_and_recovery(self):
        c,d,m=make()
        self.store.save("slot1","Early",c,d,m)
        original=self.store.path("slot1").read_bytes()
        step(m)
        self.store.save("slot2","Later",c,d,m)
        self.store.save(RECOVERY,"Recovery autosave",c,d,m,overwrite=True)
        self.assertEqual(self.store.info("slot1").phase,"Preparation")
        self.assertEqual(self.store.info("slot2").phase,"Maneuver")
        self.assertEqual(self.store.info(RECOVERY).name,"Recovery autosave")
        self.assertEqual(self.store.path("slot1").read_bytes(),original)
        self.assertEqual(self.store.load("slot2").match.history,m.history)
        self.assertFalse(self.store.info("slot3").occupied)
        with self.assertRaises(SaveError):
            self.store.load("slot3")

    def test_overwrite_confirmation(self):
        c,d,m=make()
        self.store.save("slot1","First",c,d,m)
        old=self.store.path("slot1").read_bytes()
        with self.assertRaises(SaveError):
            self.store.save("slot1","Second",c,d,m)
        self.assertEqual(old,self.store.path("slot1").read_bytes())
        self.store.save("slot1","Second",c,d,m,overwrite=True)
        self.assertEqual(self.store.info("slot1").name,"Second")

    def test_failed_atomic_replace_preserves_previous(self):
        c,d,m=make()
        self.store.save("slot1","First",c,d,m)
        path=self.store.path("slot1")
        old=path.read_bytes()
        with patch("game.savegame.os.replace",side_effect=OSError("test")):
            with self.assertRaises(SaveError):
                self.store.save("slot1","Second",c,d,m,overwrite=True)
        self.assertEqual(path.read_bytes(),old)
        self.assertEqual(list(path.parent.iterdir()),[path])

    def test_truncated_corrupt_incompatible_and_duplicate_json(self):
        c,d,m=make()
        self.store.save("slot1","First",c,d,m)
        path=self.store.path("slot1")
        good=json.loads(path.read_text())
        for raw in ("{", '{"format":"Rising Waters","format":"X"}',
                    json.dumps({**good,"schema_version":99}),
                    json.dumps({**good,"sha256":"0"*64})):
            path.write_text(raw)
            self.assertTrue(self.store.info("slot1").error)
            with self.assertRaises(SaveError):
                self.store.load("slot1")

    def test_invalid_semantics_even_with_recomputed_checksum(self):
        c,d,m=make()
        self.store.save("slot1","First",c,d,m)
        path=self.store.path("slot1")
        original=json.loads(path.read_text())
        for key,value in (("_points",999),("_team_index",99),("_phase","BAD"),("_round",False),("_crew",[])):
            tampered=copy.deepcopy(original)
            tampered["payload"]["expedition"]["match"][key]=value
            tampered["sha256"]=_digest(tampered["payload"])
            path.write_text(json.dumps(tampered))
            with self.subTest(key=key), self.assertRaises(SaveError):
                self.store.load("slot1")

    def test_bad_slots_names_and_size_limit(self):
        c,d,m=make()
        for slot,name in (("../outside","Name"),("slot1",""),("slot1","<bad>"),("slot1","a"*33)):
            with self.subTest(slot=slot,name=name),self.assertRaises(SaveError):
                self.store.save(slot,name,c,d,m)
        self.assertFalse(self.store.directory.exists())
        self.store.save("slot1","Valid",c,d,m)
        with patch("game.savegame.MAX_BYTES",64):
            self.assertTrue(self.store.info("slot1").error)
            with self.assertRaises(SaveError):
                self.store.load("slot1")

    def test_schema_coverage_guards_against_new_unserialized_state(self):
        c,d,m=make()
        m.future_rule_field=True
        with self.assertRaises(SaveError):
            snapshot(c,d,m)

    def test_custom_rules_and_seed_after_restart(self):
        c,d,m=make(GameConfig(seed=-1,players=4,calm=True,no_artifacts=True,no_tactics=True,
                              no_specializations=True,legacy_vessels=True,classic_turns=True))
        for _ in range(4): step(m)
        self.store.save("slot3","Custom",c,d,m)
        r=self.store.load("slot3")
        self.assertEqual(r.config,c)
        self.assertEqual(snapshot(c,d,m),snapshot(r.config,r.deployment,r.match))

    def test_board_or_deployment_mismatch_rejected(self):
        c,d,m=make()
        raw=snapshot(c,d,m)
        raw["board"]="wrong"
        with self.assertRaises(SaveError):
            restore(raw)
        raw=snapshot(c,d,m)
        raw["placements"][0]=raw["placements"][1]
        with self.assertRaises(SaveError):
            restore(raw)

    def test_completed_match_can_be_saved_and_reopened(self):
        c,d,m=make(GameConfig(seed=6))
        for _ in range(500):
            if m.finished:
                break
            if m.phase is TurnPhase.COASTAL_COLLAPSE and m.collapse_targets:
                m.collapse(m.collapse_targets[0])
            else:
                m.advance_phase()
        self.assertTrue(m.finished)
        self.store.save("slot4","Final results",c,d,m)
        info=self.store.info("slot4")
        self.assertEqual(info.phase,"Complete")
        restored=self.store.load("slot4")
        self.assertEqual(restored.match.results,m.results)
        self.assertEqual(restored.match.history,m.history)
        self.assertEqual(snapshot(restored.config,restored.deployment,restored.match),snapshot(c,d,m))


    def test_accepted_alpha5_fixture_loads_without_migration(self):
        fixture = Path(__file__).parent / "fixtures" / "alpha5-save.json"
        raw = json.loads(fixture.read_text())
        self.assertEqual(raw["payload"]["game_version"], "0.4 Alpha 5")
        self.store.directory.mkdir()
        self.store.path("slot1").write_bytes(fixture.read_bytes())
        restored = self.store.load("slot1")
        c,d,m = make(GameConfig(seed=42,players=3))
        for _ in range(24):
            step(m)
        self.assertEqual(snapshot(c,d,m), snapshot(restored.config,restored.deployment,restored.match))
        self.assertEqual(raw["payload"]["expedition"], snapshot(c,d,m))
        self.store.save("slot2","Continued in Beta 1",restored.config,restored.deployment,restored.match)
        self.assertEqual(self.store.path("slot1").read_bytes(),fixture.read_bytes())

    def test_full_matches_with_repeated_disk_resume(self):
        # Reload from a fresh SaveStore at each distinct phase, round boundary
        # and surge warning, then compare with an uninterrupted seeded match.
        for seed, players in ((6,2),(42,3),(2026,4)):
            with self.subTest(seed=seed,players=players):
                c,d,m = make(GameConfig(seed=seed,players=players))
                resumed = m
                seen = set()
                phases = set()
                for _ in range(1400):
                    if resumed.finished:
                        break
                    # Round and phase are independent of seeded history.
                    key = (resumed.round, resumed.phase, resumed.surge.final_round)
                    if key not in seen:
                        seen.add(key)
                        phases.add(resumed.phase)
                        last = snapshot(c,d,resumed)
                        self.store.save(RECOVERY,"Recovery autosave",c,d,resumed,overwrite=True)
                        reopened = SaveStore(self.store.directory).load(RECOVERY)
                        resumed = reopened.match
                        self.assertEqual(last,snapshot(reopened.config,reopened.deployment,resumed))
                    step(m)
                    step(resumed)
                self.assertTrue(m.finished and resumed.finished)
                self.assertEqual(phases, set(TurnPhase)-{TurnPhase.COMPLETE})
                self.assertEqual(snapshot(c,d,m),snapshot(c,d,resumed))
                self.store.save(RECOVERY,"Completed expedition",c,d,resumed,overwrite=True)
                final = SaveStore(self.store.directory).load(RECOVERY)
                self.assertEqual(final.match.results,m.results)

    def test_accepted_beta1_fixture_continues_through_rc(self):
        fixture = Path(__file__).parent / "fixtures" / "beta1-save.json"
        original = fixture.read_bytes()
        raw = json.loads(original)
        self.assertEqual(raw["payload"]["game_version"], "0.4 Beta 1")
        self.store.directory.mkdir()
        path = self.store.path("slot1")
        path.write_bytes(original)
        restored = self.store.load("slot1")
        c,d,m = make(GameConfig(seed=731,players=4))
        for _ in range(48):
            step(m)
        self.assertEqual(snapshot(c,d,m),raw["payload"]["expedition"])
        self.assertEqual(snapshot(c,d,m),
                         snapshot(restored.config,restored.deployment,restored.match))
        for _ in range(1400):
            if m.finished:
                break
            step(m)
            step(restored.match)
        self.assertTrue(m.finished and restored.match.finished)
        self.assertEqual(snapshot(c,d,m),
                         snapshot(restored.config,restored.deployment,restored.match))
        self.store.save("slot2","Continued in RC1",restored.config,
                        restored.deployment,restored.match)
        self.assertEqual(self.store.load("slot2").match.results,m.results)
        self.assertEqual(path.read_bytes(),original)
