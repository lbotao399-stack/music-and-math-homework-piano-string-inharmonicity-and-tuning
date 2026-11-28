import unittest
from decimal import Decimal as D

from scripts.tension_cycle import (A4, P, box, candidate, lower_certificate,
                                  study, upper_certificate)


class TensionCycleTests(unittest.TestCase):
    def test_directed_interval_arithmetic(self):
        for x, y in [("2", "7"), ("-2", "7"), ("2","-7"), ("-2","-7")]:
            a,b=P(x),P(y)
            q=a/b
            assert q.lo<=q.hi
            r=q*b
            self.assertLessEqual(r.lo,D(x))
            self.assertGreaterEqual(r.hi,D(x))
        s=P(2).sqrt().powint(2)
        self.assertLess(s.lo,D(2))
        self.assertGreater(s.hi,D(2))

    def test_both_sides(self):
        d=study()
        l,u=map(D,d["bracket_hz"])
        self.assertEqual(u-l,D(".000001"))
        self.assertGreater(D(d["lower_certificate"]["cycle_drift_hz2_lower"]),D(".009"))
        self.assertGreater(D(d["lower_certificate"]["cycle_derivative_lower"]),D("1.007"))
        for key in ("upper_residual_hz","reverse_sweep_upper_residual_hz"):
            self.assertLess(D(d[key]),u)

    def test_reject_bad_witness(self):
        alpha,lo,hi=box()
        with self.assertRaises(AssertionError):
            lower_certificate(P("6.227"),alpha)
        f,_=candidate()
        f[A4]="440.1"
        with self.assertRaises(AssertionError):
            upper_certificate(f,alpha,lo,hi,P("6.226083"))


if __name__=="__main__":
    unittest.main()
