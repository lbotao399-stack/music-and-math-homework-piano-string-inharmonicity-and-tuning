"""Isolated two-partial octave comparisons; writes synthetic WAV, not piano recordings."""
import argparse
from pathlib import Path
import math
import wave
import numpy as np


def examples(f1=220., b=.0004):
    def partial(f, n):
        return n*f*math.sqrt((1+b*n*n)/(1+b))
    low2, low4 = partial(f1,2), partial(f1,4)
    # Each item is label, (low partial(s)), (coincident high partial(s)).
    top_21, top_42 = low2, low4/partial(1,2)
    return [
        ("01-strict-octave-2v1",(low2,),(2*f1,)),
        ("02-tuned-2v1",(low2,),(top_21,)),
        ("03-same-tuning-4v2",(low4,),(partial(top_21,2),)),
        ("04-retuned-4v2",(low4,),(partial(top_42,2),)),
        ("05-now-2v1-beats",(low2,),(top_42,)),
    ]


def render(out, seconds=14, rate=16000):
    out.mkdir(parents=True,exist_ok=True)
    t=np.arange(round(seconds*rate))/rate
    ramp=np.minimum(1., np.minimum(t/.06, (seconds-t)/.06))
    for name,low,high in examples():
        carrier=sum(np.sin(2*np.pi*f*t) for f in (*low,*high))
        x=np.rint(12000*ramp*carrier).astype("<i2")
        with wave.open(str(out/(name+".wav")),"wb") as f:
            f.setparams((1,2,rate,0,"NONE","not compressed"))
            f.writeframes(x.tobytes())
        print(name,"beat Hz",abs(low[0]-high[0]))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,default=Path("/tmp/octave-listening"))
    render(p.parse_args().out)
