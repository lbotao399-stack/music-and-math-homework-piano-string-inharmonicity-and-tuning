import unittest
import numpy as np
from scripts.iowa_pilot import estimate, predict


class IowaPilotTest(unittest.TestCase):
    def test_exact_recovery_from_odd_modes_and_even_holdout(self):
        n = np.arange(1,9)
        f = predict(n,np.log(440.7),.0013)
        use = n%2==1
        log_f, b = estimate(n[use],f[use])
        self.assertAlmostEqual(np.exp(log_f),440.7,8)
        self.assertAlmostEqual(b,.0013,10)
        np.testing.assert_allclose(predict(n[~use],log_f,b),f[~use],rtol=1e-10)

    def test_harmonic_reference_in_stiff_family(self):
        n=np.array([1,3,5])
        log_f,b=estimate(n,n*220.)
        self.assertLess(b,1e-7)
        np.testing.assert_allclose(predict(n,log_f,b),n*220.,rtol=1e-6)


if __name__ == "__main__":
    unittest.main()
