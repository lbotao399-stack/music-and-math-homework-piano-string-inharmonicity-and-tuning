# 受拉刚性弦的二次模态失稳窗口

在[非线性弦模型](NONLINEAR_PDE.md)中，振幅不只会改变同一模态的频率。即使第二模态最初只有一个极小扰动，基模引起的周期张力也可能放大它。下面给出理想无耗模型中窗口的首个非零宽度。结论是对周期轨道的横向**线性化**，不是实琴谐波强度预测，也不声称 Duffing–Hill 方法本身是新的。

![二次模态 Floquet 窗口](../figures/octave-instability.svg)

## 从 PDE 到周期谱问题

设 $k_j=j\pi/L$, $\mu=\rho A$, $\omega_j^2=(Tk_j^2+EI k_j^4)/\mu$。铰支弦仅激发第 $m$ 个模态时，Duffing 系数为 $\alpha=EAk_m^4/(4\mu)$。令峰值位移为 $a$，定义

$$
\eta=\alpha a^2/\omega_m^2,\qquad
\Omega=\omega_m\sqrt{1+\eta},\qquad
\epsilon=\frac{\eta}{2(1+\eta)}.
$$

精确基轨道为 $q_m(t)=a\,\mathrm{cn}(\Omega t\mid\epsilon)$。对其它模态的扰动，全局张力变化的一阶项只沿基轨道方向；因此不同横向模态解耦。$n=2m$ 的方程为 $\ddot v+(\omega_{2m}^2+4\alpha q_m^2)v=0$。以 $\tau=\Omega t$ 为时间，得到

$$
v''+(h-8\epsilon\,\mathrm{sn}^2(\tau\mid\epsilon))v=0,\qquad
h=R(1-2\epsilon)+8\epsilon,\quad
R=\frac{4(1+4b)}{1+b},\quad b=EI k_m^2/T.
$$

## 命题：开口到二阶才出现

在 $\eta>0$ 充分小时，靠近 $b=\eta/12$ 的不稳定区为 $b_-(\eta)<b<b_+(\eta)$，边界满足

$$
\boxed{
b_-=\frac{\eta}{12}+\frac{\eta^2}{128}+O(\eta^3),\qquad
b_+=\frac{\eta}{12}+\frac{5\eta^2}{128}+O(\eta^3).
}
$$

**推导。** 定义 $s=\pi\tau/(2K)$、$D=(2K/\pi)^2$。这里 $K=K(\epsilon)$ 是第一类完全椭圆积分。对固定区间上的周期谱问题，

$$
D=1+\epsilon/2+11\epsilon^2/32+O(\epsilon^3),\quad
\mathrm{sn}^2((2K/\pi)s\mid\epsilon)=\sin^2s+\epsilon(1-\cos4s)/16+O(\epsilon^2).
$$

第二式由反演 $F(\phi\mid\epsilon)=\phi+\epsilon(\phi-\sin\phi\cos\phi)/4+O(\epsilon^2)$ 得出。于是周期算符 $-\partial_s^2+8\epsilon D\,\mathrm{sn}^2$ 的势为

$$
4\epsilon(1-\cos2s)+\epsilon^2(5/2-2\cos2s-\tfrac12\cos4s)+O(\epsilon^3).
$$

在 $e^{\pm2is}$ 张成的重特征空间内，一阶矩阵为 $4I$；二阶等效矩阵的对角元为 $5/2+4(1/4-1/12)=19/6$，非对角元为 $1-1/4=3/4$（来自零频中间态和直接四次谐波）。周期本征值 $Dh_\pm=4+4\epsilon+(19/6\pm3/4)\epsilon^2+O(\epsilon^3)$。余项来自固定区间上有界解析势的孤立本征值微扰；反射对称将简并空间分成两个单本征值问题。相邻周期本征值之间是 Hill 算符的谱隙，即 $|\operatorname{tr}M|>2$，$M$ 为一个张力周期的单值矩阵。代回 $D,R,\epsilon$ 得到上式。

固定 $b$ 时，两个 $\eta$ 边界相差 $54b^2+O(b^3)$。圆截面直径 $d$ 给出 $\eta/b=4(a/d)^2/(1+b)$，所以窗口中心 $a/d\sim\sqrt3$，振幅的相对窗口宽度为 $9b/4+O(b^2)$。也就是说，只算首阶失谐能找到窗口位置，却完全看不到其宽度。

## 物理量级和复算

对假设的钢丝 $L=0.40\,\mathrm m,d=1.0\,\mathrm{mm},E=200\,\mathrm{GPa},\rho=7850\,\mathrm{kg/m^3}$，令线性基频为 $440\,\mathrm{Hz}$，得 $T\simeq763.3\,\mathrm N$。数值解给出约 $1.7289$ 至 $1.7320\,\mathrm{mm}$ 的区间，只有 $3.05\,\mu\mathrm m$ 宽；中心无耗增长率约 $0.0116\,\mathrm s^{-1}$，对应约 86 秒的 e-folding 时间。这里用 Neumann/Neumann 与 Dirichlet/Dirichlet 两个半周期边值问题求边界，并用完整单值矩阵复核窗口内外。两个数值方法共用同一 ODE 积分器，不是严格区间认证。

因此**在这组参数下**，即使理想模型允许失稳，也不应把它解释为普通琴音衰减时间内明显的第二泛音来源。没有实测支持；弦端阻抗、耗散、弦槌接触和纵向模态都未计入。尤其要与轴向动态产生的 phantom partials 区分。[纵向惯性检查](AXIAL_INERTIA.md)表明，仅基频修正就已与这个极窄窗口的失谐宽度同量级；它没有给出耦合模型的窗口。

- 复算：`python scripts/floquet_octave.py`。[窗口数据](../data/octave-instability-band.csv) · [钢丝参数](../data/octave-instability-wire.json)
- 方法对照：[Gasparetto–Gazzola, *Resonance tongues for the Hill equation with Duffing coefficients and instabilities in a nonlinear beam equation*](https://arxiv.org/abs/1703.06362)。这里保留受拉刚性弦的独立失谐参数 $b$，不把梁的线性色散直接搬用到琴弦。
- 轴向动力学对照：[Bank–Sujbert, *Generation of longitudinal vibrations in piano strings: From physics to sound synthesis*](https://dsp.mit.bme.hu/userfiles/publikaciok/bank_jasa05.pdf)。
