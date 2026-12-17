#!/usr/bin/env python3
"""Generate publication-grade TrueType vector PDF figures (pdf.fonttype=42)
for the upgraded LaTeX research paper on piano string inharmonicity and tuning.
"""
from __future__ import annotations

import csv
import json
import math
import shutil
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

FIG_DIR = Path(__file__).resolve().parent / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

# Mandatory macOS TrueType CJK setup per user_global rule (zero Type 3 / Fandol)
plt.rcParams.update({
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "font.sans-serif": ["Heiti TC", "Songti SC", "PingFang SC", "Arial Unicode MS"],
    "axes.unicode_minus": False,
    "font.size": 9.5,
    "axes.titlesize": 10.2,
    "axes.labelsize": 9.5,
    "legend.fontsize": 8.2,
    "xtick.labelsize": 8.6,
    "ytick.labelsize": 8.6,
    "axes.linewidth": 0.85,
    "grid.linewidth": 0.45,
    "grid.alpha": 0.35,
})

NAVY = "#163E64"
TEAL = "#1B7F79"
CRIMSON = "#B8332A"
AMBER = "#C87D16"
PURPLE = "#6A3D9A"
SLATE = "#5A6772"


def fig1_unison_and_nonlinear() -> None:
    """2-panel figure: (a) Unison double-string bridge coupling; (b) Kirchhoff-Duffing backbone."""
    rows0, rows1 = [], []
    with (ROOT / "data" / "unison-bridge.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            item = (
                float(r["bare_difference_Hz"]),
                float(r["exact_shift_Hz"]),
                float(r["exact_decay_per_s"]),
                float(r["frozen_shift_Hz"]),
                float(r["frozen_decay_per_s"]),
            )
            if int(r["branch"]) == 0:
                rows0.append(item)
            else:
                rows1.append(item)
    rows0.sort()
    rows1.sort()
    df = np.array([x[0] for x in rows0])
    sh0 = np.array([x[1] for x in rows0])
    sh1 = np.array([x[1] for x in rows1])
    dc0 = np.array([x[2] for x in rows0])
    dc1 = np.array([x[2] for x in rows1])
    fsh0 = np.array([x[3] for x in rows0])
    fsh1 = np.array([x[3] for x in rows1])
    fdc0 = np.array([x[4] for x in rows0])
    fdc1 = np.array([x[4] for x in rows1])

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.6, 4.15))
    fig.subplots_adjust(wspace=0.33, left=0.07, right=0.97, top=0.88, bottom=0.14)

    # Panel (a): dual y-axis or split frequency difference & decay rate
    ax1_r = ax1.twinx()
    df_split_exact = np.abs(sh1 - sh0)
    df_split_frozen = np.abs(fsh1 - fsh0)
    p1, = ax1.plot(df, df_split_exact, color=NAVY, lw=2.0, label="完整行列式：极点频差 $|\\operatorname{Re}(z_+-z_-)|/(2\\pi)$")
    p2, = ax1.plot(df, df_split_frozen, color=NAVY, lw=1.2, ls="--", alpha=0.75, label="窄带冻结导纳近似频差")
    p3, = ax1_r.plot(df, np.minimum(dc0, dc1), color=CRIMSON, lw=1.9, label="慢衰减余音支 $\\gamma_{\\mathrm{slow}}$")
    p4, = ax1_r.plot(df, np.maximum(dc0, dc1), color=AMBER, lw=1.6, ls="-.", label="快衰减明模支 $\\gamma_{\\mathrm{fast}}$")
    ax1.axvline(0.686, color=SLATE, lw=0.9, ls=":")
    ax1.axvspan(0.0, 0.686, color="#E6EEF6", alpha=0.45)
    ax1.text(0.34, 0.72, "锁频区\n$|\\Delta|<\\Gamma$", color=NAVY, ha="center", va="center", fontsize=8.5, fontweight="bold")

    ax1.set_xlabel("双弦固定端裸频差 $\\Delta f_0$ (Hz)")
    ax1.set_ylabel("耦合本征频差 (Hz)", color=NAVY)
    ax1_r.set_ylabel("振幅衰减率 $\\gamma$ ($\\mathrm{s}^{-1}$)", color=CRIMSON)
    ax1.set_xlim(0.0, 1.6)
    ax1.set_ylim(-0.04, 1.58)
    ax1_r.set_ylim(-0.15, 4.65)
    ax1.grid(True)
    ax1.set_title("(a) 同音双弦共享阻性琴桥的锁频与慢衰减余音")
    lines = [p1, p3, p4]
    ax1.legend(lines, [l.get_label() for l in lines], loc="upper left", framealpha=0.92, fontsize=7.8)

    # Panel (b): Kirchhoff geometric-stretching hardening Duffing backbone + Jensen bounds
    amp, exact_c, weak_c = [], [], []
    with (ROOT / "data" / "nonlinear-backbone.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            amp.append(float(r["amplitude_mm"]))
            exact_c.append(float(r["exact_cents"]))
            weak_c.append(float(r["weak_cents"]))
    amp_arr = np.array(amp)
    exact_arr = np.array(exact_c)
    weak_arr = np.array(weak_c)
    # Recover dimensionless r from weak_cents = (450 / ln 2) * r => r = weak_cents * ln(2) / 450
    # Wait: Omega/omega = 1 + 3/8 r => 1200 log2(1 + 3/8 r) ~ 1200 * (3/8 r) / ln 2 = (450 / ln 2) r
    r_grid = np.linspace(0.0, (weak_arr[-1] * math.log(2.0) / 450.0), 200)
    a_grid = np.linspace(0.0, amp_arr[-1], 200)
    # Since r is proportional to a^2:
    r_coeff = (weak_arr[-1] * math.log(2.0) / 450.0) / (amp_arr[-1] ** 2)
    r_dense = r_coeff * (a_grid ** 2)
    jensen_lo = 600.0 * np.log2(1.0 + 0.5 * r_dense)
    jensen_hi = 600.0 * np.log2(1.0 + 0.75 * r_dense)

    ax2.fill_between(a_grid, jensen_lo, jensen_hi, color="#DCEEF2", alpha=0.75,
                     label="非渐近 Jensen 夹界 $[600\\log_2(1+\\frac{r}{2}),\\,600\\log_2(1+\\frac{3r}{4})]$")
    ax2.plot(amp_arr, exact_arr, "o-", color=TEAL, lw=1.9, ms=4.2, label="椭圆积分周期频移 $1200\\log_2(\\Omega_1/\\omega_1)$")
    ax2.plot(amp_arr, weak_arr, "--", color=CRIMSON, lw=1.4, label="一阶弱非线性渐近 $\\frac{450}{\\ln 2}r \\propto a_0^2$")
    ax2.axhline(1.0, color=SLATE, lw=0.8, ls=":")
    a_1c = math.sqrt((1.0 * math.log(2.0) / 450.0) / r_coeff)
    ax2.axvline(a_1c, color=SLATE, lw=0.8, ls=":")
    ax2.annotate(f"$a_0\\approx {a_1c:.2f}\\,\\mathrm{{mm}}$\n($+1\\,\\mathrm{{cent}}$)",
                 xy=(a_1c, 1.0), xytext=(a_1c + 0.55, 2.3),
                 arrowprops=dict(arrowstyle="->", color=SLATE, lw=0.8),
                 fontsize=8.2, color=NAVY)
    ax2.set_xlabel("基模峰值振幅 $a_0$ (mm)")
    ax2.set_ylabel("非线性几何伸长频移 (音分)")
    ax2.set_xlim(0.0, 4.1)
    ax2.set_ylim(-0.3, 14.2)
    ax2.grid(True)
    ax2.set_title("(b) Kirchhoff 几何伸长硬化 Duffing 频移与 Jensen 界")
    ax2.legend(loc="upper left", framealpha=0.92, fontsize=7.6)

    fig.savefig(FIG_DIR / "fig_unison_nonlinear.pdf")
    plt.close(fig)


def fig2_tuning_optimization() -> None:
    """2-panel figure: (a) 88-key tuning curves across criteria; (b) Pareto cents-RMS vs worst-Hz beat."""
    from scripts.tuning_graph import keyboard_edges, synthetic_profile
    from scripts.beat_minimax import beat_matrix, minimax_hz

    midi = np.arange(21, 109)
    b_vec = synthetic_profile(midi)
    edges = keyboard_edges(midi)
    et = 440.0 * (2.0 ** ((midi - 69) / 12.0))
    anchor_idx = int(np.where(midi == 69)[0][0])
    H = beat_matrix(midi, b_vec, edges)
    lo_hz = et * (2.0 ** (-10.0 / 1200.0))
    hi_hz = et * (2.0 ** (10.0 / 1200.0))
    F_box, rate_box, _, _ = minimax_hz(H, anchor_idx, 440.0, interval=(lo_hz, hi_hz))
    minimax_box_cents = 1200.0 * np.log2(F_box / et)

    m_csv, base_c, pref42_c, pref21_c = [], [], [], []
    with (ROOT / "data" / "synthetic-tuning.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            m_csv.append(int(r["midi"]))
            base_c.append(float(r["base_cents"]))
            pref42_c.append(float(r["prefer_4_2_cents"]))
            pref21_c.append(float(r["prefer_2_1_cents"]))

    giordano = json.loads((ROOT / "data" / "giordano-baseline.json").read_text(encoding="utf-8"))
    gio2_cents = np.array(giordano["2"]["offsets_cent"], dtype=float)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.8, 4.25))
    fig.subplots_adjust(wspace=0.28, left=0.065, right=0.975, top=0.88, bottom=0.14)

    ax1.axhline(0.0, color=SLATE, lw=0.85, ls=":")
    ax1.plot(m_csv, base_c, color=NAVY, lw=2.1, label="加权音分最小二乘 $(w_{2:1},w_{4:2},w_{\\mathrm{P5}},w_{\\mathrm{P4}})=(4,2,1,1)$")
    ax1.plot(m_csv, pref42_c, color=CRIMSON, lw=1.7, ls="--", label="强化高阶八度权重 $(4,20,1,1)$")
    ax1.plot(m_csv, pref21_c, color=TEAL, lw=1.5, ls="-.", label="侧重基阶八度 $(8,0.5,1,1)$")
    ax1.plot(midi, gio2_cents, color=AMBER, lw=1.6, label="Giordano 感觉不协和度极小 ($n^{-2}$ 谱包络)")
    ax1.plot(midi, minimax_box_cents, color=PURPLE, lw=1.15, alpha=0.82, label="$\\pm 10$ 音分盒约束最坏拍频 LP 解 ($6.253\\,\\mathrm{Hz}$)")
    ax1.scatter([69], [0.0], color="black", zorder=6, s=28)
    ax1.annotate("锚点 $\\mathrm{A}_4=440\\,\\mathrm{Hz}$", xy=(69, 0.0), xytext=(53, 3.8),
                 arrowprops=dict(arrowstyle="->", color="black", lw=0.8), fontsize=8.2)

    xticks = [21, 36, 48, 60, 69, 84, 96, 108]
    xlabels = ["A0", "C2", "C3", "C4", "A4", "C6", "C7", "C8"]
    ax1.set_xticks(xticks)
    ax1.set_xticklabels(xlabels)
    ax1.set_xlabel("钢琴键位 (MIDI 21–108)")
    ax1.set_ylabel("相对十二平均律偏移 $x_i$ (音分)")
    ax1.set_xlim(20, 109)
    ax1.set_ylim(-11.2, 11.2)
    ax1.grid(True)
    ax1.set_title("(a) 88 键整琴调律有向多重图在不同目标下的 Railsback 曲线")
    ax1.legend(loc="upper left", framealpha=0.92, fontsize=7.4)

    # Panel (b): Pareto comparison across tuning methods from TUNING_COMPARISON.md
    methods = [
        ("十二平均律 (12-TET)", 1.795006, 24.619281, SLATE, "s", (-98, -6)),
        ("加权音分最小二乘", 1.166346, 10.418801, NAVY, "o", (8, -3)),
        ("盒约束最坏拍频 LP", 2.169444, 6.252987, PURPLE, "D", (-42, 10)),
        ("Rigaud 八度插值 ($\\kappa=0.55$)", 1.246196, 16.541252, TEAL, "^", (-20, 22)),
        ("Giordano 不协和度 ($n^{-2}$)", 1.456076, 16.531126, AMBER, "v", (10, 8)),
        ("Giordano 不协和度 ($n^{-3}$)", 1.353752, 15.994030, "#9C5B00", "<", (10, -14)),
        ("Hinrichsen 谱熵 ($n^{-2}$ 中位)", 2.222, 26.024, CRIMSON, "P", (-52, 9)),
    ]
    ax2.axhspan(0.0, 6.226082, color="#FADBD8", alpha=0.42,
                label="变张力 13 边环不可行禁区 ($<6.226\\,\\mathrm{Hz}$)")
    ax2.axhline(6.226082, color=CRIMSON, lw=1.2, ls="--")
    for name, c_rms, w_hz, col, mk, ofs in methods:
        ax2.scatter([c_rms], [w_hz], color=col, marker=mk, s=55, zorder=5, edgecolors="white", linewidths=0.5)
        ax2.annotate(name, xy=(c_rms, w_hz), xytext=ofs, textcoords="offset points",
                     arrowprops=dict(arrowstyle="-", color=col, lw=0.6, alpha=0.65),
                     fontsize=7.9, color=col, fontweight="medium")

    ax2.set_xlabel("316 条物理拍频边的加权音分残差 RMS (音分)")
    ax2.set_ylabel("全琴最坏物理分音拍频 $\\max_e |(HF)_e|$ (Hz)")
    ax2.set_xlim(1.0, 2.75)
    ax2.set_ylim(3.5, 29.0)
    ax2.grid(True)
    ax2.set_title("(b) 同一 88 键刚性弦谱下各调律准则的帕累托权衡")
    ax2.legend(loc="lower right", framealpha=0.93, fontsize=7.8)

    fig.savefig(FIG_DIR / "fig_tuning_optimization.pdf")
    plt.close(fig)


