#!/usr/bin/env python3
"""Reproduce a synthetic frequency-estimation and excitation experiment."""
import argparse
import csv
from itertools import combinations
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import minimize_scalar

CENT = 1200 / np.log(2)
SEED = 618349
TRUE_F, TRUE_B, NOISE_CENTS = 220.0, 4.53e-4, 0.35
TRAIN = np.array([1, 2, 3, 5, 7, 9, 12])
HOLDOUT = np.array([4, 6, 8, 10, 11])


def partials(n, fundamental, b):
    """Pinned-string frequencies in Hz, normalized at the sounding fundamental."""
    n = np.asarray(n, dtype=float)
    return n * fundamental * np.sqrt((1 + b * n**2) / (1 + b))


def log_offset(n, b):
    return (np.log1p(b * np.asarray(n, dtype=float)**2) - np.log1p(b)) / 2


def fit(n, frequencies, sigma_cents=NOISE_CENTS, bmax=0.02):
    """Profile log F analytically; numerically minimize remaining 1-D loss."""
    n, f = np.asarray(n, dtype=float), np.asarray(frequencies, dtype=float)
    sigma = np.broadcast_to(np.asarray(sigma_cents, dtype=float), n.shape) / CENT
    if n.ndim != 1 or len(n) < 2 or n.shape != f.shape or len(np.unique(n)) != n.size:
        raise ValueError("need distinct indexed partials and one frequency each")
    if not all(np.isfinite(x).all() for x in (n, f, sigma)) or not (np.all(n >= 1)
        and np.all(n == np.floor(n)) and np.all(f > 0) and np.all(sigma > 0)
        and 0 < bmax < np.inf):
        raise ValueError("require positive finite frequencies, errors and B upper bound")
    z = np.log(f / n)
    w = 1 / sigma**2

    def profile(b):
        y = z - log_offset(n, b)
        a = np.average(y, weights=w)
        return a, np.dot(w, (y-a)**2)

    optimum = minimize_scalar(lambda b: profile(b)[1], bounds=(0, bmax),
                              method="bounded", options={"xatol": 1e-15})
    if not optimum.success:
        raise RuntimeError(optimum.message)
    b = min((0.0, optimum.x, float(bmax)), key=lambda b: profile(b)[1])
    return float(np.exp(profile(b)[0])), float(b)


def fisher_b_sd(n, b, sigma_cents=NOISE_CENTS):
    """Linearized B standard error under independent known Gaussian log-errors."""
    n = np.asarray(n, dtype=float)
    w = (CENT / np.broadcast_to(sigma_cents, n.shape))**2
    v = 0.5 * (n**2 / (1 + b*n**2) - 1 / (1+b))
    return 1 / np.sqrt(np.dot(w, (v - np.average(v, weights=w))**2))


def spectra(n, pickup=0.29, strike=1/8, pluck=1/5, b=TRUE_B):
    n = np.asarray(n, dtype=float)
    fn = partials(n, 1.0, b)
    strike_amplitudes = abs(np.sin(np.pi*n*strike) * np.sin(np.pi*n*pickup) / fn)
    pluck_amplitudes = abs(np.sin(np.pi*n*pluck) * np.sin(np.pi*n*pickup) / n**2)
    # Periodic-drive control, not a nonlinear bow model. Steady-state pickup.
    forcing_harmonics = n.copy()
    modal_force_pickup = np.sin(np.pi*n*strike) * np.sin(np.pi*n*pickup)
    omega = 2*np.pi*fn
    probe = 2*np.pi*forcing_harmonics[None, :]
    gamma = omega[:, None] / 200
    transfer = 1/(omega[:, None]**2 - probe**2 + 2j*gamma*probe)
    driven_amplitudes = abs(modal_force_pickup @ transfer / n)
    return fn, strike_amplitudes, pluck_amplitudes, forcing_harmonics, driven_amplitudes


