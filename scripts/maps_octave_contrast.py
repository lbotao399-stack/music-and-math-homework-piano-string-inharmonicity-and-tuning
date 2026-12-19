"""Exploratory comparison of two all-even octave targets on the MAPS screen."""
import csv
from itertools import groupby
from pathlib import Path
import numpy as np

from scripts.iowa_crosscheck import summarize
from scripts.tuning_graph import C, shift

VIEWS = ("L_early_Hz", "L_late_Hz", "R_early_Hz", "R_late_Hz")


def contrasts(rows):
    groups = {(k, d): {int(r["partial"]): r for r in rr} for (k, d), rr
              in groupby(rows, lambda r: (r["note"], r["dynamic"]))}
    def fit(z):
        n = np.array(sorted(z))
        f = np.array([float(z[k]["consensus_Hz"]) for k in n])
        keep = np.array([int(z[k]["accepted"]) == 1 for k in n])
        return summarize(n, f, keep)
    for low, high in (("A2", "A3"), ("A3", "A4")):
        for dyn in "FMP":
            a, b = groups[(low, dyn)], groups[(high, dyn)]
            selected = (a[8], b[2], a[4], b[4])
            if not all(int(r["accepted"]) for r in selected) or fit(a) is None or fit(b) is None:
                yield low, high, dyn, None
                continue
            def delta(c):
                f, g, h, j = (float(q[c]) for q in selected)
                return C * np.log((f/h)*(g/j))
            bl, bh = fit(a)[0], fit(b)[0]
            pred = shift(bl, 8)-shift(bh, 4)-shift(bl, 4)+shift(bh, 2)
            yield low, high, dyn, (delta("consensus_Hz"), float(pred), *(delta(c) for c in VIEWS))


if __name__ == "__main__":
    with Path("data/maps-crosscheck.csv").open() as f:
        for a, b, d, vals in contrasts(csv.DictReader(f)):
            print(a, b, d, " ".join(f"{x:.3f}" for x in vals) if vals else "not evaluable")
