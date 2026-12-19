"""Verify held-out shape isolation and the locked Plath replay inventory."""
import csv
import math
from pathlib import Path
import unittest

from scripts.plath_leave_strike import evaluate, evidence


def make_takes(stiffness=0.0002):
    return {(25,j): {n:n*(100+j)*math.sqrt(1+stiffness*n*n) for n in range(1,7)}
            for j in range(4)}


class TestPlathLeaveStrike(unittest.TestCase):
    def test_shape_isolation(self):
        takes = make_takes()
        base = evaluate(takes)
        self.assertTrue(all(r["transfer_rms_cent"] < 1e-9 and
                            r["harmonic_rms_cent"] > 1 for r in base))
        takes[25,0][4] *= 1.01
        even_changed = evaluate(takes)
        self.assertEqual(base[1:],even_changed[1:])
        self.assertEqual(base[0]["donors"],even_changed[0]["donors"])
        self.assertGreater(even_changed[0]["transfer_rms_cent"],5)
        takes[25,0][3] *= 1.002
        odd_changed = evaluate(takes)
        self.assertEqual(odd_changed[0]["B"],even_changed[0]["B"])
        self.assertNotEqual(odd_changed[0]["transfer_rms_cent"],
                            even_changed[0]["transfer_rms_cent"])

    def test_tie_and_unevaluable(self):
        takes = make_takes(stiffness=0.)
        result = evaluate(takes)
        self.assertTrue(all(r["B"] == 0 and r["transfer_rms_cent"] ==
                            r["harmonic_rms_cent"] for r in result))
        del takes[25,0][2], takes[25,0][4], takes[25,0][6]
        self.assertEqual(evaluate(takes)[0]["status"],"not_evaluable")
        two_strikes = {k:v for k,v in takes.items() if k[1] < 2}
        self.assertTrue(all(r["status"] == "not_evaluable"
                            for r in evaluate(two_strikes)))

    def test_locked_archive_output(self):
        path = Path("data/plath-crosscheck.csv")
        with path.open(newline="") as f:
            takes = evidence(csv.reader(f))
        self.assertEqual(set(takes),{(k,t) for k in (25,37,49,61) for t in range(5)})
        result = evaluate(takes)
        self.assertEqual(len(result),20)
        self.assertTrue(all(r["transfer_rms_cent"] < r["harmonic_rms_cent"]
                            for r in result))
        for key, expected in (("harmonic_rms_cent",15.045904948387149),
                              ("transfer_rms_cent",1.846124982656165)):
            observed = math.sqrt(sum(r[key]**2 for r in result)/len(result))
            self.assertAlmostEqual(observed,expected,places=6)
        for row in result:
            self.assertTrue(all(t != row["take"] for t,_ in row["donors"]))
            self.assertTrue(all(n % 2 == 1 for n in row["odds"]))
            self.assertTrue(all(n % 2 == 0 for n in row["evens"]))
            if row.get("status") != "not_evaluable":
                self.assertTrue(math.isfinite(row["transfer_rms_cent"]))
                self.assertGreaterEqual(len(row["donors"]),2)


if __name__ == "__main__":
    unittest.main()
