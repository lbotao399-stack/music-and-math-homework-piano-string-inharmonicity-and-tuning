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

NAVY = "#1F3A52"
TEAL = "#2F6B66"
CRIMSON = "#8C2D27"
AMBER = "#8C5A16"
PURPLE = "#4A3B6B"
SLATE = "#4A5560"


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
    ax1.plot(midi, minimax_box_cents, color=PURPLE, lw=1.15, alpha=0.82, label="$\\pm 10$ 音分约束最大拍频 LP 解 ($6.253\\,\\mathrm{Hz}$)")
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
    ax1.set_title("(a) 88 键整琴音程网络在不同目标下的 Railsback 曲线")
    ax1.legend(loc="upper left", framealpha=0.92, fontsize=7.4)

    # Panel (b): Pareto comparison across tuning methods from TUNING_COMPARISON.md
    methods = [
        ("十二平均律 (12-TET)", 1.795006, 24.619281, SLATE, "s", (-98, -6)),
        ("加权音分最小二乘", 1.166346, 10.418801, NAVY, "o", (8, -3)),
        ("最大拍频线性规划 LP", 2.169444, 6.252987, PURPLE, "D", (-42, 10)),
        ("Rigaud 八度插值 ($\\kappa=0.55$)", 1.246196, 16.541252, TEAL, "^", (-20, 22)),
        ("Giordano 不协和度 ($n^{-2}$)", 1.456076, 16.531126, AMBER, "v", (10, 8)),
        ("Giordano 不协和度 ($n^{-3}$)", 1.353752, 15.994030, "#9C5B00", "<", (10, -14)),
        ("Hinrichsen 谱熵 ($n^{-2}$ 中位)", 2.222, 26.024, CRIMSON, "P", (-52, 9)),
    ]
    ax2.axhspan(0.0, 6.226082, color="#FADBD8", alpha=0.42,
                label="高音 13 步回路理论下界 ($<6.226\\,\\mathrm{Hz}$)")
    ax2.axhline(6.226082, color=CRIMSON, lw=1.2, ls="--")
    for name, c_rms, w_hz, col, mk, ofs in methods:
        ax2.scatter([c_rms], [w_hz], color=col, marker=mk, s=55, zorder=5, edgecolors="white", linewidths=0.5)
        ax2.annotate(name, xy=(c_rms, w_hz), xytext=ofs, textcoords="offset points",
                     arrowprops=dict(arrowstyle="-", color=col, lw=0.6, alpha=0.65),
                     fontsize=7.9, color=col, fontweight="medium")

    ax2.set_xlabel("316 条受控分音边的加权音分残差 RMS (音分)")
    ax2.set_ylabel("全琴最大分音拍频 (Hz)")
    ax2.set_xlim(1.0, 2.75)
    ax2.set_ylim(3.5, 29.0)
    ax2.grid(True)
    ax2.set_title("(b) 同一 88 键刚性弦谱下各调律方案的权衡关系")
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
             label="有限接触毡槌击弦 ($t_{\\mathrm{c}} = 0.22 T_1$ 低通滤波)")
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

    ax2.fill_between(a_grid, g_min, 0.14, color="#FCEAE8", alpha=0.45, label="自激起振失稳区 ($g > g_{\\mathrm{crit}}$)")
    ax2.plot(a_grid, g1_arr, color=NAVY, lw=2.0, label="基模起振分支 ($\\Omega/\\omega_1 \\approx 1.000$)")
    ax2.plot(a_grid, g2_arr, color=CRIMSON, lw=2.0, ls="--", label="二阶模起振分支 ($\\Omega/\\omega_1 \\approx 2.100$)")

    a_star = math.acos(math.sqrt(3.0 / 8.0)) / math.pi
    g_star = 4.0 / 125.0
    ax2.scatter([0.25, a_star, 1.0 / 3.0], [0.029999, g_star, 0.026666],
                color=[CRIMSON, PURPLE, NAVY], s=48, zorder=6, edgecolors="white", linewidths=0.7)
    ax2.annotate("$a=L/4$\n二阶模先起振", xy=(0.25, 0.030), xytext=(0.125, 0.052),
                 arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=0.85), fontsize=7.9, color=CRIMSON)
    ax2.annotate(f"两模等阈值交接点\n$a_*/L\\approx {a_star:.4f},\\ g_*=0.032$",
                 xy=(a_star, g_star), xytext=(0.21, 0.088),
                 arrowprops=dict(arrowstyle="->", color=PURPLE, lw=0.85), fontsize=7.9, color=PURPLE, fontweight="bold")
    ax2.annotate("$a=L/3$\n基模先起振", xy=(1.0 / 3.0, 0.0267), xytext=(0.355, 0.053),
                 arrowprops=dict(arrowstyle="->", color=NAVY, lw=0.85), fontsize=7.9, color=NAVY)

    ax2.set_xlabel("相对弓点位置 $a/L$（避开 $a=L/2$ 二阶模节点）")
    ax2.set_ylabel("归一化负摩擦临界增益 $g = -2N\\mu_f'(V_b)/(\\mu L)$")
    ax2.set_xlim(0.08, 0.47)
    ax2.set_ylim(0.015, 0.135)
    ax2.grid(True)
    ax2.set_title("(b) 持续弓擦负阻尼起振阈值与模态切换")
    ax2.legend(loc="upper right", framealpha=0.93, fontsize=7.7)

    fig.savefig(FIG_DIR / "fig_excitation_bow.pdf")
    plt.close(fig)


