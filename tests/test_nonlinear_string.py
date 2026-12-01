import unittest

import numpy as np

from scripts.nonlinear_string import (
    Wire, cents, duffing_frequency, energy, free_evolution, kick, modes,
    tension_increment, weak_cents,
)


class ExtensibleStringTest(unittest.TestCase):
    def setUp(self):
        self.wire = Wire()

    def test_linear_and_weak_limits(self):
        k, omega2 = modes(self.wire, 5)
        np.testing.assert_allclose(
            np.sqrt(omega2) / (2*np.pi),
            k * np.sqrt(self.wire.tension_N / self.wire.mass_per_length * (
                1 + self.wire.B * np.arange(1, 6)**2
            )) / (2*np.pi),
        )
        np.testing.assert_allclose(
            cents(duffing_frequency(self.wire, 5e-5), duffing_frequency(self.wire, 0)),
            weak_cents(self.wire, 5e-5),
            rtol=1e-5,
        )

    def test_exact_period_and_mode_invariance(self):
        times = np.linspace(0, 0.05, 101)
        sol = free_evolution(self.wire, 3, [.003, 0, 0], [0, 0, 0], times, crossing=True)
        self.assertEqual(float(np.max(np.abs(sol.y[[1, 2, 4, 5]]))), 0.0)
        self.assertAlmostEqual(1/np.mean(np.diff(sol.t_events[0])), duffing_frequency(self.wire, .003), places=7)

    def test_variational_force(self):
        k, om2 = modes(self.wire, 3)
        q = np.array([.001, .0004, -.0002])
        v = np.zeros(3)
        shifts = np.eye(3) * 1e-8
        fd = [(energy(self.wire, k, om2, q+s, v) - energy(self.wire, k, om2, q-s, v)) / 2e-8
              for s in shifts]
        mass = self.wire.mass_per_length * self.wire.length_m / 2
        exact = mass * (om2 + tension_increment(self.wire, k, q) * k**2 / self.wire.mass_per_length) * q
        np.testing.assert_allclose(fd, exact, rtol=1e-8)

    def test_modal_kick_node_and_scaling(self):
        v = kick(self.wire, 8, .003, center_fraction=.25)
        np.testing.assert_allclose(v[[3, 7]], 0.0, atol=1e-14)
        np.testing.assert_allclose(kick(self.wire, 8, .006, center_fraction=.25), 2*v)

    def test_damped_and_undamped_bookkeeping(self):
        n = 6
        times = np.linspace(0, .015, 51)
        k, om2 = modes(self.wire, n)
        for gamma in (0.0, 15.0):
            sol = free_evolution(self.wire, n, np.zeros(n), kick(self.wire, n, .004), times, damp_s=gamma)
            mechanical = energy(self.wire, k, om2, sol.y[:n], sol.y[n:2*n])
            if gamma:
                self.assertLess(mechanical[-1], mechanical[0] * .8)
                self.assertTrue(np.all(np.diff(sol.y[-1]) > 0))
            np.testing.assert_allclose((mechanical+sol.y[-1])/mechanical[0], 1, atol=2e-9, rtol=0)


if __name__ == "__main__":
    unittest.main()
