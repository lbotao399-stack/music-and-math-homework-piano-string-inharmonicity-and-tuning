# 备查：同时起振，是否意味着同时听到两个基频？

[起振计算](BOW_ONSET.md) 的共起振点有两对不同频率的简单虚根。它不决定随后的振幅。以下在同一二模态弦上只改局部非线性，先构造两个可能的结局，再检验这个结论对摩擦曲线形状有多敏感。所有结果均为合成模型；没有琴弓数据，也不模拟粘着或 Helmholtz 运动。

## 从弓点导纳得到振幅方程

设临界增益 \(g_0=4/125\)，把质量归一化后的弓点力写成
\[
F(v)=(g_0+\varepsilon)v+\beta v^2-\kappa v^3,\qquad \kappa>0.
\]
在 \(g_0\) 的线性系统上，叠加弓点力到局部速度 \(v\) 的传递函数为 \(H(s)=Y(s)/(1-g_0Y(s))\)。取 \(s_j=i\Omega_j\)，把两个模态都归一化到单位弓点速度。共振输入的投影系数就是留数
\[
r_j=\operatorname{Res}_{s=s_j}H(s)=-\frac1{g_0^2Y'(s_j)}.
\]
它也是 \(\partial_g s_j\)，从而给出超临界线性增长率 \(\varepsilon\operatorname{Re}r_j\)。本例 \(\Omega=(1.000088,2.099815)\)，留数实部约为 \(0.31255,0.46870\)，均为正。

在二、三阶无额外共振的条件下，取 \(v_1=\sum_j(z_j+\bar z_j)\)，各 \(z_j\) 带自身首阶振荡相位。二次力的速度响应 \(v_2=\beta H[v_1^2]\) 只用组合频率；\(H(0)=0\)。将 \(2\beta v_1v_2-\kappa v_1^3\) 中的基频项投回对应模态，得到 \(z_j|z_j|^2,z_j|z_k|^2\) 的系数
\[
c_{jj}=r_j[-3\kappa+2\beta^2H(2i\Omega_j)],\qquad
c_{jk}=r_j[-6\kappa+4\beta^2\{H(i(\Omega_j+\Omega_k))+H(i(\Omega_j-\Omega_k))\}].
\]
不把 \(i(\Omega_j-\Omega_k)\) 取成绝对值：在这里虚部也会通过复留数影响实部。这个标量导纳形式是标准 [双 Hopf 正规形](https://www.scholarpedia.org/article/Hopf-Hopf_bifurcation) 的对应计算；一般正规化推导见 [Kuznetsov 1999](https://doi.org/10.1137/S0036142998335005)。这里仅对指定弦和非线性求系数。

记 \(u_j=|z_j|^2,\ \rho_j=\operatorname{Re}r_j,\ S_{jk}=-\operatorname{Re}c_{jk}/\rho_j\)，则首个非线性阶给出
\[
\dot u_j=2\rho_j u_j\left(\varepsilon-\sum_k S_{jk}u_k\right).
\]
若 \(S_{jj}>0\)，第 \(j\) 个单频分支有 \(u_j=\varepsilon/S_{jj}\)，另一模态的线性振幅增长率除以 \(\rho_k\varepsilon\) 是 \(1-S_{kj}/S_{jj}\)。非零符号判断的是足够靠近起振处的横向稳定性，不适用于任意有限增益。

## 同一条被动谱，两个不同的非线性结论

取 \(\kappa=1\)。

- **奇次力 \(\beta=0\)**：自饱和为 3，交叉饱和为 6。两个单频分支的横向裕量都是 \(-1\)；混合分支 \(u_1=u_2=\varepsilon/9\) 的振幅平衡是鞍点。起振同时不妨碍两个单频吸引态共存。
- **保留曲率 \(\beta=5.3\)**：线性系统及其起振点不变。两项自饱和仍为正（约 \(0.250,3.799\)），但高频分支对低频扰动的裕量从 \(-1\) 变成 \(+0.0517\)，低频分支仍横向稳定。对应翻转发生于 \(|\beta|/\sqrt{\kappa}\simeq5.13453\)，早于低频自饱和失去正号的 \(5.53554\)。这不是全局吸引域结论；它说明只知摩擦斜率，无法推出起振后的双稳态。

对奇次力，还独立积分了原四维实方程，\(\varepsilon=0.0015,\ \kappa=1\)，初速度均为零。初位移 \((0.020,0.002)\) 和 \((0.002,0.020)\) 分别使第二坐标占末段平均被动能量约 \(0.014\%\) 和 \(99.986\%\)。固定弓点与增益，三种步长 \(0.07,0.035,0.0175\) 的同一结果差不超过 \(1.5\times 10^{-8}\)（按比例而非百分数）。这衡量坐标能量，不是录音的频谱功率。非零 \(\beta\) 的例子只报告局部正规形，不把它包装成同样的有限增益积分。

复算：

    python -m scripts.bow_saturation
    python -m unittest discover -s tests -p test_bow_saturation.py
    c++ -O3 -std=c++17 scripts/bow_saturation_time.cpp -o /tmp/bow-time
    /tmp/bow-time
