import csv
import math
from pathlib import Path
import tempfile
import unittest
import wave

import numpy as np
from scipy.integrate import quad

from scripts.envelope_blind_pairs import (
    T, GATE, RATE, SLOW, FAST, RMS, gate, phase_margin, prepare, score_coefficients
)


class TestEnvelopeBlindPairs(unittest.TestCase):
    def test_analytic_moments_against_direct_residual_quadrature(self):
        def integ(f):
            return quad(f,0,T,points=[GATE,T-GATE],epsabs=2e-13,epsrel=2e-13)[0]
        w = lambda t: gate(t)**4 * math.exp(-4*t)
        W = integ(w)
        for b,r in [(0,1),(SLOW,1),(SLOW,.25),(FAST,4)]:
            c,z = score_coefficients(b,r)
            for phi in np.arange(12)*(.37):
                cos = lambda t: math.cos(2*math.pi*b*t+phi)
                avg = integ(lambda t:w(t)*cos(t))/W
                direct = (2*r/(1+r*r))**2 * integ(lambda t:w(t)*(cos(t)-avg)**2)/W
                self.assertAlmostEqual(c+(z*np.exp(2j*phi)).real,direct,places=12)

    def test_shared_versus_independent_initial_phase(self):
        self.assertAlmostEqual(phase_margin((SLOW,1),(FAST,.25)),.028680,places=6)
        c,z = score_coefficients(SLOW,1)
        d,w = score_coefficients(FAST,.25)
        self.assertLess(c-abs(z),d+abs(w))
        d,w = score_coefficients(SLOW,.25)
        self.assertGreater(c-abs(z),d+abs(w))

    def test_wav_level_headroom_and_blinding(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            key = root/"key.csv"
            prepare(root/"anonymous",key,105)
            with key.open() as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(len(rows),16)
            for a,b in zip(rows[::2],rows[1::2]):
                self.assertEqual(a["relative_phase_rad"],b["relative_phase_rad"])
                self.assertEqual(a["carrier_phase_rad"],b["carrier_phase_rad"])
                self.assertEqual(a["comparison"],b["comparison"])
            for kind in ("fixed","reversal"):
                weak = [r for r in rows if r["comparison"]==kind and r["high_over_low"]!="1.0"]
                self.assertEqual({(r["file"][-5],r["high_over_low"]) for r in weak},
                                 {(i,j) for i in "AB" for j in ("0.25","4.0")})
            for p in (root/"anonymous").glob("*"):
                with wave.open(str(p),"rb") as f:
                    self.assertEqual((f.getnchannels(),f.getsampwidth(),f.getframerate(),f.getnframes()),
                                     (1,2,RATE,round(T*RATE)))
                    x = np.frombuffer(f.readframes(round(T*RATE)),dtype="<i2")/32767
                self.assertLess(np.max(np.abs(x)),.60)
                self.assertAlmostEqual(np.sqrt(np.mean(x*x)),RMS,places=6)
