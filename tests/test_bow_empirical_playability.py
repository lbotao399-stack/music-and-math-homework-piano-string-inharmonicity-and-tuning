import hashlib
import io
import unittest

import numpy as np
from scipy.io import savemat

from scripts import bow_empirical_playability as bow


class BowEmpiricalTest(unittest.TestCase):
    def test_checked_in_snapshot(self):
        rows = bow.load_snapshot()
        self.assertEqual(len(rows), 8)
        self.assertEqual([sum(r[3] for r in rows if r[0] == c) for c in (10, 29)],
                         [1033, 1879])
        self.assertTrue(all(r[4] < min(r[5], r[6]) for r in rows))

    def test_archive_digest_and_payload(self):
        data = np.ones((990, 3))
        output = io.BytesIO()
        savemat(output, {"matx": data})
        blob = output.getvalue()
        valid = hashlib.sha256(blob).hexdigest()
        np.testing.assert_array_equal(bow.decode_member(blob, valid), data)
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            bow.decode_member(blob, "0" * 64)

    def test_force_only_ignores_acceleration(self):
        rows = np.array([[.5, 1, 20], [2, 1, 4], [.5, 3, 25], [2, 3, 4]])
        self.assertTrue(np.all(bow.design(rows, True)[0] == bow.design(rows, True)[1]))
        fit = bow.predict(rows, rows, 10)
        self.assertGreater(fit[1], fit[0])
        self.assertGreater(fit[3], fit[2])
