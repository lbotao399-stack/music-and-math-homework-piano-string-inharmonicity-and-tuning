"""One polarisation of a stiff string with a passive one-mode bridge load.

Frequencies are reported on the lossless string-like branches, away from the
bare bridge resonance. Parameters are illustrative, not fit to recordings.
"""
import csv
from pathlib import Path

import numpy as np
from scipy.linalg import eigh
from scipy.optimize import brentq

CENTS = 1200/np.log(2)


def omega(s, alpha):
    return s*np.sqrt(1+alpha*s*s)


def characteristic(s, alpha, epsilon, gamma):
    """Regular (pole-free) determinant, s=kL and gamma=M T/(K mu L²)."""
    b=np.sqrt(s*s+1/alpha)
    p=1+alpha*s*s
    return ((1-gamma*omega(s,alpha)**2)*(1+s*s/(b*b))*np.sin(s)
            + epsilon*(p*s*np.cos(s)
                        - alpha*s**4/b*np.sin(s)/np.tanh(b)))


def exact_mode(n, B, epsilon, g):
    """Return f_n/f_* continuing the pinned n branch near epsilon=0."""
    if int(n)!=n or n<1 or B<=0 or epsilon<0 or g<0:
        raise ValueError("need n≥1, B>0, ε≥0, g≥0")
    alpha,gamma = B/np.pi**2,g/np.pi**2
    s=n*np.pi
    rigid=omega(s,alpha)
    if epsilon==0:
        return rigid/np.pi
    b=B*n*n
    z=1-g*n*n*(1+b)
    if abs(z)<.10:
        raise ValueError("too close to the bare bridge resonance")
    ds=-s*epsilon*(1+b)**2/((1+2*b)*z)
    if abs(ds)>.06*np.pi:
        raise ValueError("not in the small-shift branch used here")
    fun=lambda t:characteristic(t,alpha,epsilon,gamma)
    lo,hi=sorted((s,s+2*ds))
    if fun(lo)*fun(hi)>0:
        raise ValueError("predicted local bracket does not contain a root")
    return omega(brentq(fun,lo,hi,xtol=1e-13),alpha)/np.pi


def normalized_correction(n,B,epsilon,g):
    """First order in compliance; no small-B expansion."""
    def h(i):
        b=B*i*i
        return (1+b)/(1-g*i*i*(1+b))
    return -CENTS*epsilon*(h(n)-h(1))


def ritz_modes(count, B, epsilon, g):
    """Independent lossless generalized eigenproblem in {s, sin(nπs)}."""
    n=np.arange(1,count+1)
    t=np.pi*n
    mass=np.diag(np.r_[1/3+g/(np.pi**2*epsilon),np.full(count,.5)])
    mass[0,1:]=mass[1:,0]=(-1.)**(n+1)/t
    stiffness=np.diag(np.r_[1+1/epsilon,.5*t*t*(1+B*n*n)])
    return np.sqrt(eigh(stiffness,mass,eigvals_only=True))/np.pi


def example(output):
    # A3-like bulk frequency; illustrative local bridge oscillator.
    B=.0004
    T,L,fstar,K,fb=700.,.65,220.,5.e6,2800.
    epsilon=T/(K*L)
    g=(fstar/fb)**2
    out=[]
    ritz=ritz_modes(100,B,epsilon,g)
    for n in range(1,9):
        f=exact_mode(n,B,epsilon,g)
        f0=n*np.sqrt(1+B*n*n)
        a=CENTS*np.log(f/(n*exact_mode(1,B,epsilon,g)))
        pinned=CENTS*np.log(f0/(n*np.sqrt(1+B)))
        static=exact_mode(n,B,epsilon,0.)
        ast=CENTS*np.log(static/(n*exact_mode(1,B,epsilon,0.)))
        err=min(abs(ritz-f))*fstar
        out.append((n,f0*fstar,f*fstar,pinned,a-pinned,normalized_correction(n,B,epsilon,g),
                    ast-pinned,err))
    with Path(output).open('w',newline='') as o:
        w=csv.writer(o,lineterminator="\n")
        w.writerow(["n","pinned_Hz","loaded_Hz","pinned_cent","load_delta_cent",
                    "load_delta_first_order_cent","static_only_delta_cent","ritz_error_Hz"])
        w.writerows(out)
    return out


if __name__=='__main__':
    example("data/bridge-loading.csv")
