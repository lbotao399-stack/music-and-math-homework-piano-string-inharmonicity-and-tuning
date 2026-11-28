import tempfile
from pathlib import Path
import unittest

import numpy as np

from scripts.bridge_loading import (CENTS, characteristic, exact_mode,
                                    normalized_correction, ritz_modes, example)


class BridgeChecks(unittest.TestCase):
    def test_rigid_limit_and_bridges_on_each_side_of_resonance(self):
        b=.0004
        n=5
        f0=n*np.sqrt(1+b*n*n)
        self.assertEqual(exact_mode(n,b,0.,.02),f0)
        self.assertLess(exact_mode(n,b,.0001,.02),f0)
        self.assertGreater(exact_mode(n,b,.0001,.09),f0)
        with self.assertRaises(ValueError):
            exact_mode(n,b,.0001,1/f0**2)
        self.assertAlmostEqual(characteristic(n*np.pi,b/np.pi**2,0.,.01),
                               0.,places=12)

    def test_first_order_with_quadratic_remainder(self):
        b,g,n=.0004,(220/2800)**2,8
        errors=[]
        for ep in (.00005,.000025,.0000125):
            rigid=.5*CENTS*np.log((1+b*n*n)/(1+b))
            normalized=CENTS*np.log(exact_mode(n,b,ep,g)/(n*exact_mode(1,b,ep,g)))
            errors.append(abs(normalized-rigid-normalized_correction(n,b,ep,g)))
        for first,second in zip(errors,errors[1:]):
            self.assertAlmostEqual(first/second,4.,delta=.03)

    def test_ritz_and_boundary_determinant_are_separate(self):
        b,eps,g=.0004,700/(5e6*.65),(220/2800)**2
        r=ritz_modes(100,b,eps,g)
        for n in range(1,9):
            f=exact_mode(n,b,eps,g)
            self.assertLess(np.min(abs(f-r))*220,1e-6)
        with tempfile.TemporaryDirectory() as p:
            rows=example(Path(p)/"out.csv")
        self.assertAlmostEqual(rows[-1][4],-.26722,places=5)
        self.assertAlmostEqual(rows[-1][6],-.00940,places=5)

    def test_degenerate_bridge_hybridization_has_square_root_gap(self):
        from scipy.optimize import brentq
        n,B=5,.0004
        s=n*np.pi; alpha=B/np.pi**2
        ref=s*np.sqrt(1+alpha*s*s)
        gamma=1/ref**2
        for eps in (2.e-4,5.e-5):
            b=B*n*n
            limit=s*np.sqrt(2*eps)
            f=lambda t:characteristic(t,alpha,eps,gamma)
            modes=[brentq(f,s-limit,s),brentq(f,s,s+limit)]
            eta=np.array([t*np.sqrt(1+alpha*t*t)/ref-1 for t in modes])
            gap=np.sqrt(2*eps*(1+b))
            self.assertAlmostEqual((eta[1]-eta[0])/gap,1.,delta=.005)
            self.assertTrue(eta[0] < 0 < eta[1])
