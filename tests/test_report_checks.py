"""Check listening demonstration frequencies and selection without model leakage."""
import tempfile
import unittest
import wave
from pathlib import Path
import numpy as np
from scripts.octave_listening import examples, render
from scripts.iowa_crosscheck import classify, summarize


class ReportChecks(unittest.TestCase):
    def test_octave_listening_tradeoff_and_format(self):
        v=[abs(h[0]-l[0]) for _,l,h in examples()]
        self.assertAlmostEqual(v[0],.263815,places=6)
        self.assertAlmostEqual(v[1],0.)
        self.assertGreater(v[2],1.)
        self.assertAlmostEqual(v[3],0.,places=9)
        self.assertGreater(v[4],.5)
        with tempfile.TemporaryDirectory() as d:
            render(Path(d),seconds=1,rate=8000)
            with wave.open(str(Path(d)/"01-strict-octave-2v1.wav"),"rb") as f:
                self.assertEqual((f.getnchannels(),f.getnframes()),(1,8000))

    def test_wav_recovers_beat_period_without_frequency_inputs(self):
        from scipy.signal import hilbert, find_peaks
        with tempfile.TemporaryDirectory() as d:
            render(Path(d),seconds=14,rate=8000)
            for name, expected in [("01-strict-octave-2v1",.263815),
                                   ("03-same-tuning-4v2",1.579422),
                                   ("05-now-2v1-beats",.789238)]:
                with wave.open(str(Path(d)/(name+".wav")),"rb") as f:
                    rate=f.getframerate()
                    y=np.frombuffer(f.readframes(f.getnframes()),dtype="<i2")
                env=np.abs(hilbert(y.astype(float)))
                start=rate//8
                ids,_=find_peaks(-env[start:-start],distance=rate//3,prominence=9000)
                self.assertGreaterEqual(len(ids),3)
                self.assertAlmostEqual(rate/np.median(np.diff(ids)),expected,delta=.002)

    def test_peak_consensus_flags_failure(self):
        g=np.empty((4,4,2))
        g[:,:,0]=[100,200,300,400]
        g[:,:,1]=.02
        g[-1,1,0]=202.
        g[-1,2,1]=.002
        f,spread,amp,k=classify(g)
        np.testing.assert_array_equal(k,[True,False,False,True])
        self.assertIsNone(summarize(np.arange(1,5),f,k))

    def test_unequal_stiffness_octave_threshold(self):
        from scripts.tuning_graph import shift
        k = np.arange(1, 9)
        b = .0004
        self.assertTrue(np.all(np.diff(shift(b, 2*k) - shift(3*b, k)) > 0))
        self.assertTrue(np.all(np.diff(shift(b, 2*k) - shift(5*b, k)) < 0))
        np.testing.assert_allclose(shift(b, 2*k) - shift(4*b, k),
                                   shift(b, 2), rtol=1e-13)

    def test_blind_pairs_match_rms_without_clipping(self):
        import csv
        from scripts.octave_blind_pairs import prepare
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            key = root/"key.csv"
            listen = root/"listen"
            prepare(listen, key, 8831)
            with key.open() as f:
                rows = list(csv.DictReader(f))
            self.assertEqual([r["anonymous"] for r in rows],
                             ["1-A.wav", "1-B.wav", "2-A.wav", "2-B.wav"])
            self.assertEqual(sum(abs(float(r["beat_Hz"])) < 1e-8 for r in rows), 2)
            for f in listen.iterdir():
                with wave.open(str(f), "rb") as w:
                    x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float)
                    rate = w.getframerate()
                self.assertLess(np.max(np.abs(x)), 32767)
                self.assertAlmostEqual(np.sqrt(np.mean(x[rate:-rate]**2)), 7000, places=1)

    def test_maps_holdout_inventory_and_octave_contrast(self):
        import csv
        from itertools import groupby
        from scripts.maps_octave_contrast import contrasts
        report = Path(__file__).resolve().parents[1]
        with (report/"data/maps-crosscheck.csv").open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 72)
        self.assertEqual(len({r["source_sha256"] for r in rows}), 9)
        counts = []
        for _, rr in groupby(rows, lambda r: (r["note"], r["dynamic"])):
            z = list(rr)
            k = np.array([int(q["accepted"]) != 0 for q in z])
            v = summarize(np.arange(1,9), np.array([float(q["consensus_Hz"]) for q in z]), k)
            counts.append(v is not None and v[2] < v[1])
        self.assertEqual(sum(counts), 7)
        d = {(i,j,l): v for i,j,l,v in contrasts(rows)}
        m = d[("A3", "A4", "M")]
        self.assertAlmostEqual(m[0], 2.395, places=3)
        self.assertAlmostEqual(m[1], 2.512, places=3)
        self.assertTrue(all(u > 0 for u in m[2:]))
        self.assertLess(min(d[("A3","A4","P")][2:]), 0.)
        self.assertIsNone(d[("A2","A3","M")])

    def test_octave_view_recombination_and_late_failure(self):
        import csv
        from scripts.maps_octave_contrast import VIEWS
        from scripts.maps_octave_sensitivity import bounds, case_rows
        report = Path(__file__).resolve().parents[1]
        with (report/"data/maps-crosscheck.csv").open() as f:
            cases = {(i,j,d): np.array([[float(r[v]) for v in VIEWS] for r in rr])
                     for i,j,d,rr in case_rows(csv.DictReader(f))}
        mf = cases[("A3","A4","M")]
        a,b,c = bounds(mf)
        self.assertGreater(a[0],0)
        self.assertGreater(b[0],0)
        self.assertLess(c[0],0)
        self.assertAlmostEqual(b[1],4.367,places=3)
        np.testing.assert_allclose(bounds(mf*np.array([1.02,1.02,.99,.99])[:,None]),
                                   bounds(mf), atol=1.e-10)
        a,b,_ = bounds(cases[("A3","A4","F")])
        self.assertGreater(a[0],0)
        self.assertLess(b[0],0)
        with (report/"data/maps-late-octaves.csv").open() as f:
            late = list(csv.DictReader(f))
        self.assertEqual(len(late),16)
        mf2 = next(r for r in late if (r["pair"],r["dynamic"],r["note"],r["partial"])
                   == ("A3-A4","M","A4","2"))
        self.assertEqual(mf2["accepted"],"0")
        self.assertGreater(float(mf2["spread_cent"]),6.)
