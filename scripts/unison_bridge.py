"""Complex poles of two stiff strings sharing a damped bridge (illustration)."""
import csv
from pathlib import Path

import numpy as np
from scipy.linalg import cholesky, eigvals, solve_triangular
from scipy.optimize import linear_sum_assignment, root

L, T, MU = .65, 700., 700./(2*.65*220.)**2
D = .0004*T*L**2/np.pi**2
F0 = np.sqrt((T*(np.pi/L)**2 + D*(np.pi/L)**4)/MU)/(2*np.pi)
M, R = .02, 500.
K = M*(2*np.pi*F0)**2


def masses(delta_hz):
    """Symmetric bare frequency detuning achieved by changing only line density."""
    return MU*(F0/(F0+np.array([.5,-.5])*delta_hz))**2


def terms(z, mu):
    k2 = 2*mu*z*z/(T+np.sqrt(T*T+4*D*mu*z*z))
    k, b = np.sqrt(k2), np.sqrt(k2+T/D)
    return ((1+k2/b**2)*np.sin(k*L),
            D*(b**2*k*np.cos(k*L) - k2**2/b*np.sin(k*L)/np.tanh(b*L)))


def determinant(z, mu):
    p,g = terms(z,mu)
    return p[0]*p[1]*(K-M*z*z-1j*R*z)+g[0]*p[1]+g[1]*p[0]


def weak_roots(delta_hz):
    gamma = (T+D*(np.pi/L)**2)/(L*R)
    return 2*np.pi*F0-1j*gamma+np.array([-1,1])*np.lib.scimath.sqrt((np.pi*delta_hz)**2-gamma**2)


def exact_roots(delta_hz):
    mu = masses(delta_hz)
    base = 2*np.pi*F0
    roots=[]
    for seed in weak_roots(delta_hz):
        w=seed-base
        def residual(v):
            r=determinant(base+complex(*v),mu)
            return [r.real,r.imag]
        f=root(residual,[w.real,w.imag],tol=1e-10)
        if np.linalg.norm(f.fun)>1e-7:
            raise RuntimeError((delta_hz,f.message,f.fun))
        roots.append(base+complex(*f.x))
    if abs(roots[0]-roots[1])<1e-5:
        raise RuntimeError('both starts converged to the same root')
    return np.array(roots)


def ritz_roots(delta_hz, count):
    """Independent quadratic eigenproblem, using x/L and each string's sines."""
    n=np.arange(1,count+1)
    k=np.pi*n/L
    c=1+2*count
    mm,cc,kk=[np.zeros((c,c)) for _ in range(3)]
    mm[0,0],cc[0,0],kk[0,0]=M,R,K+2*T/L
    for i,mu in enumerate(masses(delta_hz)):
        sl=slice(1+i*count,1+(i+1)*count)
        mm[0,0]+=mu*L/3
        mm[0,sl]=mm[sl,0]=mu*L*(-1.)**(n+1)/(np.pi*n)
        mm[sl,sl]=np.diag(np.full(count,.5*mu*L))
        kk[sl,sl]=np.diag(.5*L*(T*k*k+D*k**4))
    # Separate numerical conditioning from modal truncation.  Congruence
    # by the mass Cholesky factor and time scale w0 leaves the pencil
    # roots unchanged.  With exp(-izt), z=i*w0*s_dimensionless.
    factor = cholesky(mm, lower=True)
    def whiten(matrix):
        left = solve_triangular(factor, matrix, lower=True)
        return solve_triangular(factor, left.T, lower=True).T

    w0 = 2 * np.pi * F0
    I, Z = np.eye(c), np.zeros((c,c))
    generator = np.block([[Z, I], [-whiten(kk)/w0**2, -whiten(cc)/w0]])
    z = 1j * w0 * eigvals(generator)
    return z[np.argsort(abs(z-2*np.pi*F0))[:2]]


def ordered(reference,roots):
    _, match=linear_sum_assignment(abs(reference[:,None]-roots[None,:]))
    return roots[match]


def build(output):
    rows=[]
    for detuning in np.linspace(0,1.6,81):
        exact=exact_roots(detuning)
        approx=weak_roots(detuning)
        ritz=ordered(exact,ritz_roots(detuning,40))
        for i,z in enumerate(exact):
            rows.append((detuning,i,z.real/(2*np.pi)-F0,-z.imag,
                         (approx[i].real/(2*np.pi)-F0),-approx[i].imag,abs(z-ritz[i])))
    with Path(output).open('w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(['bare_difference_Hz','branch','exact_shift_Hz','exact_decay_per_s',
                      'frozen_shift_Hz','frozen_decay_per_s','ritz_angular_error_per_s'])
        out.writerows(rows)
    return np.array(rows)




def plot(rows, output):
    import matplotlib.pyplot as plt
    from matplotlib import rc_context
    with rc_context({'svg.hashsalt':'piano-unison-bridge','font.size':9}):
        a=rows.reshape(-1,2,rows.shape[1])
        x=a[:,0,0]
        fig, (left,right)=plt.subplots(1,2,figsize=(6.6,2.48),layout='constrained')
        specs=((left,abs(np.diff(a[:,:,2],axis=1)),abs(np.diff(a[:,:,4],axis=1)),
                'Coupled frequency gap (Hz)'),
               (right,np.sort(a[:,:,3]),np.sort(a[:,:,5]),r'Amplitude decay rate ($\mathrm{s}^{-1}$)'))
        for ax,exact,frozen,label in specs:
            ax.plot(x,exact,color='#124a62',linewidth=2.6,label='PDE determinant')
            ax.plot(x,frozen,color='#e18336',linewidth=1,linestyle='--',label='Two-pole approximation')
            ax.axvline((T+D*(np.pi/L)**2)/(L*R*np.pi),color='.35',ls=':',lw=.85)
            ax.set(xlabel='Fixed-end frequency difference (Hz)',ylabel=label)
            ax.spines[['top','right']].set_visible(False)
        left.legend(loc='upper left',frameon=False,fontsize=7)
        fig.savefig(output,metadata={'Date':None})
        plt.close(fig)
        path=Path(output)
        path.write_text('\n'.join(line.rstrip() for line in path.read_text().splitlines())+'\n')


if __name__=='__main__':
    rows=build('data/unison-bridge.csv')
    print('Max Ritz angular error:',max(rows[:,-1]))
    plot(rows,'figures/unison-bridge.svg')