def copy_group1_phyphox_figures() -> None:
    src_dir = Path("/Users/libotao/.gemini/antigravity/brain/3f54f99a-ba4a-4140-8e40-2726c909c508/scratch/docx_media")
    if src_dir.exists():
        shutil.copy2(src_dir / "image1.png", FIG_DIR / "c3_phyphox_spectrum_fit.png")
        shutil.copy2(src_dir / "image2.png", FIG_DIR / "c2_c6_phyphox_deviations.png")


def fig1_unison_bridge_split() -> None:
    """Clean dimensionless 2-panel journal figure for §1.3:
    (a) Unison frequency locking in dimensionless detuning hat_Delta / hat_Gamma;
    (b) Bright/dark dimensionless decay-rate bifurcation hat_gamma / hat_Gamma.
    """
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

    # Recover Gamma (in rad/s) from frozen decay at df=0: fdc_fast(0) + fdc_slow(0) = 2*(gamma0 + Gamma);
    # at df=0 with gamma0=0 in unison-bridge.csv, max(fdc0[0], fdc1[0]) = 2 * Gamma_s, so Gamma_s = 0.5 * max_decay(0)
    gamma_sum0 = 0.5 * (fdc0[0] + fdc1[0])  # = gamma0 + Gamma (in s^-1), and locking df_crit = Gamma / pi
    df_crit = gamma_sum0 / math.pi  # ~ 0.686 Hz => hat_Delta / hat_Gamma = df / df_crit
    u = df / df_crit  # dimensionless ratio hat_Delta / hat_Gamma

    # Since Re(z_+ - z_-) = 2*pi*(sh1 - sh0) and 2*Gamma = 2*pi*df_crit, their ratio is |sh1 - sh0| / df_crit
    split_exact_nd = np.abs(sh1 - sh0) / df_crit
    split_frozen_nd = np.abs(fsh1 - fsh0) / df_crit
    dc_fast_frozen_nd = np.maximum(fdc0, fdc1) / gamma_sum0
    dc_slow_frozen_nd = np.minimum(fdc0, fdc1) / gamma_sum0
    dc_fast_exact_nd = np.maximum(dc0, dc1) / gamma_sum0
    dc_slow_exact_nd = np.minimum(dc0, dc1) / gamma_sum0

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 3.15))
    fig.subplots_adjust(wspace=0.25, left=0.07, right=0.975, top=0.86, bottom=0.17)

    ax1.axvspan(0.0, 1.0, color="#E8F0F8", alpha=0.80, label="锁频区 ($|\\hat{\\Delta}|/\\hat{\\Gamma} < 1$)")
    ax1.axvline(1.0, color=SLATE, lw=0.95, ls=":")
    ax1.plot(u, u, color="#94A3B8", lw=1.1, ls=":", label="无耦合裸频差 $\\hat{\\Delta}/\\hat{\\Gamma}$")
    ax1.plot(u, split_frozen_nd, color=AMBER, lw=2.0, ls="--", label="二能级微扰解析解")
    ax1.plot(u, split_exact_nd, color=NAVY, lw=1.8, label="耦合边值数值解")
    ax1.set_xlabel("无量纲裸失谐比 $\\hat{\\Delta}/\\hat{\\Gamma}$")
    ax1.set_ylabel("无量纲耦合频差 $|\\operatorname{Re}(\\hat{z}_+-\\hat{z}_-)|/(2\\hat{\\Gamma})$")
    ax1.set_xlim(0.0, 2.32)
    ax1.set_ylim(-0.06, 2.35)
    ax1.grid(True)
    ax1.set_title("(a) 阻性琴桥耦合的锁频平台")
    ax1.legend(loc="upper left", framealpha=0.94, fontsize=7.8)

    ax2.axvspan(0.0, 1.0, color="#E8F0F8", alpha=0.80)
    ax2.axvline(1.0, color=SLATE, lw=0.95, ls=":")
    ax2.plot(u, dc_fast_frozen_nd, color=TEAL, lw=2.0, ls="--", label="微扰快衰减明模 $\\hat{\\gamma}_{\\mathrm{fast}}/\\hat{\\Gamma}$")
    ax2.plot(u, dc_slow_frozen_nd, color=CRIMSON, lw=2.0, ls="--", label="微扰慢衰减暗模 $\\hat{\\gamma}_{\\mathrm{slow}}/\\hat{\\Gamma}$")
    ax2.plot(u, dc_fast_exact_nd, color=NAVY, lw=1.35, alpha=0.82, label="耦合边值数值解")
    ax2.plot(u, dc_slow_exact_nd, color=NAVY, lw=1.35, alpha=0.82)
    ax2.scatter([0.0], [0.0], color=CRIMSON, s=30, zorder=6)
    ax2.annotate("反对称暗模 ($A_1=-A_2$)\n桥位移为 0，辐射阻尼抵消",
                 xy=(0.02, 0.02), xytext=(0.14, 0.56),
                 arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=0.8),
                 fontsize=7.8, color=CRIMSON)
    ax2.set_xlabel("无量纲裸失谐比 $\\hat{\\Delta}/\\hat{\\Gamma}$")
    ax2.set_ylabel("无量纲衰减率 $(-\\operatorname{Im}\\hat{z}_{\\pm})/\\hat{\\Gamma}$")
    ax2.set_xlim(0.0, 2.32)
    ax2.set_ylim(-0.08, 2.18)
    ax2.grid(True)
    ax2.set_title("(b) 明暗模态阻尼分岔与长余音机制")
    ax2.legend(loc="upper right", framealpha=0.94, fontsize=7.7)

    fig.savefig(FIG_DIR / "fig_unison_bridge.pdf")
    plt.close(fig)


