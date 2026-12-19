"""Directed-rounding replay of lower/upper certificates for the changing-tension model.

The floating-point sweep only constructs a candidate, never certifies either
bound. The verifier uses the decimal-real model encoded by synthetic_profile.
"""
from dataclasses import dataclass
from decimal import Context, Decimal as D, ROUND_CEILING, ROUND_FLOOR
import argparse
import json
from pathlib import Path

import numpy as np
from scripts.tuning_graph import keyboard_edges, synthetic_profile

LOW = Context(prec=55, rounding=ROUND_FLOOR)
HIGH = Context(prec=55, rounding=ROUND_CEILING)
NEAR = Context(prec=55)
A4 = 69
MIDI = tuple(range(21,109))
ANCHOR = ((69,81,4,2),(81,93,4,2),(93,100,3,2))
CYCLE_NOTES = (100,107,102,97,104,99,106,101,108,96,103,98,105,100)
RATIO = {7:(3,2),-5:(3,4),-12:(1,2)}
CYCLE = tuple((i,j,*RATIO[j-i]) for i,j in zip(CYCLE_NOTES,CYCLE_NOTES[1:]))


@dataclass(frozen=True)
class I:
    lo: D
    hi: D

    def __add__(a,b):
        return I(LOW.add(a.lo,b.lo),HIGH.add(a.hi,b.hi))

    def __sub__(a,b):
        return I(LOW.subtract(a.lo,b.hi),HIGH.subtract(a.hi,b.lo))

    def __mul__(a,b):
        p=((x,y) for x in (a.lo,a.hi) for y in (b.lo,b.hi))
        p=tuple(p)
        return I(min(LOW.multiply(x,y) for x,y in p), max(HIGH.multiply(x,y) for x,y in p))

    def __truediv__(a,b):
        assert b.lo>0 or b.hi<0
        return a*I(LOW.divide(D(1),b.hi),HIGH.divide(D(1),b.lo))

    def sqrt(a):
        assert a.lo>=0
        return I(max(D(0),NEAR.next_minus(NEAR.sqrt(a.lo))),NEAR.next_plus(NEAR.sqrt(a.hi)))

    def exp(a):
        return I(NEAR.next_minus(NEAR.exp(a.lo)),NEAR.next_plus(NEAR.exp(a.hi)))

    def ln(a):
        assert a.lo>0
        return I(NEAR.next_minus(NEAR.ln(a.lo)), NEAR.next_plus(NEAR.ln(a.hi)))

    def powint(a,n):
        b=P(1)
        for _ in range(n):
            b=b*a
        return b

    def abs_upper(a):
        return max(a.lo.copy_abs(),a.hi.copy_abs())


def P(x):
    d=D(x)
    return I(d,d)


def box():
    log2=P(2).ln()
    F0={i:P(440)*(log2*P(i-A4)/P(12)).exp() if i!=A4 else P(440) for i in MIDI}
    B={i:P(".00007")+P(".00036")*(P(21-i)/P(13)).exp()
                 +P(".0015")*(P(i-108)/P(14)).exp() for i in MIDI}
    alpha={i:B[i]/(P(1)+B[i])*F0[i].powint(2) for i in MIDI}
    scale=(log2/P(120)).exp() # 10 cent
    lower={i:F0[i]/scale if i!=A4 else P(440) for i in MIDI}
    upper={i:F0[i]*scale if i!=A4 else P(440) for i in MIDI}
    return alpha,lower,upper


def partial(x,alpha,n):
    return P(n)*(x+P(n*n-1)*alpha).sqrt()


