"""Propagate view ranges for the four-frequency octave contrast without a sampling model."""
import csv
from itertools import groupby, product
from pathlib import Path

import numpy as np

from scripts.maps_octave_contrast import VIEWS
from scripts.tuning_graph import C


def bounds(f):
    """f is (low8, low4, high4, high2) × views, in Hz."""
    z = C*np.log(f)
    low, high = z[0]-z[1], z[2]-z[3]
    matched = low-high
    pairs = np.array([a-b for a,b in product(low, high)])
    mn, mx = z.min(axis=1), z.max(axis=1)
    box = (mn[0]-mx[1]-mx[2]+mn[3], mx[0]-mn[1]-mn[2]+mx[3])
    return (matched.min(), matched.max()), (pairs.min(), pairs.max()), box


def case_rows(rows):
    groups = {(k,d): {int(r["partial"]):r for r in g} for (k,d),g
              in groupby(rows, lambda r:(r["note"],r["dynamic"]))}
    for low, high in (("A2","A3"),("A3","A4")):
        for dyn in "FMP":
            a,b=groups[(low,dyn)],groups[(high,dyn)]
            selected=(a[8],a[4],b[4],b[2])
            if all(int(r["accepted"]) for r in selected):
                yield low, high, dyn, selected


def run(path):
    with path.open() as f:
        for lo, hi, dyn, selected in case_rows(csv.DictReader(f)):
            z = np.array([[float(r[k]) for k in VIEWS] for r in selected])
            s=lambda xx: " ".join(f"{q:.3f}" for q in xx)
            print(lo, hi, dyn, " / ".join(map(s,bounds(z))))


if __name__ == "__main__":
    run(Path("data/maps-crosscheck.csv"))
