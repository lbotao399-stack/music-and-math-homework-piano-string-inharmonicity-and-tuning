"""Same-input Giordano/Sethares amplitude-product octave baseline."""
import argparse
import csv
import json
from pathlib import Path

import numpy as np

try:
    from .hinrichsen_baseline import metrics, prepare
except ImportError:
    from hinrichsen_baseline import metrics, prepare

def kernel(low, high):
    u = 0.24*np.abs(low-high)/(0.021*np.minimum(low,high)+19)
    return np.exp(-3.5*u)*(-np.expm1(-2.25*u))

def octave_costs(low, high, shifts, exponents=(1,2,3)):
    # Section VI adjusts upper partial n additively by n times its fundamental move.
    l = low[low <= 10000]
    h = high[high <= 10000]
    n_l, n_h = np.arange(1,len(l)+1),np.arange(1,len(h)+1)
    df = high[0]*np.expm1(shifts*np.log(2)/1200)
    d = kernel(l[None,:,None], (h[None,:]+df[:,None]*n_h)[...,None,:])
    weights=[]
    for e in exponents:
        pl = n_l.astype(float)**(-e)
        ph = n_h.astype(float)**(-e)
        weights.append(np.sqrt((pl/pl.sum())[:,None]*(ph/ph.sum()))/2)
    return np.einsum("xij,kij->xk", d, np.array(weights))

def run(key_file, edge_file):
    with open(key_file,newline="",encoding="utf-8") as fp:
        keys=sorted(csv.DictReader(fp),key=lambda r:int(r["midi"]))
    assert [int(r["midi"]) for r in keys]==list(range(21,109))
    with open(edge_file,newline="",encoding="utf-8") as fp:
        edges=np.array([[int(r["lower_midi"])-21,int(r["upper_midi"])-21,int(r["p"])-1,
                         int(r["q"])-1,float(r["weight"]),float(r["target_cents"])]
                        for r in csv.DictReader(fp)])
    assert len(edges)==316
    f, mult, _=prepare(np.array([float(r["synthetic_B"]) for r in keys]),2)
    hz=f[:,None]*mult
    fine=np.arange(-320,321)/8
    coarse=fine[::2]
    fine_delta = np.empty((76,3))
    coarse_delta = np.empty((76,3))
    for i in range(76):
        costs=octave_costs(hz[i],hz[i+12],fine)
        fine_delta[i] = fine[np.argmin(costs,axis=0)]
        coarse_delta[i] = coarse[np.argmin(costs[::2],axis=0)]
    out={}
    for j,k in enumerate((1,2,3)):
        x=np.zeros(88)
        for i in range(38,-1,-1):
            x[i]=x[i+12]-fine_delta[i,j]
        for i in range(51,88):
            x[i]=x[i-12]+fine_delta[i-12,j]
        assert np.allclose(x[12:]-x[:-12],fine_delta[:,j],atol=1e-12,rtol=0)
        out[str(k)]=dict(**metrics(f,mult,edges,x),offsets_cent=x.tolist(),
                         box_violations=int(sum(np.abs(x)>10)),
                         octave_mesh_boundary_hits=int(sum(np.abs(fine_delta[:,j])==40)),
                         max_octave_refinement_cent=float(np.max(np.abs(fine_delta[:,j]-coarse_delta[:,j]))))
    return out

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--keys",default="data/synthetic-tuning.csv")
    p.add_argument("--edges",default="data/synthetic-tuning-edges.csv")
    p.add_argument("--output",type=Path)
    a=p.parse_args()
    out=json.dumps(run(a.keys,a.edges),indent=2)+"\n"
    if a.output:
        a.output.write_text(out,encoding="utf-8")
    else:
        print(out,end="")

