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
