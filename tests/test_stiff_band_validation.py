"""Exact edge and joint-only failure regressions for simultaneous pitch bands."""
from fractions import Fraction as F
from itertools import combinations
import unittest

from scripts.stiff_band_validation import evaluate, exact_required_scale


class StiffBandValidationTests(unittest.TestCase):
    def test_marginal_overlap_does_not_imply_joint_fit(self):
        # Anchor x=(f_n/n)^2 at n=1 to 10000, varying only the
        # allowed slope. Choose rational frequencies, not rounded roots.
        #
        # The n=2 upper bound forces b <= 6.67; the n=4 lower
        # bound forces b >= 8.024. The odd bands permit both separately.
        rows = [(1, F(100), F(100)), (3, F(300), F(303)),
                (2, F(200), F("200.20")), (4, F("402.40"), F("403.20"))]
        result = evaluate(rows)
        self.assertEqual(result["status"], "odd_feasible")
        self.assertEqual([x["gap_cent"] for x in result["heldout"]], [0, 0])
        self.assertFalse(result["joint_compatible_at_zero"])
        self.assertEqual(result["certificate_partials"], [1, 2, 4])
        cert = [row for row in rows if row[0] in result["certificate_partials"]]
        exact = exact_required_scale(rows)
        self.assertEqual(exact_required_scale(cert), exact)
        self.assertGreater(exact, 1)
        for pair in combinations(cert, 2):
            self.assertEqual(exact_required_scale(pair), 1)

    def test_harmonic_boundary_and_exact_downward_perturbations(self):
        # At b=0 both normalized peak frequencies are 1. If the
        # second drops, nonnegative b forces an exact common slack.
        for eps in [F(0), F(1, 10**8), F(1, 10**14)]:
            with self.subTest(eps=eps):
                f2 = 2*(1-eps)
                rows = [(1,F(1),F(1)),(2,f2,f2)]
                self.assertEqual(exact_required_scale(rows), 1/(1-eps)**2)
                self.assertEqual(exact_required_scale(rows[::-1]), 1/(1-eps)**2)
                self.assertEqual(exact_required_scale(rows) == 1, eps == 0)


class ExactOddClassification(unittest.TestCase):
    def test_odd_exact_classification_below_float_tolerance(self):
        eps = F(1, 10**14)
        f3 = 3*(1-eps)
        rows = [(1,F(1),F(1)),(2,F(2),F(2)),(3,f3,f3)]
        res = evaluate(rows)
        self.assertEqual(res["status"], "odd_infeasible")
        self.assertFalse(res["joint_compatible_at_zero"])
        self.assertEqual(F(res["joint_required_scale_exact"]), 1/(1-eps)**2)
        self.assertEqual(res["certificate_partials"], [1,3])

if __name__ == "__main__":
    unittest.main()
