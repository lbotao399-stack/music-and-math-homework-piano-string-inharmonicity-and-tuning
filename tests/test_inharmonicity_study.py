import tempfile
import unittest
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from inharmonicity_study import (TRAIN, TRUE_B, TRUE_F, fit, fisher_b_sd,
                                log_offset, partials, run, spectra)


class InharmonicityStudy(unittest.TestCase):
    def test_normalization_and_monotonicity(self):
        n = np.arange(1, 11)
        np.testing.assert_allclose(partials(n, TRUE_F, 0), n*TRUE_F)
        self.assertAlmostEqual(partials(1, TRUE_F, TRUE_B), TRUE_F)
        d = log_offset(n, TRUE_B)
        self.assertEqual(d[0], 0)
        self.assertTrue(np.all(np.diff(d)>0))
        np.testing.assert_allclose(np.exp(d), partials(n, TRUE_F, TRUE_B)/(n*TRUE_F))

    def test_noiseless_fit_and_zero_boundary(self):
        for n in (TRAIN, np.array([2, 9])):
            f,b = fit(n,partials(n,TRUE_F,TRUE_B))
            self.assertAlmostEqual(f, TRUE_F, places=6)
            self.assertAlmostEqual(b, TRUE_B, places=10)
        f,b = fit(TRAIN,partials(TRAIN,TRUE_F,0))
        self.assertAlmostEqual(f,TRUE_F,places=8)
        self.assertEqual(b,0)

    def test_uncertainty_index_leverage(self):
        short, wide = np.arange(1,5), np.array([1,4,8,12])
        self.assertGreater(fisher_b_sd(short,TRUE_B)/fisher_b_sd(wide,TRUE_B), 7)

    def test_excitation_line_locations_and_nodes(self):
        n = np.arange(1,15)
        poles,strike,pluck,forcing,forced = spectra(n)
        np.testing.assert_array_equal(forcing,n)
        np.testing.assert_allclose(poles,partials(n,1,TRUE_B))
        self.assertTrue(np.all(poles[1:] > forcing[1:]))
        self.assertLess(strike[7],1e-15)
        self.assertLess(pluck[4],1e-15)
        self.assertTrue(np.isfinite(forced).all())

    def test_honest_output_and_heldout(self):
        with tempfile.TemporaryDirectory() as tmp:
            metrics = run(tmp,trials=12)
            self.assertLess(metrics["stiff_holdout_rmse_cents"],1)
            self.assertGreater(metrics["harmonic_holdout_rmse_cents"],12)
            self.assertTrue((Path(tmp)/"figures/inharmonicity-study.svg").is_file())
            out = (Path(tmp)/"data/synthetic-inharmonicity-study.csv").read_text()
            self.assertIn("input_hz_synthetic",out)
            self.assertEqual(out.count(",holdout,"),5)


if __name__ == "__main__":
    unittest.main()
