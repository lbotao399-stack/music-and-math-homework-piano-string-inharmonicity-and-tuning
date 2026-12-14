"""Replay Hinrichsen-style entropy search on the same synthetic 88-key input."""
import argparse
import csv
import json
import random
from pathlib import Path

import numpy as np

def entropy_primitive(x):
    # 0 log 0 := 0. Tiny negative roundoff from removal is clipped.
    y = np.maximum(x, 0)
    return y * np.log(np.where(y > 0, y, 1))

def power_response(f):
    f2 = f*f
    r = 12200**2*f2**2 / ((f2+20.6**2)*(f2+12200**2) *
                         np.sqrt((f2+107.7**2)*(f2+737.9**2)))
    return r*r

def prepare(b, exponent, partials=32):
    n = np.arange(1, partials+1)
    f = 440*2.0**((np.arange(21, 109)-69)/12)
    mult = n * np.sqrt((1+b[:,None]*n*n)/(1+b[:,None]))
    hz = f[:,None]*mult
    shapes = []
    for tones in hz:
        keep = tones <= 10000
        modes = n[keep]
        bins = np.rint(1200*np.log2(tones[keep]/10)).astype(int)
        pw = modes.astype(float)**(-exponent)
        pw /= sum(pw)
        shapes.append((bins, pw*power_response(tones[keep])))
    return f, mult, shapes

def evaluate(shapes, offsets):
    p = np.zeros(12021)
    for (bins, w), x in zip(shapes, offsets):
        np.add.at(p, bins+x, w)
    mass = p.sum()
    return float(np.log(mass) - entropy_primitive(p).sum()/mass)

def optimize(shapes, seed, cap=10):
    x = np.zeros(88,dtype=int)
    z = np.zeros(12021)
    for bins, w in shapes:
        np.add.at(z, bins,w)
    mass = z.sum()
    rng = random.Random(seed)
    moves = [(i,d) for i in range(88) if i != 48 for d in [-1,1]]
    start = evaluate(shapes,x)
    accepts = sweeps = 0
    def step(i,d,apply):
        if not -cap <= x[i]+d <= cap:
            return False
        bins,w = shapes[i]
        old = bins+x[i]
        new = old+d
        j, inverse = np.unique(np.r_[old,new],return_inverse=True)
        delta = np.bincount(inverse,weights=np.r_[-w,w],minlength=len(j))
        trial = z[j] + delta
        gain = np.sum(entropy_primitive(trial)-entropy_primitive(z[j]))
        if gain <= 1e-12:
            return False
        if apply:
            z[j] = np.maximum(trial,0)
            x[i] += d
        return True
    while True:
        sweeps += 1
        rng.shuffle(moves)
        changes = sum(step(i,d,True) for i,d in moves)
        accepts += changes
        if not changes:
            break
    stop = evaluate(shapes,x)
    assert abs(stop-(np.log(mass)-entropy_primitive(z).sum()/mass)) < 1e-10
    assert not any(step(i,d,False) for i,d in moves)
    for i,d in moves:
        if -cap <= x[i]+d <= cap:
            y=x.copy()
            y[i]+=d
            assert evaluate(shapes,y) >= stop - 1e-11
    return x, dict(initial_entropy=start, final_entropy=stop, sweeps=sweeps, accepted_moves=accepts)

def metrics(f,mult,edges,x):
    tuned = f*2.0**(x/1200)
    i,j,p,q,w,target = edges.T
    i,j,p,q = (v.astype(int) for v in (i,j,p,q))
    residual = x[j]-x[i]-target
    hz = np.abs(tuned[i]*mult[i,p]-tuned[j]*mult[j,q])
    k = np.argmax(hz)
    return dict(weighted_rms_cent=float(np.sqrt(np.average(residual**2,weights=w))),
                rms_beat_hz=float(np.sqrt(np.mean(hz**2))), max_beat_hz=float(hz[k]),
                worst_edge=[int(i[k]+21),int(j[k]+21),int(p[k]+1),int(q[k]+1)],
                endpoint_offsets=[float(x[0]),float(x[-1])])

def run(key_file, edge_file):
    def read(path):
        with open(path, newline="", encoding="utf-8") as f:
            return list(csv.DictReader(f))
    keys = sorted(read(key_file),key=lambda r:int(r["midi"]))
    assert [int(r["midi"]) for r in keys] == list(range(21,109))
    b = np.array([float(r["synthetic_B"]) for r in keys])
    ls = np.array([float(r["base_cents"]) for r in keys])
    edges = np.array([[int(r["lower_midi"])-21,int(r["upper_midi"])-21,int(r["p"])-1,
                       int(r["q"])-1,float(r["weight"]),float(r["target_cents"])]
                      for r in read(edge_file)])
    assert len(edges)==316
    result={}
    for exponent in (1,2,3):
        f,mult,shapes=prepare(b,exponent)
        methods = {"equal_temperament":metrics(f,mult,edges,np.zeros(88)),
                   "weighted_cents_ls":metrics(f,mult,edges,ls)}
        for seed in (0,1,2):
            x,diag=optimize(shapes,seed)
            methods[str(seed)]=dict(diag,**metrics(f,mult,edges,x),offsets_cent=x.tolist())
        result[str(exponent)]=methods
    return result

if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--keys", default="data/synthetic-tuning.csv")
    p.add_argument("--edges", default="data/synthetic-tuning-edges.csv")
    p.add_argument("--output", type=Path)
    a=p.parse_args()
    out=json.dumps(run(a.keys,a.edges),indent=2)+"\n"
    if a.output:
        a.output.write_text(out,encoding="utf-8")
    else:
        print(out,end="")

