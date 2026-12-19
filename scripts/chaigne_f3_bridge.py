"""Replay the published-figure digitization and endpoint bounds."""
import csv
import math
from pathlib import Path

def bridge_bounds(path=None):
    if path is None:
        path = Path(__file__).resolve().parents[1] / "data" / "chaigne-f3-bridge.csv"
    out = []
    with path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            f, dlo, dhi, rlo, rhi = (float(row[k]) for k in (
                "f_hz", "mag_db_lo_re_1_s_per_kg", "mag_db_hi_re_1_s_per_kg",
                "re_lo_s_per_kg", "re_hi_s_per_kg"))
            ylo, yhi = 10**(dlo/20), 10**(dhi/20)
            if not (0 <= rlo <= min(rhi, yhi) and ylo <= yhi):
                raise ValueError("Inconsistent mobility readout")
            a = 746/.95
            out.append((f, a*rlo, a*min(rhi,yhi), a*math.sqrt(yhi*yhi-rlo*rlo)/(2*math.pi)))
    return out

if __name__ == "__main__":
    for row in bridge_bounds():
        print(*row, sep=",")
