import unittest
import numpy as np
from scripts.tuning_graph import Edge, problem, shift, solve, cycle_project, synthetic_profile, keyboard_edges

class TuningTest(unittest.TestCase):
    def test_normalization(self):
        self.assertEqual(shift(.0004, 1), 0.)
        self.assertEqual(shift(0., 12), 0.)
        self.assertAlmostEqual(float(shift(.0004, 2)), 1.037702851, 8)
        with self.assertRaises(ValueError):
            shift(.001, 2.5)

    def test_octave_sign_is_rule_dependent(self):
        self.assertGreater(shift(.0004,4)-2*shift(.0004,2),0)
        self.assertLess(shift(.0001,4)-shift(.002,2),0)

    def test_parallel_analytic_conflict(self):
        a,d,w=problem([57,69],[.0004,.0004],[Edge(57,69,2,1,4),Edge(57,69,4,2,2)])
        x,e,_=solve(a,d,w,0)
        self.assertAlmostEqual(x[1],np.dot(w,d)/sum(w))
        self.assertAlmostEqual(np.dot(w,e*e),4/3*(d[1]-d[0])**2)
        np.testing.assert_allclose(e,-cycle_project(a,d,w),atol=2e-12)

    def test_zero_cycle_and_harmonic_limits(self):
        a,d,w=problem([57,64,69],[0,0,0],[Edge(57,64,3,2,1),Edge(64,69,4,3,1),Edge(57,69,2,1,1)])
        _,e,_=solve(a,d,w,0)
        np.testing.assert_allclose(e,0,atol=2e-12)

    def test_disconnection(self):
        a,d,w=problem([57,58,69], [.001]*3,[Edge(57,69,2,1,1)])
        with self.assertRaises(ValueError):
            solve(a,d,w,0)

    def test_keyboard_projection_and_anchor(self):
        m=np.arange(21,109);a,d,w=problem(m,synthetic_profile(m),keyboard_edges(m))
        x,e,_=solve(a,d,w,48)
        y,r,_=solve(a,d,w,0)
        self.assertEqual(len(d),316)
        np.testing.assert_allclose(a.T@(w*e),0,atol=1e-11)
        np.testing.assert_allclose(e,-cycle_project(a,d,w),atol=1e-11)
        np.testing.assert_allclose(e,r,atol=1e-11)
        self.assertLess(np.dot(w,e*e), np.dot(w,d*d))

if __name__ == "__main__":
    unittest.main()
