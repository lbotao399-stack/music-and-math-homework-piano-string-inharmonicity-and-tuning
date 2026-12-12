"""Same-input Rigaud–David–Daudet baseline. Run from repository root."""
import argparse
import csv
import json
from math import erf, fsum, log, log1p, prod, sqrt
from pathlib import Path

def rows(s):
    return list(csv.DictReader(s.splitlines()))

def run(keys, edge_rows):
    b = {int(r["midi"]): float(r["synthetic_B"]) for r in keys}
    assert set(b) == set(range(21, 109)) and len(keys) == 88
    assert len(edge_rows) == 316

    def shift(i, n):
        return 600 / log(2) * (log1p(n*n*b[i]) - log1p(b[i]))

    def rigaud(kappa, center=60, width=25):
        def increment(i):
            rho = 1 + kappa / 2 * (1 - erf((i-center)/width))
            # Eq. (6) converted from ideal F0 to actual first partial.
            return shift(i, 2*rho) - shift(i+12, rho)
        a = {69: 0.0}
        for i in range(57, 20, -12):
            a[i] = a[i+12] - increment(i)
        for i in range(69, 97, 12):
            a[i+12] = a[i] + increment(i)
        def interpolate(i):
            return a[i] if i in a else fsum(
                v * prod((i-k)/(j-k) for k in a if k != j) for j,v in a.items()
            )
        return {i: interpolate(i) for i in b}

    def metrics(x):
        def partial(i, n):
            return n * 440 * 2**((i-69)/12 + (x[i]+shift(i,n))/1200)
        data = []
        for e in edge_rows:
            i, j, p, q = (int(e[k]) for k in ("lower_midi","upper_midi","p","q"))
            w = float(e["weight"])
            d = 1200*log(p/q, 2)-100*(j-i)+shift(i,p)-shift(j,q)
            assert abs(d-float(e["target_cents"])) < 2e-11
            h = abs(partial(i,p)-partial(j,q))
            data.append((x[j]-x[i]-d, h, w, [i,j,p,q], e["kind"]))
        worst = max(data, key=lambda z: z[1])
        return dict(
            weighted_rms_cent=sqrt(fsum(z[0]**2*z[2] for z in data)/fsum(z[2] for z in data)),
            rms_beat_hz=sqrt(fsum(z[1]**2 for z in data)/len(data)),
            max_beat_hz=worst[1], worst_edge=worst[3], endpoints_cent=[x[21],x[108]],
            offset_range_cent=[min(x.values()),max(x.values())],
            family_max_hz={kind:max(z[1] for z in data if z[4]==kind)
                           for kind in sorted({z[4] for z in data})},
        )
    assert max(abs(x) for x in rigaud(0).values()) > 0
    methods = {
        "equal_temperament": dict.fromkeys(b,0.0),
        "existing_weighted_cents_ls": {int(z["midi"]):float(z["base_cents"]) for z in keys},
        "rigaud_2013_typical_unfitted": rigaud(3.5),
        "rigaud_constant_rho1_control": rigaud(0),
    }
    for x in methods.values():
        assert abs(x[69]) < 1e-12
    result = {k: metrics(v) for k,v in methods.items()}
    mesh = [(k/40, metrics(rigaud(k/40))) for k in range(141)]
    admissible = [(k,m) for k,m in mesh if max(map(abs,m["offset_range_cent"])) <= 10]
    result["rigaud_within_10c_mesh"] = {
        "center": 60, "width": 25, "kappa_mesh": [0, 3.5, 0.025],
        "within_10c_candidates": len(admissible),
        "best_on_mesh_in_cents": min(admissible, key=lambda z: z[1]["weighted_rms_cent"]),
        "best_on_mesh_in_max_hz": min(admissible, key=lambda z: z[1]["max_beat_hz"]),
    }
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--keys", type=Path, default=Path("data/synthetic-tuning.csv"))
    p.add_argument("--edges", type=Path, default=Path("data/synthetic-tuning-edges.csv"))
    p.add_argument("--output", type=Path)
    a=p.parse_args()
    out=json.dumps(run(rows(a.keys.read_text()),rows(a.edges.read_text())),indent=2)+"\n"
    if a.output:
        a.output.write_text(out,encoding="utf-8")
    else:
        print(out,end="")

if __name__=="__main__":
    main()
