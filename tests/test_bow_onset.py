import unittest
from fractions import Fraction as F

import numpy as np

from scripts.bow_onset import P,coincident_onset,crossings,numerator,quartic,routh


class TestBowOnset(unittest.TestCase):
    def test_three_exact_brackets(self):
        for p in P.values():
            z=crossings(p)
            self.assertEqual(len(z),3)
            for c in z:
                self.assertLess(numerator(p,c.x_lo)*numerator(p,c.x_hi),0)
                self.assertLess(c.g_hi-c.g_lo,F(1,10**6))

    def test_first_gain_and_frequency_switch(self):
        a,b=(crossings(p)[0] for p in P.values())
        self.assertAlmostEqual(a.gain,.02999915,places=8)
        self.assertAlmostEqual(b.gain,.02666621,places=8)
        self.assertAlmostEqual(a.omega,2.09986144,places=8)
        self.assertAlmostEqual(b.omega,1.00005866,places=8)

    def test_routh_and_direct_poles_on_both_sides(self):
        for p in P.values():
            c=crossings(p)[0]
            gl,gu=c.g_lo-F(1,10**5),c.g_hi+F(1,10**5)
            self.assertTrue(all(x>0 for x in routh(p,gl)))
            self.assertTrue(all(x>0 for x in routh(p,gu)[:-1]))
            self.assertLess(routh(p,gu)[-1],0)
            self.assertLess(max(np.roots([1.,*map(float,quartic(p,gl))]).real),0)
            self.assertGreater(max(np.roots([1.,*map(float,quartic(p,gu))]).real),0)

    def test_two_pair_onset_between_tested_locations(self):
        a,g,z=coincident_onset()
        self.assertTrue(.25<a<1/3)
        self.assertEqual(g,F(4,125))
        self.assertTrue(1<z[0]<1.001 and 2.099<z[1]<2.1)
