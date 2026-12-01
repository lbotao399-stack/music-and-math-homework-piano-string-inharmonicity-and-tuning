import math
import unittest

import numpy as np
from scipy.integrate import quad

from scripts.beat_envelope import Pair, octave_demo


class BeatEnvelopeTest(unittest.TestCase):
    def test_direct_weighted_least_squares(self):
        for A,B,g,h,T,f in [(1,1,.4,.9,1.3,.53),
                            (3,1,.3,2.1,.63,1.1),
                            (.2,1.4,0,.2,3.4,.13),
                            (1,1,0,0,1.,1.43)]:
            dt=2*math.pi*f
            W=lambda t: math.exp(-2*(g+h)*t)
            S=quad(W,0,T)[0]
            baseline=lambda t: (A*A*math.exp(-2*g*t)+B*B*math.exp(-2*h*t))/2
            n=quad(lambda t: baseline(t)**2,0,T)[0]
            ss=0.
            for phi in 2*np.pi*np.arange(20)/20:
                c=quad(lambda t: W(t)*math.cos(dt*t+phi),0,T)[0]/S
                ss+=quad(lambda t: W(t)*(math.cos(dt*t+phi)-c)**2,0,T)[0]/20
            self.assertAlmostEqual(Pair(A,B,g,h).score(f,T),A*B*math.sqrt(ss/n),12)

    def test_limits_scaling_and_small_frequency(self):
        p=Pair(4,1,1,1)
        self.assertEqual(p.score(0,.4),0)
        self.assertEqual(Pair(3,0,1,0).score(2),0)
        self.assertAlmostEqual(p.score(.7,50),p.score(.7))
        self.assertAlmostEqual(p.score(.7,2),Pair(4e-60,1e-60,1,1).score(.7,2))
        self.assertAlmostEqual(p.ceiling(),8/(17*math.sqrt(2)))
        q=Pair(1,1,0,0)
        self.assertAlmostEqual(q.score(1e-8,1)/(2*math.pi*1e-8),1/math.sqrt(24))

    def test_monotone_inversion_and_finite_nonmonotonicity(self):
        p=Pair(1,2,.1,.2)
        for T in [.1,1.3,3.]:
            U=1/T
            values=[p.score(x,T) for x in np.linspace(0,U,52)]
            self.assertTrue(all(a<b for a,b in zip(values,values[1:])))
            self.assertAlmostEqual(p.budget(p.score(U*.62,T),T,U),U*.62,12)
        self.assertAlmostEqual(p.budget(p.score(.4)),.4)
        self.assertTrue(math.isinf(p.budget(p.ceiling())))
        with self.assertRaises(ValueError): p.budget(.1,1,1.00001)
        q=Pair(1,1,.015,.02)
        self.assertGreater(q.score(1,1),q.score(1.4303,1))

    def test_octave_counterexample(self):
        d=octave_demo()
        self.assertAlmostEqual(d["beat_hz_solution"]["a4_hz"],440.790078875096,8)
        weak=d["weak_4_2_partial"]
        self.assertAlmostEqual(weak["a4_hz"],440.5413680157984,8)
        self.assertLess(weak["max_index"],weak["max_index_at_beat_hz_solution"])
        self.assertGreater(max(weak["beats_hz"]),max(d["beat_hz_solution"]["beats_hz"]))


if __name__=="__main__":
    unittest.main()
