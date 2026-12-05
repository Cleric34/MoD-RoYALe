"""Smoke tests for MoD-RoYALe models and simulator."""

import unittest
import torch

from model.agent import ClashRoyaleAgent
from model.card_cnn import CardClassifierCNN
from model.unit_detector import UnitDetectorCNN
from sim.arena import ArenaSim


class TestMoDRoYALe(unittest.TestCase):
    def test_param_budget(self):
        total = (
            ClashRoyaleAgent().count_parameters()
            + CardClassifierCNN().count_parameters()
            + UnitDetectorCNN().count_parameters()
        )
        self.assertLess(total, 10_000_000)

    def test_agent_forward(self):
        agent = ClashRoyaleAgent()
        g = torch.zeros(1, 12, 32, 18)
        h = torch.zeros(1, 5, dtype=torch.long)
        s = torch.zeros(1, 12)
        c_log, t_log, val, hx = agent(g, h, s)
        self.assertEqual(tuple(c_log.shape), (1, 5))
        self.assertEqual(tuple(t_log.shape), (1, 4, 32, 18))
        self.assertEqual(tuple(val.shape), (1,))

    def test_sim_step(self):
        sim = ArenaSim(dt=0.5, max_time=180.0, seed=42)
        g, h, s = sim.reset()
        self.assertEqual(g.shape, (12, 32, 18))
        (g2, h2, s2), done, info = sim.step((0, 9, 10), (-1, 0, 0))
        self.assertFalse(done)
        self.assertIn("damage_dealt", info)

    def test_sim_determinism(self):
        g1, _, _ = ArenaSim(seed=42).reset()
        g2, _, _ = ArenaSim(seed=42).reset()
        self.assertTrue((g1 == g2).all())

    def test_elixir_bounds(self):
        sim = ArenaSim(dt=0.5, max_time=180.0, seed=7)
        for _ in range(40):
            sim.step((-1, 0, 0), (-1, 0, 0))
            self.assertGreaterEqual(sim.elixir[0], 0.0)
            self.assertLessEqual(sim.elixir[0], 10.0)


if __name__ == "__main__":
    unittest.main()
