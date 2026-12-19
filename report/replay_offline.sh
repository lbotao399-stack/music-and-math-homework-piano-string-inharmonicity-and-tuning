#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export MPLBACKEND=Agg PYTHONHASHSEED=0 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
scratch="$(mktemp -d)"
trap 'rm -rf "$scratch"' EXIT
export MPLCONFIGDIR="$scratch/mpl"
python -m unittest discover -s tests -v
python scripts/tuning_graph.py --out "$scratch"
python scripts/inharmonicity_study.py --out "$scratch"
python -m scripts.peak_error_propagation > "$scratch/data/peak-error-propagation.json"
python -m scripts.plath_leave_strike < data/plath-crosscheck.csv > "$scratch/data/plath-leave-strike.json"
python - "$scratch" <<'PY'
import csv
import json
import math
import re
import sys
from pathlib import Path

base=Path("data")
fresh=Path(sys.argv[1])/"data"

def compare(old, new, label):
    if isinstance(old, dict):
        assert isinstance(new, dict) and old.keys()==new.keys(), label
        for k in old:
            compare(old[k], new[k], (label,k))
    elif isinstance(old, list):
        assert isinstance(new, list) and len(old)==len(new), label
        for i, (a, b) in enumerate(zip(old,new)):
            compare(a,b,(label,i))
    elif isinstance(old,int) or old is None:
        assert old==new,(label,old,new)
    else:
        try:
            a,b=float(old),float(new)
        except (TypeError,ValueError):
            assert old==new,(label,old,new)
        else:
            assert math.isclose(a,b,rel_tol=2e-7,abs_tol=1e-10),(label,old,new)

for name in ("synthetic-tuning.csv","synthetic-tuning-edges.csv",
             "synthetic-inharmonicity-study.csv","synthetic-inharmonicity-summary.csv",
             "synthetic-tuning-summary.json","peak-error-propagation.json","plath-leave-strike.json"):
    def read(path):
        with path.open(encoding="utf-8", newline="") as f:
            return json.load(f) if path.suffix==".json" else list(csv.reader(f))
    compare(read(base/name),read(fresh/name),name)
    print("Reproduced:", name)

for target in re.findall(r'\]\(((?:docs|data|figures|report)/[^() ]+)\)', Path("REPORT.md").read_text(encoding="utf-8")):
    assert Path(target).is_file(), f"Missing report evidence: {target}"

for title in ("tuning-compromise","inharmonicity-study"):
    path=fresh.parent/"figures"/(title+".svg")
    assert path.stat().st_size>1000 and "<svg" in path.read_text(encoding="utf-8"), path
print("Report source links and both regenerated figures verified.")
PY
