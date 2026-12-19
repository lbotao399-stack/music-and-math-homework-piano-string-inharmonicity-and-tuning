"""Regression checks for the reported tuning comparison and uncertainty certificates."""
import json
import unittest
from decimal import Decimal
from pathlib import Path

from scripts import rigaud_baseline, tuning_robust_shared, tuning_robustness


class TuningBenchmarks(unittest.TestCase):
    def test_literature_baseline(self):
        data=Path("data")
        result=rigaud_baseline.run(
            rigaud_baseline.rows((data/"synthetic-tuning.csv").read_text()),
            rigaud_baseline.rows((data/"synthetic-tuning-edges.csv").read_text()),
        )
        saved=json.loads((data/"rigaud-baseline.json").read_text())
        for method in ("equal_temperament","rigaud_2013_typical_unfitted","rigaud_constant_rho1_control","existing_weighted_cents_ls"):
            for key in ("weighted_rms_cent","rms_beat_hz","max_beat_hz"):
                self.assertAlmostEqual(result[method][key],saved[method][key],places=8)
        c=result["rigaud_constant_rho1_control"]["family_max_hz"]
        a=result["existing_weighted_cents_ls"]["family_max_hz"]
        self.assertLess(c["octave 2:1"],a["octave 2:1"])
        self.assertGreater(c["fifth 3:2"],a["fifth 3:2"])
        self.assertEqual(result["rigaud_within_10c_mesh"]["within_10c_candidates"],44)

    def test_uncertainty_certificate(self):
        d=tuning_robustness.check(Path("data/tension-cycle.json").read_text())
        self.assertEqual(d["uniform_interval_hz"],["5.5","7.839"])
        self.assertGreater(Decimal(d["tradeoff"]["necessarily_at_least_2_to_1_beat_hz"]),Decimal("4.7382257"))

    def test_shared_tuning_certificate(self):
        s=tuning_robust_shared.study()
        lo,hi=map(Decimal,s["certified_bracket_hz"])
        self.assertGreater(Decimal(s["stronger_cycle"]["square_frequency_drift_hz2_lower"]),0)
        self.assertEqual(len(s["stronger_cycle"]["edges"]),12)
        for direction in ("forward","reverse"):
            self.assertLess(Decimal(s[direction+"_worst_upper_hz"]),hi)
        self.assertLessEqual(hi-lo,Decimal("0.0000011"))

if __name__=="__main__":
    unittest.main()
