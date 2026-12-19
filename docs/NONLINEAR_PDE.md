# 振幅依赖的非线性刚性弦：方程、精确周期与截断证书

这是课程作业的研究扩展。目标不是把振幅依赖的音高漂移与线性的刚度非谐性合成一个拟合常数，而是先把两者分离。以下定理只针对无外力、无耗散、均匀铰支弦的准静态纵向约化。

## 1. 从局域应变到非局域张力

令 $L,\mu,T_0,D,E,A$ 分别表示发声长度、线密度、预张力、抗弯刚度、杨氏模量与截面积；取 $D,T_0,\mu,EA>0$。横向位移为 $y(x,t)$，纵向位移为 $\xi(x,t)$。在 $|y_x|\ll1$、$\xi_x=O(y_x^2)$ 的小斜率展开中，增量伸长为
$$
\varepsilon=\xi_x+\tfrac12 y_x^2 .
$$
保留横向二次弹性能与伸长四次能，取
$$
V[y,\xi]=\tfrac12\int_0^L(Dy_{xx}^2+T_0 y_x^2)\,dx
+\tfrac{EA}{2}\int_0^L \varepsilon^2\,dx .
$$
这是选定的低阶模型，不是所有同阶几何修正的完整展开；例如舍弃了系数带有小预应变 $T_0/(EA)$ 的预应力四次项，也不模拟非线性曲率的修正。固定纵向端点 $\xi(0)=\xi(L)=0$，**另**假定纵向加速度可忽略，即对固定 $y$ 瞬时最小化伸长能。此时
$$
\int_0^L\varepsilon\,dx=\tfrac12\int_0^L y_x^2\,dx,\qquad
\varepsilon(x,t)=\tfrac1{2L}\int_0^L y_x^2\,dx
$$
是 Cauchy–Schwarz 等号条件，也满足 $\partial_x(EA\varepsilon)=0$。故有效势能与方程为
$$
V_{\rm red}[y]=\tfrac12\int_0^L(D y_{xx}^2+T_0y_x^2)\,dx+
\tfrac{EA}{8L}\left(\int_0^L y_x^2\,dx\right)^2,
$$
$$
\mu y_{tt}+D y_{xxxx}-
\left(T_0+\tfrac{EA}{2L}\int_0^L y_x^2\,dx\right)y_{xx}=0,\qquad
y=y_{xx}=0\quad(x=0,L).
$$
铰支的条件由固定端位移、自由端转角得来。$EA/(2L)\int y_x^2 dx$ 的单位是力，且恒非负。纵向惯性不可忽略时，$\partial_x(EA\varepsilon)$ 可非零；因此这个约化排除了自由纵波、纵向共振和带空间结构的张力波。实琴的第二横向极化、琴桥与复弦耦合也未纳入。关于真实钢琴中纵向振动及其简化条件，参见 [Bank–Sujbert, JASA 117, 2268–2278 (2005), §II 与附录](https://home.mit.bme.hu/~bank/publist/jasa05.pdf)；铰支梁的轴力伸长模型已有 [Woinowsky-Krieger (1950)](https://doi.org/10.1115/1.4010053) 的经典先例。

## 2. 全局解与可检查的 Galerkin 误差

记 $H=L^2(0,L)$、$K=-\partial_x^2$ 为正的 Dirichlet Laplacian，$V=\mathcal D(K)=H^2\cap H^1_0$，$W=\mathcal D(K^{1/2})=H^1_0$。定义
$$
\mathcal L=\tfrac{D}{\mu}K^2+\tfrac{T_0}{\mu}K,\qquad
g(y)=-\tfrac{EA}{2\mu L}\|K^{1/2}y\|_H^2 Ky.
$$
以 $\|(y,v)\|_{\mathcal H}^2=\|\mathcal L^{1/2}y\|_H^2+\|v\|_H^2$ 为 $\mathcal H=V\times H$ 的范数。正弯刚度使这个问题在能量空间是半线性的：$g:V\to H$ 局部 Lipschitz。具体地令 $c=EA/(2\mu L)$、$k_1=\pi/L$，并记 $a=\sqrt{\mu/D}$、$b=a/k_1$；则
$$
\|Ky\|\le a\|\mathcal L^{1/2}y\|,\qquad
\|K^{1/2}y\|\le b\|\mathcal L^{1/2}y\|.
$$
所以在两个位置分量的 $\|\mathcal L^{1/2}\cdot\|$ 都不超过 $M$ 时，
$$
\|g(y)-g(z)\|\le C_M\|\mathcal L^{1/2}(y-z)\|,
\qquad C_M=3cab^2M^2 .
$$
第一项来自 $g(y)-g(z)$ 中 $K(y-z)$，另两项来自平方范数之差。无量纲指数 $C_M t$ 依赖所选物理范数和单位。

**定理。** 每组 $(y_0,v_0)\in V\times H$ 都有唯一全局能量解，属于 $C(\mathbb R;V)\cap C^1(\mathbb R;H)$，并守恒物理能量
$$
\mathcal E=\tfrac{\mu}{2}\|y_t\|_H^2+V_{\rm red}[y].
$$
若数据进一步属于 $\mathcal D(K^2)\times\mathcal D(K)$，解在每个有限时间区间中保持该正则性，且 $y_{tt}\in C(H)$。对一阶状态 $U=(y,y_t)$，令 $P_N$ 为前 $N$ 个正弦模态的两分量投影；令 $U_N$ 从 $P_N U(0)$ 出发，在相同方程中截断到该子空间。则对 $t\ge0$，
$$
\|U(t)-U_N(t)\|_{\mathcal H}
\le e^{C_M t}\|(1-P_N)U(0)\|_{\mathcal H},
\qquad M=\sqrt{2\mathcal E(0)/\mu}.
$$
特别地，对强解数据，右边可进一步由
$$
\frac{e^{C_M t}}{((N+1)\pi/L)^2}
\left(\|\mathcal L^{1/2}Ky_0\|_H^2+\|Kv_0\|_H^2\right)^{1/2}
$$
控制。这是直接由初态检测截断误差的验收式，不是实琴模型总误差；短时间使用较合理，指数界不主张渐近最优。

**证明。** 线性波群由各频率 $\sqrt{\lambda(\mathcal L)}$ 的旋转组成，在 $\mathcal H$ 等距；结合 $g$ 的局部 Lipschitz 界，由 Duhamel 公式和压缩映射得能量局部解与延拓准则。$g$ 在任意截断子空间中取值仍在该子空间；有限维解乘以 $y_t$ 即守恒能量，并且 $\mathcal E(P_N U(0))\le\mathcal E(U(0))$（每项均是模态平方和或其平方的正组合）。因此任意两个有限维解的 Duhamel 差在共同能量球内受 Grönwall 控制；初态投影的尾项趋零，故在任意固定时间窗能量范数一致收敛，连续性把完整能量守恒传给极限。唯一性由同一 Lipschitz 界得出。对强数据，在图范数里重复局部论证：$Kg(y)=-c\|K^{1/2}y\|^2 K^2y$，其图范数强度由已有的能量界乘以高阶范数控制；再用 Grönwall 延拓。最后直接比较 $U$ 与 $U_N$，二者满足同一完整积分方程，得到所述截断估计及对 $K$ 的尾部估计。证毕。

这还给出一个模型鉴别：如果某个正弦模态的初始位移和速度均为零，该模态始终不出现。公共张力能调制已存在的模态，但本模型不会从严格零初态凭空产生另一个横向空间本征模态。若实验观测到这类生成（排除测量噪声、输入谱及双弦等），不能靠增加 Galerkin 截断阶数修复。

## 3. 精确单模态周期与非渐近界

采用物理峰值归一化 $y=q(t)\sin(k_nx)$、$k_n=n\pi/L$。这是精确不变子空间；其动力学不是线性扫频近似，而是硬化 Duffing 振子：
$$
q''+\omega_n^2 q+\beta_n q^3=0,\qquad
\omega_n^2=\frac{T_0 k_n^2+Dk_n^4}{\mu},\quad
\beta_n=\frac{EA k_n^4}{4\mu}.
$$
取 $q(0)=a_0>0$、$q'(0)=0$，定义无量纲强度 $r=\beta_n a_0^2/\omega_n^2$。由一维守恒能量，代入 $q=a_0\sin\theta$：
$$
P(r)=\frac4{\omega_n}\int_0^{\pi/2}
\frac{d\theta}{\sqrt{1+\tfrac r2(1+\sin^2\theta)}} .
$$
于是 $\Omega_n(r)=2\pi/P(r)$ 随 $r$ 严格增大（积分核逐点严格减小）。用单调性给下界，再对凸函数 $s\mapsto (1+s)^{-1/2}$ 用 Jensen 不等式给上界：
$$
\sqrt{1+r/2}\ \le\ \frac{\Omega_n(r)}{\omega_n}\ \le\ \sqrt{1+3r/4}.
$$
小振幅系数由对积分核逐项求导并用 $\mathbb E(\sin^2\theta)=1/2$、$\mathbb E(\sin^4\theta)=3/8$ 获得：
$$
\frac{P(r)}{P(0)}=1-\tfrac38r+\tfrac{57}{256}r^2+O(r^3),\qquad
\frac{\Omega_n(r)}{\omega_n}=1+\tfrac38r-\tfrac{21}{256}r^2+O(r^3).
$$
对任意 $r\ge0$，Taylor 定理还给直接的积分证书
$$
-\tfrac5{16} r^3
\le \frac{P(r)}{P(0)}-\left(1-\tfrac38 r+\tfrac{57}{256} r^2\right)
\le 0,
$$
因为 $\big|(d^3/ds^3)(1+s)^{-1/2}\big|\le15/8$，且 $0\le(1+\sin^2\theta)/2\le1$。同一数学界转成音分：
$$
600\log_2(1+r/2)\le 1200\log_2(\Omega_n/\omega_n)\le
600\log_2(1+3r/4).
$$

**怎样做一次可证伪的实验。** 对同一个可辨认、近似单模态的振动，以多个已校准峰值 $a_0$ 记录短窗音高；弱振幅截距是刚度模型的 $\omega_n$，初始音分变化应随 $a_0^2$ 线性，其系数为 $450\beta_n/(\omega_n^2\ln 2)$。衰减数据的短窗应用还需振幅变化慢于窗内周期且频率分辨率足够。普通槌击激发多模态时，不宜把单模态公式逐泛音套用；也不能把同一空间模态的 $q(t)$ 的时间高次谐波和不同空间模态的 $\omega_m$ 混为一谈。

**结果归属。** Kirchhoff 型公共张力与 Duffing 周期降阶是已知结构，不宣称首创；这里的交付是针对同一作业模型推导并给出可复核的频率区间、周期余项和初态截断证书。以上均是选定模型的结论，并非全耦合钢琴弦的定理。
