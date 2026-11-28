"""Create anonymous, matched-RMS versions of two octave comparisons."""
import argparse
import csv
from pathlib import Path
from random import Random
import wave

import numpy as np

from scripts.octave_listening import examples


def prepare(out, key_file, seed):   # key is kept separate from listener files
    out.mkdir(parents=True, exist_ok=True)
    rng = Random(seed)
    rate, seconds = 16000, 14
    t = np.arange(rate * seconds) / rate
    ramp = np.minimum(1., np.minimum(t/.06, (seconds-t)/.06))
    middle = slice(rate, -rate)
    base = examples()
    with key_file.open("w", newline="") as handle:
        w = csv.writer(handle)
        w.writerow(["anonymous", "source", "beat_Hz"])
        for pair, ids in enumerate(((1, 4), (2, 3)), 1):
            ids = list(ids)
            rng.shuffle(ids)
            for label, idx in zip("AB", ids):
                source, low, high = base[idx]
                y = ramp * sum(np.sin(2*np.pi*f*t) for f in (*low, *high))
                y *= 7000 / np.sqrt(np.mean(y[middle]**2))
                if np.max(np.abs(y)) >= 32767:
                    raise ValueError("clipping")
                name = f"{pair}-{label}.wav"
                with wave.open(str(out/name), "wb") as f:
                    f.setparams((1, 2, rate, 0, "NONE", "not compressed"))
                    f.writeframes(np.rint(y).astype("<i2").tobytes())
                w.writerow([name, source, abs(low[0]-high[0])])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--key", type=Path, required=True)
    p.add_argument("--seed", type=int, required=True)
    a = p.parse_args()
    prepare(a.out, a.key, a.seed)
