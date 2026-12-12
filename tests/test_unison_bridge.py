import unittest

import numpy as np

from scripts.unison_bridge import F0, exact_roots, ordered, ritz_roots, weak_roots


class UnisonBridgeTests(unittest.TestCase):
    def test_exact_poles_against_independent_two_string_ritz(self):
        for detuning in (0,.12,.50,.68,.70,1.10,1.60):
            with self.subTest(detuning=detuning):
                exact=exact_roots(detuning)
                ritz=ordered(exact,ritz_roots(detuning,40))
                self.assertLess(max(abs(exact-ritz)), 1.0e-6)
                self.assertLess(max(exact.imag), 1e-10)

    def test_modal_convergence_near_close_poles(self):
        for detuning in (.68, .70):
            with self.subTest(detuning=detuning):
                exact = exact_roots(detuning)
                coarse = max(abs(exact - ordered(exact, ritz_roots(detuning, 40))))
                fine = max(abs(exact - ordered(exact, ritz_roots(detuning, 60))))
                self.assertLess(fine, coarse)
                self.assertLess(fine, 2e-7)

    def test_dark_branch_and_threshold_limit(self):
        poles=exact_roots(0)
        self.assertLess(min(abs(poles-2*np.pi*F0)), 1e-9)
        self.assertGreater(max(-poles.imag), 4)
        self.assertEqual(np.ptp(weak_roots(.60).real), 0)
        self.assertGreater(np.ptp(weak_roots(.60).imag), 1)
        self.assertGreater(np.ptp(weak_roots(.90).real), 1)
        self.assertEqual(np.ptp(weak_roots(.90).imag), 0)
