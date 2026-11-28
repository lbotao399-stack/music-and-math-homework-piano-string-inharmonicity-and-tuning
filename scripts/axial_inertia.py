"""Frequency-domain axial-inertia diagnostic for a fixed-end stiff string."""
import math
from scripts.floquet_octave import physical_example


def transfer(nu, axial_omega):
    """Forced ratio of nonuniform strain to geometric strain; no free motion."""
    if axial_omega <= 0:
        raise ValueError("axial natural frequency must be positive")
    r = (nu/axial_omega)**2
    if r == 1.:
        raise ValueError("undamped resonance has no bounded periodic response")
    return -r/(1-r)


def example(amp=1.73e-3):
    wire = physical_example()
    L, d, E, rho, b = [wire[key] for key in ("length_m", "diameter_m",
                                             "young_pa", "density_kg_m3", "B")]
    f = 440.
    k = math.pi/L
    area = math.pi*d*d/4
    axial_f = math.sqrt(E/rho)/(2*L)
    H = transfer(2*f, 2*axial_f)
    a2 = (k*amp)**2/8
    uniform = E*area*a2
    omega = 2*math.pi*f
    alpha = (E/rho)*k**4/4
    eta = alpha*amp**2/omega**2
    shift = eta*H/16    # leading fractional change relative to the QS frequency
    mode_f = lambda n: n*f*math.sqrt((1+b*n*n)/(1+b))
    pairs = {(n,n+1): (mode_f(n)+mode_f(n+1),
                      abs(transfer(mode_f(n)+mode_f(n+1),axial_f))) for n in (6,7)}
    return dict(axial_f_Hz=axial_f, uniform_N=uniform,
                nonuniform_N=abs(H)*uniform,
                pitch_change_cents=1200*shift/math.log(2),
                mode3_initial_accel_m_s2=-1.5*(E/rho)*k*k*a2*H*amp,
                pairs_Hz_and_abs_transfer=pairs)


if __name__ == "__main__":
    for label, value in example().items():
        print(label, value)
