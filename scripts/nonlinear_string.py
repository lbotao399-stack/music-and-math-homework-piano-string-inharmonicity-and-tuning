#!/usr/bin/env python3
"""Reproduce the isolated, pinned, geometrically extensible string experiment."""
from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from scipy.special import ellipk


@dataclass(frozen=True)
class Wire:
    length_m: float = 0.68
    radius_m: float = 0.00050
    tension_N: float = 650.0
    young_Pa: float = 200e9
    density_kg_m3: float = 7850.0

    def __post_init__(self):
        values = np.asarray(tuple(vars(self).values()))
        if not np.all(np.isfinite(values) & (values > 0)):
            raise ValueError("wire parameters must be finite positive SI values")

    @property
    def area(self):
        return np.pi * self.radius_m**2

    @property
    def mass_per_length(self):
        return self.density_kg_m3 * self.area

    @property
    def second_moment(self):
        return np.pi * self.radius_m**4 / 4

    @property
    def B(self):
        return np.pi**2 * self.young_Pa * self.second_moment / (self.tension_N * self.length_m**2)


def modes(wire, count):
    k = np.pi / wire.length_m * np.arange(1, count + 1)
    omega2 = (wire.tension_N + wire.young_Pa * wire.second_moment * k**2) * k**2 / wire.mass_per_length
    return k, omega2


def tension_increment(wire, k, q):
    """First axis of q is the mode number; columns may be distinct times."""
    return wire.young_Pa * wire.area / 4 * np.einsum("i,i...->...", k**2, q**2)


def energy(wire, k, omega2, q, v):
    mass = wire.mass_per_length * wire.length_m / 2
    quadratic = mass / 2 * (np.sum(v**2, axis=0) + np.einsum("i,i...->...", omega2, q**2))
    quartic = wire.length_m / (2 * wire.young_Pa * wire.area) * tension_increment(wire, k, q)**2
    return quadratic + quartic


def free_evolution(wire, count, q, v, times, *, rtol=1e-10, damp_s=0.0, crossing=False):
    """Damping is velocity amplitude loss per second (q'' + 2 damp_s q')."""
    k, omega2 = modes(wire, count)
    mass = wire.mass_per_length * wire.length_m / 2

    def rhs(_, y):
        q, v = y[:count], y[count:2 * count]
        a = -(omega2 + tension_increment(wire, k, q) * k**2 / wire.mass_per_length) * q - 2 * damp_s * v
        return np.r_[v, a, 2 * damp_s * mass * (v @ v)]

    def zero_crossing(_, y):
        return y[0]

    zero_crossing.direction = -1
    sol = solve_ivp(
        rhs, (times[0], times[-1]), np.r_[q, v, 0.0],
        t_eval=times, method="DOP853", rtol=rtol, atol=rtol * 1e-4,
        events=zero_crossing if crossing else None,
    )
    if not sol.success:
        raise RuntimeError(sol.message)
    return sol


def duffing_frequency(wire, amplitude_m, n=1):
    """Exact maximum-displacement (not RMS) frequency in Hz."""
    k, omega2 = modes(wire, n)
    omega2 = omega2[-1]
    z = wire.young_Pa / (4 * wire.density_kg_m3) * k[-1]**4 * np.asarray(amplitude_m)**2
    return np.sqrt(omega2 + z) / (4 * ellipk(z / (2 * (omega2 + z))))


def weak_cents(wire, amplitude_m, n=1):
    k, omega2 = modes(wire, n)
    p = wire.young_Pa * k[-1]**4 / (4 * wire.density_kg_m3 * omega2[-1]) * np.asarray(amplitude_m)**2
    return 1200 / np.log(2) * 3 / 8 * p


def cents(frequency, reference):
    return 1200 * np.log2(np.asarray(frequency) / reference)


def kick(wire, count, impulse_Ns, center_fraction=0.18, width_m=0.040):
    """Dirichlet heat-kernel impulse: exact modal coefficients, not a felt-contact law."""
    if not 0 < center_fraction < 1 or width_m <= 0:
        raise ValueError("kick center must lie inside wire and width must be positive")
    k, _ = modes(wire, count)
    return (2 * impulse_Ns / (wire.mass_per_length * wire.length_m)
            * np.sin(k * center_fraction * wire.length_m) * np.exp(-0.5 * (k * width_m)**2))


def table(path, fields, data):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(fields.split(","))
        writer.writerows(data)


