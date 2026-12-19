"""Render the two 3 s envelope comparisons; keep the assignment key private."""
from argparse import ArgumentParser
import csv
from math import comb
from pathlib import Path
from random import Random
import wave

import numpy as np

T = 3.
GATE = .025
RATE = 48000
SLOW = .526263522
FAST = 1.023983485
RMS = .12


def gate(t):
    return np.sin((np.pi/2)*np.minimum(1., np.minimum(t/GATE, (T-t)/GATE)))**2


def weighted_integral(nu):
    """Integral of gate(t)^4 exp((-4+i*nu)t); exact gate Fourier expansion."""
    s = complex(-4., nu)
    def span(q, length):
        return np.expm1(q*length)/q
    def edge(q):
        # sin^8(pi*t/(2*GATE)) has Fourier modes k*pi/GATE, -4 <= k <= 4.
        return sum((-1.)**k*comb(8,4-k)*span(q+1j*k*np.pi/GATE,GATE)
                   for k in range(-4,5))/256
    return edge(s) + np.exp(s*GATE)*span(s,T-2*GATE) + np.exp(s*T)*edge(-s)


def score_coefficients(b, ratio):
    """J_phi^2 = c + Re(z exp(2i*phi))."""
    V = 2*ratio/(1+ratio**2)
    norm = weighted_integral(0).real
    m1 = weighted_integral(2*np.pi*b)/norm
    m2 = weighted_integral(4*np.pi*b)/norm
    return .5*V**2*(1-abs(m1)**2), .5*V**2*(m2-m1*m1)


def phase_margin(first, second):
    c,z = score_coefficients(*first)
    d,w = score_coefficients(*second)
    return c-d-abs(z-w)


def samples(t, b, ratio, phi, carrier_phi):
    lo = 2*np.pi*(440-b/2)*t + carrier_phi
    hi = 2*np.pi*(440+b/2)*t + carrier_phi + phi
    y = gate(t)*np.exp(-t)*(np.cos(lo)+ratio*np.cos(hi))
    return y*(RMS/np.sqrt(np.mean(y*y)))


def prepare(out, key, seed):
    if out.resolve() in key.resolve().parents:
        raise ValueError("keep the answer key outside the listener directory")
    out.mkdir(parents=True,exist_ok=True)
    key.parent.mkdir(parents=True,exist_ok=True)
    rng = Random(seed)
    t = np.arange(round(RATE*T))/RATE
    trials = []
    for kind, weak_rate in (("fixed",SLOW),("reversal",FAST)):
        # A/B order and weaker line orientation are crossed once per comparison.
        # Complementary phases represent both signs of initial envelope slope.
        for reverse in (False,True):
            midpoint = rng.uniform(0,2*np.pi)
            for high_weak,shift in ((True,0.),(False,np.pi)):
                weak = (weak_rate,.25 if high_weak else 4.)
                strong = (SLOW,1.)
                trials.append((kind, (weak,strong) if reverse else (strong,weak),
                               (midpoint+shift)%(2*np.pi), rng.uniform(0,2*np.pi)))
    rng.shuffle(trials)
    with key.open("w",newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["file","comparison","beat_Hz","high_over_low","relative_phase_rad","carrier_phase_rad"])
        for i,(kind,pair,phi,carrier) in enumerate(trials,1):
            for label,(b,ratio) in zip("AB",pair):
                y = samples(t,b,ratio,phi,carrier)
                if np.max(np.abs(y)) >= 1.:
                    raise ValueError("clipping")
                name = f"{i:02}-{label}.wav"
                with wave.open(str(out/name),"wb") as wav:
                    wav.setparams((1,2,RATE,0,"NONE","not compressed"))
                    wav.writeframes(np.rint(y*32767).astype("<i2").tobytes())
                writer.writerow([name,kind,b,ratio,phi,carrier])


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--key",type=Path,required=True)
    p.add_argument("--seed",type=int,required=True)
    a = p.parse_args()
    prepare(a.out,a.key,a.seed)
