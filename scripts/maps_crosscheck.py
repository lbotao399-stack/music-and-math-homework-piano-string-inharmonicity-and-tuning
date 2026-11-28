"""Repeat the Iowa four-view protocol on all normal two-second MAPS A2–A4 takes.

Read only the ZIP directory and the nine members. The recordings are not
redistributed. A source that ignores Range requests is rejected.
"""
import argparse
import csv
import hashlib
import io
import re
from pathlib import Path
from urllib.request import Request, urlopen
from zipfile import ZipFile

import numpy as np
from scipy.io.wavfile import read as read_wav

from scripts.iowa_crosscheck import RATE, WINDOWS, classify, spectral_peaks, summarize

ARCHIVE = "https://zenodo.org/api/records/18160555/files/ENSTDkCl.zip/content"
ARCHIVE_SIZE = 2608287080
SELECTION = (("A2", 45), ("A3", 57), ("A4", 69))


class ZIPRanges(io.RawIOBase):
    """Seekable, bounded reads for the published immutable MAPS archive."""

    def __init__(self):
        self.pos = 0
        self.offset = 0
        self.buf = b""

    def seekable(self):
        return True

    def readable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, offset, whence=0):
        if whence not in (0, 1, 2):
            raise ValueError("bad origin")
        self.pos = offset + (0, self.pos, ARCHIVE_SIZE)[whence]
        if self.pos < 0:
            raise ValueError("negative offset")
        return self.pos

    def read(self, n=-1):
        remaining = max(0, ARCHIVE_SIZE - self.pos)
        n = remaining if n < 0 else min(n, remaining)
        if n == 0:
            return b""
        if n > 4 * 1024 * 1024:
            raise ValueError("unexpected large ZIP range")
        if not self.offset <= self.pos <= self.offset + len(self.buf) - n:
            span = min(remaining, max(n, 512 * 1024))
            end = self.pos + span - 1
            req = Request(ARCHIVE, headers={"Range": f"bytes={self.pos}-{end}",
                                            "Accept-Encoding": "identity"})
            with urlopen(req, timeout=35) as response:
                expected = f"bytes {self.pos}-{end}/{ARCHIVE_SIZE}"
                if response.status != 206 or response.headers.get("Content-Range") != expected:
                    raise OSError(f"unexpected archive response: {response.status}, "
                                  f'{response.headers.get("Content-Range")}')
                self.buf = response.read(span + 1)
            if len(self.buf) != span:
                raise OSError("short ZIP byte range")
            self.offset = self.pos
        start = self.pos - self.offset
        self.pos += n
        return self.buf[start:start+n]


def acquire(cache):
    cache.mkdir(parents=True, exist_ok=True)
    with ZipFile(ZIPRanges()) as archive:
        for key, midi in SELECTION:
            pattern = re.compile(rf"MAPS_ISOL_NO_([PMF])_S([01])_M{midi}_ENSTDkCl\.wav")
            candidates = [(match[1], int(match[2]), member) for member in archive.namelist()
                          if (match := pattern.fullmatch(Path(member).name))]
            if sorted(x[0] for x in candidates) != ["F", "M", "P"]:
                raise ValueError(f"unexpected normal-note inventory for {key}: {candidates}")
            # Include all normal takes; pedal state is not orthogonal to note and dynamic.
            for dynamic, pedal, member in sorted(candidates):
                raw = archive.read(member)  # verifies the ZIP CRC
                (cache / Path(member).name).write_bytes(raw)
                rate, x = read_wav(io.BytesIO(raw))
                if rate != RATE or x.ndim != 2 or x.shape[1] != 2 or x.dtype != np.dtype("int16"):
                    raise ValueError(f"unexpected WAV format: {rate}, {x.shape}, {x.dtype}")
                yield key, midi, dynamic, pedal, member, hashlib.sha256(raw).hexdigest(), x.astype(float)/32768


def run(cache, target):
    rows = []
    orders = np.arange(1, 9)
    views = ["L_early", "L_late", "R_early", "R_late"]
    for key, midi, dynamic, pedal, source, sha, audio in acquire(cache):
        nominal = 440 * 2**((midi-69)/12)
        g = np.asarray([spectral_peaks(audio[:, ch], a, b, nominal, orders)
                        for ch in (0, 1) for a, b in WINDOWS])
        f, spread, weaker, keep = classify(g)
        opts = [(s, t, summarize(orders, *classify(g, s, t)[::3]))
                for s in (4., 6., 8.) for t in (.002, .003, .004)]
        print(key, dynamic, pedal, "kept", orders[keep], "fit B / harmonic RMS / stiff RMS",
              summarize(orders, f, keep), "grid", opts, flush=True)
        rows.extend((key, dynamic, pedal, int(order), *g[:, j, 0], *g[:, j, 1], f[j], spread[j],
                     weaker[j], int(keep[j]), source, sha)
                    for j, order in enumerate(orders))
    with target.open("w", newline="") as handle:
        w = csv.writer(handle, lineterminator="\n")
        w.writerow(["note", "dynamic", "pedal", "partial", *[v+"_Hz" for v in views],
                    *[v+"_relative_amp" for v in views], "consensus_Hz",
                    "spread_cent", "min_relative_amp", "accepted", "archive_member",
                    "source_sha256"])
        w.writerows(rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache", type=Path, default=Path(".maps-cache"))
    p.add_argument("--out", type=Path, default=Path("data/maps-crosscheck.csv"))
    args = p.parse_args()
    run(args.cache, args.out)
