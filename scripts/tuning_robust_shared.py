"""A shared tuning for all independent +/-1% B, certified from both sides."""
import argparse
import json
from decimal import Decimal as D
from pathlib import Path

import numpy as np
from scripts.tension_cycle import ANCHOR, CYCLE, I, MIDI, P, RATIO, box, partial, upper_certificate
from scripts.tuning_graph import keyboard_edges

NEW_NOTES = (100,107,102,97,104,99,106,101,108,103,98,105,100)
NEW_CYCLE = tuple((i,j,*RATIO[j-i]) for i,j in zip(NEW_NOTES,NEW_NOTES[1:]))


def endpoints():
    ls = P(2).ln()
    rows = {}
    for i in MIDI:
        f0 = P(440)*(ls*P(i-69)/P(12)).exp()
        b = P(".00007")+P(".00036")*(P(21-i)/P(13)).exp()+P(".0015")*(P(i-108)/P(14)).exp()
        ans = []
        for m in (".99","1.01"):
            z = b*P(m)
            ans.append(z/(P(1)+z)*f0.powint(2))
        rows[i] = tuple(ans)
    return rows


def directed_edges():
    return [(i,j,p,q) for e in keyboard_edges(MIDI)
            for i,j,p,q in ((e.lo,e.hi,e.p,e.q),(e.hi,e.lo,e.q,e.p))]


def cycle_check(t, cycle, ends):
    arcs = set(directed_edges())
    assert all(e in arcs for e in (*ANCHOR,*cycle))
    def propagate(x,e):
        i,j,p,q = e
        # A single f-vector must satisfy this edge when source B is high
        # and destination B is low. Interval-evaluate those exact endpoints.
        f = partial(x,ends[i][1],p)
        assert (f-t).lo>0
        z = ((f-t)/P(q)).powint(2)-P(q*q-1)*ends[j][0]
        assert z.lo>0
        return z,f.lo
    x=P(440**2)
    for e in ANCHOR:
        x,_=propagate(x,e)
    start=x
    scale=P(1)
    minimum=D("Infinity")
    for i,j,p,q in cycle:
        x,f=propagate(x,(i,j,p,q))
        minimum=min(f,minimum)
        scale=scale*(P(p)/P(q)).powint(2)
    drift=x-start
    derivative=scale*(P(1)-t/P(4100)).powint(len(cycle))
    assert minimum>D(4100) and drift.lo>0 and derivative.lo>1
    return dict(beat_cap_hz=str(t.lo),edges=cycle,
                start_hz_lower=str(start.sqrt().lo), source_partial_hz_lower=str(minimum),
                square_frequency_drift_hz2_lower=str(drift.lo),
                derivative_lower=str(derivative.lo))


def construct(t,ends,reverse=False):
    # Candidate only. Its floating sweep is never used to prove a bound.
    f0=440*np.exp2((np.array(MIDI)-69)/12)
    alo=np.array([float(ends[i][0].lo) for i in MIDI])
    ahi=np.array([float(ends[i][1].hi) for i in MIDI])
    old=f0*np.exp2(-1/120)*(1+1e-10)
    x=old**2
    x[69-MIDI[0]]=440**2
    edges=[(i-MIDI[0],j-MIDI[0],p,q) for i,j,p,q in directed_edges()]
    if reverse: edges.reverse()
    for sweep in range(1,10001):
        largest=0.
        for i,j,p,q in edges:
            y=(max(0.,p*np.sqrt(x[i]+(p*p-1)*ahi[i])-t)/q)**2-(q*q-1)*alo[j]
            if y>x[j]:
                largest=max(largest,y-x[j])
                x[j]=y
        if not np.all(np.isfinite(x)):
            break
        if largest<1e-8:
            return {i:repr(float(v)) for i,v in zip(MIDI,np.sqrt(x))},sweep
    raise RuntimeError("candidate sweep did not settle")


def study():
    ends=endpoints()
    _,lo,hi=box()
    uncertain={i:I(ends[i][0].lo,ends[i][1].hi) for i in MIDI}
    ref=cycle_check(P("6.84"),CYCLE,ends)
    better=cycle_check(P("6.892648"),NEW_CYCLE,ends)
    cap=P("6.8926491")
    fs,n=construct(6.892649,ends)
    u=upper_certificate(fs,uncertain,lo,hi,cap)
    fr,nr=construct(6.892649,ends,reverse=True)
    ur=upper_certificate(fr,uncertain,lo,hi,cap)
    return dict(B_independent_factor_range=[".99","1.01"],
                feasible_box="88 keys, A4=440 Hz, each note within +/-10 cent ET",
                target="one shared tuning, worst over all B vectors and all 316 integer-partial edges",
                certified_bracket_hz=[better["beat_cap_hz"],str(cap.hi)],
                original_cycle=ref, stronger_cycle=better, anchor_path=ANCHOR,
                forward_sweeps=n,reverse_sweeps=nr,
                forward_worst_upper_hz=str(u),reverse_worst_upper_hz=str(ur),
                forward_candidate_hz=fs,reverse_candidate_hz=fr)


if __name__=="__main__":
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--output",type=Path)
    x=a.parse_args()
    j=json.dumps(study(),indent=2)+"\n"
    if x.output:
        x.output.write_text(j,encoding="utf-8")
    else:
        print(j,end="")
