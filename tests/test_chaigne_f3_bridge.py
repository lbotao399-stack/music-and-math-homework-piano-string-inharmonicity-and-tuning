"""Tests for the measured upright F3 mobility bound replay."""
import math
import unittest

from scripts.chaigne_f3_bridge import bridge_bounds


class ChaigneF3BridgeTest(unittest.TestCase):
    def test_readout_and_constant_dashpot_obstruction(self):
        rows = bridge_bounds()
        expected = [(1000,.05496842105263,.23557894736842,.04897967076909),
                    (3400,.35336842105263,.78526315789474,.14694375955209)]
        self.assertEqual(len(rows), 2)
        self.assertLess(rows[0][2], rows[1][1])
        for row, ref in zip(rows, expected):
            self.assertTrue(all(math.isclose(a,b,rel_tol=1e-10) for a,b in zip(row,ref)))
