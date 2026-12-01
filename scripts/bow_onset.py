"""Two passive modes with local velocity-weakening feedback at one point."""
from dataclasses import dataclass
from fractions import Fraction as F
from math import acos,pi,sqrt

import numpy as np
from numpy.polynomial.polynomial import polymul

K=(F(1),F('4.41'))
D=(F('.02'),F('.03'))
P={'L/4': (F('0.5'),F(1)), 'L/3':(F('0.75'), F('0.75'))}


def denom(i,x):
    return (K[i]-x)**2+D[i]**2*x


def numerator(p,x):
    return p[0]*(K[0]-x)*denom(1,x)+p[1]*(K[1]-x)*denom(0,x)


def quartic(p,g):
    a=D[0]-g*p[0]
    b=D[1]-g*p[1]
    return a+b, sum(K)+a*b-g*g*p[0]*p[1], a*K[1]+b*K[0], K[0]*K[1]


def routh(p,g):
    a,b,c,d=quartic(p,g)
    return a,b,c,d,a*b-c,a*b*c-c*c-a*a*d


def sq_bounds(x,y):
    return (min(x*x,y*y) if x*y>0 else 0,max(x*x,y*y))


@dataclass(frozen=True)
class Crossing:
    x_lo:F
    x_hi:F
    g_lo:F
    g_hi:F

    @property
    def omega(self):
        return sqrt(float((self.x_lo+self.x_hi)/2))

    @property
    def gain(self):
        return float((self.g_lo+self.g_hi)/2)


def crossings(p):
    if len(p)!=2 or not all(v>0 for v in p):
        raise ValueError('two positive squared contact amplitudes required')
    den=[np.array([float(k*k),float(d*d-2*k),1.]) for k,d in zip(K,D)]
    co=sum(float(p[i])*polymul([float(K[i]),-1.],den[1-i]) for i in range(2))
    # A floating root seeds each bracket; no number of roots is inferred from it.
    # Three disjoint exact sign-changing brackets exhaust this cubic.
    out=[]
    for v in sorted(np.roots(co[::-1]).real):
        a=F(round(float(v)*10**10),10**10)
        lo,hi=a-F(1,10**10),a+F(1,10**10)
        if not lo>0 or not numerator(p,lo)*numerator(p,hi)<0:
            raise ValueError('failed exact root isolation')
        if out and not out[-1].x_hi<lo:
            raise ValueError('root brackets overlap')
        y_min=y_max=F(0)
        for i in range(2):
            s,t=sq_bounds(K[i]-hi,K[i]-lo)
            y_min+=p[i]*D[i]*lo/(t+D[i]**2*hi)
            y_max+=p[i]*D[i]*hi/(s+D[i]**2*lo)
        out.append(Crossing(lo,hi,1/y_max,1/y_min))
    by_gain=sorted(out,key=lambda v:v.g_lo)
    if not all(a.g_hi<b.g_lo for a,b in zip(by_gain,by_gain[1:])):
        raise ValueError('gain intervals overlap')
    return by_gain


def coincident_onset():
    """Exact rational check of the two-pair onset at one intermediate position."""
    ratio=D[1]/D[0]
    theta=acos(sqrt(float(ratio/4)))
    p=(1-ratio/4,ratio*(1-ratio/4))
    gs=D[0]/p[0]
    a,b,c,d=quartic(p,gs)
    assert a==c==0 and b>0 and b*b-4*d>0 and d>0
    A=sum(D)
    C=D[0]*K[1]+D[1]*K[0]
    # Below gs write t=1-g/gs>0. a1=A*t, a3=C*t and a2 rises
    # linearly with t. These are the minimal two Routh margins at t=0
    # after removing t and t^2, respectively.
    assert A*b-C>0 and A*b*C-C*C-A*A*d>0
    return theta/pi,gs,tuple(sorted(np.sqrt(np.roots([1.,-float(b),float(d)]))))


if __name__=='__main__':
    for k,p in P.items():
        for j,z in enumerate(crossings(p)):
            print(k,'first' if j==0 else 'other',
                  f'g={z.gain:.8f}',f'Omega={z.omega:.8f}')
    a,g,f=coincident_onset()
    print(f'a/L={a:.8f}; g={g}; two pairs at {f}')