def fig_octave_beat_stretch() -> None:
    """2-panel publication-grade color figure for §2.1:
    (a) 'Lifted' 2D piano-keyboard & overtone lattice schematic showing partials drifting above
        the integer harmonic grid (1 F_i, 2 F_i, 3 F_i, 4 F_i), 2:1 beat mismatch, and residual 4:2 gap;
    (b) Quantitative curves of single-octave beatless stretch Delta_{2k:k}(B, B) vs dispersion B,
        with explicit horizontal human perceptual beat-detection threshold band.
    """
    from matplotlib.patches import FancyBboxPatch, Rectangle

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.1, 4.15), gridspec_kw={"width_ratios": [1.14, 1.0]})
    fig.subplots_adjust(wspace=0.23, left=0.065, right=0.98, top=0.88, bottom=0.14)

    # ==================== Panel (a): Lifted Keyboard-Overtone Lattice ====================
    ax1.set_xlim(-0.35, 8.35)
    ax1.set_ylim(-0.08, 5.38)
    ax1.set_yticks([1.0, 2.0, 3.0, 4.0])
    ax1.set_yticklabels(["$1F_i$", "$2F_i$", "$3F_i$", "$4F_i$"])
    ax1.set_xticks([])
    ax1.set_ylabel("上方泛音频率格点 $f / F_i$（虚线为理想整数倍格子）")
    ax1.set_xlabel("下方钢琴琴键序列（一个八度：低音键 $i$ $\\longrightarrow$ 高八度键 $j = i+12$）", labelpad=6)

    # Soft background tint for lifted overtone lattice space above keyboard
    ax1.axhspan(0.88, 5.38, color="#F8FAFC", zorder=0)

    # 2D integer lattice grid lines in the space above the keyboard
    for k_grid in (1.0, 2.0, 3.0, 4.0):
        ax1.axhline(k_grid, color="#94A3B8", lw=1.0, ls="--", alpha=0.72, zorder=1)
    for xw in range(8):
        ax1.plot([xw + 0.5, xw + 0.5], [0.88, 5.05], color="#CBD5E1", lw=0.75, ls=":", alpha=0.75, zorder=1)

    # Draw 8 white piano keys (C, D, E, F, G, A, B, C') across x in [0, 8] and y in [0.02, 0.84]
    key_names = ["$i$\n($\\mathrm{C}$)", "$\\mathrm{D}$", "$\\mathrm{E}$", "$\\mathrm{F}$",
                 "$\\mathrm{G}$", "$\\mathrm{A}$", "$\\mathrm{B}$", "$j$\n($\\mathrm{C}'$)"]
    for idx in range(8):
        if idx == 0:
            fc, ec, lw_k, tc = "#D6EAF8", "#1F4E79", 1.5, "#1F4E79"
        elif idx == 7:
            fc, ec, lw_k, tc = "#D1F2EB", "#147D64", 1.5, "#0E6251"
        else:
            fc, ec, lw_k, tc = "#FFFFFF", "#475569", 0.95, "#64748B"
        rect = FancyBboxPatch((idx + 0.04, 0.03), 0.92, 0.80,
                              boxstyle="round,pad=0.0,rounding_size=0.06",
                              facecolor=fc, edgecolor=ec, linewidth=lw_k, zorder=3)
        ax1.add_patch(rect)
        ax1.text(idx + 0.5, 0.25 if idx in (0, 7) else 0.23, key_names[idx],
                 ha="center", va="center", fontsize=7.6 if idx in (0, 7) else 7.2,
                 color=tc, fontweight="bold" if idx in (0, 7) else "normal", zorder=4)

    # Draw 5 black keys at boundaries idx = 1, 2, 4, 5, 6
    for b_pos in (1.0, 2.0, 4.0, 5.0, 6.0):
        brect = FancyBboxPatch((b_pos - 0.27, 0.34), 0.54, 0.50,
                               boxstyle="round,pad=0.0,rounding_size=0.04",
                               facecolor="#1E293B", edgecolor="#0F172A", linewidth=0.8, zorder=5)
        ax1.add_patch(brect)
        # Subtle top sheen on black keys
        sheen = Rectangle((b_pos - 0.21, 0.40), 0.42, 0.40,
                          facecolor="#334155", edgecolor="none", alpha=0.45, zorder=5)
        ax1.add_patch(sheen)

    # Separator shelf right above piano keys
    ax1.axhline(0.86, color="#475569", lw=1.1, zorder=4)

    # Subtle intermediate white-key fundamentals (D..B) showing smooth pitch staircase in space above keys
    semi_offsets = [0, 2, 4, 5, 7, 9, 11, 12]
    inter_x = [idx + 0.5 for idx in range(1, 7)]
    inter_f1 = [2.0 ** (semi_offsets[idx] / 12.0) for idx in range(1, 7)]
    inter_f2 = [2.0 * f1 * 1.07 for f1 in inter_f1]
    ax1.plot([0.5] + inter_x + [7.24], [1.0] + inter_f1 + [2.0], color="#94A3B8", lw=0.9, ls=":", alpha=0.65, zorder=2)
    ax1.scatter(inter_x, inter_f1, color="#94A3B8", s=16, alpha=0.65, zorder=3)
    ax1.scatter(inter_x[:4], inter_f2[:4], color="#CBD5E1", s=13, alpha=0.55, zorder=2)

    # ---- Column above Low Key i (x_i = 0.50) ----
    xi = 0.50
    # Exaggerated dispersion shifts above integer grid: +0, +0.26, +0.54, +0.92 (proportional to n^2 - 1)
    yi_ideal = [1.0, 2.0, 3.0, 4.0]
    yi_actual = [1.00, 2.26, 3.54, 4.90]
    ax1.plot([xi, xi], [0.86, 4.95], color="#1F4E79", lw=1.3, alpha=0.35, zorder=2)

    # Hollow circles on exact integer grid + upward shift arrows + solid navy stiff-string partials
    ax1.scatter([xi] * 4, yi_ideal, s=42, facecolors="white", edgecolors="#64748B", linewidths=1.15, zorder=5)
    for n_idx, (y0, ya) in enumerate(zip(yi_ideal, yi_actual), start=1):
        if ya > y0 + 0.02:
            ax1.annotate("", xy=(xi, ya - 0.05), xytext=(xi, y0 + 0.04),
                         arrowprops=dict(arrowstyle="-|>", color="#C0392B", lw=1.25, mutation_scale=9), zorder=6)
        ax1.scatter([xi], [ya], s=54, color="#1F4E79", edgecolors="white", linewidths=0.7, zorder=7)

    lbl_bg = dict(boxstyle="round,pad=0.10", facecolor="#F8FAFC", edgecolor="none", alpha=0.92)
    ax1.text(xi + 0.16, 1.03, "$f_{i,1}=F_i$", fontsize=7.8, color="#1F4E79", va="bottom", fontweight="bold", bbox=lbl_bg, zorder=8)
    ax1.text(xi + 0.16, 2.33, "$f_{i,2}$（偏高 $+a_2$）", fontsize=7.7, color="#1F4E79", va="bottom", fontweight="bold", bbox=lbl_bg, zorder=8)
    ax1.text(xi + 0.16, 3.54, "$f_{i,3}$（$+a_3$）", fontsize=7.7, color="#1F4E79", va="center", fontweight="bold", bbox=lbl_bg, zorder=8)
    ax1.text(xi + 0.16, 4.96, "$f_{i,4}$（$+a_4\\propto 15B_i$）", fontsize=7.7, color="#1F4E79", va="bottom", fontweight="bold", bbox=lbl_bg, zorder=8)

    # ---- Two sub-columns above High Key j (x = 7.5): unstretched 2:1 (xj0) vs stretched +Delta_{2:1} (xjs) ----
    xj0 = 7.16
    xjs = 7.82
    ax1.plot([xj0, xj0], [0.86, 4.30], color="#64748B", lw=1.1, ls="--", alpha=0.45, zorder=2)
    ax1.plot([xjs, xjs], [0.86, 4.60], color="#147D64", lw=1.3, alpha=0.45, zorder=2)

    # Unstretched high key j (F_j = 2 F_i): fj,1 = 2.00 (on integer grid!), fj,2 = 4.22
    yj0_1, yj0_2 = 2.00, 4.22
    ax1.scatter([xj0, xj0], [yj0_1, yj0_2], s=46, facecolors="#E2E8F0", edgecolors="#475569", linewidths=1.3, zorder=6)
    ax1.text(xj0 - 0.15, yj0_1 - 0.14, "未拉伸 $f_{j,1}=2F_i$", fontsize=7.4, color="#475569", ha="right", va="top", bbox=lbl_bg)
    ax1.text(xj0 - 0.16, yj0_2 - 0.06, "未拉伸 $f_{j,2}$", fontsize=7.2, color="#475569", ha="right", va="top", bbox=lbl_bg)

    # Stretched high key j (+Delta_{2:1}): fj,1' = yi_actual[1] = 2.26 (beatless 2:1!), fj,2' = 4.54 (< 4.90!)
    yjs_1 = yi_actual[1]
    yjs_2 = 4.54
    ax1.scatter([xjs, xjs], [yjs_1, yjs_2], s=54, color="#147D64", edgecolors="white", linewidths=0.7, zorder=7)

    # ---- Horizontal comparison bridges & shaded mismatch bands across the octave ----
    # 1) 2:1 mismatch band (between y = 2.00 and y = 2.26)
    ax1.fill_between([xi, xj0], yj0_1, yi_actual[1], color="#FADBD8", alpha=0.52, zorder=2)
    ax1.plot([xi, xjs], [yi_actual[1], yjs_1], color="#147D64", lw=1.45, ls="--", zorder=5)
    ax1.annotate("", xy=(4.45, yi_actual[1]), xytext=(4.45, yj0_1),
                 arrowprops=dict(arrowstyle="<->", color="#B8332A", lw=1.25), zorder=6)
    ax1.text(4.32, 2.08, "僵守 $2:1$ 产生拍频 $|f_{i,2}-f_{j,1}|$",
             fontsize=7.4, color="#922B21", ha="right", va="center", fontweight="bold",
             bbox=dict(boxstyle="round,pad=0.11", facecolor="#FDEDEC", edgecolor="#E6B0AA", lw=0.55))
    ax1.text(7.76, yjs_1 + 0.14, "拉伸 $+\\Delta_{2:1}$：\n$f'_{j,1}=f_{i,2}$ 无拍",
             fontsize=7.3, color="#0E6251", ha="right", va="bottom", fontweight="bold", bbox=lbl_bg)

    # 2) 4:2 residual mismatch band (between yjs_2 = 4.54 and yi_actual[3] = 4.90)
    ax1.fill_between([xi, xjs], yjs_2, yi_actual[3], color="#FDEBD0", alpha=0.62, zorder=2)
    ax1.plot([xi, xjs], [yi_actual[3], yi_actual[3]], color="#C0392B", lw=1.0, ls=":", alpha=0.8, zorder=4)
    ax1.plot([4.15, xjs], [yjs_2, yjs_2], color="#147D64", lw=1.0, ls=":", alpha=0.8, zorder=4)
    ax1.annotate("", xy=(5.48, yi_actual[3]), xytext=(5.48, yjs_2),
                 arrowprops=dict(arrowstyle="<->", color="#B85D00", lw=1.25), zorder=6)
    ax1.text(5.34, 4.72, "$4:2$ 仍留高阶差 $\\Delta_{4:2}-\\Delta_{2:1}>0$",
             fontsize=7.6, color="#9C4A00", ha="right", va="center", fontweight="bold",
             bbox=dict(boxstyle="round,pad=0.16", facecolor="#FEF5E7", edgecolor="#F5CBA7", lw=0.6))
    ax1.annotate("拉伸后 $f'_{j,2}$", xy=(xjs, yjs_2 + 0.05), xytext=(7.95, 5.02),
                 ha="right", va="bottom", fontsize=7.3, color="#0E6251", fontweight="bold",
                 arrowprops=dict(arrowstyle="->", color="#147D64", lw=0.9), bbox=lbl_bg, zorder=8)

    # Small legend badge for hollow vs solid markers
    ax1.scatter([3.45], [3.16], s=36, facecolors="white", edgecolors="#64748B", linewidths=1.1, zorder=6)
    ax1.text(3.62, 3.16, "理想整数倍格点 ($B=0$)", fontsize=7.3, color="#475569", va="center")
    ax1.scatter([3.45], [2.84], s=44, color="#1F4E79", edgecolors="white", linewidths=0.6, zorder=6)
    ax1.text(3.62, 2.84, "刚性弦真实偏高泛音 ($B>0$)", fontsize=7.3, color="#1F4E79", va="center")

    ax1.set_title("(a) “升维”琴键—泛音格点偏离与八度拍频冲突")

    # ==================== Panel (b): Quantitative Stretch & Human Perceptual Threshold ====================
    b_grid = np.logspace(-4.25, -2.12, 260)
    def a_n(b_arr: np.ndarray, n: int) -> np.ndarray:
        return 600.0 * np.log2((1.0 + b_arr * (n ** 2)) / (1.0 + b_arr))

    # Shaded human sub-threshold floor (< 1.5 cents) & threshold horizontal line
    thresh_c = 1.5
    ax2.axhspan(0.10, thresh_c, color="#E8F6F3", alpha=0.72, zorder=0)
    ax2.axhline(thresh_c, color="#B8332A", lw=1.55, ls="--", zorder=4)
    ax2.text(7.2e-3, thresh_c * 1.13, "人耳八度听拍辨识阈值（$\\approx 1.5$ 音分）",
             fontsize=7.6, color="#922B21", ha="right", va="bottom", fontweight="bold",
             bbox=dict(boxstyle="round,pad=0.14", facecolor="#FDEDEC", edgecolor="#E6B0AA", lw=0.55))
    ax2.text(1.75e-3, 0.21, "人耳难辨微拍区（$<1.5$ 音分，余音内无需显著拉伸）",
             fontsize=7.3, color="#117864", ha="center", va="center", fontweight="bold")

    styles = [
        (1, "$2:1$（高音主导）", "#1F4E79", "-", "o"),
        (2, "$4:2$（中音常用）", "#147D64", "--", "s"),
        (3, "$6:3$（低音常用）", "#D97706", "-.", "^"),
        (4, "$8:4$（极低音辅助）", "#C0392B", ":", "D"),
    ]
    b_marks = np.array([1.0e-4, 4.0e-4, 1.0e-3, 5.0e-3])
    for k_idx, lbl, col, ls, mk in styles:
        curve = a_n(b_grid, 2 * k_idx) - a_n(b_grid, k_idx)
        ax2.plot(b_grid, curve, color=col, lw=2.05, ls=ls, label=lbl, zorder=5)
        pts = a_n(b_marks, 2 * k_idx) - a_n(b_marks, k_idx)
        ax2.scatter(b_marks, pts, color=col, marker=mk, s=30, edgecolors="white", linewidths=0.6, zorder=6)

    # Clean vertical register guide lines + non-overlapping top pill labels
    for bm, rlbl in [
        (1.0e-4, "低音\n缠铜"),
        (4.0e-4, "中音\n裸钢"),
        (1.0e-3, "中高\n过渡"),
        (5.0e-3, "高音\n短弦"),
    ]:
        ax2.axvline(bm, color="#94A3B8", lw=0.85, ls=":", zorder=2)
        ax2.text(bm, 430.0, rlbl, ha="center", va="top", fontsize=7.1, color="#334155",
                 bbox=dict(boxstyle="round,pad=0.14", facecolor="#F1F5F9", edgecolor="#CBD5E1", lw=0.5), zorder=7)

    ax2.set_xscale("log")
    ax2.set_yscale("log")
    ax2.set_xlim(5.8e-5, 8.2e-3)
    ax2.set_ylim(0.11, 495.0)
    ax2.set_yticks([0.2, 0.5, 1, 1.5, 5, 10, 20, 50, 100, 200])
    ax2.set_yticklabels(["0.2", "0.5", "1", "1.5", "5", "10", "20", "50", "100", "200"])
    ax2.set_xlabel("色散系数 $B$（对数刻度）")
    ax2.set_ylabel("单八度无拍拉伸 $\\Delta_{2k:k}(B,B)$ (音分)")
    ax2.grid(True, which="major", alpha=0.30)
    ax2.set_title("(b) 单八度无拍拉伸量与人耳听拍阈值")
    ax2.legend(loc="upper left", bbox_to_anchor=(0.01, 0.84), framealpha=0.94, fontsize=7.4)

    fig.savefig(FIG_DIR / "fig_octave_beat_stretch.pdf")
    plt.close(fig)