def lower_certificate(t,alpha):
    # Proof uses the unclipped branch; for a lower bound clipping can only help
    # as long as the input partial minus t stays positive. At L and along the
    # named cycle we certify both positivity and absence of clipping.
    def arc(x,edge):
        i,j,p,q=edge
        a=partial(x,alpha[i],p)
        assert (a-t).lo>0
        z=((a-t)/P(q)).powint(2)-P(q*q-1)*alpha[j]
        assert z.lo>0
        return z,a.lo
    x=P(440**2)
    for e in ANCHOR:
        x,_=arc(x,e)
    L=x
    min_source=D("Infinity")
    slope=P(1)
    actual_edges={(e.lo,e.hi,e.p,e.q) for e in keyboard_edges(MIDI)}
    actual_edges |= {(j,i,q,p) for i,j,p,q in tuple(actual_edges)}
    assert all(e in actual_edges for e in (*ANCHOR,*CYCLE))
    for i,j,p,q in CYCLE:
        x,f=arc(x,(i,j,p,q))
        min_source=min(min_source,f)
        slope=slope*(P(p)/P(q)).powint(2)
    diff=x-L
    slope=slope*(P(1)-t/P(4100)).powint(len(CYCLE))
    assert min_source>D(4100) and diff.lo>0 and slope.lo>1
    return {"forced_MIDI100_F_hz_lower":str(L.sqrt().lo),
            "cycle_drift_hz2_lower":str(diff.lo),
            "min_cycle_source_partial_hz_lower":str(min_source),
            "cycle_derivative_lower":str(slope.lo)}


def candidate(t=6.2260827,reverse=False):
    # Float algorithm on squared fundamentals. Move starting box slightly
    # inwards so the final decimal numbers can be certified inside it.
    keys=np.array(MIDI)
    f=440*np.exp2((keys-A4)/12)
    b=synthetic_profile(keys)
    alpha=b/(1+b)*f*f
    lo=f*np.exp2(-1/120)*(1+1e-10)
    hi=f*np.exp2(1/120)*(1-1e-10)
    x=lo*lo
    x[A4-MIDI[0]]=440**2
    edges=[(i-MIDI[0],j-MIDI[0],p,q) for e in keyboard_edges(MIDI)
           for i,j,p,q in ((e.lo,e.hi,e.p,e.q),(e.hi,e.lo,e.q,e.p))]
    if reverse:
        edges.reverse()
    for k in range(1,10001):
        dx=0.
        for i,j,p,q in edges:
            y=(max(0.,p*np.sqrt(x[i]+(p*p-1)*alpha[i])-t)/q)**2-(q*q-1)*alpha[j]
            if y>x[j]:
                if j==A4-MIDI[0] or y>hi[j]**2:
                    raise ValueError("float sweep crossed a cap; no feasibility conclusion")
                dx=max(dx,y-x[j])
                x[j]=y
        if dx<1e-8:
            return {i:repr(float(v)) for i,v in zip(MIDI,np.sqrt(x))},k
    raise ValueError("float sweep did not settle")


def upper_certificate(freq,alpha,lower,upper,t):
    assert set(freq)==set(MIDI)
    fs={i:P(v) for i,v in freq.items()}
    assert fs[A4]==P(440)
    assert all(fs[i].lo>=lower[i].hi and fs[i].hi<=upper[i].lo for i in MIDI)
    x={i:v.powint(2) for i,v in fs.items()}
    max_residual=D(0)
    for e in keyboard_edges(MIDI):
        a=partial(x[e.lo],alpha[e.lo],e.p)
        b=partial(x[e.hi],alpha[e.hi],e.q)
        max_residual=max(max_residual,(a-b).abs_upper())
    assert max_residual<t.lo
    return max_residual


def study():
    alpha,lo,hi=box()
    tlo,thi=P("6.226082"),P("6.226083")
    cert=lower_certificate(tlo,alpha)
    fs,k=candidate()
    fsr,kr=candidate(reverse=True)
    ub=upper_certificate(fs,alpha,lo,hi,thi)
    ubr=upper_certificate(fsr,alpha,lo,hi,thi)
    return dict(bracket_hz=[str(tlo.lo),str(thi.hi)], lower_certificate=cert,
                anchor_path=ANCHOR, cycle=CYCLE, upper_residual_hz=str(ub),
                reverse_sweep_upper_residual_hz=str(ubr), sweeps=[k,kr],
                edges=316, tolerance_for_candidate_construction_hz="6.2260827",
                candidate_fundamentals_hz=fs, reverse_candidate_fundamentals_hz=fsr)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,default=Path("data/tension-cycle.json"))
    d=study()
    p.parse_args().out.write_text(json.dumps(d,indent=2)+"\n")
    print(d["bracket_hz"],d["lower_certificate"],d["upper_residual_hz"],d["sweeps"])
