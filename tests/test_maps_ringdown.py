"""Algebraic and predictive checks with controls that share the WAV processing."""
import unittest

import numpy as np

from scripts.maps_ringdown import CARRIER, WINDOWS, demodulate, pair_scores, take_models


def synthetic(kind, noise=.02, seed=88129):
    rate = 44100
    t = np.arange(int(1.65*rate))/rate
    p = np.exp(t*(-3.2+2j*np.pi*(CARRIER-2.4)))
    q = np.exp(t*(-.90+2j*np.pi*(CARRIER-.72)))
    y=p[:,None]*np.array([.40+.03j, .15-.13j])
    if kind == "double":
        y+=q[:,None]*np.array([.23-.04j, -.08+.25j])
    elif kind == "chirp":
        # A single instantaneous line, not a sum of stationary decaying modes.
        y*=np.exp(1j*np.pi*1.8*t**2)[:,None]
    elif kind != "single":
        raise ValueError(kind)
    return demodulate(y.real+noise*np.random.default_rng(seed).normal(size=y.shape),rate)


class RingdownTests(unittest.TestCase):
    def test_controls_predict(self):
        for kind in ("single","double"):
            t,y=synthetic(kind)
            models=take_models(t,y)
            a,b = np.array(list(pair_scores(t,y,models)))[1:].mean(axis=(0,2))
            if kind == "single":
                self.assertLess(a, .20)
                self.assertGreater(b, .6*a)  # no false evidence from extra parameters
            else:
                self.assertLess(b,.10*a)
                np.testing.assert_allclose(models[1].params[:,1],[-2.4,-.72],atol=.02)
                np.testing.assert_allclose(models[1].params[:,0],[3.2,.9],atol=.08)

    def test_chirp_can_fit_training_better_without_reliable_prediction(self):
        t,y=synthetic("chirp")
        models=take_models(t,y)
        es=np.array(list(pair_scores(t,y,models))).mean(axis=2)
        self.assertLess(es[0,1], es[0,0])
        self.assertGreater(es[-1,1], es[-1,0])

    def test_translated_onset(self):
        from scripts.maps_ringdown import find_onset
        x=np.vstack((np.zeros((44100,2)), np.full((4410,2),.05)))
        self.assertEqual(find_onset(x,44100),1.0)

    def test_filter_windows_disjoint(self):
        from scripts.maps_ringdown import HALFWIDTH
        self.assertTrue(all(a[1]+HALFWIDTH<b[0]-HALFWIDTH for a,b in zip(WINDOWS,WINDOWS[1:])),
                        "FIR must not mix training and validation raw frames")

    def test_hankel_factorizations_and_repeated_root(self):
        a,b=.9+.1j,.79-.33j
        c,d=1.2-.7j,.6+.2j
        n=3
        h=lambda k:c*a**k+d*b**k
        self.assertAlmostEqual(abs(h(n)*h(n+2)-h(n+1)**2-c*d*(a*b)**n*(a-b)**2),0.)
        u,v=np.array([1,2j]),np.array([1j,1-1j])
        Y=lambda k:u*a**k+v*b**k
        self.assertAlmostEqual(abs(np.linalg.det(np.stack([Y(n),Y(n+1)],axis=1))-
                                   (a*b)**n*(b-a)*np.linalg.det(np.stack([u,v],axis=1))),0.)
        j=lambda k:(c+k*d)*a**k
        self.assertAlmostEqual(abs(j(n)*j(n+2)-j(n+1)**2+d*d*a**(2*n+2)),0.)


if __name__=="__main__":
    unittest.main()
