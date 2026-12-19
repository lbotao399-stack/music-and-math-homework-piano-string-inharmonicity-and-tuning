import unittest
import numpy as np

from scripts.beat_minimax import (beat_matrix, minimax_hz, moving_tension_rates,
                                  tension_drift_bounds, two_edge_closed_form, study)
from scripts.tuning_graph import C, Edge


class BeatMinimaxTests(unittest.TestCase):
    def test_octave_closed_formula_and_dual(self):
        notes=[57,69]
        b=[.0004,.0004]
        H=beat_matrix(notes,b,[Edge(57,69,2,1,1),Edge(57,69,4,2,1)])
        high,rate=two_edge_closed_form(220,*b)
        F, r, y, cert=minimax_hz(H,0,220.)
        self.assertAlmostEqual(F[1],high)
        self.assertAlmostEqual(r,rate)
        self.assertAlmostEqual(cert,rate)
        np.testing.assert_allclose(H@F,[rate,-rate],atol=1e-11)
        np.testing.assert_allclose(H[:,1]@y,0.,atol=1e-14)

    def test_boxed_certificate_and_positive_tuning(self):
        H=np.array([[-2.,1.],[-4.2,2.]])
        F,r,y,cert=minimax_hz(H,0,220.,(np.array([210.,400.]),np.array([230.,450.])))
        self.assertAlmostEqual(F[1],450.)
        self.assertAlmostEqual(r,24.)
        self.assertAlmostEqual(cert,r)

    def test_uniform_tension_drift(self):
        notes=[57,69]
        B=[.00044,.0011]
        ET=np.array([220.,440.])
        edges=[Edge(57,69,2,1,1),Edge(57,69,4,2,1)]
        H=beat_matrix(notes,B,edges)
        np.testing.assert_allclose(moving_tension_rates(notes,B,edges,ET,ET),H@ET,atol=1e-12)
        bound=tension_drift_bounds(notes,B,edges,ET,10.)
        for d in np.random.default_rng(1999).uniform(-10,10,(80,2)):
            F=ET*np.exp(d/C)
            self.assertTrue(np.all(abs(moving_tension_rates(notes,B,edges,ET,F)-H@F)<=bound))

    def test_study(self):
        d=study()
        self.assertAlmostEqual(d["hz_minimax"]["max_hz"],d["hz_minimax_within_10c"]["max_hz"],8)
        self.assertAlmostEqual(d["dual_hz"],d["boxed_dual_hz"],8)
        self.assertGreaterEqual(d["moving_tension_interval_hz"][0],5.53)
        self.assertLessEqual(d["moving_tension_interval_hz"][1],6.39)
        self.assertLess(d["hz_minimax"]["max_hz"],d["cents_least_squares"]["max_hz"])
        self.assertLess(d["cents_least_squares"]["weighted_rms_cent"],d["hz_minimax_within_10c"]["weighted_rms_cent"])


if __name__=="__main__":
    unittest.main()
