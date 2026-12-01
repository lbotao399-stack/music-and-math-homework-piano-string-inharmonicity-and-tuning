import unittest
import numpy as np
from scripts.axial_inertia import example, transfer


class AxialInertiaTests(unittest.TestCase):
    def test_transfer_sign_and_resonance(self):
        self.assertAlmostEqual(transfer(2., 4.),-1/3)
        self.assertAlmostEqual(transfer(4., 2.),4/3)
        with self.assertRaises(ValueError):
            transfer(2.,2.)

    def test_mode3_projection_independent_quadrature(self):
        from scipy.integrate import quad
        from scripts.floquet_octave import physical_example
        p = physical_example()
        L, rho, E = [p[k] for k in ("length_m","density_kg_m3","young_pa")]
        k = np.pi/L
        A = 1.73e-3
        s2 = (k*A)**2/8*transfer(880.,np.sqrt(E/rho)/L)
        f = lambda x: np.cos(3*k*x)*np.cos(k*x)*np.cos(2*k*x)
        a3 = -2/L*(E/rho)*3*k*k*A*s2*quad(f,0.,L)[0]
        self.assertAlmostEqual(a3,example()["mode3_initial_accel_m_s2"],places=8)

    def test_example_scales(self):
        p = example()
        self.assertAlmostEqual(p["axial_f_Hz"],6309.44,delta=.1)
        self.assertAlmostEqual(p["nonuniform_N"],.01772,places=5)
        self.assertAlmostEqual(p["pitch_change_cents"],-.0050,places=4)
        pairs = p["pairs_Hz_and_abs_transfer"]
        self.assertAlmostEqual(pairs[(6,7)][1],5.63,places=2)
        self.assertAlmostEqual(pairs[(7,8)][1],8.00,places=2)
