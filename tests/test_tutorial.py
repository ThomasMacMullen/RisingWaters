"""Verify every practice checkpoint can be completed with real game rules."""
import unittest

from game.tutorial import (SEED, SCOUT, BOAT, START, SITE, BOAT_HEX, SAIL_HEX,
                           STATION, LESSONS, TutorialSession, build_checkpoint)
from game.board import generate_board
from game.catastrophe import SurgeStage
from game.phases import TurnPhase


class TutorialTests(unittest.TestCase):
    def test_deployment_checkpoints_and_roles(self):
        for i in (0, 1):
            cp = build_checkpoint(i)
            self.assertIsNone(cp.match)
            self.assertEqual(cp.deployment.board.seed, SEED)
            self.assertEqual(len(cp.deployment.crew), 12)
            self.assertFalse(cp.deployment.placements)
            self.assertFalse(cp.deployment.locked)

    def test_hidden_treasure_and_discovery(self):
        m = build_checkpoint(2).match
        self.assertEqual(m.crew[SCOUT].land, START)
        self.assertNotIn(SITE, m.artifact_sites)
        self.assertEqual(m.points, 5)
        m.perform(SCOUT, SITE)
        self.assertIn(SITE, m.artifact_sites)
        self.assertEqual(m.points, 4)

    def test_recover_board_and_sail(self):
        m = build_checkpoint(3).match
        self.assertIn(SITE, m.artifact_targets(SCOUT))
        m.recover_artifact(SCOUT, SITE)
        self.assertEqual(len(m.artifact_cargo(SCOUT)), 1)
        self.assertEqual(m.points, 3)
        m = build_checkpoint(4).match
        m.perform(SCOUT, BOAT_HEX)
        self.assertEqual(m.actors_at(BOAT_HEX), (BOAT, SCOUT))
        m.perform(BOAT, SAIL_HEX)
        self.assertEqual(m.vessels[BOAT].coord, SAIL_HEX)

    def test_deposit_and_rescue(self):
        m = build_checkpoint(5).match
        self.assertEqual(m.points, 5)
        self.assertEqual(m.active_team.id, 1)
        self.assertIn(STATION, m.deposit_targets(SCOUT))
        m.deposit_artifacts(SCOUT, STATION)
        self.assertTrue(m.artifact_secured(SCOUT))
        self.assertFalse(m.crew[SCOUT].rescued)
        self.assertEqual(m.crew[SCOUT].vessel_id, BOAT)
        m.perform(SCOUT, STATION)
        self.assertTrue(m.crew[SCOUT].rescued)
        self.assertEqual(m.points, 3)

    def test_coastal_and_creature_checkpoint(self):
        cp = build_checkpoint(6)
        m = cp.match
        self.assertTrue(m.marine_due)
        self.assertEqual(m.tide.integrity[cp.collapse_target], 1)
        result = m.collapse(cp.collapse_target)
        self.assertTrue(result.stress.submerged)
        self.assertTrue(m.marine_range())
        m.end_turn()
        self.assertIsNotNone(m.last_marine)
        self.assertEqual(m.active_team.id, 2)

    def test_surge_checkpoint(self):
        m = build_checkpoint(7).match
        self.assertEqual(m.surge_stage, SurgeStage.FINAL_ROUND)
        self.assertEqual(m.phase, TurnPhase.OCEAN_ACTIVITY)
        self.assertTrue(m.crew[SCOUT].rescued)
        self.assertTrue(m.artifact_secured(SCOUT))
        score = m.score(m.teams[0]).total
        m.end_turn()
        self.assertTrue(m.finished)
        self.assertIsNotNone(m.last_surge)
        self.assertEqual(m.score(m.teams[0]).total, score)
        self.assertIsNotNone(m.results)

    def test_checkpoint_isolation_and_seed_validation(self):
        one = build_checkpoint(2)
        one.match.perform(SCOUT, SITE)
        two = build_checkpoint(2)
        self.assertIsNot(one.match, two.match)
        self.assertNotIn(SITE, two.match.artifact_sites)
        with self.assertRaises(ValueError):
            build_checkpoint(-1)
        with self.assertRaises(ValueError):
            build_checkpoint(2, generate_board(SEED+1))

    def test_session_gating_and_retry(self):
        s = TutorialSession()
        self.assertFalse(s.next_lesson())
        s.advance()
        s.retry()
        self.assertEqual(s.step.id, "pan")
        for i, lesson in enumerate(LESSONS):
            self.assertEqual(s.lesson_index, i)
            for step in lesson.steps:
                self.assertEqual(s.step, step)
                s.advance()
            self.assertTrue(s.complete)
            s.advance()
            self.assertEqual(s.step_index, len(lesson.steps))
            self.assertEqual(s.next_lesson(), i < len(LESSONS)-1)
        self.assertTrue(s.finished)