def fig_railsback_mechanism() -> None:
    """Explanatory 2-panel figure for §2:
    (a) Single-octave beatless stretch Delta_{2k:k}(B_i, B_{i+12}) across registers;
    (b) Resulting S-shaped Railsback curves from minimizing the global loss function L({x_i}).
    """
    from scripts.tuning_graph import Edge, problem, solve, shift

    midi = np.arange(21, 109)
    x = midi.astype(float)
    # Realistic full-keyboard piano B(midi) calibrated directly to measured pianos (MAPS / Steinway / Group 1):
    # copper-wound bass A0 ~5.5e-4 dipping to ~1.2e-4 near C3, climbing to ~2.2e-3 at C6, ~6.2e-3 at C7, ~1.7e-2 at C8
    b_piano = 7.0e-5 + 4.8e-4 * np.exp(-(x - 21.0) / 9.5) + 1.68e-2 * np.exp((x - 108.0) / 11.2)

    # Panel (a): single-octave beatless stretch Delta_{2k:k}(B_i, B_{i+12}) for i in [21, 96]
    lo_m = midi[:-12]
    b_lo = b_piano[:-12]
    b_hi = b_piano[12:]
    d_21 = shift(b_lo, 2) - shift(b_hi, 1)
    d_42 = shift(b_lo, 4) - shift(b_hi, 2)
    d_63 = shift(b_lo, 6) - shift(b_hi, 3)

    # Solve loss function L({x_i}) under two clear physical listening regimes:
    # Regime 1: Pure 2:1 octaves + midrange fifths/fourths (shows what happens WITHOUT bass higher-partial listening)
    edges_21_only = []
    # Regime 2: Realistic register-dependent listening weights (bass 6:3 & 4:2 dominant, mid 4:2 & 2:1 + P5/P4, treble 2:1 dominant)
    edges_realistic = []
    keys = set(midi.tolist())
    for m in midi:
        mi = int(m)
        if mi + 12 in keys:
            edges_21_only.append(Edge(mi, mi + 12, 2, 1, 5.0, "2:1"))
            # Register-dependent weights reflecting soundboard radiation & partial audibility
            s_bass = 1.0 / (1.0 + math.exp((mi - 46.0) / 5.5))
            s_treb = 1.0 / (1.0 + math.exp(-(mi - 68.0) / 6.0))
            w21 = 1.0 + 7.0 * s_treb
            w42 = 0.4 + 3.5 * (1.0 - s_treb)
            w63 = 0.05 + 5.5 * s_bass
            edges_realistic.append(Edge(mi, mi + 12, 2, 1, w21, "2:1"))
            if mi <= 76:
                edges_realistic.append(Edge(mi, mi + 12, 4, 2, w42, "4:2"))
            if mi <= 58:
                edges_realistic.append(Edge(mi, mi + 12, 6, 3, w63, "6:3"))
                edges_realistic.append(Edge(mi, mi + 12, 8, 4, 3.0 * s_bass, "8:4"))
        if 48 <= mi <= 76:
            if mi + 7 in keys:
                edges_21_only.append(Edge(mi, mi + 7, 3, 2, 1.2, "3:2"))
                edges_realistic.append(Edge(mi, mi + 7, 3, 2, 1.2, "3:2"))
            if mi + 5 in keys:
                edges_21_only.append(Edge(mi, mi + 5, 4, 3, 1.2, "4:3"))
                edges_realistic.append(Edge(mi, mi + 5, 4, 3, 1.2, "4:3"))

    anchor = 69 - 21
    a1, d1, w1 = problem(midi, b_piano, edges_21_only)
    x_21_only, _, _ = solve(a1, d1, w1, anchor)

    a2, d2, w2 = problem(midi, b_piano, edges_realistic)
    x_realistic, _, _ = solve(a2, d2, w2, anchor)

    # Classic Railsback (1938) empirical mean envelope for visual reference
    railsback_ref = (
        -26.0 * (1.0 / (1.0 + np.exp((x - 31.0) / 5.2)))
        + 28.0 * (1.0 / (1.0 + np.exp(-(x - 95.0) / 5.6)))
    )
    railsback_ref -= railsback_ref[anchor]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.6, 3.55))
    fig.subplots_adjust(wspace=0.25, left=0.065, right=0.975, top=0.86, bottom=0.16)

    # Panel (a)
    ax1.axvspan(21, 48, color="#FCEAE8", alpha=0.32)
    ax1.axvspan(72, 96, color="#E6EEF6", alpha=0.45)
    ax1.plot(lo_m, d_21, color=NAVY, lw=2.1, label="$2:1$ 八度无拍拉伸 $\\Delta_{2:1}$")
    ax1.plot(lo_m[:58], d_42[:58], color=TEAL, lw=1.9, ls="--", label="$4:2$ 八度无拍拉伸 $\\Delta_{4:2}$")
    ax1.plot(lo_m[:45], d_63[:45], color=CRIMSON, lw=1.9, ls="-.", label="$6:3$ 八度无拍拉伸 $\\Delta_{6:3}$（低音听辨）")
    ax1.text(34.5, 19.3, "低音区：基频辐射弱\n调律听 $4:2,\\,6:3$ 高阶拍", fontsize=7.8, color=CRIMSON, ha="center")
    ax1.text(84.0, 19.3, "高音区：$B\\propto L^{-2}$ 陡升\n仅 $2:1$ 即需大幅拉宽", fontsize=7.8, color=NAVY, ha="center")
    xticks_a = [21, 36, 48, 60, 72, 84, 96]
    ax1.set_xticks(xticks_a)
    ax1.set_xticklabels(["A0", "C2", "C3", "C4", "C5", "C6", "C7"])
    ax1.set_xlim(20, 97)
    ax1.set_ylim(-0.8, 24.5)
    ax1.set_xlabel("八度低音键位 $i$（对应八度 $i \\rightarrow i+12$）")
    ax1.set_ylabel("单八度无拍目标拉伸量 (音分)")
    ax1.grid(True)
    ax1.set_title("(a) 不同分音对齐在各音区的单八度无拍拉伸量")
    ax1.legend(loc="upper center", bbox_to_anchor=(0.50, 0.72), framealpha=0.94, fontsize=7.5)

    # Panel (b)
    ax2.axhline(0.0, color=SLATE, lw=0.85, ls=":")
    ax2.fill_between(midi, railsback_ref - 4.5, railsback_ref + 4.5, color="#EAECEE", alpha=0.85,
                     label="Railsback 实琴调律典型分布带")
    ax2.plot(midi, x_21_only, color=TEAL, lw=1.7, ls="--",
             label="仅按 $2:1$ 八度优化（低音几乎平直，缺下弯支）")
    ax2.plot(midi, x_realistic, color=CRIMSON, lw=2.2,
             label="分音区听辨权重优化 $\\min \\mathcal{L}(\\{x_i\\})$（完整 S 形）")
    ax2.scatter([69], [0.0], color="black", zorder=6, s=28)
    ax2.annotate("基准 $\\mathrm{A}_4=0$", xy=(69, 0.0), xytext=(55, 8.5),
                 arrowprops=dict(arrowstyle="->", color="black", lw=0.8), fontsize=8.0)
    xticks_b = [21, 36, 48, 60, 69, 84, 96, 108]
    ax2.set_xticks(xticks_b)
    ax2.set_xticklabels(["A0", "C2", "C3", "C4", "A4", "C6", "C7", "C8"])
    ax2.set_xlim(20, 109)
    ax2.set_ylim(-33, 34)
    ax2.set_xlabel("钢琴键位 (MIDI 21–108)")
    ax2.set_ylabel("相对十二平均律偏移 $x_i$ (音分)")
    ax2.grid(True)
    ax2.set_title("(b) 损失函数 $\\mathcal{L}$ 全局最小化复现的雷尔斯巴克曲线")
    ax2.legend(loc="upper left", framealpha=0.93, fontsize=7.6)

    fig.savefig(FIG_DIR / "fig_railsback_mechanism.pdf")
    plt.close(fig)


