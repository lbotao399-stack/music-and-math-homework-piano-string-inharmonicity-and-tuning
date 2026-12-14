"""Plath 2019 v1 piano held-out partial pilot, with bridge corroboration."""
import csv
import hashlib
import io
import sys
import subprocess
import time
from urllib.error import HTTPError, URLError
from concurrent.futures import ThreadPoolExecutor
from threading import local
from zipfile import ZipFile

import numpy as np
from scripts import maps_crosscheck as maps
from scripts.iowa_crosscheck import classify, summarize

ARCHIVE = "https://zenodo.org/records/3271370/files/Data.zip"
ARCHIVE_SIZE = 4611115433
RATE = 50000
SELECT = tuple((key, take) for key in (25,37,49,61) for take in range(5))
WINDOWS = ((.08,.35),(.35,.62))
ORDERS = np.arange(1,7)
TLS = local()


class PlathRanges(maps.ZIPRanges):
    def seek(self, offset, whence=0):
        if whence not in (0, 1, 2):
            raise ValueError("bad origin")
        position = offset + (0, self.pos, ARCHIVE_SIZE)[whence]
        if position < 0:
            raise ValueError("negative offset")
        self.pos = position
        return self.pos

    def read(self, n=-1):
        for trial in range(4):
            try:
                return self.read_once(n)
            except (HTTPError, URLError, TimeoutError, OSError):
                if trial==3:
                    raise
                time.sleep(1+trial)

    def read_once(self,n):
        if n > 8*1024*1024:
            return b"".join(self.read(min(8*1024*1024,n-k))
                            for k in range(0,n,8*1024*1024))
        remaining=max(0, ARCHIVE_SIZE-self.pos)
        if n<0: n=remaining
        n=min(n,remaining)
        if not n: return b""
        if not self.offset<=self.pos<=self.offset+len(self.buf)-n:
            start=self.pos
            if start>=ARCHIVE_SIZE-235433:
                start=ARCHIVE_SIZE-235433
            end=min(ARCHIVE_SIZE-1,max(self.pos+n-1,start+524287))
            expected=f"bytes {start}-{end}/{ARCHIVE_SIZE}"
            p=subprocess.run(["curl","-fsS","--max-time","30","--range",f"{start}-{end}",
                              "-D","-",ARCHIVE],capture_output=True,check=False)
            if p.returncode or b"\r\n\r\n" not in p.stdout:
                raise OSError(str(p.stderr))
            h,out=p.stdout.split(b"\r\n\r\n",1)
            if b"content-range:" not in h.lower():
                h,out=out.split(b"\r\n\r\n",1)
            if f"content-range: {expected}".encode() not in h.lower() or len(out)!=end-start+1:
                raise OSError("wrong HTTP range")
            self.offset,self.buf=start,out
        k=self.pos-self.offset
        self.pos+=n
        return self.buf[k:k+n]


def peaks(x, onset, nominal, start, stop):
    z = x[onset+round(start*RATE):onset+round(stop*RATE)]
    if len(z) != round(stop*RATE)-round(start*RATE):
        raise ValueError("recording shorter than locked window")
    nfft=8*(1 << (len(z)-1).bit_length())
    s = abs(np.fft.rfft(np.hanning(len(z))*(z-z.mean()),nfft))
    f = np.arange(len(s))*RATE/nfft
    base = int(np.argmax(np.where(abs(f/nominal-1)<.025,s,-1)))
    out = []
    for n in ORDERS:
        allowed=(f>=f[base]*(n-.16)) & (f<=f[base]*(n+.35))
        j=int(np.argmax(np.where(allowed,s,-1)))
        if not (0<j<len(s)-1 and s[j]>0 and s[j]>=max(s[j-1],s[j+1])):
            out.append((np.nan,0.))
            continue
        a,b,c=np.log(s[j-1:j+2])
        out.append(((j+.5*(a-c)/(a-2*b+c))*RATE/nfft,s[j]/s[base]))
    return out


def evaluate(item):
    key,take=item
    if not hasattr(TLS,"archive"):
        TLS.archive=ZipFile(PlathRanges())
    member=f"D1_PROD07_{key:02d}__0000_M{take:04d}.csv"
    raw=TLS.archive.read(member)
    header=TLS.archive.read(member[:-3]+"txt")
    a=np.loadtxt(io.BytesIO(raw),delimiter=";",skiprows=1)
    if a.shape[1]!=5 or not np.allclose(np.diff(a[:100,0]),1/RATE,atol=1e-9):
        raise ValueError(f"unexpected columns/time for {member}")
    force=abs(a[:,1]-np.median(a[:500,1]))
    onset=int(np.flatnonzero(force>.05*force.max())[0])
    nominal=440*2**((key+20-69)/12)
    grid=np.array([peaks(a[:,j],onset,nominal,x,y) for j in (2,3,4) for x,y in WINDOWS])
    f,spread,floor,mask=classify(grid[2:])
    fit=summarize(ORDERS,f,mask)
    out=[key,key+20,take,onset,hashlib.sha256(raw).hexdigest(),
         hashlib.sha256(header).hexdigest()," ".join(map(str,ORDERS[mask])),
         *(fit if fit is not None else ("","",""))]
    for k,n in enumerate(ORDERS):
        yield [*out,n,*grid[:,k,0],*grid[:,k,1],f[k],spread[k],floor[k],int(mask[k])]


def main():
    names=["archive_key","midi","take","force_onset_sample","source_sha256","header_sha256",
           "accepted_orders","B_odd_train","rms_harmonic_cent","rms_stiff_cent","partial"]
    views=("bridge_early","bridge_late","left_early","left_late","right_early","right_late")
    w=csv.writer(sys.stdout,lineterminator="\n")
    w.writerow(names+[x+"_Hz" for x in views]+[x+"_relative_amp" for x in views]+
               ["ear_consensus_Hz","ear_spread_cent","ear_min_relative_amp","accepted"])
    tasks = SELECT if len(sys.argv)==1 else (tuple(map(int,sys.argv[1:3])),)
    with ThreadPoolExecutor(max_workers=4) as pool:
        for rows in pool.map(lambda task: list(evaluate(task)),tasks):
            w.writerows(rows)
            sys.stdout.flush()


if __name__=="__main__":
    main()
