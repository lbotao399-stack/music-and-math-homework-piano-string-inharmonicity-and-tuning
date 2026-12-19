"""Held-out within-take replay of the octave difference using disjoint late windows.

The two channels are not independent takes. Stiffness fits are not used.
"""
import argparse
import csv
import hashlib
from pathlib import Path

import numpy as np
from scipy.io.wavfile import read as read_wav

from scripts.iowa_crosscheck import RATE, classify, spectral_peaks
from scripts.maps_octave_sensitivity import case_rows, bounds
from scripts.tuning_graph import C

LATE = ((.83, 1.18), (1.18, 1.53))


def run(path, cache):
    records=[]
    with path.open() as f:
        for lo, hi, dyn, selected in case_rows(csv.DictReader(f)):
            v=[]
            kept=[]
            for key, src_rows in [(lo,selected[:2]), (hi,selected[2:])]:
                wav=cache / Path(src_rows[0]["archive_member"]).name
                assert all(hashlib.sha256(wav.read_bytes()).hexdigest() ==
                           r["source_sha256"] for r in src_rows)
                fs, x=read_wav(wav)
                assert fs==RATE and x.ndim==2 and x.shape[1]==2 and x.dtype==np.int16
                x=x.astype(float)/32768
                n=[int(r["partial"]) for r in src_rows]
                piano={"A2":110.,"A3":220.,"A4":440.}
                g=np.array([spectral_peaks(x[:,ch],a,b,piano[key],n)
                            for ch in (0,1) for a,b in LATE])
                f, spread, floor, accept=classify(g)
                v.extend(g[:,:,0].T)
                kept.extend(accept.tolist())
                for j, k in enumerate(n):
                    row=src_rows[j]
                    records.append((f"{lo}-{hi}",dyn,key,k,*g[:,j,0],*g[:,j,1],f[j],
                                    spread[j],floor[j],int(accept[j]),row["source_sha256"]))
            vv=np.asarray(v)
            if all(kept):
                consensus=C*np.mean(np.log(vv),axis=1) @ np.array([1.,-1.,-1.,1.])
                print(lo,hi,dyn,f"consensus {consensus:.3f}, ranges",
                      " / ".join(" ".join(f"{a:.3f}" for a in k) for k in bounds(vv)))
            else:
                print(lo,hi,dyn,"inconclusive, retained",kept)
    return records


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache",type=Path,default=Path(".maps-cache"))
    p.add_argument("--out",type=Path,default=Path("data/maps-late-octaves.csv"))
    a=p.parse_args()
    with a.out.open("w",newline="") as h:
        w=csv.writer(h,lineterminator="\n")
        labels=["L_083_118","L_118_153","R_083_118","R_118_153"]
        w.writerow(["pair","dynamic","note","partial",*[v+"_Hz" for v in labels],
                    *[v+"_relative_amp" for v in labels],"consensus_Hz","spread_cent",
                    "min_relative_amp","accepted","source_sha256"])
        w.writerows(run(Path("data/maps-crosscheck.csv"),a.cache))
