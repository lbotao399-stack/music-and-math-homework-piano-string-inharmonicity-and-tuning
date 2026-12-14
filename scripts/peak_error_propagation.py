"""Per-recording held-out prediction robustness, conditional on peak boxes."""
import csv
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

VIEWS = ("L_early_Hz", "L_late_Hz", "R_early_Hz", "R_late_Hz")
def cents(f):
    return 1200 * math.log2(f)

def linear(bounds, weights):
    return (sum(w * x[w < 0] for w, x in zip(weights, bounds)),
            sum(w * x[w >= 0] for w, x in zip(weights, bounds)))

def assess(rows, pad=0.):
    if pad < 0 or not math.isfinite(pad):
        raise ValueError("pad must be nonnegative and finite")
    odd = sorted(n for n in rows if n % 2)
    even = sorted(n for n in rows if not n % 2)
    if len(odd) < 2 or not even:
        return {"status": "not_evaluable"}
    # First and last accepted odd partial are chosen by order, not fit quality.
    i,j = odd[0],odd[-1]
    fac = 2 ** (pad / 1200)
    def box(n):
        lo,hi = min(rows[n])/fac,max(rows[n])*fac
        if not 0 < lo <= hi or not math.isfinite(hi):
            raise ValueError("invalid frequency bounds")
        return lo,hi
    t = [box(n) for n in (i,j)]
    y = [((lo/n)**2,(hi/n)**2) for n,(lo,hi) in zip((i,j),t)]
    d = j*j-i*i
    a = linear(y, (j*j/d,-i*i/d))
    b = linear(y, (-1/d,1/d))
    row = {"train": [i,j], "test": even}
    if a[0] <= 0 or b[0] < 0:
        return dict(row,status="physical_fit_not_certified")
    h = linear([tuple(cents(f/n) for f in win) for n,win in zip((i,j),t)],(.5,.5))
    lower,upper = 0.,0.
    out = {}
    for n in even:
        w = (n*n-i*i)/d
        slo,shi = linear(y,(1-w,w))
        p = tuple(cents(n*math.sqrt(k)) for k in (slo,shi))
        q = tuple(cents(n)+k for k in h)
        z = tuple(cents(k) for k in box(n))
        # For every fixed observation z, optimize squared residual over each
        # predictor interval separately.  Breakpoints occur at predictor
        # endpoints and midpoints; the difference on each open piece is at
        # most quadratic. Include stationary points of the single quadratic
        # pieces (which are already among the predictor endpoints).
        def res(x, interval):
            lo,hi = interval
            return max(0., lo-x, x-hi)**2, max(abs(lo-x),abs(hi-x))**2
        cuts = sorted(set(z + tuple(x for win in (p,q) for x in (*win,sum(win)/2) if z[0]<=x<=z[1])))
        bounds = (min(res(x,q)[0]-res(x,p)[1] for x in cuts),
                  max(res(x,q)[1]-res(x,p)[0] for x in cuts))
        lower += bounds[0]
        upper += bounds[1]
        out[n] = {"stiff_width_cent": p[1]-p[0], "harmonic_width_cent": q[1]-q[0],
                  "advantage_cent2_bounds": bounds}
    gain = (lower/len(even),upper/len(even))
    status = "stiff_certified" if gain[0]>1e-8 else "harmonic_certified" if gain[1]<-1e-8 else "undecided"
    return dict(row,status=status,B_bounds=(max(0.,b[0])/a[1],b[1]/a[0]),
                advantage_cent2_bounds=gain,partials=out)

def replay(path):
    groups = defaultdict(dict)
    with path.open(newline="") as f:
        for r in csv.DictReader(f):
            key = "/".join([r["note"]]+[r[k] for k in ("dynamic","pedal") if k in r])
            g = groups[key]
            if r["accepted"] == "1":
                g[int(r["partial"])] = tuple(float(r[v]) for v in VIEWS)
    return {"sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "results": {k:{str(p):assess(v,p) for p in (0.,.25,.5,1.)}
                        for k,v in sorted(groups.items())}}

def run():
    out = {}
    for src in ("iowa-crosscheck.csv","maps-crosscheck.csv"):
        out[src] = replay(Path("data")/src)
    print(json.dumps(out,indent=2,sort_keys=True,allow_nan=False))

if __name__ == "__main__":
    run()
