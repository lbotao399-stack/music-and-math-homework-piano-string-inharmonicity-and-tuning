# 一维弦上的两种横向偏振

沿弦传播的空间坐标只有 $x$，但横向未知量是 $\mathbf u(x,t)=(y,z)$；纵向位移是另外的第三个分量。对理想各向同性圆丝的铰支模型，纵向准静态消元前的伸长率是 $w_x+|\mathbf u_x|^2/2$。固定两端的纵向位移后，消元给出

$$
\mu\mathbf u_{tt}+EI\mathbf u_{xxxx}-(T+\Delta T)\mathbf u_{xx}=0,
\qquad \Delta T=\frac{EA}{2L}\int_0^L|\mathbf u_x|^2\,dx.
$$

因此之前的标量结果只要求初值与载荷的横向分量都沿同一固定方向，且端点不混合偏振；这个平面由方程和唯一性保持。线性铰支圆丝的两套模态频率相同，原第一问的频率公式仍成立，每个空间模态有两个偏振。真实钢琴的琴马可以使偏振的衰减率和频率不同，也可以线性混合偏振。[Weinreich 的单弦实验说明](https://www.speech.kth.se/music/5_lectures/weinreic/motion.html)还展示了两种偏振何以影响音的衰减包络和麦克风测到的信号。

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

## 与已发表的 1:1 共振分析对照

[Tan、Touzé 和 Cotté（Vienna Talk 2015）](https://viennatalk2015.mdw.ac.at/proceedings/ViennaTalk2015_submission_58.pdf) 的 §3.2–4、式 (22)、(25) 和图 4 已给出低频偏振的有限振幅失稳及椭圆分支。按其等三次系数的特例，取椭圆分支对应的 $r=1$，将其扰动参数乘三次系数写成 $alpha$，并将其复振幅模 $a$ 换成物理峰值 $A=2a$，式 (22) 的领先阶上边界为 $omega_perp-omegasimeqalpha A^2/(4omega)$。这正是上述精确 Lamé 边界 $omega_perp^2-omega^2=alpha A^2/2$ 的小失谐极限。本说明的工作是给等系数模型做精确带边复核，并对自由衰减算有限时间增益；不主张 1:1 机制或精确带边处理在文献中首次出现。

## 量级与复算

沿用 [440 Hz 钢丝示例](FLOQUET_OCTAVE.md)，若固定峰值振幅为 1.73 mm，理想无耗偏振窗口约为 $0<f_\perp-f<1.04\,\mathrm{Hz}$。窗口中点的理想增长率约 $3.27\,\mathrm{s}^{-1}$。这些是对假设的频差和固定振幅做的量级测试，并没有测得真实钢琴的频差或发生失稳。要验证，需要独立测量两个偏振的频率、阻尼、琴马耦合和激励方向，最好用双轴测振；仅凭录音的两个近峰不能区分偏振与同音多弦。

用 `scripts/floquet_octave.py` 中的 `polarization_floquet` 求完整单值矩阵，其迹在精确边界等于 $-2$，窗内小于 $-2$。

## 自由衰减：比较有限时间增益，不沿用恒振幅指数

放开维持基轨道的外力，给两个偏振分别加 $2\gamma_p\dot p$ 和 $2\gamma_q\dot q$。数值上积分实衰减的 Duffing 基轨道及完整的正交微扰方程

$$
\ddot q+2\gamma_q\dot q+(\omega_\perp^2+\alpha p(t)^2)q=0.
$$

在 $(q,\dot q/\omega_\perp)$ 的欧氏范数中，增益是从初始时刻到 $t$ 的传播矩阵最大奇异值，即在**所有初始种子相位**上取最大，不是任意种子都会达到的放大倍数。李乌维尔公式给出独立的不变量检查 $\det M(t)=\exp(-2\gamma_q t)$。

![自由衰减中的偏振增益](../figures/polarization-ringdown.svg)

取 $f=440\,\mathrm{Hz}$、$\eta_0=0.00946248$、$\delta=\eta_0/4$（频差约 $0.5201\,\mathrm{Hz}$）、$\gamma_p=1\,\mathrm{s}^{-1}$、$\gamma_q=0.5\,\mathrm{s}^{-1}$。两秒计算中最大增益约 2.143，出现在约 0.611 s；改取 $\gamma_q=0$ 得约 3.027。积分步长比较及李乌维尔恒等式在测试中复核。图中为按周期分箱的增益范围；峰值是密集网格的数值峰值，不是区间认证。它们是设定衰减率下的模型数值，并非实琴预测。`python scripts/polarization_ringdown.py` 可复画。

另可用小失谐平均模型说明为何不能无限外推指数。令 $A(t)=A_0e^{-\gamma_pt}$、$\eta(t)=\eta_0e^{-2\gamma_pt}$，写 $q=X\cos\vartheta+Y\sin\vartheta$，其中 $\dot\vartheta=\omega(1+3\eta/8)$ 到领先阶；分别投影常驻的正弦、余弦项，得

$$
\frac{d}{dt}\begin{pmatrix}X\\Y\end{pmatrix}
=\left[-\gamma_q I+\frac\omega2
\begin{pmatrix}0&\delta-\eta/2\\-\delta&0\end{pmatrix}\right]
\begin{pmatrix}X\\Y\end{pmatrix}.
$$

矩阵对称部分的最大特征值为 $\omega\eta/8-\gamma_q$，故任意初相位的平均包络增益不超过

$$
\exp\left[\frac{\omega\eta_0}{16\gamma_p}(1-e^{-2\gamma_p t})-\gamma_q t\right]
\quad(\gamma_p>0).
$$

这是平均方程的界，不是原振动方程的严格包络误差证书。它不要求瞬时矩阵对易，也不需要每一刻都在冻结振幅的失稳窗内。

**实验区分建议。** 固定一根弦、压制同音的其它弦，用双轴弱振幅衰减先定两个本征方向、频差、衰减率及线性串扰基线。然后沿两条本征轴分别激发并扫初始振幅，检验超阈值的延迟增长是否只从较低频的初始轴显著产生。只看到近邻峰或两段声衰减，不能排除琴马线性混合或同音多弦。
