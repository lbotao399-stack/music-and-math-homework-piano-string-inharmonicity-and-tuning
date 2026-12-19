import json
import math
import unittest
from pathlib import Path

import numpy as np

from scripts.giordano_baseline import kernel, octave_costs, run


class GiordanoBaselineTests(unittest.TestCase):
    def test_scalar_kernel_and_symmetry(self):
        u = 0.24 * 4 / (0.021 * 438 + 19)
        expected = math.exp(-3.5*u) - math.exp(-5.75*u)
        self.assertAlmostEqual(kernel(438.,442.), expected, places=15)
        self.assertEqual(kernel(438.,442.), kernel(442.,438.))
        self.assertEqual(kernel(440.,440.), 0)

    def test_full_replay(self):
        baseline = json.loads(Path("data/giordano-baseline.json").read_text())
        actual = run("data/synthetic-tuning.csv", "data/synthetic-tuning-edges.csv")
        for exponent, row in actual.items():
            self.assertEqual(row["offsets_cent"], baseline[exponent]["offsets_cent"])
            self.assertEqual(row["offsets_cent"][39:51], [0.0]*12)
            self.assertEqual(row["octave_mesh_boundary_hits"], 0)
            self.assertAlmostEqual(row["max_beat_hz"], baseline[exponent]["max_beat_hz"], places=9)

    def test_octave_objective_against_scalar_sum(self):
        low, high = [100., 200.1], [201., 401.]
        d = octave_costs(np.array(low),np.array(high),np.array([0.]),exponents=(2,))
        w = [0.8,0.2]
        expected = 0.5*sum(math.sqrt(w[i]*w[j])*kernel(l,h)
                           for i,l in enumerate(low) for j,h in enumerate(high))
        self.assertAlmostEqual(d[0,0], expected, places=15)
