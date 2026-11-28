import unittest
import numpy as np
from scripts.polarization_ringdown import ringdown


class RingdownTests(unittest.TestCase):
    def test_zero_nonlinearity(self):
        t, gain, det = ringdown(f=110., eta=0., delta=.003, gamma_q=0.,
                                duration=.04)
        np.testing.assert_allclose(gain,1.,rtol=0.,atol=1e-8)
        np.testing.assert_allclose(det,1.,rtol=0.,atol=1e-8)

    def test_finite_gain_and_liouville_identity(self):
        t, gain, det = ringdown(duration=.8)
        t2, gain2, det2 = ringdown(duration=.8,steps_per_cycle=24)
        np.testing.assert_array_equal(t,t2)
        self.assertAlmostEqual(t[np.argmax(gain)],.6113,places=3)
        self.assertAlmostEqual(np.max(gain),2.1428,places=3)
        np.testing.assert_allclose(gain,gain2,rtol=0.,atol=1e-6)
        np.testing.assert_allclose(det,np.exp(-t),rtol=0.,atol=1e-7)
        np.testing.assert_allclose(det2,np.exp(-t),rtol=0.,atol=1e-7)