def study(out):
    import matplotlib
    matplotlib.use("Agg")
    matplotlib.rcParams.update({"svg.hashsalt": "nonlinear-piano", "svg.fonttype": "none"})
    import matplotlib.pyplot as plt

    out = Path(out)
    for dirname in ("figures", "data"):
        (out / dirname).mkdir(parents=True, exist_ok=True)
    wire = Wire()
    f0 = duffing_frequency(wire, 0)
    amps_mm = np.array([0, .1, .25, .5, .75, 1, 1.5, 2., 2.5, 3., 4.])
    exact = cents(duffing_frequency(wire, amps_mm / 1e3), f0)
    numerical = []
    for amp in amps_mm[1:]:
        sol = free_evolution(wire, 1, [amp / 1e3], [0.0], np.linspace(0, 16/f0, 201), crossing=True)
        numerical.append(float(cents(1 / np.mean(np.diff(sol.t_events[0])), f0)))
    table(out / "data/nonlinear-backbone.csv", "amplitude_mm,exact_cents,weak_cents,numerical_cents",
          zip(amps_mm, exact, weak_cents(wire, amps_mm / 1e3), [0.0, *numerical]))

    times = np.linspace(0, 0.024, 1001)
    def shot(count, rtol=1e-9, damping=0.0):
        return free_evolution(wire, count, np.zeros(count), kick(wire, count, .004), times, rtol=rtol, damp_s=damping)

    ref = shot(24, 1e-11)
    damp = shot(16, 1e-10, 15.0)
    k, om2 = modes(wire, 16)
    damp_E = energy(wire, k, om2, damp.y[:16], damp.y[16:32])
    balance = np.max(np.abs((damp_E + damp.y[-1]) / damp_E[0] - 1))
    rows = []
    for count in (4, 8, 12, 16, 20):
        k, om2 = modes(wire, count)
        for rtol in (1e-7, 1e-9, 1e-11):
            s = shot(count, rtol)
            E = energy(wire, k, om2, s.y[:count], s.y[count:2*count])
            rows.append((count, rtol, float(np.max(np.abs(s.y[0] - ref.y[0]))*1e6),
                         float(np.max(np.abs(E / E[0] - 1)))))
    table(out / "data/nonlinear-convergence.csv", "mode_count,rtol,max_error_q1_um,max_relative_energy_defect", rows)
    k24, om24 = modes(wire, 24)
    delta_t = tension_increment(wire, k24, ref.y[:24])
    # Instantaneous coefficient is a diagnostic, not a time-varying spectrum estimate.
    a1 = np.sqrt(om24[0] + delta_t * k24[0]**2 / wire.mass_per_length) / (2 * np.pi)
    table(out / "data/nonlinear-kick.csv", "time_s,q1_m,tension_increment_N,instantaneous_coefficient_shift_cents",
          zip(times, ref.y[0], delta_t, cents(a1, f0)))

    fig, axes = plt.subplots(2, 2, figsize=(10.8, 7.3), constrained_layout=True)
    blue, orange = "#026C94", "#AD4800"
    xx = np.linspace(0, 4, 401)
    ax = axes[0, 0]
    ax.plot(xx, cents(duffing_frequency(wire, xx/1e3), f0), color=blue, label="Exact Duffing")
    ax.plot(xx, weak_cents(wire, xx/1e3), "--", color=orange, label="Leading $a^2$ term")
    ax.scatter(amps_mm[1:], numerical, color="#183040", s=14, zorder=3, label="Time integration")
    ax.axhline(1, color="#777777", linewidth=0.8)
    ax.set(xlabel="Fundamental peak displacement (mm)", ylabel="Frequency shift (cents)", title="A  |  Single-mode hardening")
    ax.legend(frameon=False, fontsize=8)
    ax = axes[0, 1]
    ax.plot(times*1e3, delta_t, color=blue)
    ax.set(xlabel="Time after idealized impact (ms)", ylabel="Additional tension (N)", title="B  |  Multimode tension is time dependent")
    ax = axes[1, 0]
    for tol, col in ((1e-7, orange), (1e-9, blue), (1e-11, "#524394")):
        subset = [(n, e) for n, t, e, _ in rows if t == tol]
        ax.semilogy(*zip(*subset), marker="o", color=col, label=f"rtol = {tol:.0e}")
    ax.set(xlabel="Retained modes", ylabel="Max. fundamental error (µm)", title="C  |  Modal and time-integration audit")
    ax.legend(frameon=False, fontsize=8)
    ax = axes[1, 1]
    ax.plot(times*1e3, damp_E/damp_E[0], color=blue, label="Mechanical energy")
    ax.plot(times*1e3, damp.y[-1]/damp_E[0], "--", color=orange, label="Cumulative dissipation")
    ax.plot(times*1e3, (damp_E+damp.y[-1])/damp_E[0], color="#524394", label="Sum")
    ax.set(xlabel="Time after idealized impact (ms)", ylabel="Fraction of initial energy", title="D  |  Damped energy balance")
    ax.legend(frameon=False, fontsize=8)
    for ax in axes.flat:
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(alpha=.17)
    fig.suptitle("Extensible stiff wire: controlled simulations, not piano measurements", fontsize=15, weight="bold")
    svg = out / "figures/nonlinear-string.svg"
    fig.savefig(svg, metadata={"Date": None})
    svg.write_text("\n".join(line.rstrip() for line in svg.read_text().splitlines()) + "\n")
    plt.close(fig)
    threshold_mm = 1e3 * brentq(lambda a: cents(duffing_frequency(wire, a), f0) - 1, 0, .01)
    result = dict(f1_Hz=float(f0), B=float(wire.B), one_cent_mm=float(threshold_mm),
                  peak_tension_increment_N=float(max(delta_t)), damping_balance=float(balance),
                  max_backbone_error_cents=float(np.max(np.abs(exact[1:] - numerical))))
    print(result)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parents[1])
    study(parser.parse_args().out)
