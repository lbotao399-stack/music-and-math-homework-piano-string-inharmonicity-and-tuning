"""Worst audible-rate proxies in Hz (not a perceptual model)."""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

from scripts.tuning_graph import C, keyboard_edges, problem, shift, solve, synthetic_profile


def beat_matrix(midi, b, edges):
    """H times fundamentals is a signed difference of partials in Hz."""
    idx = {int(n): i for i,n in enumerate(midi)}
    H = np.zeros((len(edges), len(midi)))
    for r,e in enumerate(edges):
        i,j = idx[e.lo],idx[e.hi]
        H[r,i] = -e.p*np.exp(shift(b[i],e.p)/C)
        H[r,j] = e.q*np.exp(shift(b[j],e.q)/C)
    return H


def minimax_hz(H, anchor, hertz, interval=None):
    """Primal solution plus independent dual solve in beat units."""
    if not np.isfinite(hertz) or hertz <= 0:
        raise ValueError("positive anchor required")
    A,b=np.delete(H,anchor,axis=1), H[:,anchor]*hertz
    E,n=A.shape
    if interval is not None:
        lower,upper=np.delete(interval[0],anchor),np.delete(interval[1],anchor)
        if np.any(lower<=0) or np.any(lower>upper):
            raise ValueError("invalid positive-frequency limits")
        variable_bounds=list(zip(lower,upper))
    else:
        variable_bounds=[(None,None)]*n
    c=np.r_[np.zeros(n), 1.]
    pos=np.column_stack([A,-np.ones(E)])
    neg=np.column_stack([-A,-np.ones(E)])
    r=linprog(c, A_ub=np.vstack((pos,neg)), b_ub=np.r_[-b,b],
              bounds=variable_bounds+[(0,None)], method="highs")
    if not r.success:
        raise RuntimeError(r.message)
    obj=np.r_[-b,b]
    le=np.ones((1,2*E))
    eq=np.hstack((A.T,-A.T))
    if interval is not None:
        obj=np.r_[obj,-lower,upper]
        le=np.c_[le,np.zeros((1,2*n))]
        eq=np.c_[eq,-np.eye(n),np.eye(n)]
    d=linprog(obj,A_ub=le,b_ub=[1.],A_eq=eq,b_eq=np.zeros(n),
              bounds=(0,None),method="highs")
    if not d.success:
        raise RuntimeError(d.message)
    y=d.x[:E]-d.x[E:2*E]
    F=np.insert(r.x[:n],anchor,hertz)
    if min(F)<=0:
        raise ValueError("primal optimum is not a positive-frequency tuning")
    rate=max(abs(H@F),default=0.)
    cert=float(b@y)
    if interval is None:
        assert np.max(abs(A.T@y),initial=0.)<1e-9
    else:
        v=A.T@y
        cert+=np.minimum(v*lower,v*upper).sum()
    assert abs(rate-cert)<2e-8
    assert np.sum(abs(y))<=1+1e-10
    return F,rate,y,cert


def two_edge_closed_form(low, B_low, B_high):
    """Fixed lower fundamental and two octave comparisons, 2:1 and 4:2."""
    F1=2*np.exp(shift(B_low,2)/C)*low
    w2=2*np.exp(shift(B_high,2)/C)
    F2=4*np.exp(shift(B_low,4)/C)*low/w2
    return (F1+w2*F2)/(1+w2), abs(F2-F1)*w2/(1+w2)


def tension_drift_bounds(midi, B, edges, ET, box_cents):
    """Uniform absolute beat drift per edge if retuning changes T, not EI or L."""
    eps=box_cents/C
    kappa=np.asarray(B)/(1+np.asarray(B))
    idx={int(n):i for i,n in enumerate(midi)}
    def partial(i,n):
        return (n*kappa[i]*(n*n-1)*ET[i]*np.expm1(2*eps)*np.exp(eps)/2)
    return np.array([partial(idx[e.lo],e.p)+partial(idx[e.hi],e.q) for e in edges])


def moving_tension_rates(midi, B, edges, ET, F):
    """Exact beam-model beat rates after changing tension at fixed L, μ, EI."""
    idx={int(n):i for i,n in enumerate(midi)}
    B=np.asarray(B)
    kappa=B/(1+B)
    def partial(i,n):
        return n*np.sqrt(F[i]**2+(n*n-1)*kappa[i]*ET[i]**2)
    return np.array([partial(idx[e.hi],e.q)-partial(idx[e.lo],e.p) for e in edges])


def study():
    midi=np.arange(21,109)
    b=synthetic_profile(midi)
    edges=keyboard_edges(midi)
    a,d,w=problem(midi,b,edges)
    H=beat_matrix(midi,b,edges)
    ET=440*np.exp2((midi-69)/12)
    x,e,_=solve(a,d,w,48)
    l2=ET*np.exp(x/C)
    mm,rate,y,cert=minimax_hz(H,48,440)
    mmb,rateb,yb,certb=minimax_hz(H,48,440,(ET*np.exp(-10/C),ET*np.exp(10/C)))
    bounds=tension_drift_bounds(midi,b,edges,ET,10)
    physical=moving_tension_rates(midi,b,edges,ET,mmb)
    assert np.all(abs(physical-H@mmb)<=bounds+1e-10)
    drift=float(abs(y)@bounds)
    physical_interval=(cert-drift,float(max(abs(physical))))
    assert physical_interval[0]<=physical_interval[1]+1e-8
    def stats(F):
        r=H@F
        offset=C*np.log(F/ET)
        cent=a@offset-d
        e=edges[np.argmax(abs(r))]
        lo=np.argmax(a==-1,axis=1)
        assert np.max(abs(r/(-H[np.arange(len(edges)),lo]*F[lo])-
                         np.expm1(cent/C)))<1e-13
        return dict(max_hz=float(max(abs(r))), rms_hz=float(np.sqrt(np.mean(r*r))),
                    weighted_rms_cent=float(np.sqrt(np.dot(w,cent*cent)/sum(w))),
                    worst_edge=[e.lo,e.hi,e.p,e.q], offset_range_cent=[float(min(offset)),float(max(offset))])
    return dict(equal_temperament=stats(ET), cents_least_squares=stats(l2), hz_minimax=stats(mm),
                hz_minimax_within_10c=stats(mmb), dual_hz=cert, boxed_dual_hz=certb,
                moving_tension_interval_hz=physical_interval,
                moving_tension_max_edge_drift_hz=float(max(bounds)),
                moving_tension_cert_drift_hz=drift,
                dual_edges=[[e.lo,e.hi,e.p,e.q,float(v)] for e,v in zip(edges,y) if abs(v)>1e-9],
                two_edge_220Hz_fixed_lower=two_edge_closed_form(220,4e-4,4e-4))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,default=Path("data/beat-minimax.json"))
    text=json.dumps(study(),indent=2)+"\n"
    p.parse_args().out.write_text(text)
    print(text)