def fig3_B_multisource() -> None:
    """Overlay Group 1's phyphox C2-C6 B measurements with MAPS Yamaha, Iowa Steinway B, and Plath Concert Grand."""
    # Group 1 phyphox C2-C6 exact table values
    g1_midi = np.array([36, 48, 60, 72, 84])
    g1_names = ["C2", "C3", "C4", "C5", "C6"]
    g1_B = np.array([1.042e-4, 1.215e-4, 3.305e-4, 6.500e-4, 46.83e-4])
    g1_sig = np.array([0.020e-4, 0.106e-4, 0.161e-4, 0.408e-4, 1.03e-4])
    g1_jk_lo = np.array([1.01e-4, 1.20e-4, 2.97e-4, 5.25e-4])
    g1_jk_hi = np.array([1.06e-4, 1.24e-4, 3.45e-4, 9.82e-4])

    # MAPS Yamaha upright 88-key odd-partial fits (evaluable > 0)
    maps_m, maps_b = [], []
    with (ROOT / "data" / "maps-full-keyboard-holdout.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["B_odd_train"]:
                bv = float(r["B_odd_train"])
                if bv > 1e-6:
                    maps_m.append(int(r["midi"]))
                    maps_b.append(bv)

    # Iowa Steinway B primary channel A1-A6
    note_to_midi = {"A1": 33, "A2": 45, "A3": 57, "A4": 69, "A5": 81, "A6": 93}
    iowa_m, iowa_b = [], []
    with (ROOT / "data" / "iowa-pilot.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["primary"] == "1" and r["note"] in note_to_midi:
                bv = float(r["B_fit"])
                if bv > 1e-6:
                    iowa_m.append(note_to_midi[r["note"]])
                    iowa_b.append(bv)

    # Plath concert grand A2-A5 (median across 5 strikes per key)
    plath_by_m = {}
    with (ROOT / "data" / "plath-crosscheck.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["partial"] == "1":
                m = int(r["midi"])
                plath_by_m.setdefault(m, []).append(float(r["B_odd_train"]))
    plath_m = sorted(plath_by_m.keys())
    plath_b = [float(np.median(plath_by_m[m])) for m in plath_m]

    fig, ax = plt.subplots(figsize=(9.2, 4.35))
    fig.subplots_adjust(left=0.09, right=0.97, top=0.89, bottom=0.14)

    ax.scatter(maps_m, maps_b, color="#8DA0B2", alpha=0.58, s=22, marker="o",
               label="MAPS Yamaha 立式琴（66 键长窗奇阶拟合）")
    ax.plot(iowa_m, iowa_b, "s--", color=TEAL, lw=1.3, ms=5.5, alpha=0.9,
            label="Iowa Steinway Model B 三角琴（A1–A6 长窗拟合）")
    ax.plot(plath_m, plath_b, "^-.", color=AMBER, lw=1.4, ms=6.2, alpha=0.95,
            label="Plath 消声室音乐会三角琴（A2–A5 五次击键中位数）")

    # Shaded jackknife bars for C2-C5
    for idx in range(4):
        ax.plot([g1_midi[idx], g1_midi[idx]], [g1_jk_lo[idx], g1_jk_hi[idx]],
                color=CRIMSON, lw=4.5, alpha=0.25, solid_capstyle="round")
    ax.plot(g1_midi[:4], g1_B[:4], "-", color=CRIMSON, lw=1.9, zorder=6)
    ax.plot(g1_midi[3:], g1_B[3:], "--", color=CRIMSON, lw=1.5, zorder=6)
    ax.errorbar(g1_midi[:4], g1_B[:4], yerr=g1_sig[:4], fmt="o", color=CRIMSON, ms=6.8,
                capsize=3.5, lw=1.4, zorder=7, label="本组实琴测量 C2–C5（42.7 ms 时域多正弦拟合 $\\pm 1\\sigma$，粗带为 Jackknife）")
    ax.errorbar([g1_midi[4]], [g1_B[4]], yerr=[g1_sig[4]], fmt="o", mfc="white", mec=CRIMSON,
                ecolor=CRIMSON, mew=1.8, ms=7.2, capsize=3.5, zorder=8,
                label="本组实琴测量 C6（仅 $n=1,2$ 双分音代数反演，无自由度冗余）")

    offsets = [(-8, -15), (4, -14), (5, -14), (6, -13), (-58, 7)]
    for m, name, bv, ofs in zip(g1_midi, g1_names, g1_B, offsets):
        exp = int(math.floor(math.log10(bv)))
        mant = bv / (10 ** exp)
        ax.annotate(f"{name}: ${mant:.2f}\\times 10^{{{exp}}}$", xy=(m, bv), xytext=ofs,
                    textcoords="offset points", fontsize=8.1, color=CRIMSON, fontweight="bold")

    ax.set_yscale("log")
    xticks = [21, 33, 36, 45, 48, 57, 60, 69, 72, 81, 84, 96, 108]
    xlabels = ["A0", "A1", "C2", "A2", "C3", "A3", "C4", "A4", "C5", "A5", "C6", "C7", "C8"]
    ax.set_xticks(xticks)
    ax.set_xticklabels(xlabels)
    ax.set_xlim(19, 109)
    ax.set_ylim(4e-5, 2.8e-2)
    ax.set_xlabel("钢琴键位（缠铜低音弦平滑区 $\\rightarrow$ 裸钢丝中音区 $\\rightarrow$ 短弦高音区 $B\\propto L^{-2}$ 陡升）")
    ax.set_ylabel("非谐性系数 $B$（对数刻度）")
    ax.grid(True, which="both", alpha=0.28)
    ax.set_title("本组实琴短窗测量 (C2–C6) 与三套多秒公开实琴数据集的非谐性系数 $B$ 跨琴对照")
    ax.legend(loc="upper left", framealpha=0.94, fontsize=8.0)

    fig.savefig(FIG_DIR / "fig_B_multisource.pdf")
    plt.close(fig)


def fig4_public_holdout() -> None:
    """2-panel figure: (a) Iowa + Plath odd-train even-holdout RMS; (b) MAPS neighbor-key transfer."""
    # Panel (a): Iowa 4-window screened A2, A3, A4 + Plath leave-one-strike-out per key A2, A3, A4, A5
    plath_folds = json.loads((ROOT / "data" / "plath-leave-strike.json").read_text(encoding="utf-8"))
    key_map = {25: "Plath A2", 37: "Plath A3", 49: "Plath A4", 61: "Plath A5"}
    by_k_h, by_k_s = {}, {}
    for row in plath_folds:
        k = key_map[int(row["key"])]
        by_k_h.setdefault(k, []).append(float(row["harmonic_rms_cent"]) ** 2)
        by_k_s.setdefault(k, []).append(float(row["transfer_rms_cent"]) ** 2)

    labels = ["Iowa A2\n(四窗筛查)", "Iowa A3\n(四窗筛查)", "Iowa A4\n(四窗筛查)",
              "Plath A2\n(5击留一)", "Plath A3\n(5击留一)", "Plath A4\n(5击留一)", "Plath A5\n(5击留一)"]
    harm_vals = [2.36, 8.08, 2.46] + [math.sqrt(np.mean(by_k_h[f"Plath A{i}"])) for i in (2, 3, 4, 5)]
    stiff_vals = [0.95, 0.83, 0.33] + [math.sqrt(np.mean(by_k_s[f"Plath A{i}"])) for i in (2, 3, 4, 5)]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.8, 4.15))
    fig.subplots_adjust(wspace=0.27, left=0.065, right=0.975, top=0.88, bottom=0.16)

    x = np.arange(len(labels))
    w = 0.36
    b1 = ax1.bar(x - w / 2, harm_vals, width=w, color="#C8D1D9", edgecolor=SLATE, lw=0.8,
                 label="理想谐波基线 ($B=0$)")
    b2 = ax1.bar(x + w / 2, stiff_vals, width=w, color=NAVY, edgecolor=NAVY, lw=0.8,
                 label="刚性弦奇训偶留出预测")
    for rect in b2:
        h = rect.get_height()
        ax1.text(rect.get_x() + rect.get_width() / 2, h + 0.35, f"{h:.2f}",
                 ha="center", va="bottom", fontsize=7.3, color=NAVY, fontweight="bold")
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels, fontsize=7.9)
    ax1.set_ylabel("未参与拟合的偶阶分音 RMS 误差 (音分)")
    ax1.set_ylim(0, max(harm_vals) * 1.16)
    ax1.grid(True, axis="y")
    ax1.set_title("(a) Steinway B 与消声室三角琴：偶阶分音留出预测误差")
    ax1.legend(loc="upper left", framealpha=0.93, fontsize=8.0)

    # Panel (b): MAPS neighbor-key holdout across 28 evaluable target even keys
    m_nb, h_nb, s_nb = [], [], []
    with (ROOT / "data" / "maps-neighbor-key-holdout.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["status"] == "evaluable":
                m_nb.append(int(r["midi"]))
                h_nb.append(float(r["rms_harmonic_cent"]))
                s_nb.append(float(r["rms_interpolated_cent"]))

    ax2.plot(m_nb, h_nb, "s--", color=SLATE, lw=1.2, ms=4.3, alpha=0.85,
             label="理想谐波预测误差（键均 RMS $= 9.16$ 音分）")
    ax2.plot(m_nb, s_nb, "o-", color=TEAL, lw=1.8, ms=4.8,
             label="相邻奇键刚度迁移预测误差（27/28 键改善，RMS $= 1.92$ 音分）")
    ax2.fill_between(m_nb, s_nb, h_nb, where=(np.array(h_nb) >= np.array(s_nb)),
                     color="#D1ECEA", alpha=0.55)
    xticks = [24, 36, 48, 60, 72, 84, 94]
    xlabels = ["C1", "C2", "C3", "C4", "C5", "C6", "A#6"]
    ax2.set_xticks(xticks)
    ax2.set_xticklabels(xlabels)
    ax2.set_xlabel("留出目标偶键位 (MAPS Yamaha 强奏，偶键刚度完全由邻近奇键内插)")
    ax2.set_ylabel("留出偶阶分音 RMS 误差 (音分)")
    ax2.set_ylim(-0.6, 23.8)
    ax2.grid(True)
    ax2.set_title("(b) MAPS Yamaha 跨键刚度迁移留出检验 (28 个可评偶键)")
    ax2.legend(loc="upper left", framealpha=0.93, fontsize=7.8)

    fig.savefig(FIG_DIR / "fig_public_holdout.pdf")
    plt.close(fig)


def fig5_excitation_and_bow() -> None:
    """2-panel figure: (a) Struck vs felt-hammer vs plucked modal weights; (b) Bow-position Hopf onset."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.7, 4.15))
    fig.subplots_adjust(wspace=0.29, left=0.065, right=0.975, top=0.88, bottom=0.14)

    # Panel (a): Modal displacement envelope on identical stiff string (B = 4e-4, a = L/7)
    n = np.arange(1, 17)
    B = 4e-4
    a_ratio = 1.0 / 7.0
    sin_fac = np.abs(np.sin(n * math.pi * a_ratio))
    omega_rel = n * np.sqrt(1.0 + B * (n ** 2))

    # Ideal impulse struck: |q_n| propto |sin(n pi a/L)| / omega_n
    q_imp = sin_fac / omega_rel
    q_imp /= q_imp[0]

    # Finite hammer-felt contact (half-sine force pulse duration tau_c = 0.22 * T_1):
    # spectrum factor |cos(omega_n tau_c / 2) / (1 - (omega_n tau_c / pi)^2)|
    alpha_c = 0.22  # tau_c / T_1
    u = alpha_c * omega_rel
    felt_filter = np.array([
        0.5 * math.pi / 2.0 if abs(val - 1.0) < 1e-6 else abs(math.cos(0.5 * math.pi * val) / (1.0 - val ** 2))
        for val in u
    ])
    q_felt = (sin_fac / omega_rel) * felt_filter
    q_felt /= q_felt[0]

    # Ideal triangular pluck: |q_n| propto |sin(n pi a/L)| / n^2
    q_pluck = sin_fac / (n ** 2)
    q_pluck /= q_pluck[0]

    ax1.plot(n, 20.0 * np.log10(np.maximum(q_imp, 1e-4)), "o--", color=SLATE, lw=1.3, ms=4.5,
             label="理想冲量击弦 $|q_n|\\propto |\\sin(k_n a)|/\\omega_n$")
    ax1.plot(n, 20.0 * np.log10(np.maximum(q_felt, 1e-4)), "s-", color=NAVY, lw=1.9, ms=5.0,
             label="有限接触毡槌击弦 ($\\tau_c = 0.22 T_1$ 低通滤波)")
    ax1.plot(n, 20.0 * np.log10(np.maximum(q_pluck, 1e-4)), "^-", color=CRIMSON, lw=1.8, ms=5.2,
             label="三角形初位移拨弦 $|q_n|\\propto |\\sin(k_n a)|/n^2$")
    for node_n in (7, 14):
        ax1.axvline(node_n, color=AMBER, lw=1.0, ls=":")
    ax1.text(8.15, -54, "$n=7,14$ 施力点节点消隐\n($\\sin(n\\pi/7)=0$)", fontsize=7.9, color="#8C5300")
    ax1.set_xticks(n)
    ax1.set_xlabel("刚性弦自由模态阶数 $n$（各阶均位于非谐固有频率 $f_n = n f_*\\sqrt{1+Bn^2}$）")
    ax1.set_ylabel("归一化位移振幅 $20\\log_{10}(|q_n|/|q_1|)$ (dB)")
    ax1.set_ylim(-62, 4)
    ax1.grid(True)
    ax1.set_title("(a) 击弦与拨弦的模态振幅权重选择（不改变非谐频率位置）")
    ax1.legend(loc="upper right", framealpha=0.93, fontsize=7.7)

    # Panel (b): Two-mode stiff string bow-position Hopf onset threshold g_crit(a/L)
    # Using exact cubic admittance imaginary-part zero condition from docs/BOW_ONSET.md:
    # (omega1, omega2) = (1.0, 2.1), (d1, d2) = (0.02, 0.03)
    k1, k2 = 1.0, 2.1 ** 2
    d1, d2 = 0.02, 0.03
    a_grid = np.linspace(0.08, 0.47, 400)
    g_low_branch, g_high_branch = [], []
    for a_val in a_grid:
        p1_sq = math.sin(math.pi * a_val) ** 2
        p2_sq = math.sin(2.0 * math.pi * a_val) ** 2
        # Cubic in x = Omega^2: p1^2 (k1 - x)[(k2 - x)^2 + d2^2 x] + p2^2 (k2 - x)[(k1 - x)^2 + d1^2 x] = 0
        # Expand polynomial in x:
        # Term 1: p1^2 (k1 - x)(x^2 + (d2^2 - 2 k2)x + k2^2)
        # Term 2: p2^2 (k2 - x)(x^2 + (d1^2 - 2 k1)x + k1^2)
        def poly_coeffs(p_sq, ka, kb, db):
            # (ka - x)(x^2 + (db^2 - 2 kb)x + kb^2)
            b1 = db ** 2 - 2.0 * kb
            b0 = kb ** 2
            # -x^3 + (ka - b1)x^2 + (ka*b1 - b0)x + ka*b0
            return np.array([-1.0, ka - b1, ka * b1 - b0, ka * b0]) * p_sq

        coeffs = poly_coeffs(p1_sq, k1, k2, d2) + poly_coeffs(p2_sq, k2, k1, d1)
        roots = np.roots(coeffs)
        real_pos = sorted([float(r.real) for r in roots if abs(r.imag) < 1e-8 and r.real > 0])
        # Roots near k1=1 and k2=4.41 (plus middle unstable root)
        g_near1, g_near2 = np.nan, np.nan
        for x_r in real_pos:
            A1 = (k1 - x_r) ** 2 + (d1 ** 2) * x_r
            A2 = (k2 - x_r) ** 2 + (d2 ** 2) * x_r
            denom = p1_sq * d1 * x_r / A1 + p2_sq * d2 * x_r / A2
            gv = 1.0 / denom
            if abs(math.sqrt(x_r) - 1.0) < 0.25:
                g_near1 = gv
            elif abs(math.sqrt(x_r) - 2.1) < 0.25:
                g_near2 = gv
        g_low_branch.append(g_near1)
        g_high_branch.append(g_near2)

    g1_arr = np.array(g_low_branch)
    g2_arr = np.array(g_high_branch)
    g_min = np.minimum(g1_arr, g2_arr)

    ax2.fill_between(a_grid, g_min, 0.14, color="#FCEAE8", alpha=0.45, label="线性自激失稳区 ($g > g_{\\mathrm{crit}}$)")
    ax2.plot(a_grid, g1_arr, color=NAVY, lw=2.0, label="基模 Hopf 分支 ($\\Omega/\\omega_1 \\approx 1.000$)")
    ax2.plot(a_grid, g2_arr, color=CRIMSON, lw=2.0, ls="--", label="二阶模 Hopf 分支 ($\\Omega/\\omega_1 \\approx 2.100$)")

    a_star = math.acos(math.sqrt(3.0 / 8.0)) / math.pi
    g_star = 4.0 / 125.0
    ax2.scatter([0.25, a_star, 1.0 / 3.0], [0.029999, g_star, 0.026666],
                color=[CRIMSON, PURPLE, NAVY], s=48, zorder=6, edgecolors="white", linewidths=0.7)
    ax2.annotate("$a=L/4$\n二阶模先起振", xy=(0.25, 0.030), xytext=(0.125, 0.052),
                 arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=0.85), fontsize=7.9, color=CRIMSON)
    ax2.annotate(f"双 Hopf 交接点\n$a_*/L\\approx {a_star:.4f},\\ g_*=0.032$",
                 xy=(a_star, g_star), xytext=(0.21, 0.088),
                 arrowprops=dict(arrowstyle="->", color=PURPLE, lw=0.85), fontsize=7.9, color=PURPLE, fontweight="bold")
    ax2.annotate("$a=L/3$\n基模先起振", xy=(1.0 / 3.0, 0.0267), xytext=(0.355, 0.053),
                 arrowprops=dict(arrowstyle="->", color=NAVY, lw=0.85), fontsize=7.9, color=NAVY)

    ax2.set_xlabel("相对弓点位置 $a/L$（避开 $a=L/2$ 二阶模节点）")
    ax2.set_ylabel("归一化负摩擦临界增益 $g = -2N\\mu_f'(V_b)/(\\mu L)$")
    ax2.set_xlim(0.08, 0.47)
    ax2.set_ylim(0.015, 0.135)
    ax2.grid(True)
    ax2.set_title("(b) 持续弓擦负阻尼线性起振阈值与双 Hopf 模态交接")
    ax2.legend(loc="upper right", framealpha=0.93, fontsize=7.7)

    fig.savefig(FIG_DIR / "fig_excitation_bow.pdf")
    plt.close(fig)


def copy_group1_phyphox_figures() -> None:
    src_dir = Path("/Users/libotao/.gemini/antigravity/brain/3f54f99a-ba4a-4140-8e40-2726c909c508/scratch/docx_media")
    shutil.copy2(src_dir / "image1.png", FIG_DIR / "c3_phyphox_spectrum_fit.png")
    shutil.copy2(src_dir / "image2.png", FIG_DIR / "c2_c6_phyphox_deviations.png")


def fig1_unison_bridge_split() -> None:
    """Clean 2-panel figure for §1.4: (a) Unison frequency locking; (b) Bright/dark decay bifurcation."""
    rows0, rows1 = [], []
    with (ROOT / "data" / "unison-bridge.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            item = (
                float(r["bare_difference_Hz"]),
                float(r["exact_shift_Hz"]),
                float(r["exact_decay_per_s"]),
                float(r["frozen_shift_Hz"]),
                float(r["frozen_decay_per_s"]),
            )
            if int(r["branch"]) == 0:
                rows0.append(item)
            else:
                rows1.append(item)
    rows0.sort()
    rows1.sort()
    df = np.array([x[0] for x in rows0])
    sh0 = np.array([x[1] for x in rows0])
    sh1 = np.array([x[1] for x in rows1])
    dc0 = np.array([x[2] for x in rows0])
    dc1 = np.array([x[2] for x in rows1])
    fsh0 = np.array([x[3] for x in rows0])
    fsh1 = np.array([x[3] for x in rows1])
    fdc0 = np.array([x[4] for x in rows0])
    fdc1 = np.array([x[4] for x in rows1])

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.4, 3.75))
    fig.subplots_adjust(wspace=0.26, left=0.07, right=0.975, top=0.87, bottom=0.15)

    df_split_exact = np.abs(sh1 - sh0)
    df_split_frozen = np.abs(fsh1 - fsh0)
    ax1.axvspan(0.0, 0.686, color="#E6EEF6", alpha=0.55, label="耦合锁频区 ($|\\Delta| < \\Gamma$)")
    ax1.axvline(0.686, color=SLATE, lw=0.9, ls=":")
    ax1.plot(df, df, color="#B0BAC5", lw=1.1, ls=":", label="无耦合裸频差基准 $\\Delta f_0$")
    ax1.plot(df, df_split_frozen, color=TEAL, lw=2.2, ls="--", label="二模线性边界微扰解析解")
    ax1.plot(df, df_split_exact, color=NAVY, lw=1.8, label="耦合边值数值解")
    ax1.set_xlabel("双弦固定端裸频差 $\\Delta f_0$ (Hz)")
    ax1.set_ylabel("耦合本征频率差 $|\\operatorname{Re}(z_+-z_-)|/(2\\pi)$ (Hz)")
    ax1.set_xlim(0.0, 1.6)
    ax1.set_ylim(-0.04, 1.62)
    ax1.grid(True)
    ax1.set_title("(a) 同音双弦经琴桥阻性耦合的锁频平台")
    ax1.legend(loc="upper left", framealpha=0.93, fontsize=7.9)

    ax2.axvspan(0.0, 0.686, color="#E6EEF6", alpha=0.55)
    ax2.axvline(0.686, color=SLATE, lw=0.9, ls=":")
    ax2.plot(df, np.maximum(fdc0, fdc1), color=AMBER, lw=2.1, ls="--", label="线性微扰：快衰减明模支 $\\gamma_{\\mathrm{fast}}$")
    ax2.plot(df, np.minimum(fdc0, fdc1), color=CRIMSON, lw=2.1, ls="--", label="线性微扰：慢衰减余音支 $\\gamma_{\\mathrm{slow}}$")
    ax2.plot(df, np.maximum(dc0, dc1), color=NAVY, lw=1.3, alpha=0.85, label="耦合边值数值解（两支）")
    ax2.plot(df, np.minimum(dc0, dc1), color=NAVY, lw=1.3, alpha=0.85)
    ax2.scatter([0.0], [0.0], color=CRIMSON, s=36, zorder=6)
    ax2.annotate("反相暗模 ($A_1=-A_2$)\n琴桥静止 $q=0,\\ \\gamma_{\\mathrm{bridge}}=0$",
                 xy=(0.02, 0.04), xytext=(0.24, 0.52),
                 arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=0.85),
                 fontsize=7.9, color=CRIMSON)
    ax2.set_xlabel("双弦固定端裸频差 $\\Delta f_0$ (Hz)")
    ax2.set_ylabel("振幅衰减率 $\\gamma$ ($\\mathrm{s}^{-1}$)")
    ax2.set_xlim(0.0, 1.6)
    ax2.set_ylim(-0.18, 4.65)
    ax2.grid(True)
    ax2.set_title("(b) 明暗模态阻尼分岔与钢琴长余音机制")
    ax2.legend(loc="upper right", framealpha=0.93, fontsize=7.8)

    fig.savefig(FIG_DIR / "fig_unison_bridge.pdf")
    plt.close(fig)


if __name__ == "__main__":
    fig1_unison_bridge_split()
    fig1_unison_and_nonlinear()
    fig2_tuning_optimization()
    fig3_B_multisource()
    fig4_public_holdout()
    fig5_excitation_and_bow()
    copy_group1_phyphox_figures()
    print("Generated all figures in:", FIG_DIR)
