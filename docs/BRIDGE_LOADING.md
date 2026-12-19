# 从固定端到有动柔度的琴桥

## 1. 端点运动不是另一项弯曲刚度

设 $D=EI>0$，弦长 $L$、线密度 $\mu$、预张力 $T>0$。先算一个横向偏振。左端固定且可转；右端坐标 $q(t)=y(L,t)$ 也可转，但琴桥有等效质量 $M$、弹性系数 $K$ 和阻尼系数 $R$。它们是给定频段、位置与方向的模型参数，不是整块音板的结构常数。能量为
$$
\mathcal E=\tfrac12\int_0^L(\mu y_t^2+Ty_x^2+Dy_{xx}^2)\,dx
+\tfrac12M\dot q^2+\tfrac12Kq^2.
$$
弦势能变分有边界项 $[(Ty_x-Dy_{xxx})\delta y+Dy_{xx}\delta y_x]_0^L$。允许转角自由变分给出两端零弯矩；右端坐标的变分给出
$$
\mu y_{tt}=Ty_{xx}-Dy_{xxxx},\qquad
M\ddot q+R\dot q+Kq+Ty_x(L)-Dy_{xxx}(L)=0.
$$
以 $y_t$ 乘 PDE 积分，弦端功率为 $(Ty_x-Dy_{xxx})\dot q$，故总能量满足 $\dot{\mathcal E}=-R\dot q^2\le0$，也检验了剪力的符号。端点导纳的实验方法见 [Ege 与 Chaigne](https://arxiv.org/abs/1101.4511)；全面耦合模型见 [Chabassier、Chaigne 与 Joly](https://www.numdam.org/item/M2AN_2014__48_5_1241_0/)。

取 $e^{-i\omega t}$，动态刚度 $Z_b(\omega)=K-M\omega^2-iR\omega$，速度导纳为 $-i\omega/Z_b$。一个实琴有多个音板模态，可用测得的点导纳替换这个振子。横向有两个自由度；若弦的两方向体算符相同，两偏振的琴桥动态刚度可写成 $2\times2$ 矩阵，非对角项允许方向混合。本文数值限定在单方向、端转角自由。

## 2. 精确频率与弱端载荷

令 $k>0$，$\kappa^2=k^2+T/D$，$\mu\omega^2=Tk^2+Dk^4$。左端的两条条件将模态化为 $Y(x)=A\sin(kx)+B_0\sinh(\kappa x)$，右端零弯矩给出 $B_0\sinh(\kappa L)=(k^2/\kappa^2)A\sin(kL)$。代回右端的位移和剪力得到无 $\cot$ 极点的特征式：
$$
Z_b(1+k^2/\kappa^2)\sin(kL)
+D\left[\kappa^2k\cos(kL)-\frac{k^4}{\kappa}\coth(\kappa L)\sin(kL)\right]=0.
$$
本文只求无耗散实根。写 $\epsilon=T/(KL)$、$g=(f_*/f_b)^2$、$f_b=(2\pi)^{-1}\sqrt{K/M}$、$b_n=Bn^2$（$M=0$ 则 $g=0$）。固定 $n,B,g$，在 $k_n^0=n\pi/L$ 附近，将特征式除以 $K$，若 $1-g n^2(1+b_n)$ 与零保持有限距离，$\epsilon=0$ 时导数非零。隐函数定理给出
$$
\frac{\delta k_n}{k_n^0}
=-\epsilon\frac{(1+b_n)^2}{(1+2b_n)[1-g n^2(1+b_n)]}+O(\epsilon^2),\qquad
\frac{\delta f_n}{f_n^{(0)}}
=-\epsilon\frac{1+b_n}{1-g n^2(1+b_n)}+O(\epsilon^2).
$$
第二式使用 $d\ln\omega/d\ln k=(1+2b_n)/(1+b_n)$。共振上方的弦样分支可以反号；近共振时微扰式失效，不可把小分母解释为无穷大的频移。$K\to\infty$ 而 $M/K$ 固定时，离共振的弦样分支恢复固定端谱；载荷还有自身的分支，不能简单按全系统频率顺序给分音编号。

**共振内区：为何不出现发散。** 写 $\eta=(f-f_n^{(0)})/f_n^{(0)}$、$\delta=(f_b-f_n^{(0)})/f_n^{(0)}$。若 $R=0$，且 $|\delta|=O(\sqrt\epsilon)$，则特征式在 $k_n^0$ 附近有两根。利用 $Z_b/K=2(\delta-\eta)+O(\epsilon)$，以及
$kL-n\pi=n\pi(1+b_n)\eta/(1+2b_n)+O(\eta^2)$，代入精确特征式并约去非零因子：
$$
2(\delta-\eta)\eta+\epsilon(1+b_n)=O(\epsilon^{3/2}),
\qquad
\eta_\pm=\frac{\delta\pm\sqrt{\delta^2+2\epsilon(1+b_n)}}2+O(\epsilon).
$$
证明误差时，令 $\eta=\sqrt\epsilon\,u,\delta=\sqrt\epsilon\,v$；除以 $\epsilon$ 后，二次首项两个根的导数绝对值均至少 $\sqrt{8(1+b_n)}$，故 $\eta$ 的余项为 $O(\epsilon)$（有界 $v$）。这两根是弦与载荷混合的分支；裸频率调到相等时，频隙的相对尺度为 $\sqrt{2\epsilon(1+b_n)}$。这一区的频率分裂与远共振的 $O(\epsilon)$ 频移是不同的量。

## 3. 录音能分辨什么？

相对本键第一分音的音分修正为
$$
\delta a_n=-\frac{1200\epsilon}{\ln2}\left[
\frac{1+Bn^2}{1-g n^2(1+Bn^2)}-\frac{1+B}{1-g(1+B)}\right]+O(\epsilon^2).
$$
在 $Bn^2,gn^2\ll1$ 时，保留 $B,g$ 的一次项及其在一阶 $\epsilon$ 系数中的影响：
$$
a_n\simeq\frac{1200}{\ln 2}
\left[\frac{B}{2}-\epsilon(B+g)\right](n^2-1).
$$
固定端弯曲与琴桥的低阶动态修正都沿同一个 $(n^2-1)$ 方向。因此仅一条低阶斜率无法把 $D,K,M$ 分开；这并不宣称精确模型用足够多、足够好的分音也不可辨识。若要检验琴桥解释，可先测该弦端的力和速度，比较已知方向的频移、衰减和高阶残差。麦克风给出混合声压；同音多弦、两个横向偏振、音板及空间传递均可能移动谱峰最大值，不等于改变某个本征频率。

示范取 $L=0.65$ m、$T=700$ N、$f_*=220$ Hz、$B=4\times10^{-4}$、$K=5\times10^6$ N/m、$f_b=2800$ Hz。$D$ 由 $B$ 算得，$\mu$ 由 $T,L,f_*$ 定出，$M$ 由 $K,f_b$ 定出。这些值只示范尺度，不是对录音的拟合。若只留静刚度（$M=0$），$a_8$ 修正为 $-0.0094$ cent；保留 $M$ 后，完整特征根给 $-0.2672$ cent，弱载荷式给 $-0.2676$ cent。固定端的 $a_8$ 为 $21.5347$ cent。这个示范中的琴桥效应不只是一个可以重新调音吸收的常数，却仍小于实录个别峰的视窗离散度。

独立计算用 $\xi=x/L$ 上的基 $\{\xi,\sin(n\pi\xi)\}$，使 $\xi$ 的广义坐标等于 $q$。以 $\mu L$ 与 $T/L$ 分别缩放质量和刚度矩阵：
$$
\begin{aligned}
{\sf M}_{00}&=\tfrac13+M/(\mu L),&
{\sf M}_{0n}&=\frac{(-1)^{n+1}}{n\pi},&
{\sf M}_{nn}&=\tfrac12,\\
{\sf K}_{00}&=1+1/\epsilon,&
{\sf K}_{0n}&=0,&
{\sf K}_{nn}&=\tfrac12(n\pi)^2(1+Bn^2).
\end{aligned}
$$
未列出的非对角元（除对称项）为零。100 个正弦函数的广义特征值与精确根在八个弦样频率上相差不到 $10^{-7}$ Hz，这是计算的交叉检查，不是实琴测量精度。运行 **python -m scripts.bridge_loading** 重建[逐阶数据](../data/bridge-loading.csv)。

For measured driving-point constraints (not fits to the recordings in this repository), see [the external upright F3 case](CHAIGNE_F3_BRIDGE.md).
