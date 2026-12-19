"""Finite-gain Floquet map for the two-mode curved bow-point model."""
import argparse
import csv
import sys

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import root

from scripts.bow_saturation import D0, K0, P, coefficients, modes_and_transfer

G0 = 4/125
BETA = (4.8, 5.0, 5.13453, 5.2, 5.3, 5.4)
AMPLITUDES = ((.001,.003,.006,.009,.012), (.0003,.0006,.0012,.0024,.0048))
P0 = np.sqrt(P)
O, _, _ = modes_and_transfer()


def dynamics(x, beta, eps):
    q,w = x[:2], x[2:]
    v = P0 @ w
    force = ((G0+eps)+beta*v-v*v)*v
    return np.r_[w, -K0*q-D0*w+P0*force]


def jacobian(x, beta, eps):
    v = P0 @ x[2:]
    slope = G0+eps+2*beta*v-3*v*v
    return np.block([[np.zeros((2,2)), np.eye(2)],
                     [-np.diag(K0), -np.diag(D0)+slope*np.outer(P0,P0)]])


def integrate(x,T,beta,eps,rtol,variational=False,slices=64):
    if not variational:
        return solve_ivp(lambda _,z: dynamics(z,beta,eps), (0,T), x,
                         method='DOP853',rtol=rtol,atol=rtol/100,
                         max_step=T/slices).y[:,-1]

    def augmented(_,z):
        f = dynamics(z[:4], beta, eps)
        J = jacobian(z[:4], beta, eps)
        return np.r_[f, (J@z[4:20].reshape(4,4)).ravel(), np.trace(J)]

    end = solve_ivp(augmented, (0,T), np.r_[x,np.eye(4).ravel(),0.],
                    method='DOP853',rtol=rtol,atol=rtol/100,
                    max_step=T/slices).y[:,-1]
    return end[:4], end[4:20].reshape(4,4), end[-1]


def guess(j,beta,eps):
    _,S,_=coefficients(beta,1)
    s = 1j*O[j]
    q = G0*P0/(s*s+D0*s+K0)
    amp = 2*np.sqrt(eps/S[j,j])
    a = amp*np.exp(-1j*np.angle(q[j]))
    x = np.real(a*np.r_[q,s*q])
    return np.r_[x, (2*np.pi/O[j])]


def one(j,beta,A,rtol,slices,orbit=False):
    x0=guess(j,beta,1e-6)
    scale=A
    gain0=1e-6*(A/x0[j])**2
    x0[:4] *= A/x0[j]
    i=1-j
    T0=x0[-1]

    def unpack(y):
        x=np.zeros(4)
        x[j]=A
        x[i],x[2+i]=y[:2]
        return x,y[2],y[3]

    def residual(y):
        x,T,eps=unpack(y)
        return (integrate(x,T,beta,eps,rtol,slices=slices)-x)/scale

    ans=root(residual,[x0[i],x0[2+i],T0,gain0],tol=1e-10)
    x,T,eps=unpack(ans.x)
    end,M,L=integrate(x,T,beta,eps,rtol,True,slices=slices)
    residual_max=np.max(np.abs(residual(ans.x)))
    assert residual_max<1e-10, (j,beta,A,ans.message,ans.x,residual_max)
    assert abs(T/T0-1)<.03
    assert dynamics(x,beta,eps)[2+j]<0
    assert np.max(np.abs(end-x))<1e-9*scale
    assert abs(np.linalg.det(M)-np.exp(L))<2e-10
    mul=np.linalg.eigvals(M)
    phase=int(np.argmin(abs(mul-1)))
    assert abs(mul[phase]-1)<1e-8, (j,beta,A,mul,abs(mul[phase]-1))
    idx = [k for k in range(len(mul)) if k!=phase]
    radial = min(idx,key=lambda k: abs(mul[k].imag))
    trans = [mul[k] for k in idx if k!=radial]
    assert abs(trans[0]-trans[1].conjugate())<2e-10
    assert abs(mul[radial].imag)<1e-9 and abs(trans[0].imag)>.05, (j,beta,A,mul)
    if orbit:
        return x,T,eps,M
    return T, eps, np.log(abs(mul[radial]))/T, np.log(abs(trans[0]))/T, residual_max


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--csv',type=argparse.FileType('w'),default=sys.stdout)
    a=p.parse_args()
    out=csv.writer(a.csv,lineterminator='\n')
    out.writerow(('beta','branch','q_at_section','period','eps','radial_exponent',
                 'transverse_exponent','local_transverse_exponent','residual','refinement_delta'))
    for beta in BETA:
        r,S,_=coefficients(beta,1)
        for j in (0,1):
            for A in AMPLITUDES[j]:
                base=np.array(one(j,beta,A,4e-12,64))
                fine=np.array(one(j,beta,A,5e-14,96))
                err=max(abs(base[:4]-fine[:4]))
                assert err<5e-9,(j,beta,A,err)
                local=r[1-j].real*fine[1]*(1-S[1-j,j]/S[j,j])
                out.writerow((beta,j+1,A,*[f'{x:.10g}' for x in fine[:4]],
                              f'{local:.10g}',f'{fine[-1]:.3g}',f'{err:.3g}'))


if __name__=='__main__':
    main()
