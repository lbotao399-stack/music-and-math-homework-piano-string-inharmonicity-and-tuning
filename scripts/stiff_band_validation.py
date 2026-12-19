#!/usr/bin/env python3
"""Deterministic simultaneous stiff-string bands; WAV-derived inputs are versioned CSVs."""
import argparse
import csv
import hashlib
import io
import json
import math
from collections import defaultdict
from itertools import combinations
from fractions import Fraction
from pathlib import Path
from statistics import median

VIEWS = ("L_early_Hz", "L_late_Hz", "R_early_Hz", "R_late_Hz")
EPS = 2e-11

def vertices(rows, scale, pad=0):
    # Coordinates a=(f*/scale)^2 and b=a B; exact model is y_n=a+n^2 b.
    lines = [(-1., 0., 0.), (0., -1., 0.)]
    for n, f0, f1 in rows:
        lo = (f0/(n*scale) * 2**(-pad/1200))**2
        hi = (f1/(n*scale) * 2**(pad/1200))**2
        lines.extend(((1., n*n, hi), (-1., -n*n, -lo)))
    points = []
    for (i,j,k), (l,m,n) in combinations(lines, 2):
        d = i*m-j*l
        if d == 0:
            continue
        a, b = (k*m-j*n)/d, (i*n-k*l)/d
        if all(x*a+y*b <= z+EPS for x,y,z in lines):
            points.append((max(0.,a), max(0.,b)))
    return points

def required_pad(rows, scale):
    if vertices(rows, scale):
        return 0.
    lo, hi = 0., 1.
    while not vertices(rows, scale, hi):
        hi *= 2
        if hi > 4096:
            raise ValueError("invalid or implausible peak list")
    for _ in range(50):
        mid = (lo+hi)/2
        if vertices(rows, scale, mid):
            hi = mid
        else:
            lo = mid
    return hi

def exact_required_scale(rows):
    """Find exact rational s=2**(pad/300) by upper-envelope minimization."""
    lows = [(n*n, (Fraction(lo)/n)**2) for n,lo,_ in rows]
    highs = [(n*n, (Fraction(hi)/n)**2) for n,_,hi in rows]
    # Multiply the model coordinates by sqrt(s). At each trial slope t>=0,
    # the least feasible intercept is max(0, low_i - t * n_i^2).
    lines = {(Fraction(0),Fraction(1))}
    for j,hi in highs:
        for i,lo in [(0,Fraction(0)),*lows]:
            lines.add(((j-i)/hi,lo/hi))
    pts = {Fraction(0)}
    for (a,b),(c,d) in combinations(lines,2):
        if a != c and (x := (d-b)/(a-c)) > 0:
            pts.add(x)
    # The objective is convex and piecewise linear, bounded below by 1.
    return min(max(a*x+b for a,b in lines) for x in pts)

def checked_pad(rows, scale):
    exact = exact_required_scale(rows)
    pad = 300*math.log2(float(exact))
    assert abs(pad-required_pad(rows, scale)) < 1e-7
    return exact, round(pad,9)

def rounded(xs):
    return [round(float(x), 9) for x in xs]

def interval(n, scale, poly):
    v = [n*scale*math.sqrt(a+n*n*b) for a,b in poly]
    return min(v), max(v)

def evaluate(rows):
    train = [r for r in rows if r[0]%2]
    test = [r for r in rows if not r[0]%2]
    out = {"train_odd":[r[0] for r in train], "test_even":[r[0] for r in test]}
    if len(train) < 2 or not test:
        out["status"] = "insufficient"
        return out
    scale = median((lo+hi)/(2*n) for n,lo,hi in train)
    poly = vertices(train, scale)
    odd,pad_odd = checked_pad(train, scale)
    exact,pad_joint = checked_pad(train+test, scale)
    out["odd_extra_each_side_cent"] = pad_odd
    out["joint_extra_each_side_cent"] = pad_joint
    out["joint_required_scale_exact"] = str(exact)
    out["joint_compatible_at_zero"] = exact == 1
    if exact > 1:
        # For bands in two variables, Helly gives an inconsistent subset
        # of at most three bands, intersecting each band with the quadrant.
        subsets = (s for k in range(1,4) for s in combinations(sorted(train+test),k))
        strongest,witness = max(((exact_required_scale(s),s) for s in subsets),
                                key=lambda q:(q[0],-len(q[1])))
        assert strongest == exact
        out["certificate_partials"] = [r[0] for r in witness]
    if odd > 1:
        out["status"] = "odd_infeasible"
        return out
    assert poly, "exactly feasible training must have a floating vertex"
    out["status"] = "odd_feasible"
    out["B_min"] = round(min(b/a for a,b in poly if a > EPS),12)
    out["B_max"] = (None if any(a <= EPS for a,b in poly) else round(max(b/a for a,b in poly),12))
    out["f1_Hz_interval"] = rounded(interval(1,scale,poly))
    out["heldout"] = []
    for n,lo,hi in test:
        p0,p1 = interval(n,scale,poly)
        gap = max(0., 1200*math.log2(lo/p1), 1200*math.log2(p0/hi))
        out["heldout"].append({"partial":n, "prediction_Hz":rounded((p0,p1)),
                              "measured_Hz":rounded((lo,hi)), "gap_cent":round(gap,9)})
    return out

def read_data(path):
    groups = defaultdict(list)
    raw = path.read_bytes()
    with io.StringIO(raw.decode("utf-8"), newline="") as f:
        for row in csv.DictReader(f):
            name = "/".join([row["note"]]+([row["dynamic"], row["pedal"]] if "dynamic" in row else []))
            groups[name]  # preserve failed takes
            if row["accepted"] != "1":
                continue
            freq = tuple(Fraction(row[v]) for v in VIEWS)
            assert all(math.isfinite(x) and x > 0 for x in freq)
            groups[name].append((int(row["partial"]), min(freq),max(freq)))
    return {"sha256":hashlib.sha256(raw).hexdigest(),
            "takes":{k:evaluate(sorted(v)) for k,v in sorted(groups.items())}}

def control():
    # Exact two-parameter harmonics without observation spread.
    scale=100.
    f=lambda n: 100*n*math.sqrt(1+.0004*n*n)
    rows=[(n,f(n)*(1-1e-9),f(n)*(1+1e-9)) for n in (1,3,4,5)]
    assert evaluate(rows)["joint_compatible_at_zero"]
    assert abs(evaluate(rows)["B_min"]-.0004) < 1e-9
    # Deliberately moved even line: odd inversion unchanged but joint fails.
    z=evaluate(rows+[(6,f(6)*1.005,f(6)*1.005)])
    assert not z["joint_compatible_at_zero"] and z["joint_extra_each_side_cent"] > 0
    nz = z["heldout"][-1]
    assert abs(nz["gap_cent"]-1200*math.log2(1.005)) < 1e-5
    # Construct marginal overlap with no common point: one fixed odd line
    # anchors y at n=1, the other permits B to vary. Targets pull B apart.
    obs=lambda n,B: 100*n*math.sqrt(1+B*(n*n-1))
    j=evaluate([(1,100,100),(3,obs(3,0),obs(3,.002)),
                (2,obs(2,.0003),obs(2,.0004)),(4,obs(4,.001),obs(4,.0012))])
    assert all(r["gap_cent"] == 0 for r in j["heldout"]) and not j["joint_compatible_at_zero"]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("files",nargs="*",type=Path)
    args=p.parse_args()
    control()
    out={str(x):read_data(x) for x in args.files}
    print(json.dumps(out,ensure_ascii=False,indent=2,sort_keys=True,allow_nan=False))

if __name__ == "__main__":
    main()
