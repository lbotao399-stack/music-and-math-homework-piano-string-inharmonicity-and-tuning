"""Predict held-out stereo envelope from shared damped poles; no phase refitting."""
import argparse
import csv
from dataclasses import dataclass
import hashlib
from itertools import product
from pathlib import Path

import numpy as np
from scipy.io.wavfile import read as read_wav
from scipy.optimize import least_squares
from scipy.signal import fftconvolve, firwin

CARRIER = 880.0
WINDOWS = ((.14, .49), (.65, .95), (1.10, 1.45))
HALFWIDTH = .060


def find_onset(x, rate):
    """First 10-ms stereo RMS block above 3% of the maximum."""
    n = round(rate*.01)
    blocks = x[:len(x)//n*n].reshape(-1,n,2)
    q = rms(blocks, axis=(1,2))
    if q.max() <= 0:
        raise ValueError("no onset")
    return np.flatnonzero(q > .03*q.max())[0] * n / rate


def demodulate(x, rate, carrier=CARRIER):
    """One finite-support complex FIR, using no samples >HALFWIDTH away."""
    t = np.arange(len(x)) / rate
    h = firwin(2*int(HALFWIDTH*rate)+1, 26, fs=rate, window=("kaiser", 8.0))
    v = 2*x*np.exp(-2j*np.pi*carrier*t[:, None])
    baseband = fftconvolve(v, h[:, None], mode="same", axes=0)
    stride = max(1, round(rate/400))
    return t[::stride], baseband[::stride]


@dataclass
class Fit:
    params: np.ndarray       # rows (amplitude decay [1/s], detuning [Hz])
    residues: np.ndarray     # channels can have different complex weights

    def predict(self, t):
        return signal_matrix(self.params, t) @ self.residues


def signal_matrix(p, t):
    return np.exp(t[:, None]*(-p[None, :, 0] + 2j*np.pi*p[None, :, 1]))


def fit(t, y, poles, freq_bound=8):
    """Variable projection with fixed grids of starts; t=0 at train start."""
    scale = np.linalg.norm(y)
    if not scale > 0:
        raise ValueError("empty signal")
    x = y/scale

    def evaluate(p):
        A = signal_matrix(p.reshape(-1, 2), t)
        # Truncation only at close degeneracy, where pole residues are unstable.
        b = np.linalg.lstsq(A, x, rcond=1e-8)[0]
        return A@b - x, b

    def f(p):
        z, _ = evaluate(p)
        return np.r_[z.real.ravel(), z.imag.ravel()]

    grid = np.linspace(-freq_bound+.05, freq_bound-.05, 121)
    c = grid[np.argmax(np.sum(abs(np.exp(-2j*np.pi*grid[:,None]*t)@x)**2, axis=1))]
    if poles == 1:
        guesses = [np.array([g, c]) for g in (1., 8., 21.)]
    elif poles == 2:
        guesses = [np.array([g, c-d/2, h, c+d/2])
                   for d,(g,h) in product((.34, 1.1, 3.0, 7.0), ((2., 2.1), (2., 11.), (11., 2.)))]
        guesses += [np.array([2., c-.02, 10., c+.02])]
    else:
        raise ValueError("only one or two poles")
    lo = np.tile([0., -freq_bound], poles)
    hi = np.tile([35., freq_bound], poles)
    options = []
    for p in guesses:
        opt = least_squares(f, np.clip(p, lo+1e-4, hi-1e-4),
                            bounds=(lo, hi), max_nfev=150,
                            ftol=3e-9, xtol=3e-9, x_scale=np.tile([5., 1.], poles))
        options.append(opt)
    opt = min(options,key=lambda a:a.cost)
    _, b = evaluate(opt.x)
    p = opt.x.reshape(-1, 2)
    i = np.lexsort((p[:, 0], p[:, 1]))
    return Fit(p[i], b[i]*scale)


def rms(x, axis=None):
    return np.sqrt(np.mean(np.abs(x)**2, axis=axis))


def pair_scores(t, y, models):
    for a,b in WINDOWS:
        keep=(a<=t)&(t<b)
        target=y[keep]
        yield [(rms(m.predict(t[keep]-WINDOWS[0][0])-target,axis=0)/rms(target,axis=0))
               for m in models]


def take_models(t,y):
    a,b=WINDOWS[0]
    training=(a<=t)&(t<b)
    return [fit(t[training]-a, y[training], n) for n in (1,2)]


def run(cache, source, output):
    with source.open() as f:
        rows=sorted((r for r in csv.DictReader(f) if r["note"]=="A4" and r["partial"]=="2"),
                    key=lambda r:r["dynamic"])
    assert [r["dynamic"] for r in rows]==["F","M","P"]
    with output.open("w",newline="") as out:
        w=csv.writer(out,lineterminator="\n")
        w.writerow(["dynamic","input_channels","window_start_s","window_end_s","model","onset_s",
                    "error_L","error_R","frequency1_Hz","gamma1_s-1","frequency2_Hz","gamma2_s-1",
                    "amplitude_ratio_2_to_1","condition","out_of_band_L","out_of_band_R","source_sha256"])
        for r in rows:
            raw=cache/Path(r["archive_member"]).name
            assert hashlib.sha256(raw.read_bytes()).hexdigest()==r["source_sha256"]
            sr,x=read_wav(raw)
            assert x.ndim==2 and x.shape[1]==2 and x.dtype==np.int16
            x=x.astype(float)/32768.
            t,y=demodulate(x,sr)
            _,floor0=demodulate(x,sr,CARRIER-64)
            _,floor1=demodulate(x,sr,CARRIER+64)
            onset=find_onset(x,sr)
            t=t-onset
            for subset in ("LR","L","R"):
                ids=["LR".index(ch) for ch in subset]
                models=take_models(t,y[:,ids])
                scores=list(pair_scores(t,y[:,ids],models))
                for (a,b), es in zip(WINDOWS,scores):
                    k=(a<=t)&(t<b)
                    floor=np.sqrt((rms(floor0[k],0)**2+rms(floor1[k],0)**2)/2)/rms(y[k],0)
                    for m,(model,e) in enumerate(zip(models,es),1):
                        vals=[v for g,df in model.params for v in (CARRIER+df,g)]
                        amp=np.linalg.norm(model.residues,axis=1)
                        ratio=amp[1]/amp[0] if m==2 else ""
                        tr=(WINDOWS[0][0]<=t)&(t<WINDOWS[0][1])
                        cond=np.linalg.cond(signal_matrix(model.params,t[tr]-WINDOWS[0][0]))
                        errs=dict(zip(subset,e))
                        w.writerow([r["dynamic"],subset,a,b,m,onset,errs.get("L",""),errs.get("R",""),
                                    *vals,*(["",""] if m==1 else []),
                                    ratio,cond,*floor,r["source_sha256"]])


if __name__=="__main__":
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--cache",type=Path,default=Path(".maps-cache"))
    a.add_argument("--source",type=Path,default=Path("data/maps-crosscheck.csv"))
    a.add_argument("--out",type=Path,default=Path("data/maps-ringdown.csv"))
    p=a.parse_args()
    run(p.cache,p.source,p.out)
