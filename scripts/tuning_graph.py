"""Reproducible log-frequency tuning, with an independent cycle certificate."""
from dataclasses import dataclass
from pathlib import Path
import argparse
import csv
import json
import numpy as np

C = 1200 / np.log(2)


def shift(b, partial):
    """Cents above partial * measured fundamental, not the flexible limit."""
    b, n = np.asarray(b, float), np.asarray(partial, float)
    if np.any(~np.isfinite(b)) or np.any(b < 0) or np.any(~np.isfinite(n)) or np.any(n < 1) or np.any(n != np.floor(n)):
        raise ValueError("B >= 0 and positive integer partial orders required")
    return (C / 2) * (np.log1p(n*n*b) - np.log1p(b))


@dataclass(frozen=True)
class Edge:
    lo: int
    hi: int
    p: int
    q: int
    weight: float
    kind: str = ""


def problem(midi, b, edges):
    midi, b = np.array(midi), np.asarray(b)
    if midi.ndim != 1 or len(midi) != len(b) or len(set(midi.tolist())) != len(midi):
        raise ValueError("bad note list")
    idx = {key: i for i, key in enumerate(midi)}
    a, d, w = np.zeros((len(edges), len(midi))), [], []
    for r, e in enumerate(edges):
        if e.hi <= e.lo or not np.isfinite(e.weight) or e.weight <= 0:
            raise ValueError("ordered notes and positive finite weights required")
        i, j = idx[e.lo], idx[e.hi]
        a[r, i], a[r, j] = -1, 1
        d.append(C * np.log(e.p/e.q) - 100*(e.hi-e.lo) + shift(b[i], e.p) - shift(b[j], e.q))
        w.append(e.weight)
    return a, np.array(d), np.array(w)


def solve(a, d, w, anchor):
    """Unique anchored least-squares solution; reject disconnected graphs."""
    g = np.delete(a, anchor, axis=1)
    x0, _, rank, singular = np.linalg.lstsq(np.sqrt(w)[:, None] * g, np.sqrt(w)*d, rcond=None)
    if rank != g.shape[1]:
        raise ValueError("graph disconnected; fix one reference per component")
    x = np.insert(x0, anchor, 0.)
    return x, a @ x - d, singular


def cycle_project(a, d, w):
    """Project sqrt(W)d into ker((sqrt(W)D)^T), with independent SVD."""
    b = np.sqrt(w)[:, None] * a
    u, s, _ = np.linalg.svd(b, full_matrices=True)
    rank = np.count_nonzero(s > max(b.shape)*np.finfo(float).eps*s[0]) if s.size else 0
    cyc = u[:, rank:]
    return (cyc @ (cyc.T @ (np.sqrt(w)*d))) / np.sqrt(w)


def synthetic_profile(midi):
    """Illustrative only: two broad shoulders, not a measured piano."""
    x = np.asarray(midi, float)
    return 7e-5 + 3.6e-4*np.exp(-(x-21)/13) + 1.5e-3*np.exp((x-108)/14)


def keyboard_edges(midi):
    tuning_rules = [(12, 2, 1, 4, "octave 2:1"), (12, 4, 2, 2, "octave 4:2"),
                    (7, 3, 2, 1, "fifth 3:2"), (5, 4, 3, 1, "fourth 4:3")]
    keys = set(midi)
    return [Edge(int(i), int(i+interval), p, q, w, kind)
            for i in midi for interval, p, q, w, kind in tuning_rules if i+interval in keys]


def save_study(out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    out = Path(out)
    (out/"figures").mkdir(parents=True, exist_ok=True)
    (out/"data").mkdir(parents=True, exist_ok=True)
    midi = np.arange(21, 109)
    b = synthetic_profile(midi)
    edges = keyboard_edges(midi)
    a, d, w = problem(midi, b, edges)
    anchor = 69-21
    x, e, singular = solve(a, d, w, anchor)
    xb, eb, _ = solve(a, d, np.array([20 if z.kind == "octave 4:2" else z.weight for z in edges]), anchor)
    xc, ec, _ = solve(a, d, np.array([20 if z.kind == "octave 2:1" else z.weight for z in edges]), anchor)
    er = cycle_project(a, d, w)
    assert np.max(np.abs(er+e)) < 5e-10
    with (out/"data"/"synthetic-tuning.csv").open("w", newline="") as f:
        h = csv.writer(f, lineterminator="\n")
        h.writerow(["midi","synthetic_B","base_cents","prefer_4_2_cents","prefer_2_1_cents"])
        h.writerows(zip(midi,b,x,xb,xc))
    with (out/"data"/"synthetic-tuning-edges.csv").open("w", newline="") as f:
        h = csv.writer(f, lineterminator="\n")
        h.writerow(["lower_midi","upper_midi","p","q","weight","target_cents","signed_residual_cents","kind"])
        h.writerows((z.lo,z.hi,z.p,z.q,z.weight,t,r,z.kind) for z,t,r in zip(edges,d,e))
    stats=dict(edges=len(edges),weighted_rms_et=float(np.sqrt(np.dot(w,d*d)/sum(w))),
               weighted_rms_fit=float(np.sqrt(np.dot(w,e*e)/sum(w))),
               max_cycle_replay_error=float(np.max(np.abs(er+e))),
               offsets={str(int(k)):float(x[k-21]) for k in [21,33,69,81,93,108]},
               endpoint_ranges=[[float(row[0]),float(row[-1])] for row in [x,xb,xc]],
               smallest_weighted_singular=float(singular[-1]))
    (out/"data"/"synthetic-tuning-summary.json").write_text(json.dumps(stats, indent=2)+"\n")
    with plt.rc_context({"svg.hashsalt":"music-and-math-tuning-v1","font.size":10}):
        fig, axes=plt.subplots(2,1,figsize=(9,6.3),sharex=True,layout="constrained")
        ax, bx=axes
        ax.plot(midi,x,label="Baseline: octave 2:1 / 4:2 weights 4 / 2",color="#173b67",lw=2.3)
        ax.plot(midi,xb,label="Stronger preference for octave 4:2",color="#ba5719",lw=1.8)
        ax.plot(midi,xc,label="Stronger preference for octave 2:1",color="#0b825e",lw=1.8)
        ax.axhline(0,color="0.5",lw=.8,ls="--");ax.axvline(69,color="0.7",lw=.7)
        ax.set(ylabel="Offset from equal temperament (cents)",title="An 88-key tuning compromise (synthetic B profile; not a measured Railsback curve)")
        ax.legend(frameon=False,fontsize=8)
        for name,color in zip(("octave 2:1","octave 4:2","fifth 3:2","fourth 4:3"),("#173b67","#ba5719","#0b825e","#8b3f7e")):
            sel=[i for i,z in enumerate(edges) if z.kind==name]
            bx.scatter([edges[i].lo for i in sel],e[sel],s=10,label=name,color=color,alpha=.76)
        bx.axhline(0,color="0.5",lw=.8,ls="--")
        bx.set(xlabel="MIDI note (A0 = 21, A4 = 69, C8 = 108)",ylabel="Baseline signed mismatch (cents)")
        bx.legend(frameon=False,fontsize=8,ncols=4)
        svg = out/"figures"/"tuning-compromise.svg"
        fig.savefig(svg, metadata={"Date": None})
        svg.write_text("\n".join(line.rstrip() for line in svg.read_text().splitlines()) + "\n")
        plt.close(fig)
    return stats


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,default=Path("."))
    print(json.dumps(save_study(p.parse_args().out),indent=2))
