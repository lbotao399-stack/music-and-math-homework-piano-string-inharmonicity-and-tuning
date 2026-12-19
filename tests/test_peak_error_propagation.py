from math import sqrt
from random import Random
import unittest
from scripts.peak_error_propagation import assess, cents


class PeakErrorPropagation(unittest.TestCase):
    def test_harmonic_and_stiff_controls(self):
        for stiffness in (0., 0.0004):
            rows = {n: (100*n*sqrt(1+stiffness*n*n),) for n in (1,2,3,4,5)}
            result = assess(rows)
            self.assertEqual(result["status"], "stiff_certified" if stiffness else "undecided")
            if stiffness:
                h = sqrt(rows[1][0]*rows[5][0]/5)
                rows[2], rows[4] = (2*h,),(4*h,)
                self.assertEqual(assess(rows)["status"], "harmonic_certified")

    def test_joint_box_randomized_replay(self):
        rng = Random(54101)
        rows = {n: tuple((1 + p)*100*n*sqrt(1+.0004*n*n)
                             for p in (-.0007,.0007)) for n in (1,2,3,4,5,6)}
        pad = 0.25
        d = 2**(pad/1200)
        lower,upper = assess(rows,pad)["advantage_cent2_bounds"]
        for _ in range(1500):
            f = {n:rng.uniform(a/d,b*d) for n,(a,b) in rows.items()}
            y1,y5=f[1]**2,(f[5]/5)**2
            slope=(y5-y1)/24
            h=sqrt(f[1]*f[5]/5)
            adv=sum(cents(f[n]/(n*h))**2 -
                    cents(f[n]/(n*sqrt(y1+(n*n-1)*slope)))**2
                    for n in (2,4,6))/3
            self.assertLessEqual(lower-1e-8,adv)
            self.assertLessEqual(adv,upper+1e-8)


if __name__ == "__main__":
    unittest.main()
