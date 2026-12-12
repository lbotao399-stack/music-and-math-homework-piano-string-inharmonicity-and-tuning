"""Complete 88-key MAPS ENSTDkCl forte census with fixed odd/even partial holdout."""
import argparse
import csv
import hashlib
import io
import re
from concurrent.futures import ThreadPoolExecutor
from threading import local
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from scipy.io.wavfile import read as read_wav

from scripts.maps_crosscheck import ZIPRanges
from scripts.iowa_crosscheck import RATE, WINDOWS, classify, spectral_peaks, summarize

# Locked before waveform retrieval. All MIDI keys 21 through 108, forte normal takes only.
PITCHES = ("C","C#","D","D#","E","F","F#","G","G#","A","A#","B")
SELECTION = tuple((f"{PITCHES[m % 12]}{m // 12 - 1}", m) for m in range(21, 109))
ORDERS = np.arange(1, 9)
GRID = tuple((s, t) for s in (4., 6., 8.) for t in (.002, .003, .004))


STATE = local()


def evaluate(key_midi):
    key, midi = key_midi
    nominal = 440 * 2**((midi-69)/12)
    if not hasattr(STATE, "archive"):
        STATE.archive = ZipFile(ZIPRanges())
        STATE.members = {}
        pattern = re.compile(r"MAPS_ISOL_NO_F_S([01])_M(\d+)_ENSTDkCl\.wav")
        for src in STATE.archive.namelist():
            if match := pattern.fullmatch(Path(src).name):
                m = int(match[2])
                if m in STATE.members:
                    raise ValueError(f"duplicate forte sample: {m}")
                STATE.members[m] = (int(match[1]), src)
        if set(STATE.members) != set(range(21,109)):
            raise ValueError("complete 88-key forte inventory unavailable")
    archive = STATE.archive
    pedal, src = STATE.members[midi]
    dynamic = 'F'
    wav = archive.read(src)  # ZIP CRC verified
    rate, audio = read_wav(io.BytesIO(wav))
    if rate != RATE or audio.ndim != 2 or audio.shape[1] != 2 or audio.dtype != np.int16:
        raise ValueError(f"unexpected WAV format for {src}")
    audio = audio.astype(float)/32768
    grid = np.asarray([spectral_peaks(audio[:, ch], a, b, nominal, ORDERS)
                       for ch in (0, 1) for a, b in WINDOWS])
    consensus, _, _, keep = classify(grid)
    return key,midi,pedal,consensus,keep,hashlib.sha256(wav).hexdigest()

from scripts.iowa_pilot import estimate, CENTS


def run_transfer(handle, workers=8):
    with ThreadPoolExecutor(max_workers=workers) as pool:
        rows = {x[1]:x for x in pool.map(evaluate,SELECTION)}
    training = {}
    for midi in range(21,109,2):
        k,m,p,f,v,h=rows[midi]
        odd = (ORDERS%2==1)&v
        if odd.sum() >= 2:
            fitted_B = float(estimate(ORDERS[odd],f[odd])[1])
            # At the nonnegative boundary this does not identify stiffness.
            if fitted_B > 1e-8:
                training[midi] = fitted_B
    out = csv.writer(handle,lineterminator="\n")
    out.writerow(("note","midi","pedal","status","train_accepted","test_accepted",
                  "interpolated_B","rms_harmonic_cent","rms_interpolated_cent",
                  "left_train_sha256","test_sha256","right_train_sha256"))
    for midi in range(22,109,2):
        key,m,p,f,v,sha=rows[midi]
        odd=(ORDERS%2==1)&v
        even=(ORDERS%2==0)&v
        status="evaluable"
        vals=[""]*3
        if not (midi-1 in training and midi+1 in training):
            status="unavailable-training-neighbor"
        elif odd.sum()<2 or even.sum()<1:
            status="insufficient-target-partials"
        else:
            B=(training[midi-1]+training[midi+1])/2
            def error(b):
                shape=ORDERS*np.sqrt(1+b*ORDERS**2)
                scale=np.exp(np.mean(np.log(f[odd]/shape[odd])))
                return np.sqrt(np.mean((CENTS*np.log(scale*shape[even]/f[even]))**2))
            vals=[format(x,".12g") for x in (B,error(0),error(B))]
        out.writerow((key,m,p,status,int(odd.sum()),int(even.sum()),*vals,
                      rows.get(midi-1,("",)*6)[5],sha,rows.get(midi+1,("",)*6)[5]))


if __name__ == "__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out",type=Path,default=Path("data/maps-neighbor-key-holdout.csv"))
    cli.add_argument("--workers",type=int,default=8)
    opts=cli.parse_args()
    with opts.out.open("w",newline="") as f:
        run_transfer(f,opts.workers)