def run(out, trials=400):
    if trials < 2:
        raise ValueError("need at least two Monte Carlo trials")
    out = Path(out)
    figures, data = out / "figures", out / "data"
    figures.mkdir(parents=True, exist_ok=True)
    data.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    n = np.arange(1, 15)
    truth = partials(n, TRUE_F, TRUE_B)
    observed = truth * np.exp(rng.normal(0, NOISE_CENTS/CENT, n.size))
    f_fit, b_fit = fit(TRAIN, observed[TRAIN-1])
    ideal_fit = np.exp(np.mean(np.log(observed[TRAIN-1]/TRAIN)))
    hres = CENT*np.log(observed[HOLDOUT-1]/(HOLDOUT*ideal_fit))
    mres = CENT*np.log(observed[HOLDOUT-1]/partials(HOLDOUT, f_fit,b_fit))
    with (data/"synthetic-inharmonicity-study.csv").open("w", newline="") as stream:
        w = csv.writer(stream, lineterminator="\n")
        w.writerow(["partial","split","input_hz_synthetic","truth_hz_synthetic",
                    "stiff_prediction_hz","harmonic_prediction_hz"])
        for k,y,a in zip(n,observed,truth):
            split = "train" if k in TRAIN else "holdout" if k in HOLDOUT else "unused"
            w.writerow([k,split,f"{y:.9f}",f"{a:.9f}",f"{partials(k,f_fit,b_fit):.9f}",
                        f"{k*ideal_fit:.9f}"])

    short = np.arange(1, 5)
    def draws(ix):
        f = partials(ix, TRUE_F, TRUE_B)
        z = rng.normal(0, NOISE_CENTS/CENT, (trials,len(ix)))
        return np.array([fit(ix,f*np.exp(a))[1] for a in z])
    matched_wide = np.array([1, 4, 8, 12])
    long_draw, short_draw, wide_draw = draws(TRAIN), draws(short), draws(matched_wide)
    scales = [1.11e-4, TRUE_B, 2e-3]
    names = [r"$1.11\cdot 10^{-4}$ (published A2 coefficient)",
             r"$4.53\cdot 10^{-4}$ (published A0 coefficient)",
             r"$2.00\cdot 10^{-3}$ (synthetic stress test)"]
    colors = ["#247991", "#D26942", "#684F9E"]
    plt.rcParams.update({"font.size": 10.5, "axes.spines.top": False,
                         "axes.spines.right": False, "svg.hashsalt":"piano-study"})
    fig, ((ax,ay),(az,av)) = plt.subplots(2,2,figsize=(12.2,8.0),layout="constrained")
    fig.suptitle("Stiff strings: dispersion, inference and excitation", fontsize=17, weight="bold")
    for b,label,color in zip(scales,names,colors):
        ax.plot(n,CENT*log_offset(n,b),".-",color=color,label=label)
    ax.set(xlabel="Partial index",ylabel="Offset from n × sounding F (cents)",
           title="A   Model-predicted stretch of individual partials")
    ax.legend(frameon=False,fontsize=8,loc="upper left")
    ax.grid(alpha=.2)
    ay.axhline(0,color="#868686",lw=.8)
    ay.scatter(HOLDOUT,hres,color="#9b4b74",label="Harmonic null",marker="s",s=40)
    ay.scatter(HOLDOUT,mres,color=colors[0],label="Stiff-string fit",s=40)
    ay.axhspan(-NOISE_CENTS,NOISE_CENTS,color=colors[0],alpha=.10,label="±1 noise SD")
    ay.set(xlabel="Withheld partial index",ylabel="Observed − predicted (cents)",
           title="B   Holdout prediction, synthetic noisy partials")
    ay.legend(frameon=False,fontsize=8,loc="upper left")
    az.hist(short_draw*1e4,bins=20,alpha=.5,color=colors[1],label="Partials 1–4")
    az.hist(wide_draw*1e4,bins=20,alpha=.65,color=colors[0],label="Partials 1, 4, 8, 12")
    az.axvline(TRUE_B*1e4,color="#333333",ls="--",lw=1,label="Known synthetic B")
    az.set(xlabel=r"$10^4$ × fitted $B$",ylabel="Monte Carlo count",
           title=f"C   Index leverage, {trials} trials per design")
    az.legend(frameon=False,fontsize=8,loc="upper left")
    modes,struck,plucked,drive,forced = spectra(n,b=.002)
    for i,(x,a,color,lab) in enumerate(zip((modes,modes,drive),(struck,plucked,forced),
                                  colors,("Impulse","Triangular\npluck","Periodic\nforcing"))):
        signal = a / np.max(a)
        offset = 2-i
        visible = signal > 1e-8
        height = 0.72*signal[visible]**.35
        av.vlines(x[visible],offset,offset+height,color=color,lw=1.5)
        av.axhline(offset,color="#cecece",lw=.55)
        av.text(-1.66,offset+.12,lab,color=color,fontsize=9)
    for k in n: av.axvline(k,color="#d4d4d4",lw=.6,ls=":")
    av.set(xlim=(-1.8,16.8),ylim=(-.05,2.9),xticks=np.arange(0,17,2),yticks=[],xlabel="Frequency / sounding F",
           title="D   Free poles vs. imposed harmonic lines")
    svg = figures/"inharmonicity-study.svg"
    fig.savefig(svg, metadata={"Date": None})
    svg.write_text("\n".join(line.rstrip() for line in svg.read_text().splitlines()) + "\n")
    plt.close(fig)

    rmse = lambda a: np.sqrt(np.mean(a*a))
    stats = {"f_fit_hz":f_fit,"b_fit":b_fit,"harmonic_holdout_rmse_cents":rmse(hres),
             "stiff_holdout_rmse_cents":rmse(mres),"short_mc_sd_b":np.std(short_draw,ddof=1),
             "long_mc_sd_b":np.std(long_draw,ddof=1),
             "matched_wide_mc_sd_b":np.std(wide_draw,ddof=1),
             "matched_wide_fisher_sd_b":fisher_b_sd(matched_wide,TRUE_B),
             "short_fisher_sd_b":fisher_b_sd(short,TRUE_B),
             "long_fisher_sd_b":fisher_b_sd(TRAIN,TRUE_B)}
    with (data/"synthetic-inharmonicity-summary.csv").open("w",newline="") as f:
        w=csv.writer(f, lineterminator="\n");w.writerow(["synthetic_metric","value"])
        w.writerows((metric,f"{value:.9g}") for metric,value in stats.items())
    return stats


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, default=Path(__file__).resolve().parents[1])
    ap.add_argument("--trials", type=int, default=400)
    options = ap.parse_args()
    for key,result in run(options.out, options.trials).items():
        print(f"{key}: {result:.9g}")
