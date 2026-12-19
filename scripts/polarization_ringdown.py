"""Gain of infinitesimal cross-polarization seeds in the freely decaying model."""
import argparse
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp


def ringdown(f=440., eta=.00946248, delta=.00946248/4, gamma_p=1.,
             gamma_q=.5, duration=2., steps_per_cycle=12):
    """Return time, largest singular value, and determinant of seed propagator.

    Pump state is (p/A0, p_dot/(omega*A0)); probe columns use (q,q_dot/omega_perp).
    The time grid samples 64 points per pump cycle; maxima are grid maxima.
    """
    if f <= 0 or eta < 0 or delta <= -1 or min(gamma_p, gamma_q) < 0:
        raise ValueError("invalid squared frequency, nonlinearity or damping")
    omega = 2*np.pi*f
    other = omega*np.sqrt(1+delta)
    def rhs(t, u):
        p, v = u[:2]
        q, w = u[2:4], u[4:6]
        return np.r_[omega*v, -2*gamma_p*v-omega*(p+eta*p**3),
                     other*w, -2*gamma_q*w-(other+omega**2*eta*p**2/other)*q]
    grid = np.linspace(0., duration, int(np.ceil(duration*f*64))+1)
    sol = solve_ivp(rhs, (0., duration), [1.,0.,1.,0.,0.,1.], t_eval=grid,
                    method="DOP853", max_step=1/(steps_per_cycle*f),
                    rtol=2e-10, atol=2e-12)
    if not sol.success:
        raise RuntimeError(sol.message)
    matrices = sol.y[2:].T.reshape(-1,2,2).transpose(0,2,1)
    return grid, np.linalg.svd(matrices, compute_uv=False)[:,0], np.linalg.det(matrices)


def run(out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    out = Path(out)
    (out/"figures").mkdir(parents=True,exist_ok=True)
    with plt.rc_context({"svg.hashsalt":"piano-ringdown"}):
        fig, ax = plt.subplots(figsize=(7.2,4),layout="constrained")
        for g, color in [(0.,"#225ea8"),(.5,"#9e3d4c"),(1.5,"#267357")]:
            t, gain, det = ringdown(gamma_q=g)
            j = int(np.argmax(gain))
            print(f"gamma_q={g:.1f}/s: gain {gain[j]:.6f} at {t[j]:.6f} s; "
                  f"det error {np.max(np.abs(det-np.exp(-2*g*t))):.2e}")
            # Max and min within a short interval show the fast oscillatory envelope.
            stride = 64
            n = (len(t)-1)//stride
            ts = t[:n*stride].reshape(n,stride).mean(axis=1)
            bins = gain[:n*stride].reshape(n,stride)
            ax.plot(ts,bins.max(axis=1),color=color,label=f"Orthogonal damping {g:g}/s")
            ax.fill_between(ts,bins.min(axis=1),bins.max(axis=1),color=color,alpha=.15)
        ax.axhline(1,color="gray",linestyle="--",linewidth=.8)
        ax.set(xlabel="Time after release (s)",ylabel="Maximum gain over initial seed phase",
               title="Two-polarization ringdown, 440 Hz illustrative wire")
        ax.grid(alpha=.2)
        ax.legend(frameon=False)
        p = out/"figures/polarization-ringdown.svg"
        fig.savefig(p,metadata={"Date":None})
        p.write_text("\n".join(line.rstrip() for line in p.read_text().splitlines())+"\n")
        plt.close(fig)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out",type=Path,default=Path("."))
    run(ap.parse_args().out)
