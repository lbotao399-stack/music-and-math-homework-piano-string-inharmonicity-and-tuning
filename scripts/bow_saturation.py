"""Local double-onset calculation for F(v)=(g0+mu)v+beta*v**2-kappa*v**3."""
import numpy as np

from scripts.bow_onset import K,D,coincident_onset

P=np.array([5/8,15/16])
D0=np.array(D,dtype=float)
K0=np.array(K,dtype=float)


def modes_and_transfer():
    _,g,O=coincident_onset()
    g=float(g)
    O=np.array(O)
    def H(s):
        den=s*s+D0*s+K0
        n=s*(P[0]*den[1]+P[1]*den[0])
        return n/(den.prod()-g*n)
    r=np.array([-1/(g*g*np.sum(P*(K0-s*s)/(s*s+D0*s+K0)**2)) for s in 1j*O])
    return O,r,H


def coefficients(beta,kappa):
    if kappa<=0:raise ValueError('positive cubic saturation required')
    O,r,H=modes_and_transfer()
    z=np.empty((2,2),complex)
    for j,k in [(0,1),(1,0)]:
        z[j,j]=r[j]*(-3*kappa+2*beta*beta*H(2j*O[j]))
        z[j,k]=r[j]*(-6*kappa+4*beta*beta*(
            H(1j*(O[j]+O[k]))+H(1j*(O[j]-O[k]))))
    return r,-z.real/r.real[:,None],z


def margins(beta,kappa):
    _,S,_=coefficients(beta,kappa)
    return 1-np.array([S[1,0]/S[0,0],S[0,1]/S[1,1]])


if __name__=='__main__':
    for b in [0.,5.3]:
        r,S,c=coefficients(b,1.)
        print('beta',b,'residues',r,'saturation',S,'transverse margins',margins(b,1.))
    _,S0,_=coefficients(0.,1.)
    _,S1,_=coefficients(1.,1.)
    d=S1-S0
    t=np.sqrt((S0[0,1]-S0[1,1])/(d[1,1]-d[0,1]))
    t_self=np.sqrt(-S0[0,0]/d[0,0])
    print('threshold beta/sqrt(kappa)',t,'lower-mode self sign changes at',t_self)
