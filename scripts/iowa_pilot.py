"""Measured pilot: Iowa MIS Steinway B. Raw audio is downloaded on demand, not vendored."""
import argparse
import csv
from concurrent.futures import ThreadPoolExecutor
import hashlib
from pathlib import Path
import subprocess
from urllib.request import urlopen
import numpy as np
from scipy.optimize import least_squares

ROOT = "https://theremin.music.uiowa.edu/sound%20files/MIS/Piano_Other/piano/"
RATE = 44100
CENTS = 1200 / np.log(2)


def acquire(key, cache):
    name = f"Piano.pp.{key}.aiff"
    url = ROOT+name
    raw = cache/name
    if not raw.exists():
        with urlopen(url, timeout=40) as response:
            content = response.read()
        if not content.startswith(b"FORM") or content[8:12] not in (b"AIFF", b"AIFC"):
            raise ValueError(f"Expected AIFF for {key}")
        tmp = raw.with_suffix(".tmp")
        tmp.write_bytes(content)
        tmp.replace(raw)
    audio = subprocess.check_output(["ffmpeg","-v","error","-i",str(raw),"-ac","2",
                                     "-ar",str(RATE),"-f","f32le","-"])
    return url, hashlib.sha256(raw.read_bytes()).hexdigest(), np.frombuffer(audio,dtype="<f4").reshape(-1,2)


