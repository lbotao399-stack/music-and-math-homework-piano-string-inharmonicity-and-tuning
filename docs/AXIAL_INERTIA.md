# 何时能忽略轴向惯性？

横向位移 $\mathbf u=(y,z)$ 有两个分量，纵向位移 $w$ 另算。取线密度 $\mu=\rho A$、$c_L^2=E/\rho$、$\phi=|\mathbf u_x|^2/2$、总附加应变 $S=w_x+\phi$。在固定轴向端点与横向铰支下，小斜率模型为

$$
\mu w_{tt}=EA\,S_x,\qquad
\mu\mathbf u_{tt}+EI\mathbf u_{xxxx}-T\mathbf u_{xx}
= EA\,\partial_x(S\mathbf u_x).
$$

这与 [Bank–Sujbert, JASA 117 (2005), §II 和附录](https://dsp.mit.bme.hu/userfiles/publikaciok/bank_jasa05.pdf) 的轴向强迫、和频差频与均匀张力近似直接对应。保留轴向惯性不等于更换原来的线性刚弦谱；它改动的是非线性耦合。固定轴向端点给出精确平均 $\bar S=\bar\phi$，不要求准静态。忽略惯性才进一步给出 $S=\bar S$，这就是 [非局部横向 PDE](NONLINEAR_PDE.md)。

## 精确强迫传递函数

令 $k_j=j\pi/L$、$\Omega_j=c_L k_j$。$w$ 的正弦系数为 $b_j$，$\phi$ 的非零余弦系数为 $\phi_j=2\int_0^L\phi\cos(k_jx)\,dx/L$。于是

$$
\ddot b_j+\Omega_j^2 b_j=-c_L^2 k_j\phi_j,\qquad
S_j=k_j b_j+\phi_j,\qquad \ddot S_j+\Omega_j^2 S_j=\ddot\phi_j.
$$

频率 $\nu$ 的无耗**非共振强迫分量**满足

$$
\boxed{H_j(\nu)=S_j/\phi_j=-\nu^2/(\Omega_j^2-\nu^2).}
$$

若选无自由轴向分量的周期解，而且 $\phi_j$ 的频谱都满足 $|\nu|\le\sigma\Omega_j$、$\sigma<1$，则 Parseval 给出 $\|S_j\|_2\le\sigma^2(1-\sigma^2)^{-1}\|\phi_j\|_2$，范数取一个共同时间周期。任意初值须另外加上由两项初值差确定的 $\cos\Omega_j t,\sin\Omega_j t$ 齐次项。弦被突然放开而未预置轴向位移时，这一项未必小。共振分母为零时，不能用公式声称有限稳态振幅；应处理有限驱动时间、阻尼与反馈。

## 单一基模：变调仍小，却能产生第三空间模态

规定领先阶横向基模 $\mathbf u=(Q\sin kx,0)$，$Q=a\cos\omega t$，$k=\pi/L$，并选无自由轴向分量。令 $r=(\omega/(c_L k))^2$，则

$$
\bar S=k^2Q^2/4,\qquad
S_2=-(k^2a^2/8)\frac{r}{1-r}\cos 2\omega t.
$$

把 $S_2Qk\cos(2kx)\cos(kx)$ 写成空间一、三次谐波，再代回横向方程：第一个空间模态增加回复项 $(c_L^2k^2/2)S_2Q$；第三个空间模态强迫为 $-(3c_L^2k^2/2)S_2Q$。后者在 $q_3=\dot q_3=0$ 时依然能给非零加速度，故准静态模型中「未激发模态始终为零」的性质不延伸到含轴向惯性的模型。反射对称的基频激发和相容的轴向初值仍排除偶数横向空间模态。这里的第三**空间模态**不等于第三**时间谐波**，其驱动同时含 $\omega$ 与 $3\omega$。

令 $\eta=c_L^2 k^4a^2/(4\omega^2)$。投影到基频，$Q^3$ 在 $\omega$ 的系数为 $3a^3/4$，而 $Q\cos2\omega t$ 在 $\omega$ 的系数为 $a/2$。因此相对于原准静态结果，领先阶频率变化为

$$
\Delta\omega/\omega=-\frac{\eta}{16}\frac{r}{1-r}.
$$

对 [440 Hz 示例](FLOQUET_OCTAVE.md) 中的钢丝、峰值 1.73 mm：轴向基频为 6.309 kHz，张力均匀项的时间二次谐波为 3.625 N，非均匀项同频振幅为 0.0177 N。领先阶基频改变量约 −0.0050 cent。固定相位的示例初态给第三空间模态约 $0.460\,\mathrm{m/s^2}$ 的初始加速度，脚本用空间积分独立核查投影；这不是可闻度预测。尽管变调很小，**只算基频的变化**就已经达到先前 2:1 窗口 detuning 宽度的量级，故不能把约 3 μm 的准静态窗口视为实琴的稳健预测。判定新窗口需要对含轴向惯性的周期轨道作耦合稳定性分析。

## 多模态敲击：不能把基模误差当成全频带误差

两横向模态 $n,m$ 的交叉斜率积驱动轴向空间指标 $n+m,|n-m|$，在时间频域给和频和差频。若它们的偏振正交，平方范数中的这个交叉项为零。仍用同一 440 Hz 钢丝，$6+7$ 与 $7+8$ 的和频分别约 5814 Hz、6745 Hz；同偏振时均可驱动轴向空间基模，$|H_1|$ 分别约 5.63、8.00。增益还必须乘上实际的横向模态振幅乘积，不能单凭传递倍率断言可闻，也不能把这根钢丝的数字套给[另一根钢丝的敲击模拟](NONLINEAR_MODEL.md)。

复算：`python -m scripts.axial_inertia`。