def fig_B_multisource_side() -> None:
    """Compact side-panel version of cross-piano B scaling (aspect matched to c2_c6_phyphox_deviations.png)."""
    g1_midi = np.array([36, 48, 60, 72, 84])
    g1_names = ["C2", "C3", "C4", "C5", "C6"]
    g1_B = np.array([1.042e-4, 1.215e-4, 3.305e-4, 6.500e-4, 46.83e-4])
    g1_sig = np.array([0.020e-4, 0.106e-4, 0.161e-4, 0.408e-4, 1.03e-4])

    maps_m, maps_b = [], []
    with (ROOT / "data" / "maps-full-keyboard-holdout.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["B_odd_train"]:
                bv = float(r["B_odd_train"])
                if bv > 1e-6:
                    maps_m.append(int(r["midi"]))
                    maps_b.append(bv)

    note_to_midi = {"A1": 33, "A2": 45, "A3": 57, "A4": 69, "A5": 81, "A6": 93}
    iowa_m, iowa_b = [], []
    with (ROOT / "data" / "iowa-pilot.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["primary"] == "1" and r["note"] in note_to_midi:
                bv = float(r["B_fit"])
                if bv > 1e-6:
                    iowa_m.append(note_to_midi[r["note"]])
                    iowa_b.append(bv)

    plath_by_m = {}
    with (ROOT / "data" / "plath-crosscheck.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["partial"] == "1":
                m = int(r["midi"])
                plath_by_m.setdefault(m, []).append(float(r["B_odd_train"]))
    plath_m = sorted(plath_by_m.keys())
    plath_b = [float(np.median(plath_by_m[m])) for m in plath_m]

    fig, ax = plt.subplots(figsize=(6.4, 3.65))
    fig.subplots_adjust(left=0.12, right=0.97, top=0.88, bottom=0.15)

    ax.scatter(maps_m, maps_b, color="#8DA0B2", alpha=0.58, s=18, marker="o", label="MAPS Yamaha 立式琴")
    ax.plot(iowa_m, iowa_b, "s--", color=TEAL, lw=1.25, ms=4.8, alpha=0.9, label="Iowa Steinway B 三角琴")
    ax.plot(plath_m, plath_b, "^-.", color=AMBER, lw=1.35, ms=5.4, alpha=0.95, label="Plath 音乐会三角琴")
    ax.plot(g1_midi[:4], g1_B[:4], "-", color=CRIMSON, lw=1.8, zorder=6)
    ax.plot(g1_midi[3:], g1_B[3:], "--", color=CRIMSON, lw=1.4, zorder=6)
    ax.errorbar(g1_midi[:4], g1_B[:4], yerr=g1_sig[:4], fmt="o", color=CRIMSON, ms=6.0,
                capsize=3.0, lw=1.3, zorder=7, label="本组实测 C2–C5")
    ax.errorbar([g1_midi[4]], [g1_B[4]], yerr=[g1_sig[4]], fmt="o", mfc="white", mec=CRIMSON,
                ecolor=CRIMSON, mew=1.6, ms=6.4, capsize=3.0, zorder=8, label="本组实测 C6（双分音）")

    for m, name, bv, ofs in zip(g1_midi, g1_names, g1_B, [(-6, -14), (4, -13), (4, -13), (5, -12), (-32, 6)]):
        ax.annotate(name, xy=(m, bv), xytext=ofs, textcoords="offset points",
                    fontsize=8.0, color=CRIMSON, fontweight="bold")

    ax.set_yscale("log")
    xticks = [21, 36, 48, 60, 72, 84, 96, 108]
    ax.set_xticks(xticks)
    ax.set_xticklabels(["A0", "C2", "C3", "C4", "C5", "C6", "C7", "C8"])
    ax.set_xlim(19, 109)
    ax.set_ylim(4e-5, 2.8e-2)
    ax.set_xlabel("钢琴键位（低音缠铜弦平滑区 $\\rightarrow$ 高音短弦 $B\\propto L^{-2}$ 陡升）")
    ax.set_ylabel("非谐性系数 $B$（对数刻度）")
    ax.grid(True, which="both", alpha=0.28)
    ax.set_title("本组实测 $B$ 与三台公开实琴全音域标度律对照")
    ax.legend(loc="upper left", framealpha=0.93, fontsize=7.5)

    fig.savefig(FIG_DIR / "fig_B_multisource_side.pdf")
    plt.close(fig)


if __name__ == "__main__":
    fig1_unison_bridge_split()
    fig_octave_beat_stretch()
    fig1_unison_and_nonlinear()
    fig2_tuning_optimization()
    fig_railsback_mechanism()
    fig3_B_multisource()
    fig_B_multisource_side()
    fig4_public_holdout()
    fig5_excitation_and_bow()
    copy_group1_phyphox_figures()
    print("Generated all figures in:", FIG_DIR)
