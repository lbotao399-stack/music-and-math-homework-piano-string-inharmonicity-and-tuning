import json
import unittest
from pathlib import Path

import numpy as np

from scripts.hinrichsen_baseline import evaluate, run


class HinrichsenBaselineTests(unittest.TestCase):
    def test_coincident_lines_reduce_entropy(self):
        shapes = [(np.array([100]), np.array([1.0])),
                  (np.array([101]), np.array([1.0]))]
        self.assertAlmostEqual(evaluate(shapes, [0, 0]), np.log(2))
        self.assertAlmostEqual(evaluate(shapes, [0, -1]), 0.0)

    def test_committed_full_grid_replay(self):
        baseline = json.loads(Path("data/hinrichsen-baseline.json").read_text())
        calculated = run("data/synthetic-tuning.csv", "data/synthetic-tuning-edges.csv")
        for exponent, runs in calculated.items():
            for seed in ("0", "1", "2"):
                row = runs[seed]
                self.assertEqual(row["offsets_cent"], baseline[exponent][seed]["offsets_cent"])
                self.assertEqual(row["offsets_cent"][48], 0)
                self.assertLessEqual(max(map(abs, row["offsets_cent"])), 10)
                self.assertLess(row["final_entropy"], row["initial_entropy"])
                self.assertAlmostEqual(row["max_beat_hz"], baseline[exponent][seed]["max_beat_hz"], places=9)
