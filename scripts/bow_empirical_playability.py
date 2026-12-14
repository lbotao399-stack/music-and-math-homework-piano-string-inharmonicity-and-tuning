"""Audit short-attack prediction on four real bowed-string sessions."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
from urllib.request import Request, urlopen
from zipfile import ZipFile

import numpy as np
from scipy.io import loadmat
from scipy.optimize import minimize
from scipy.special import expit

ARCHIVE = "https://zenodo.org/api/records/10946413/files/zenodo.zip/content"
SIZE = 21950506374
MEMBERS = {
    "2023-10-18": "ea25e27afddb7d76cc0ef8312fe63d1010d6ed7dcc770f9cb7127b0d1c05a903",
    "2023-10-19_r": "53d8daa896d60731cd0cd38aaa93bb321db120ff792c71b6acb1ebb4cb9d2d8b",
    "2023-10-20": "aa7bbc3f5235f8f95280af8df9461204ad553168ab81da878078a82981cb23fa",
    "2023-10-20_r": "d62340d69a4ba01f7f4b4d9a0494ccc0da01e104da5a51e8fa91ada8e1404ccf",
}
SNAPSHOT = Path(__file__).resolve().parents[1] / "data/bow-playability-holdout.csv"
FIELDS = ("cut_cycles", "session", "test_count", "short_count", "joint_brier",
          "force_brier", "constant_brier", "joint_accuracy")


class ArchiveRanges(io.RawIOBase):
    """Restricted read-only seekable view of the pinned ZIP64 archive."""

    def __init__(self):
        self.pos = 0
        self.offset = 0
        self.block = b""

    def seekable(self):
        return True

    def readable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, offset, whence=0):
        if whence not in (0, 1, 2):
            raise ValueError("invalid seek origin")
        dest = offset + (0, self.pos, SIZE)[whence]
        if dest < 0:
            raise ValueError("negative archive offset")
        self.pos = dest
        return dest

    def read(self, n=-1):
        remaining = max(0, SIZE - self.pos)
        n = remaining if n < 0 else min(remaining, n)
        if n == 0:
            return b""
        if n > 4 * 1024 * 1024:
            raise ValueError("unexpectedly large archive range")
        if not self.offset <= self.pos <= self.offset + len(self.block) - n:
            span = min(remaining, max(n, 512 * 1024))
            end = self.pos + span - 1
            req = Request(ARCHIVE, headers={"Range": f"bytes={self.pos}-{end}",
                                            "Accept-Encoding": "identity"})
            with urlopen(req, timeout=40) as response:
                expected = f"bytes {self.pos}-{end}/{SIZE}"
                if response.status != 206 or response.headers.get("Content-Range") != expected:
                    raise OSError("archive did not return requested bounded range")
                self.block = response.read(span + 1)
            if len(self.block) != span:
                raise OSError("incorrect range length")
            self.offset = self.pos
        start = self.pos - self.offset
        self.pos += n
        return self.block[start:start + n]


def decode_member(raw, expected_sha256):
    if hashlib.sha256(raw).hexdigest() != expected_sha256:
        raise ValueError("archive member SHA-256 mismatch")
    data = loadmat(io.BytesIO(raw))["matx"]
    if data.shape != (990, 3) or not np.isfinite(data).all():
        raise ValueError("invalid attack table")
    if np.any(data[:, :2] <= 0):
        raise ValueError("force and acceleration must be positive")
    return data


def acquire():
    with ZipFile(ArchiveRanges()) as archive:
        return {
            session: decode_member(
                archive.read(f"zenodo/raw_data/first_repetitions/{session}/matx.mat"),
                sha,
            )
            for session, sha in MEMBERS.items()
        }


def design(records, force_only=False):
    acceleration, force = np.log(records[:, :2]).T
    one = np.ones_like(force)
    if force_only:
        return np.column_stack((one, force, force**2))
    return np.column_stack((one, acceleration, force, acceleration**2,
                            acceleration * force, force**2))


def predict(train, test, threshold, force_only=False):
    x = design(train, force_only)
    y = train[:, 2] <= threshold
    ridge = 1e-4

    def objective(w):
        z = x @ w
        loss = np.mean(np.logaddexp(0, z) - y * z) + ridge * (w[1:] @ w[1:])
        grad = x.T @ (expit(z) - y) / len(y) + 2 * ridge * np.r_[0, w[1:]]
        return loss, grad

    fit = minimize(objective, np.zeros(x.shape[1]), jac=True, method="BFGS", tol=1e-8)
    # Some BLAS builds report precision loss once already close to the minimum.
    if not np.isfinite(fit.x).all() or np.linalg.norm(fit.jac, ord=np.inf) > 1e-7:
        raise RuntimeError(f"fit did not converge: {fit.message}")
    return expit(design(test, force_only) @ fit.x)


def replay(sessions):
    for cut in (10, 29):
        for name, test in sessions.items():
            train = np.vstack([value for key, value in sessions.items() if key != name])
            y = test[:, 2] <= cut
            joint = predict(train, test, cut)
            control = predict(train, test, cut, force_only=True)
            constant = np.mean(train[:, 2] <= cut)
            yield (cut, name, len(y), int(sum(y)), np.mean((joint - y)**2),
                   np.mean((control - y)**2), np.mean((constant - y)**2),
                   np.mean((joint > .5) == y))


def load_snapshot(path=SNAPSHOT):
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if tuple(reader.fieldnames or ()) != FIELDS:
            raise ValueError("unexpected snapshot header")
        rows = [(int(r[FIELDS[0]]), r[FIELDS[1]], int(r[FIELDS[2]]), int(r[FIELDS[3]]),
                 *(float(r[k]) for k in FIELDS[4:])) for r in reader]
    if [(r[0], r[1]) for r in rows] != [(c, n) for c in (10, 29) for n in MEMBERS]:
        raise ValueError("snapshot must contain exactly the eight pinned holdouts")
    if any(r[2] != 990 or not 0 <= r[3] <= r[2] or
           not all(0 <= x <= 1 for x in r[4:]) for r in rows):
        raise ValueError("invalid snapshot value")
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="store_true", help="fetch pinned members and refit")
    args = parser.parse_args()
    rows = load_snapshot()
    if args.replay:
        observed = list(replay(acquire()))
        for old, new in zip(rows, observed, strict=True):
            if old[:4] != new[:4] or not np.allclose(old[4:], new[4:], rtol=0, atol=5e-7):
                raise RuntimeError(f"snapshot replay differs: {old} != {new}")
    print(json.dumps([dict(zip(FIELDS, row, strict=True)) for row in rows], indent=2))


if __name__ == "__main__":
    main()