def peaks(audio, nominal, orders, channel):
    x = np.asarray(audio[:,channel],float)
    # Detect initial sustained attack at 3% of the peak RMS envelope.
    frames = x[:(len(x)//441)*441].reshape(-1,441)
    envelope = np.sqrt(np.mean(frames*frames,axis=1))
    onset = int(np.flatnonzero(envelope>.03*envelope.max())[0])*441
    end = min(len(x),onset + int(RATE*(1.65 if nominal<600 else .85)))
    z = x[onset+int(.08*RATE):end].copy()
    z -= z.mean()
    n_fft = 8 * (1<<int(np.ceil(np.log2(len(z)))))
    s = np.abs(np.fft.rfft(np.hanning(len(z))*z,n_fft))
    freq = np.arange(len(s))*RATE/n_fft
    # Broad but nonoverlapping search intervals, fixed before reading the fit.
    base = np.argmax(np.where(np.abs(freq/nominal-1)<.025,s,-1))
    rough = freq[base]
    out=[]
    for k in orders:
        low=rough*(k-.16)
        high=rough*(k+.35)
        m=(freq>=low)&(freq<=high)
        j=int(np.argmax(np.where(m,s,-1)))
        if j<1 or j>=len(s)-1 or not (s[j]>=s[j-1] and s[j]>=s[j+1]):
            raise ValueError(f"no interior spectral peak for {nominal=} {k=}")
        q=np.log(s[j-1:j+2])
        delta=.5*(q[0]-q[2])/(q[0]-2*q[1]+q[2])
        out.append((k,(j+delta)*RATE/n_fft,float(s[j]/s[base])))
    return out


def predict(n, log_f1, b):
    n=np.asarray(n)
    return n*np.exp(log_f1)*np.sqrt((1+n*n*b)/(1+b))


def estimate(n, f):
    n,f=np.asarray(n),np.asarray(f)
    # Fit log frequencies, not amplitudes. Mode orders held out do not enter.
    return least_squares(lambda q: np.log(predict(n,*q)/f),[np.log(f[0]),.0002],
                         bounds=([-np.inf,0],[np.inf,.08]),
                         xtol=1e-13,ftol=1e-13,gtol=1e-13).x


def main(out, cache):
    out,cache=Path(out),Path(cache)
    (out/"data").mkdir(parents=True,exist_ok=True)
    (out/"figures").mkdir(parents=True,exist_ok=True)
    cache.mkdir(parents=True,exist_ok=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        files=list(pool.map(lambda k:acquire(k,cache),[f"A{i}" for i in range(1,8)]))
    rows,details=[],[]
    for octv,(url,sha,audio) in enumerate(files,1):
        f_et=440*2**(octv-4)
        n=np.arange(1,9 if octv<=4 else (7 if octv<=6 else 5))
        channel=0 if octv<=4 else 1
        for ch in (channel,1-channel):
            p=np.array(peaks(audio,f_et,n,ch))
            f=p[:,1]
            use=(n%2==1)
            q=estimate(n[use],f[use])
            fit=predict(n,*q)
            harmonic=n*np.exp(np.mean(np.log(f[use]/n[use])))
            err=CENTS*np.log(fit/f); harmerr=CENTS*np.log(harmonic/f)
            rms=lambda arr:float(np.sqrt(np.mean(arr[~use]**2)))
            rows.append((f"A{octv}",ch,int(ch==channel),len(n),np.exp(q[0]),q[1],CENTS*np.log(np.exp(q[0])/f_et),rms(err),rms(harmerr),url,sha))
            details.extend((f"A{octv}",ch,int(k),"fit" if u else "holdout",measured,pred,rel,e,h)
                           for k,u,measured,pred,rel,e,h in zip(n,use,f,fit,p[:,2],err,harmerr))
    with (out/"data"/"iowa-pilot.csv").open("w", newline="") as f:
        w=csv.writer(f, lineterminator="\n");w.writerow(["note","channel_zero_based","primary","partial_count","first_partial_fit_hz","B_fit","first_partial_offset_from_440_et_cents","heldout_stiff_rms_cents","heldout_harmonic_rms_cents","source_url","source_sha256"]);w.writerows(rows)
    with (out/"data"/"iowa-pilot-partials.csv").open("w", newline="") as f:
        w=csv.writer(f, lineterminator="\n");w.writerow(["note","channel_zero_based","partial","role","measured_hz","predicted_hz","peak_amp_relative","stiff_residual_cents","harmonic_residual_cents"]);w.writerows(details)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    with plt.rc_context({"svg.hashsalt":"iowa-pilot-v1"}):
        fig,ax=plt.subplots(2,1,figsize=(8.3,5.4),sharex=True,layout="constrained")
        primary=[r for r in rows if r[2]]
        alternate=[r for r in rows if not r[2]]
        for vals,l,fmt in [(primary,"Primary channel","o-"),(alternate,"Other channel","x--")]:
            b_plot=np.array([r[5] for r in vals])
            ax[0].semilogy([r[0] for r in vals],np.where(b_plot>=1e-5,b_plot,np.nan),fmt,label=l)
        floor=[r[0] for r in rows if r[5]<1e-5]
        ax[0].semilogy(floor,[1e-5]*len(floor),"v",mfc="none",color="0.3",label="Near-zero fit (display floor)")
        ax[0].set_ylim(7e-6,1.2e-2)
        ax[0].set(ylabel="Fitted stiffness B",title="Recorded Steinway B, Iowa MIS piano pp · seven isolated A notes")
        ax[0].legend(frameon=False)
        ax[1].semilogy([r[0] for r in primary],[r[7] for r in primary],"o-",label="Stiff-string model")
        ax[1].semilogy([r[0] for r in primary],[r[8] for r in primary],"s--",label="Harmonic baseline")
        ax[1].set(ylabel="Even-order held-out RMS (cents)",xlabel="Recorded note (odd orders used for fitting)")
        ax[1].legend(frameon=False)
        for a in ax:a.grid(alpha=.2)
        svg = out/"figures"/"iowa-pilot.svg"
        fig.savefig(svg, metadata={"Date": None})
        svg.write_text("\n".join(line.rstrip() for line in svg.read_text().splitlines()) + "\n")
        plt.close(fig)
    for r in rows:
        if r[2]: print(r[:9])


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,default=Path("."))
    p.add_argument("--cache",type=Path,default=Path(".iowa-cache"))
    a=p.parse_args()
    main(a.out,a.cache)
