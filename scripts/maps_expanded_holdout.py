"""Expand the fixed MAPS protocol to six additional notes; retain every normal take."""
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
            trials = [summarize(ORDERS, *classify(grid, s, t)[::3]) for s, t in GRID]
            valid = [q for q in trials if q is not None]
            results.append([key, midi, dynamic, pedal, " ".join(map(str, ORDERS[keep])),
                            *([""]*3 if fit is None else [format(f, ".12g") for f in fit]),
                            len(valid), sum(q[2] < q[1] for q in valid),
                            sum(q[2] > q[1] for q in valid),
                            sum(q[2] == q[1] for q in valid),
                            src, hashlib.sha256(wav).hexdigest()])
    return results


def run(handle, workers=6):
    names = ["note", "midi", "dynamic", "pedal", "accepted_partials",
             "B_odd_train", "rms_harmonic_cent", "rms_stiff_cent", "grid_evaluable",
             "grid_stiff_wins", "grid_stiff_losses", "grid_ties", "archive_member", "source_sha256"]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(evaluate, SELECTION))
    out = csv.writer(handle, lineterminator="\n")
    out.writerow(names)
    for batch in results:
        out.writerows(batch)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, default=Path("data/maps-expanded-holdout.csv"))
    cli.add_argument("--workers", type=int, default=6)
    opts = cli.parse_args()
    with opts.out.open("w", newline="") as f:
        run(f, opts.workers)
