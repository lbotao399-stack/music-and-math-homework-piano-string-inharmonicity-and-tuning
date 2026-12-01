"""Peak repeatability check in fixed early/late windows and two channels.

Candidate association uses no fitted or predicted stiff-string frequencies.
"""
import argparse
import csv
from pathlib import Path
import numpy as np
from scripts.iowa_pilot import RATE, CENTS, acquire, estimate, predict

WINDOWS = ((.08, .43), (.43, .78))
MAX_SPREAD = 6.
MIN_RELATIVE = .003


def spectral_peaks(x, lo, hi, nominal, orders):
    usable = x[:(len(x)//441)*441].reshape(-1,441)
    envelope = np.sqrt(np.mean(usable**2,axis=1))
    onset = int(np.flatnonzero(envelope > .03*envelope.max())[0])*441
    z = np.array(x[onset+round(lo*RATE):onset+round(hi*RATE)], dtype=float)
    if len(z) != round(hi*RATE)-round(lo*RATE):
        raise ValueError("recording shorter than fixed window")
    z -= z.mean()
    nfft=8*(1<<int(np.ceil(np.log2(len(z)))))
    s=np.abs(np.fft.rfft(np.hanning(len(z))*z,nfft))
    f=np.arange(len(s))*RATE/nfft
    base=int(np.argmax(np.where(abs(f/nominal-1)<.025,s,-1)))
    out=[]
    for n in orders:
        idx=int(np.argmax(np.where((f>=f[base]*(n-.16)) & (f<=f[base]*(n+.35)),s,-1)))
        if not 0 < idx < len(s)-1 or s[idx] < max(s[idx-1],s[idx+1]):
            out.append((np.nan,0.))
            continue
        a,b,c=np.log(s[idx-1:idx+2])
        out.append(((idx+.5*(a-c)/(a-2*b+c))*RATE/nfft,s[idx]/s[base]))
    return out


def classify(grid, spread=MAX_SPREAD, floor=MIN_RELATIVE):
    """grid dimensions view × order × (Hz, relative spectral amplitude)."""
    f, amp = grid[:,:,0], grid[:,:,1]
    logf=np.log(f)
    sp=CENTS*(np.max(logf,axis=0)-np.min(logf,axis=0))
    weaker=np.min(amp,axis=0)
    keep=(sp<=spread)&(weaker>=floor)
    return np.exp(np.mean(logf,axis=0)), sp, weaker, keep


def summarize(n, f, keep):
    fit=keep&(n%2==1)
    test=keep&(n%2==0)
    if np.count_nonzero(fit)<2 or np.count_nonzero(test)<1:
        return None
    q=estimate(n[fit],f[fit])
    h=n[test]*np.exp(np.mean(np.log(f[fit]/n[fit])))
    rms=lambda a: np.sqrt(np.mean((CENTS*np.log(a/f[test]))**2))
    return (float(q[1]),float(rms(h)),float(rms(predict(n[test],*q))))


def run(cache, target):
    rows=[]
    for i in range(1,8):
        note=f"A{i}"
        nominal=440*2**(i-4)
        n=np.arange(1,9 if i<=4 else (7 if i<=6 else 5))
        _,sha,audio=acquire(note,cache)
        g=np.asarray([spectral_peaks(audio[:,ch],a,b,nominal,n)
                      for ch in (0,1) for a,b in WINDOWS])
        f,spread,min_amp,keep=classify(g)
        opts = [(x,y,summarize(n,*classify(g,x,y)[::3]))
                for x in (4.,6.,8.) for y in (.002,.003,.004)]
        print(note,"kept",n[keep],"RMS",summarize(n,f,keep),"grid",opts)
        rows.extend((note,int(o),*g[:,j,0],*g[:,j,1],f[j],spread[j],
                     min_amp[j],int(keep[j]),sha) for j,o in enumerate(n))
    with target.open("w",newline="") as handle:
        w=csv.writer(handle,lineterminator="\n")
        sides=["L_early","L_late","R_early","R_late"]
        w.writerow(["note","partial",*[x+"_Hz" for x in sides],
                    *[x+"_relative_amp" for x in sides],
                    "consensus_Hz","spread_cent","min_relative_amp","accepted","source_sha256"])
        w.writerows(rows)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache",type=Path,default=Path(".iowa-cache"))
    p.add_argument("--out",type=Path,default=Path("data/iowa-crosscheck.csv"))
    a=p.parse_args()
    run(a.cache,a.out)
