"""Predict an octave contrast from odd partials and test on four disjoint even partials."""
import argparse
import csv
import hashlib
import io
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from scipy.io.wavfile import read as read_wav

from scripts.maps_crosscheck import ZIPRanges
from scripts.iowa_crosscheck import RATE, WINDOWS, classify, spectral_peaks, summarize

# Locked before waveform retrieval. Include the new A1 boundary check and
# one chromatic pitch class in five other octaves; do not change by outcome.
SELECTION = (("A1", 33), ("C3", 48), ("C4", 60), ("C5", 72), ("C6", 84), ("C7", 96))
ORDERS = np.arange(1, 9)
GRID = tuple((s, t) for s in (4., 6., 8.) for t in (.002, .003, .004))


def evaluate(key_midi):
    key, midi = key_midi
    nominal = 440 * 2**((midi-69)/12)
    results = []
    with ZipFile(ZIPRanges()) as archive:
        match = re.compile(rf"MAPS_ISOL_NO_([PMF])_S([01])_M{midi}_ENSTDkCl\.wav")
        takes = sorted((m[1], int(m[2]), src) for src in archive.namelist()
                       if (m := match.fullmatch(Path(src).name)))
        if [x[0] for x in takes] != ["F", "M", "P"]:
            raise ValueError(f"unexpected normal-note inventory for {key}: {takes}")
        for dynamic, pedal, src in takes:
            wav = archive.read(src)  # ZIP CRC verified
            rate, audio = read_wav(io.BytesIO(wav))
            if rate != RATE or audio.ndim != 2 or audio.shape[1] != 2 or audio.dtype != np.int16:
                raise ValueError(f"unexpected WAV format for {src}")
            audio = audio.astype(float)/32768
            grid = np.asarray([spectral_peaks(audio[:, ch], a, b, nominal, ORDERS)
                               for ch in (0, 1) for a, b in WINDOWS])
            consensus, _, _, keep = classify(grid)
            fit = summarize(ORDERS, consensus, keep)
            results.append((key,midi,dynamic,pedal,grid,consensus,keep,fit,src,hashlib.sha256(wav).hexdigest()))
    return results




from scripts.iowa_pilot import estimate, predict


def delta(f, g):
    return 1200*np.log2((f[7]/f[3])/(g[3]/g[1]))


def model(f, keep):
    odd = (ORDERS % 2 == 1) & keep
    return predict(ORDERS, *estimate(ORDERS[odd], f[odd]))


def run_octaves(handle, workers=6):
    names = ("lower", "upper", "dynamic", "lower_pedal", "upper_pedal", "status",
             "measured_cent", "odd_only_predicted_cent", "view_lower_cent", "view_upper_cent",
             "lower_sha256", "upper_sha256")
    with ThreadPoolExecutor(max_workers=workers) as pool:
        rows = {(r[1], r[2]): r for batch in pool.map(evaluate, SELECTION) for r in batch}
    out = csv.writer(handle, lineterminator="\n")
    out.writerow(names)
    for a,b in ((48,60), (60,72), (72,84), (84,96)):
        for dyn in "FMP":
            x,y = rows[a,dyn], rows[b,dyn]
            keep_x,keep_y = x[6],y[6]
            values = [""]*4
            if x[3] != y[3]:
                status = "pedal-mismatch"
            elif x[7] is None or y[7] is None:
                status = "insufficient-train-or-test"
            elif not (keep_x[3] and keep_x[7] and keep_y[1] and keep_y[3]):
                status = "missing-even-partial"
            else:
                status = "evaluable"
                # Keep paired frequencies within each note view, allow independent
                # view choice between the two recordings. These are not confidence intervals.
                ratio_x = x[4][:,7,0]/x[4][:,3,0]
                ratio_y = y[4][:,3,0]/y[4][:,1,0]
                values = [format(v, ".12g") for v in (
                    delta(x[5],y[5]), delta(model(x[5],keep_x),model(y[5],keep_y)),
                    1200*np.log2(ratio_x.min()/ratio_y.max()),
                    1200*np.log2(ratio_x.max()/ratio_y.min()))]
            out.writerow([x[0],y[0],dyn,x[3],y[3],status,*values,x[9],y[9]])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, default=Path("data/maps-expanded-octaves.csv"))
    cli.add_argument("--workers", type=int, default=6)
    opts = cli.parse_args()
    with opts.out.open("w", newline="") as f:
        run_octaves(f, opts.workers)
