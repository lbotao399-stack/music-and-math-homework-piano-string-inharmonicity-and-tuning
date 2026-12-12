"""Offline guard against target-frequency leakage to the neighbor stiffness fit."""
import csv
import io
import unittest
from unittest.mock import patch

import numpy as np

from scripts import maps_neighbor_key_holdout as model


def replay(perturb=False):
    n = model.ORDERS

    def evaluate(key_midi):
        key, midi = key_midi
        active = midi in (21, 22, 23)
        b = {21: .0002, 22: .0004, 23: .0006}.get(midi, 0)
        f = 100 * n * np.sqrt(1+b*n*n)
        if perturb and midi == 22:
            f[n%2==0] *= 1.005
        return key, midi, 0, f, np.full(len(n), active), f"hash{midi}"

    out = io.StringIO()
    with patch.object(model, "evaluate", evaluate):
        model.run_transfer(out,workers=1)
    return {int(row["midi"]):row for row in csv.DictReader(io.StringIO(out.getvalue()))}


class KeyTransferLeakage(unittest.TestCase):
    def test_target_even_peaks_change_error_not_transferred_b(self):
        before,after=replay()[22],replay(True)[22]
        self.assertEqual(before["status"],"evaluable")
        self.assertEqual(after["status"],"evaluable")
        self.assertEqual(before["interpolated_B"],after["interpolated_B"])
        self.assertAlmostEqual(float(before["interpolated_B"]),.0004,10)
        self.assertLess(float(before["rms_interpolated_cent"]),1e-7)
        self.assertGreater(float(after["rms_interpolated_cent"]),8.6)
        self.assertEqual([before[k] for k in ("left_train_sha256","test_sha256","right_train_sha256")],
                         ["hash21","hash22","hash23"])


if __name__ == "__main__":
    unittest.main()
