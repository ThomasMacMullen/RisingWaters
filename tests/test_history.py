"""History follows successful rule-engine actions without revealing private state."""
import unittest
from dataclasses import FrozenInstanceError

from game.board import Hex
from game.equipment import EquipmentKind
from game.history import EventCategory as EC, HistoryBrowser, filter_history
from game.maneuver import Match, ManeuverError
from game.phases import TurnPhase
from game.tactics import TacticKind
from game.tutorial import (build_checkpoint, SCOUT, BOAT, START, SITE,
                           BOAT_HEX, SAIL_HEX, STATION)


class HistoryTests(unittest.TestCase):
    def test_opening_and_hidden_artifacts(self):
        m = build_checkpoint(2).match
        self.assertEqual(m.history[0].category, EC.TURN)
        self.assertEqual(m.history[0].sequence, 1)
        self.assertEqual(m.history[0].round, 1)
        self.assertTrue(all(e.coord != SITE for e in m.history))
        self.assertNotIn(SITE, m.artifact_sites)
        self.assertTrue(all(e.coord in m.artifact_sites for e in filter_history(m.history, EC.TREASURE)))
        with self.assertRaises(FrozenInstanceError):
            m.history[0].message = "changed"

    def test_valid_action_then_discovery(self):
        m = build_checkpoint(2).match
        before = m.history
        with self.assertRaises(ManeuverError):
            m.perform(SCOUT, Hex(99, 99))
        self.assertEqual(m.history, before)
        m.perform(SCOUT, SITE)
        self.assertEqual(m.history[:len(before)], before)
        events = m.history[len(before):]
        self.assertEqual([e.category for e in events], [EC.MOVEMENT, EC.TREASURE])
        self.assertEqual(events[0].actor_id, SCOUT)
        self.assertEqual(events[0].team, "Coral")
        self.assertEqual(events[0].phase, TurnPhase.MANEUVER)
        self.assertEqual(events[1].coord, SITE)
        self.assertEqual(events[1].team, "Coral")
        self.assertIn("Bronze Seal", events[1].message)

    def test_artifact_collection_board_sail(self):
        m = build_checkpoint(3).match
        m.recover_artifact(SCOUT, SITE)
        self.assertEqual(m.history[-1].category, EC.TREASURE)
        self.assertIn("Bronze Seal", m.history[-1].message)
        before = m.history
        with self.assertRaises(ManeuverError):
            m.recover_artifact(SCOUT, SITE)
        self.assertEqual(before, m.history)
        m.perform(SCOUT, BOAT_HEX)
        m.perform(BOAT, SAIL_HEX)
        movement = filter_history(m.history, EC.MOVEMENT)[-2:]
        self.assertIn("Board V3", movement[0].message)
        self.assertEqual(movement[1].actor_id, BOAT)
        self.assertEqual(movement[1].coord, SAIL_HEX)

    def test_bank_then_rescue(self):
        m = build_checkpoint(5).match
        m.deposit_artifacts(SCOUT, STATION)
        self.assertEqual(m.history[-1].category, EC.TREASURE)
        self.assertIn("+2 pts", m.history[-1].message)
        self.assertFalse(m.crew[SCOUT].resolved)
        m.perform(SCOUT, STATION)
        self.assertEqual(m.history[-1].category, EC.RESCUE)
        self.assertIn("+4 pts", m.history[-1].message)
        self.assertEqual(m.score(m.teams[0]).total, 6)

    def test_hazards_and_phase_transition(self):
        cp = build_checkpoint(6)
        m = cp.match
        before = m.history
        with self.assertRaises(ManeuverError):
            m.advance_phase()
        self.assertEqual(m.history, before)
        m.collapse(cp.collapse_target)
        events = m.history[len(before):]
        self.assertEqual(events[0].category, EC.HAZARD)
        self.assertIn("submerged", events[0].message)
        self.assertEqual(events[0].coord, cp.collapse_target)
        self.assertEqual(events[-1].phase, TurnPhase.OCEAN_ACTIVITY)
        before = m.history
        m.end_turn()
        new = m.history[len(before):]
        self.assertTrue(any(e.category is EC.HAZARD and "Stalker" in e.message for e in new)
                        or any(e.category is EC.HAZARD and m.last_marine.kind.value in e.message for e in new))
        self.assertEqual(new[-1].team, "Azure")
        self.assertEqual(new[-1].phase, TurnPhase.PREPARATION)
        self.assertTrue(all(e.round == 1 for e in new))

    def test_private_information_and_public_support(self):
        m = Match(build_checkpoint(2).deployment)
        # An earned note is represented here by a fixture award; toggling is private.
        team = m.active_team
        m._tactics[team][TacticKind.BEACON] = 1
        before = m.history
        m.toggle_defense(TacticKind.BEACON)
        self.assertEqual(m.history, before)
        m._tactics[team][TacticKind.RALLY] = 1
        m.play_tactic(TacticKind.RALLY)
        self.assertEqual(m.history[-1].category, EC.SUPPORT)
        m.advance_phase()
        targets = m.specialty_targets(SCOUT)
        self.assertTrue(targets)
        h = targets[0]
        m.use_specialty(SCOUT, h)
        self.assertIsNotNone(m.surveyed_discovery(h))
        self.assertEqual(m.history[-1].category, EC.SUPPORT)
        self.assertIn("private result", m.history[-1].message)
        self.assertNotIn(m.surveyed_discovery(h).kind.value, m.history[-1].message)
        m.use_equipment(EquipmentKind.JACKET, SCOUT)
        self.assertEqual(m.history[-1].category, EC.SUPPORT)
        self.assertIn(EquipmentKind.JACKET.value, m.history[-1].message)

    def test_surge_and_exactly_one_final_entry(self):
        m = build_checkpoint(7).match
        stages = filter_history(m.history, EC.SURGE)
        self.assertTrue(any("warning!" in e.message for e in stages))
        self.assertTrue(any("Final round" in e.message for e in stages))
        final_round = m.round
        m.end_turn()
        self.assertTrue(m.finished)
        stages = filter_history(m.history, EC.SURGE)
        self.assertIn("struck", stages[-1].message)
        self.assertEqual(stages[-1].round, final_round)
        self.assertEqual(m.history[-1].phase, TurnPhase.COMPLETE)
        self.assertIn("Coral: 6 pts", m.history[-1].message)
        self.assertEqual(m.history[-1].round, final_round)
        before = m.history
        m.end_turn()
        self.assertEqual(before, m.history)
        self.assertEqual(tuple(e.sequence for e in m.history), tuple(range(1, len(m.history)+1)))
        self.assertEqual([e.round for e in m.history], sorted(e.round for e in m.history))

    def test_filtered_paging_and_isolation(self):
        m = build_checkpoint(7).match
        b = HistoryBrowser(m.history, page_size=3)
        self.assertEqual(b.visible, tuple(reversed(m.history[-3:])))
        b.step_page(1)
        self.assertEqual(b.visible, tuple(reversed(m.history[-6:-3])))
        b.set_category(EC.SURGE)
        self.assertEqual(b.page, 0)
        self.assertTrue(all(e.category is EC.SURGE for e in b.visible))
        b.step_round(1)
        self.assertEqual(b.round_number, m.round)
        self.assertTrue(all(e.round == m.round for e in b.visible))
        b.set_team("Coral")
        self.assertEqual(b.visible, ())
        self.assertEqual(b.page_count, 1)
        b.step_page(9)
        self.assertEqual(b.page, 0)
        b.set_team(...)
        b.reset_round()
        b.set_category(None)
        self.assertEqual(b.visible, tuple(reversed(m.history[-3:])))
        fresh = build_checkpoint(2).match
        self.assertLess(len(fresh.history), len(m.history))
        self.assertEqual(fresh.history[0].sequence, 1)
        self.assertIsNot(fresh.history, m.history)

    def test_classic_history_and_new_round(self):
        m = Match(build_checkpoint(2).deployment, rising_tide=False,
                  ocean_events=False, structured_turns=False)
        self.assertEqual(m.phase, TurnPhase.MANEUVER)
        m.perform(SCOUT, SITE)
        m.end_turn()
        self.assertEqual(m.history[-1].team, "Azure")
        m.end_turn()
        self.assertEqual(m.history[-1].team, "Coral")
        self.assertEqual(m.history[-1].round, 2)
        self.assertTrue(any(e.message == "Round 2 begins." for e in m.history))
        self.assertFalse(filter_history(m.history, EC.HAZARD))

    def test_weather_drift_uses_completed_round(self):
        from game.ocean import EventKind
        from test_ocean import event_fixture, next_round
        m, vid, dest = event_fixture(EventKind.CURRENT, "drift")
        m.perform(SCOUT, m.vessels[vid].coord)
        next_round(m)
        m.end_turn()
        before = m.history
        m.end_turn()
        events = m.history[len(before):]
        self.assertEqual(m.round, 3)
        drift = next(e for e in events if e.actor_id == vid and e.category is EC.HAZARD)
        self.assertEqual(drift.coord, dest)
        self.assertEqual(drift.round, 2)
        self.assertIsNone(drift.team)
        self.assertIn("drifted", drift.message)

    def test_revealed_cache_stranding_and_recovery(self):
        from game.discoveries import DiscoveryKind
        from test_discoveries import fixture
        from test_phases import finish_turn, start_maneuver
        m, h, card = fixture(DiscoveryKind.CACHE)
        finish_turn(m, h)
        self.assertTrue(m.crew["T2-1"].water == h)
        self.assertTrue(any(e.category is EC.RESCUE and e.actor_id == "T2-1"
                            and "stranded" in e.message for e in m.history))
        self.assertTrue(any(e.category is EC.SUPPORT and e.coord == h
                            and card.gear.value in e.message for e in m.history))
        start_maneuver(m)
        m.recover("T2-1", h)
        self.assertEqual(m.history[-1].category, EC.SUPPORT)
        self.assertEqual(m.history[-1].team, "Azure")

    def test_hull_damage_and_repair(self):
        from game.marine import CreatureKind
        from test_marine import fixture, adjacent_water, place_boat
        from test_phases import finish_turn, start_maneuver
        m = fixture()
        _, dest = adjacent_water(m, CreatureKind.LEVIATHAN)
        vid = place_boat(m, dest, strain=1)
        finish_turn(m)
        self.assertTrue(any(e.category is EC.HAZARD and e.actor_id == vid
                            and "hull strain 2/2" in e.message for e in m.history))
        start_maneuver(m)
        m.repair(vid)
        self.assertEqual(m.history[-1].category, EC.SUPPORT)
        self.assertIn("hull strain 1/2", m.history[-1].message)

    def test_early_rescue_finishes_once(self):
        from game.maneuver import CrewState
        m = build_checkpoint(5).match
        for cid, state in m.crew.items():
            if cid != SCOUT:
                m._crew[cid] = CrewState(state.crew, evacuated_at=STATION)
        m.perform(SCOUT, STATION)
        self.assertTrue(m.finished)
        self.assertEqual(m.history[-2].category, EC.RESCUE)
        self.assertEqual(m.history[-1].phase, TurnPhase.COMPLETE)
        self.assertFalse(filter_history(m.history, EC.SURGE))
        before = m.history
        m.end_turn()
        self.assertEqual(before, m.history)

    def test_checkpoints_have_deterministic_public_history(self):
        first = build_checkpoint(7).match
        second = build_checkpoint(7).match
        self.assertEqual(first.history, second.history)
        first.end_turn()
        second.end_turn()
        self.assertEqual(first.history, second.history)
