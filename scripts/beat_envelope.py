"""Carrier-averaged two-partial envelope, not an auditory threshold."""
import argparse
from dataclasses import dataclass
import json
import math
from pathlib import Path

from scipy.optimize import brentq


def _int_exp(k, T):
    if math.isinf(T):
        if k <= 0:
            raise ValueError("infinite observation needs decaying active partials")
        return 1 / k
    return -math.expm1(-k*T) / k if k else T


def _one_minus_sinc_sq(x):
    if abs(x) < 1e-3:
        return x*x*(1/3 + x*x*(-2/45 + x*x/315))
    return 1 - (math.sin(x)/x)**2


def _one_minus_sinh_ratio_sq(y):
    if y < 1e-3:
        return y*y*(1/3 + y*y*(-1/15 + 2*y*y/189))
    if y >= 350:
        return 1.0
    return 1 - (y/math.sinh(y))**2


@dataclass(frozen=True)
class Pair:
    A: float
    B: float
    gamma1: float
    gamma2: float

    def __post_init__(self):
        if not all(math.isfinite(x) and x >= 0 for x in
                   (self.A, self.B, self.gamma1, self.gamma2)):
            raise ValueError("amplitudes and decay rates must be finite and nonnegative")

    @property
    def a(self):
        return 2*(self.gamma1 + self.gamma2)

    def ceiling(self, T=math.inf):
        if not T > 0:
            raise ValueError("T must be positive")
        if not self.A or not self.B:
            return 0.0
        # Common-amplitude rescaling cancels in the dimensionless score.
        scale = max(self.A, self.B)
        A, B = self.A/scale, self.B/scale
        S = _int_exp(self.a, T)
        J = A**4*_int_exp(4*self.gamma1, T) + B**4*_int_exp(4*self.gamma2, T) + 2*A*A*B*B*S
        return math.sqrt(2*S)*A*B/math.sqrt(J)

    def score(self, hz, T=math.inf):
        if not math.isfinite(hz):
            raise ValueError("beat rate must be finite")
        L = self.ceiling(T)
        d = 2*math.pi*abs(hz)
        if not L or not d:
            return 0.0
        r = d / math.hypot(self.a, d)
        if math.isinf(T):
            return L*r
        vs = _one_minus_sinc_sq(d*T/2)
        vh = _one_minus_sinh_ratio_sq(self.a*T/2)
        return L*r*math.sqrt(vs + vh*(1-vs))

    def budget(self, s, T=math.inf, max_hz=None):
        """Exact feasibility inversion on infinity or an explicit first-lobe cap."""
        if not (math.isfinite(s) and s >= 0):
            raise ValueError("score budget must be finite and nonnegative")
        L = self.ceiling(T)
        if math.isinf(T):
            if s >= L:
                return math.inf
            return (self.a/(2*math.pi)) * s / math.sqrt((L-s)*(L+s))
        if max_hz is None or not 0 <= max_hz <= 1/(2*T):
            raise ValueError("finite inversion requires a hard cap <= 1/(2T)")
        if s >= self.score(max_hz,T):
            return max_hz
        return brentq(lambda u: self.score(u,T)-s, 0, max_hz, xtol=1e-14)


def octave_demo():
    """Synthetic fixed B per key, not estimated partial weights."""
    B=0.0004
    F=220.0
    def p(k):
        return k*math.sqrt((1+B*k*k)/(1+B))
    multiples = [p(1), p(2)]
    a3_partials = [F*p(2), F*p(4)]
    targets = [z/k for z,k in zip(a3_partials,multiples)]
    f0=sum(a3_partials)/sum(multiples)
    def beats(x):
        return [abs(k*x-r) for k,r in zip(multiples,a3_partials)]
    def result(a,b):
        def scores(x):
            u,v=beats(x)
            return [a.score(u),b.score(v)]
        x=brentq(lambda x: scores(x)[0]-scores(x)[1], *targets, xtol=1e-12)
        return {"a4_hz":x, "beats_hz":beats(x), "max_index":max(scores(x)),
                "max_index_at_beat_hz_solution":max(scores(f0))}
    a=Pair(1,1,1,1)
    return {"a3_hz":F, "B":B, "target_a4_hz":targets,
            "beat_hz_solution":{"a4_hz":f0,"beats_hz":beats(f0)},
            "equal_amplitudes_and_decay":result(a,a),
            "weak_4_2_partial":result(a,Pair(1,.25,1,1)),
            "fast_4_2_decay":result(a,Pair(1,1,3,3))}


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,default=Path("data/beat-envelope.json"))
    args=parser.parse_args()
    args.out.write_text(json.dumps(octave_demo(),indent=2)+"\n")
