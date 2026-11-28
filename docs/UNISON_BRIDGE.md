# 同音双弦：从边界条件到衰减与锁频

本节在[单弦模型](BRIDGE_LOADING.md)上增加一根弦。为分清同音耦合和两种横向偏振，先只取同一偏振，并假设两弦在琴桥上共享一个端点坐标。Weinreich 的[双弦对照实验](https://www.speech.kth.se/music/5_lectures/weinreic/strings.html)和[失谐分析](https://www.speech.kth.se/music/5_lectures/weinreic/mistuned.html)已阐明暗模与锁频；下面推导本项目所用刚性弦的精确特征式及其可测参数。

## 1. 不能先除以弦端位移

取时间因子 $e^{-izt}$。对第 $i$ 根弦，定义 $P_i(z),G_i(z)$，使右端位移和剪力为 $P_i A_i,G_i A_i$（即单弦特征式中分别乘和不乘 $Z_b$ 的项）。两根弦满足 $P_iA_i=q$，琴桥满足 $Z_bq+G_1A_1+G_2A_2=0$。因此
$$
\det\begin{pmatrix}P_1&0&-1\\0&P_2&-1\\G_1&G_2&Z_b\end{pmatrix}
=P_1P_2Z_b+G_1P_2+G_2P_1=0.
$$
把两根弦的能量方程和琴桥能量方程相加，端点剪力功相消，所得总功率仍为 $-R\dot q^2$；这个式子固定剪力相加的符号。当两根弦完全相同，特征式为 $P(PZ_b+2G)$，其中 $P=0$、$A_1=-A_2$ 给出精确暗模。它有非零弦位移却无琴桥运动，在当前模型中不受桥阻尼。若一上来用端点动态刚度 $G_i/P_i$ 求根，恰会漏掉这个模态。另一支 $PZ_b+2G=0$ 对应同相振动。

## 2. 同一个导纳决定分音位置和衰减

记 $\omega_i$ 为各自固定端裸频率，$k_i=n_i\pi/L_i$。刚性弦的端点动态刚度在 $\omega_i$ 的极点有留数
$$
\mathcal R_i=\frac{\omega_i(T_i+D_i k_i^2)}{L_i}.
$$
证明：$G/P$ 中含极点的一项为 $D\kappa^4k\cot(kL)/(\kappa^2+k^2)$，而 $d\omega/dk=D(\kappa^2+k^2)k/(\mu\omega)$；相乘再除以 $L$，使用 $\mu\omega^2=D\kappa^2k^2$，即得上式。把两根弦的正则部分并入 $Z_{\rm eff}$。在孤立的近同音分音对附近、且不靠近音板共振，取 $Z_{\rm eff}$ 常数。令 $\Omega_i=\omega_i-i\gamma_0$，其中 $\gamma_0$ 是共同内耗的振幅衰减率；这是对基本无弦内耗 PDE 的窄频带扩展，不把内耗误作桥损耗。保留两个极点的分子，得到
$$
(z-\Omega_1)(z-\Omega_2)+\frac{\mathcal R_1}{Z_{\rm eff}}(z-\Omega_2)
+\frac{\mathcal R_2}{Z_{\rm eff}}(z-\Omega_1)=0.
$$
它也是 $\mathrm{diag}(\Omega_1,\Omega_2)-rr^{\mathsf T}/Z_{\rm eff}$ 的特征式，$r=(\sqrt{\mathcal R_1},\sqrt{\mathcal R_2})^{\mathsf T}$。耦合来自共同边界，不另拟合一个弦间弹簧。取相同留数，以 $g=-\mathcal R/Z_{\rm eff}=J-i\Gamma$ 记各弦的对角改变量，$\Delta=(\omega_1-\omega_2)/2$，则
$$
z_\pm=\bar\omega-i\gamma_0+g\pm\sqrt{\Delta^2+g^2},\qquad
\Gamma=\frac{T+Dk^2}{L}\operatorname{Re}Y_{\rm eff},\quad
Y_{\rm eff}=-i\bar\omega/Z_{\rm eff}.
$$
最后一个等式使用共同留数在 $\bar\omega$ 的近似。耗散导纳为正给出 $\Gamma\ge0$；两模的衰减率之和为 $2(\gamma_0+\Gamma)$，只在固定载荷与冻结近似下与失谐无关。对纯阻性载荷 $J=0$，$|\Delta|<\Gamma$ 时两模频率相同，慢衰减为
$$
\gamma_{\rm slow}=\gamma_0+\Gamma-\sqrt{\Gamma^2-\Delta^2}
=\gamma_0+\frac{\Delta^2}{2\Gamma}+O(\Delta^4/\Gamma^3).
$$
超过阈值后，两模衰减相等而频率分裂。阈值是半失谐角频率，换到完整的裸频差为 $\Gamma/\pi$ Hz；不要把这条锁频条件用于反应性加载显著、不同内耗或琴桥近共振的情形。

## 3. 观测量决定看得见哪一个极点

在上述近似中，桥端信号只直接耦合到 $r^{\mathsf T}a$（$a$ 为按留数归一化的两弦振幅坐标），局部弦位移则可有暗模分量。等弦、等激励、同一桥点时，对称输入不会激发暗模；小失谐时慢模在桥端的振幅可仅为其在弦上的 $O(|\Delta/g|)$。所以“谱里只有一峰”不能证明两根弦调到同一裸频率，“局部录到更久的余音”亦不等于麦克风会测出同等增强。组内若能使用位移传感器，比较同一弦在邻弦阻尼／释放时的末段衰减，并同步测桥端；尽可能保持传感器位置和击弦条件。不能把两种准备下的衰减率之和直接对比，因为阻尼邻弦也改变载荷。本报告已有公开录音未做这个干预，不能用它对双弦耦合、两偏振分裂和声压传递作归因。

## 4. 两个横向分量不能当成两根弦

设每根弦的横向位移为 $\mathbf y_i\in\mathbb R^2$。在圆截面、预张力相同的两个方向上，弦身方程逐分量相同，$P_i,G_i$ 仍是标量。不同桥点的位移、转动或坐标投影可用实矩阵 $B_i$ 表示：$\mathbf y_i(L_i)=B_i\mathbf q$。虚功给桥端力 $B_i^{\mathsf T}G_i\mathbf A_i$，而非再乘一次 $B_i$。令 $\mathsf Z_b=\mathsf K-z^2\mathsf M-iz\mathsf R$，精确特征式应保留块矩阵
$$
\det\begin{pmatrix}
P_1 I_2&0&-B_1\\
0&P_2 I_2&-B_2\\
G_1 B_1^{\mathsf T}&G_2 B_2^{\mathsf T}&\mathsf Z_b
\end{pmatrix}=0.
$$
若 $\mathsf R$ 为半正定，能量损失率是 $-\dot{\mathbf q}^{\mathsf T}\mathsf R\dot{\mathbf q}$。等弦、同一点 $B_1=B_2=I_2$ 时，上式分解为 $P^2\det(P\mathsf Z_b+2G I_2)$：暗模在两个方向各一个；明模仍可因琴桥方向性分裂。即使没有同音的第二根弦，单弦也可能有两支不同的极点。因此要用“改变邻弦是否参与”或方向分辨的位移数据来区分两种机制，不能按麦克风上看见的峰数给它们命名。

## 5. 两个接触点分开时，暗模漏掉多少功率？

固定实频率和同一横向方向，定义接触点速度 $v=YF$。这里 $F$ 是两接触点施加到桥上的复力振幅，$Y_{ij}$ 是从 $j$ 到 $i$ 的速度导纳。被动载荷满足 $D_Y=(Y+Y^\dagger)/2\succeq0$；对 $F=a e_-$、$e_-=(1,-1)^{\mathsf T}/\sqrt2$，平均功率为
$$
\overline{\mathcal P}=\tfrac12|a|^2\operatorname{Re}Y_{--},\qquad
Y_{--}=\tfrac12(Y_{11}+Y_{22}-Y_{12}-Y_{21}).
$$
只测驱动点的 $Y_{11}$ 还不能得到这一项。若 $Y_{ij}=Y(x_i,x_j)$，且同一偏振的核 $Y(x,y)$ 在接触点附近有连续混合导数，那么两次用微积分基本定理即得
$$
2Y_{--}=\int_{x_1}^{x_2}\!\int_{x_1}^{x_2}\partial_x\partial_yY(x,y)\,dy\,dx,
\qquad
|Y_{--}|\le \tfrac12 |x_1-x_2|^2\sup|\partial_x\partial_yY|.
$$
这是对**指定的反相驱动力**的功耗上界。耦合本征模还会发生亮暗混合：互易时 $Y_{+-}=(Y_{11}-Y_{22})/2$，一般仅为一阶小量。若冻结两模模型在重合处的明、暗复极点相隔非零，且没有失谐或内耗差，向量混合也是一阶，消去明模所得暗极点位移是 $O(d^2)$（非对角项的积除以有下界的明暗间隔）。不可把这个结论用于近简并模式或未验证光滑性的点载荷模型。

更一般地，在冻结的被动模型中写 $H=\Omega-i(\gamma_0 I+D_b)$、$\Omega=\Omega^\dagger$、$D_b\succeq0$。对任一右本征对 $Hu=zu$，直接取 $u^\dagger Hu$ 的虚部，得到 $-\operatorname{Im}z=\gamma_0+(u^\dagger D_bu)/(u^\dagger u)$。所以无论模态是否正交，共同弦内耗下桥造成的衰减率差都不超过 $\lambda_{\max}(D_b)-\lambda_{\min}(D_b)$；能否在实际传感器读出两个衰减率还取决于激励和信号通道。

## 6. 数值和独立实验各能说明什么？

[可重算的双弦数值表](../data/unison-bridge.csv)以 $L=0.65$ m、$T=700$ N 及固定端约 $220$ Hz 的弦为例。改变两弦线密度，令固定端频差从 $0$ 扫到 $1.6$ Hz。取 $R=500$ kg/s、$M=0.02$ kg，令 $K=M(2\pi f_0)^2$，所以载荷在中心频率处为纯阻性。弯曲刚度、阻尼和琴桥参数均未用实琴拟合。完整的复极点由第 1 节的未约分行列式求出；另用每弦 30 个正弦函数与共同端点坐标的 Rayleigh–Ritz 模型，独立建立质量、刚度、阻尼矩阵并线性化二次本征问题。81 个失谐点的两条极点上，两方法最大偏差 $8.92\times10^{-7}$ rad/s；精确等弦时暗极点仍在实轴。近似锁频阈值 $0.686$ Hz；完整模型在中心外并非严格纯阻性，图中接近重合并不证明完整模型精确锁频。

![双弦的极点频差和振幅衰减率。模型比较，非实琴录音。](../figures/unison-bridge.svg)

独立实验可见 [Ege 与 Chaigne 图 6 下表及图 7](https://arxiv.org/pdf/1101.4511#page=7)：同一根弦耦合薄钢梁后，第一分音由 810 变为 807 Hz，振幅衰减率由 0.43 增为 3.36 s⁻¹；他们的频移／衰减反演与直接测得的加载导纳在该装置约 7 kHz 以下相符。这是单弦钢梁对照，支持同时看实部与虚部，不是双弦锁频的实测，也不是本报告 Iowa 或 MAPS 琴的标定。第四分音衰减率反而由 1.12 降到 1.06 s⁻¹；不据此断言加载为主动，也不宣称换边界前后每一条模态都必然更快衰减。
