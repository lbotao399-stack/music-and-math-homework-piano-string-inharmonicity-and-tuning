"""2:1 modal parametric resonance of a hinged, extensible stiff string."""
from argparse import ArgumentParser
import csv
from pathlib import Path
import math
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from scipy.special import ellipj, ellipk


def elliptic_parameter(eta):
    return eta / (2*(1+eta))


def propagate(h, eps, quarter=False, strength=8):
    """Lamé equation in elliptic time; vector columns are fundamental solutions."""
    K=ellipk(eps)
    def rhs(t, u):
        sn=ellipj(t,eps)[0]
        c=-(h-strength*eps*sn**2)
        return np.array([u[2],u[3],c*u[0],c*u[1]])
    sol=solve_ivp(rhs,(0,K if quarter else 2*K),[1.,0.,0.,1.],
                  method="DOP853",rtol=2e-13,atol=2e-14)
    if not sol.success:
        raise RuntimeError(sol.message)
    return sol.y[:,-1].reshape(2,2)


def bands(eta):
    """Neighbors of the double periodic eigenvalue h=4, independently via NN/DD."""
    if not 0 < eta <= .25:
        raise ValueError("implemented local band near h=4 for 0 < eta <= 0.25")
    eps=elliptic_parameter(eta)
    bracket=(4+2*eps-5*eps*eps,4+2*eps+5*eps*eps)
    hn=brentq(lambda h:propagate(h,eps,True)[1,0],*bracket,xtol=1e-14)
    hd=brentq(lambda h:propagate(h,eps,True)[0,1],*bracket,xtol=1e-14)
    R=lambda h:(h-8*eps)/(1-2*eps)
    b=lambda h:(R(h)-4)/(16-R(h))
    return sorted((b(hn),b(hd)))


def discriminant(eta,b):
    eps=elliptic_parameter(eta)
    R=4*(1+4*b)/(1+b)
    return propagate(R*(1-2*eps)+8*eps,eps)


def polarization_floquet(eta, delta, gamma_ratio=0.):
    """Cross-polarization Hill trace and growth divided by base linear omega.

    delta is the squared-frequency split divided by omega squared.
    gamma_ratio is amplitude damping / omega, for the transverse perturbation
    only; the base periodic pump amplitude is held fixed.
    """
    if eta <= 0 or gamma_ratio < 0 or delta <= -1:
        raise ValueError("expected eta > 0, gamma_ratio >= 0, delta > -1")
    eps = elliptic_parameter(eta)
    h = 1 + (delta - gamma_ratio**2)/(1+eta)
    M = propagate(h, eps, strength=2)
    growth = (np.log(max(abs(np.linalg.eigvals(M)))) *
              np.sqrt(1+eta)/(2*ellipk(eps)) - gamma_ratio)
    return float(np.trace(M)), float(growth)


def physical_example(L=.4, diameter=.001, E=200e9, density=7850, f=440):
    """Illustrative round wire parameters: tension computed from target linear f."""
    area=math.pi*diameter**2/4
    I=math.pi*diameter**4/64
    mu=density*area
    k=math.pi/L
    omega=2*math.pi*f
    tension=mu*(omega/k)**2-E*I*k**2
    b=E*I*k**2/tension
    eta_edges=[brentq(lambda eta:bands(eta)[j]-b,8*b,16*b,xtol=1e-13)
               for j in (1,0)]
    amp=lambda eta:math.sqrt(4*mu*omega**2*eta/(E*area*k**4))
    eta=sum(eta_edges)/2
    M=discriminant(eta,b)
    rate=max(0.,np.log(max(abs(np.linalg.eigvals(M))))) * omega*math.sqrt(1+eta)/(2*ellipk(elliptic_parameter(eta)))
    return dict(length_m=L,diameter_m=diameter,density_kg_m3=density,young_pa=E,tension_N=tension,B=b,
                lower_mm=1000*amp(eta_edges[0]),upper_mm=1000*amp(eta_edges[1]),
                gap_width_um=1e6*(amp(eta_edges[1])-amp(eta_edges[0])),
                midpoint_undamped_growth_s_inv=rate,det_monodromy=float(np.linalg.det(M)))


def run(out):
    out=Path(out)
    (out/"data").mkdir(parents=True,exist_ok=True)
    (out/"figures").mkdir(parents=True,exist_ok=True)
    eta=np.linspace(.008,.125,30)
    band=np.asarray([bands(x) for x in eta])
    with (out/"data"/"octave-instability-band.csv").open("w",newline="") as f:
        draw=csv.writer(f,lineterminator="\n")
        draw.writerow(["eta","b_lower","b_upper","scaled_lower","scaled_upper"])
        draw.writerows(np.column_stack((eta,band,(band-eta[:,None]/12)/eta[:,None]**2)))
    import json
    d=physical_example()
    (out/"data"/"octave-instability-wire.json").write_text(json.dumps(d,indent=2)+"\n")
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    with plt.rc_context({"svg.hashsalt":"octave-tongue","font.size":10}):
        fig,ax=plt.subplots(figsize=(8,4.4),layout="constrained")
        z=(band-eta[:,None]/12)/eta[:,None]**2
        ax.fill_between(eta,z[:,0],z[:,1],alpha=.25,label="Computed 2:1 instability gap")
        for a,c,l in [(1/128,"#1d6b55","Lower asymptote: 1/128"),(5/128,"#923865","Upper asymptote: 5/128")]:
            ax.axhline(a,color=c,ls="--",label=l)
        ax.set(xlabel="Geometric nonlinearity η",ylabel="Rescaled detuning (b − η/12) / η²",
               title="Narrow parametric instability of the second spatial mode (undamped)")
        ax.legend(frameon=False)
        ax.grid(alpha=.22)
        p=out/"figures"/"octave-instability.svg"
        fig.savefig(p,metadata={"Date":None})
        p.write_text("\n".join(s.rstrip() for s in p.read_text().splitlines())+"\n")
        plt.close(fig)
    print(json.dumps(d,indent=2))


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,default=Path("."))
    run(p.parse_args().out)
