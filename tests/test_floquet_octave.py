"""Checks tying the perturbative band calculation to separate ODE diagnostics."""
import unittest
import numpy as np
from scripts.floquet_octave import bands, discriminant, physical_example, polarization_floquet


class OctaveInstabilityTests(unittest.TestCase):
    def test_edge_asymptotics(self):
        eta = .004
        lo, hi = (np.asarray(bands(eta)) - eta / 12) / eta**2
        np.testing.assert_allclose([lo, hi], [1/128, 5/128], atol=.00042, rtol=0)

    def test_monodromy_inside_and_outside(self):
        eta = .08
        lo, hi = bands(eta)
        for b, inside in [(lo-(hi-lo)/2,False), ((lo+hi)/2,True), (hi+(hi-lo)/2,False)]:
            mat = discriminant(eta,b)
            self.assertAlmostEqual(np.linalg.det(mat),1.,places=10)
            self.assertEqual(abs(np.trace(mat)) > 2.,inside)

    def test_polarization_band_edges_and_damping(self):
        for eta in (.01, .12, .35):
            for delta in (0., eta/2):
                self.assertAlmostEqual(polarization_floquet(eta,delta)[0],-2.,places=10)
            self.assertLess(polarization_floquet(eta,eta/4)[0],-2.)
            self.assertGreater(polarization_floquet(eta,-eta/4)[0],-2.)
            self.assertGreater(polarization_floquet(eta,3*eta/4)[0],-2.)
        eta, delta, damping = .08, .02, .013
        damped = polarization_floquet(eta,delta,damping)[1]
        shifted = polarization_floquet(eta,delta-damping**2)[1]
        self.assertAlmostEqual(damped, shifted-damping,places=12)
        self.assertLess(damped,0.)

    def test_physical_window(self):
        example = physical_example()
        self.assertLess(example['lower_mm'], example['upper_mm'])
        self.assertTrue(2.9 < example['gap_width_um'] < 3.2)
        self.assertTrue(.010 < example['midpoint_undamped_growth_s_inv'] < .013)


if __name__ == '__main__':
    unittest.main()
