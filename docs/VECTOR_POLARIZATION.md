# 一维弦上的两种横向偏振

沿弦传播的空间坐标只有 $x$，但横向未知量是 $\mathbf u(x,t)=(y,z)$；纵向位移是另外的第三个分量。对理想各向同性圆丝的铰支模型，纵向准静态消元前的伸长率是 $w_x+|\mathbf u_x|^2/2$。固定两端的纵向位移后，消元给出

$$
\mu\mathbf u_{tt}+EI\mathbf u_{xxxx}-(T+\Delta T)\mathbf u_{xx}=0,
\qquad \Delta T=\frac{EA}{2L}\int_0^L|\mathbf u_x|^2\,dx.
$$

因此之前的标量结果只要求初值与载荷在同一个横向平面，且端点不混合偏振；这个平面由方程和唯一性保持。线性铰支圆丝的两套模态频率相同，原第一问的频率公式仍成立，每个空间模态有两个偏振。真实钢琴的琴马可以使偏振的衰减率和频率不同，也可以线性混合偏振。[Weinreich 的单弦实验说明](https://www.speech.kth.se/music/5_lectures/weinreic/motion.html)还展示了两种偏振何以影响音的衰减包络和麦克风测到的信号。

## 与二次空间模态不同：同阶偏振的一阶失稳窗

为隔离偏振效应，只为同一空间模态的两个偏振引入线性频差，同时保留共享的几何伸长。把模态位移写成 $(p,q)$：

$$
\ddot p+\omega^2p+\alpha(p^2+q^2)p=0,\quad
\ddot q+\omega_\perp^2q+\alpha(p^2+q^2)q=0,\qquad
\alpha=EAk_m^4/(4\mu).
$$

这是把真实琴马效应压缩为有效参数的模型，不是一个琴马边值问题的推导。取平面基轨道 $p=a\,\mathrm{cn}(\omega\sqrt{1+\eta}\,t\mid\epsilon)$、$q=0$，其中 $\eta=\alpha a^2/\omega^2$、$\epsilon=\eta/[2(1+\eta)]$。记 $\delta=(\omega_\perp^2-\omega^2)/\omega^2$。横向扰动以椭圆时间计，满足一阶 Lamé 方程

$$
v''+\left[1+\frac{\delta}{1+\eta}-2\epsilon\,\mathrm{sn}^2(\tau\mid\epsilon)\right]v=0.
$$

$\mathrm{cn}$ 和 $\mathrm{sn}$ 分别是特征值 $1$、$1+\epsilon$ 的反周期本征函数，直接代入即可核对。它们在一个势周期 $2K$ 各有一个零点（按半开周期计），故由 Sturm 振荡及 Hill 周期/反周期谱排序，它们构成第一对反周期带边（[Lamé 多项式记号](https://dlmf.nist.gov/29.12)）。两边之间的谱隙恰对应

$$
\boxed{\quad 0<\delta<\eta/2.\quad}
$$

这与[第二空间模态的二阶窗口](FLOQUET_OCTAVE.md)是两件事。各向同性时 $\delta=0$ **正好在带边**，旋转基轨道就给出中性解 $v\propto p$；不由此推出任意扰动有界。无初始扰动和无横向外力时，$q=0$ 仍是精确解。若改为从较高线性频率偏振激发，另一方向的 $\delta<0$，不落在此窗内。

若只对微扰加入 $2\gamma\dot q$ 并假定基轨道振幅由外部维持，令 $q=e^{-\gamma t}v$，即可把 $\delta$ 换成 $\delta-\gamma^2/\omega^2$，并从无阻尼增长率减去 $\gamma$。不能将这个常振幅 Floquet 结果直接用作自然衰减的琴弦结论。

## 量级与复算

沿用 [440 Hz 钢丝示例](FLOQUET_OCTAVE.md)，若固定峰值振幅为 1.73 mm，理想无耗偏振窗口约为 $0<f_\perp-f<1.04\,\mathrm{Hz}$。窗口中点的理想增长率约 $3.27\,\mathrm{s}^{-1}$。这些是对假设的频差和固定振幅做的量级测试，并没有测得真实钢琴的频差或发生失稳。要验证，需要独立测量两个偏振的频率、阻尼、琴马耦合和激励方向，最好用双轴测振；仅凭录音的两个近峰不能区分偏振与同音多弦。

用 `scripts/floquet_octave.py` 中的 `polarization_floquet` 求完整单值矩阵，其迹在精确边界等于 $-2$，窗内小于 $-2$。
