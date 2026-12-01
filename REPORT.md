---
title: "为什么钢琴的八度不能只调成 2∶1"
subtitle: "刚性弦的泛音、拍频与调律折衷"
author: "《音乐与数学》研究报告 · 第 1 题 · 组内审阅稿"
lang: zh-CN
---

## 摘要

先听 A3 与 A4。如果 A3 的第一分音是 220 Hz、非谐性系数为 $B=4.0\times10^{-4}$，把 A4 调到 440 Hz，A3 的第二分音仍会和它约每四秒拍一次。把 A4 调高到 440.264 Hz 可以消去这一组拍；换听 A3 的第四分音与 A4 的第二分音，会发现另一组分音开始拍振。我们从受拉 Euler–Bernoulli 弦的能量推出分音频率，证明不同无拍条件形成的环可以给出一个不可消除的残差下界，再问：固定 A4 后，不论怎么调，最坏的一组拍至少有多快？用合成整琴比较两种优化目标，用公开录音检验频率模型。最后比较击、拨、拉三种激励：击、拨选择各自由模态的振幅；持续弓擦还可能把实际振动锁到一个共同周期。

**组员分工（提交前填写）：** 按实际完成情况记录每位组员的姓名、工作与复核范围。

## 1　刚性弦为什么把高阶分音抬高？

设均匀弦长 $L$，预张力 $T$，线密度 $\mu$，抗弯刚度 $D=EI$。$y(x,t)$ 是沿一个固定横向偏振的位移；理想圆弦的另一个偏振在线性模型下满足同一方程。小斜率下，弧长增加给出张力势能，曲率给出弯曲势能：
$$
K=\frac12\int_0^L\mu y_t^2\,dx,\qquad
V=\frac12\int_0^L(Ty_x^2+Dy_{xx}^2)\,dx.
$$
对 $V$ 分部积分，体项为 $-Ty_{xx}+Dy_{xxxx}$。固定端点位置使 $\delta y=0$，但铰支不限制转角，故边界项 $[Dy_{xx}\delta y_x]_0^L$ 要求 $y_{xx}=0$。于是
$$
\mu y_{tt}=Ty_{xx}-Dy_{xxxx},\qquad y=y_{xx}=0\quad(x=0,L).
$$
这给出题面的 $c^2=T/\mu$、$\kappa^2=D/\mu$。正弦基 $\sin(n\pi x/L)$ 同时满足两对边界条件且完备。令 $k_n=n\pi/L$，代入有 $\mu\omega_n^2=Tk_n^2+Dk_n^4$。记去掉弯曲后的理想基频为 $f_*=\sqrt{T/\mu}/(2L)$，则
$$
f_n=nf_*\sqrt{1+Bn^2},\qquad
B=\frac{\pi^2EI}{TL^2},\qquad
\frac{f_n}{nf_1}=\sqrt{\frac{1+Bn^2}{1+B}}.\tag{1}
$$
最后一个式子用的 $f_1=f_*\sqrt{1+B}$ 才是实际第一分音。弯曲项增长为 $k^4$，比张力项的 $k^2$ 快，因此短波受影响更强。刚性钢琴弦的经典理论与测量见 [1]。

<div class="pagebreak"></div>

### 1.1　直径、张力和边界条件

实心圆截面有 $I=\pi d^4/64$，所以 $B=\pi^3Ed^4/(64TL^2)$。在其他参数固定时，直径翻倍使 $B$ 乘 16；若固定的是应力 $T/(\pi d^2/4)$，则只乘 4。沿键盘改变音高时，$L,d,T$ 通常一同变化；绕弦需按弦芯与绕丝的构造另算。固支端要求 $y=y_x=0$，需重求模态。用端点转动弹簧连接铰支与固支时，Rayleigh 商给出各阶频移；分音比的变化取决于该阶与基频的相对频移之差。

用音分表示离开整数谐波的程度：
$$
a_n(B)=1200\log_2\frac{f_n}{nf_1}
=600\log_2\frac{1+Bn^2}{1+B}.
$$
在 $Bn^2\ll1$ 时，$a_n\simeq 600B(n^2-1)/\ln 2$；下文数值均用精确式。把式 (1) 改写成 $(f_n/n)^2=f_*^2+(Bf_*^2)n^2$，还给出一种检验：如果峰的分音编号正确，这些点应近似落在同一直线上。直线的截距给出 $f_*^2=T/(4\mu L^2)$，斜率与截距之比给出 $B=\pi^2EI/(TL^2)$。

### 1.2　琴桥会动：从端点做功推到可测频移

式 (1) 是两端坐标不动的基线。让右端 $q(t)=y(L,t)$ 可动但仍可转，并用局部振子 $M,K_b,R_b$ 描述琴桥在一个横向方向的质量、回复力和阻尼。弦的变分端项是 $[(Ty_x-Dy_{xxx})\delta y+Dy_{xx}\delta y_x]_0^L$，因此右端的平衡和总能量式为
$$
M\ddot q+R_b\dot q+K_bq=-(Ty_x-Dy_{xxx})\big|_{L},\qquad
\frac{d\mathcal E}{dt}=-R_b\dot q^{\,2}.
$$
$\mathcal E$ 含弦能和琴桥的动、势能。两端仍为零弯矩。取 $e^{-i\omega t}$，右端的动态刚度为 $Z_b=K_b-M\omega^2-iR_b\omega$。端点导纳 $-i\omega/Z_b$ 可在接弦处独立测量 [10]。

**从边界到频率。** 色散式的两种波数为 $k$ 和 $i\kappa$，其中 $\kappa^2=k^2+T/D$。满足左端条件的模态是 $A\sin(kx)+C\sinh(\kappa x)$。用右端零弯矩消去 $C$，再代入右端剪力，得到
$$
Z_b(1+k^2/\kappa^2)\sin(kL)
+D\!\left[\kappa^2k\cos(kL)-\frac{k^4}{\kappa}\coth(\kappa L)\sin(kL)\right]=0 .
$$
取无耗散、离开琴桥共振的弦样分支，围绕 $k_n=n\pi/L$ 展开。令 $b_n=Bn^2$、$\epsilon=T/(K_bL)$、$g=(f_*/f_b)^2$，$f_b=\sqrt{K_b/M}/(2\pi)$，得
$$
\frac{\delta f_n}{f_n^{(0)}}=-\epsilon\,\frac{1+b_n}{1-g n^2(1+b_n)}
    +O(\epsilon^2).
$$
这里 $f_n^{(0)}$ 是式 (1) 的固定端频率。若 $Bn^2,gn^2\ll1$，减去基频的共同变化后，$a_n$ 的低阶斜率测得弦与琴桥的组合 $B/2-\epsilon(B+g)$，比例因子为 $1200/\ln 2$。共振区改解完整方程；在 $f_b=f_n^{(0)}$ 处，弦与琴桥的振动混合，两根的间距为 $f_n^{(0)}\sqrt{2\epsilon(1+b_n)}+O(\epsilon f_n^{(0)})$。

**给定参数的算例。** 取 $f_*=220$ Hz、$B=0.0004$、$L=0.65$ m、$T=700$ N、$K_b=5\times10^6$ N/m 与 $f_b=2800$ Hz。固定端的 $a_8$ 为 21.53 cent。改用动态琴桥，完整方程给出修正 $-0.267$ cent；保留同一刚度、改用无质量弹簧时，修正为 $-0.0094$ cent。[推导与独立 Ritz 核算](docs/BRIDGE_LOADING.md)。

<div class="pagebreak"></div>


### 1.3　同音弦为何会改变余音？

一个琴键常击中两根或三根弦。以同一偏振的两根弦为例，把上一节的端点位移与剪力记成 $P_i A_i$ 和 $G_i A_i$。两端共享 $q$，所以 $P_i A_i=q$，且 $Z_b q+G_1 A_1+G_2 A_2=0$。消元时保留未约分的行列式：
$$
P_1P_2 Z_b+G_1P_2+G_2P_1=0.
$$
两根弦完全相同时，该式成为 $P(PZ_b+2G)=0$。$P=0$ 的一支由两根弦反相振动组成：剪力抵消，琴桥不动；只测琴桥的传感器看不到它。把方程先除以 $P_1P_2$ 就会漏掉这一支。Weinreich 曾用同一根弦的局部位移，对比邻弦被制音与释放，测得释放后出现慢衰减 [11]。

在两根裸频率接近且不靠近琴桥共振时，设 $\Delta$ 为裸角频差的一半；对纯阻性载荷和近似相同的弦端留数，令 $\Gamma$ 为一根弦对该负载的一阶振幅衰减率。两根弦自由振动的复频率近似为
$$
z_\pm=\bar\omega-i(\gamma_0+\Gamma)\pm\sqrt{\Delta^2-\Gamma^2},
\qquad
\Gamma=\frac{T+Dk^2}{L}\operatorname{Re}Y_{\rm eff} .
$$
$\gamma_0$ 是共同弦内耗，$Y_{\rm eff}$ 是吸收了弦端正则响应的点速度导纳。$|\Delta|<\Gamma$ 时，两频率相同，但衰减率不同；慢支的额外衰减从 $\Delta^2/(2\Gamma)$ 起。这是同一琴键内两根弦的耦合锁频。

![双弦数值对照。横轴为两根弦的固定端频率差；实线解完整边界方程，虚线取窄频带近似。](figures/unison-bridge.svg){width=88%}

图中扫过 81 个裸频差。另用每弦 30 个正弦函数独立组装质量、刚度和阻尼矩阵；两种数值法所得复角频率最多相差 $8.92\times10^{-7}$ rad/s。

**录音能识别哪一个模态？** 单弦有两个横向偏振，两者也可能因琴桥阻抗不同而分裂。Weinreich 图 3、4 用邻弦制音作对照，探头始终测同一根弦。这样的对照给出了区分两种分裂机制的线索。设等间距采到的复包络为 $s_n=c_1z_1^n+c_2z_2^n$，直接相乘可得
$$
 s_ns_{n+2}-s_{n+1}^2
 =c_1c_2(z_1z_2)^n(z_1-z_2)^2 .
$$
因此一个模态即使存在，若传感器对它的留数为零，也完全读不到；两根靠近时，单路判据的信号对根距二次变小。两个方向独立观测时，相应的双路行列式可对根距一次变小，前提是两方向的模态留数不平行。[有限干预推导](docs/OBSERVABILITY.md)表明，若两坐标模型成立，三次不同方向的已知阻尼和完整极点就能重建质量、阻尼与刚度；两个方向的测量可以留下镜像歧义。§2.3 用现有录音检验另一件事：双极点模型能否预测较晚的复包络。

<div class="pagebreak"></div>

## 2　为什么调律师要拉伸八度？

两条邻近频率的叠加可写成一个高频振荡乘一个慢包络。耳朵每秒听到的响度起伏次数是两频率之差的绝对值。对低键 $i$ 的第 $p$ 分音和高键 $j$ 的第 $q$ 分音，无拍条件为 $f_{i,p}=f_{j,q}$；由式 (1) 得
$$
\frac{F_j}{F_i}=\frac pq\,2^{[a_p(B_i)-a_q(B_j)]/1200},\tag{2}
$$
其中 $F_i$ 是键 $i$ 的第一分音。以 $F_i=220$ Hz、$B_i=B_j=0.0004$ 为例：

| 比较的分音（低音∶高音） | 相对严格八度的无拍伸展 | 听觉含义 |
|:---|---:|:---|
| 2∶1 | 1.038 cent | 严格 440 Hz 留下 0.264 Hz 的拍 |
| 4∶2 | 4.138 cent | 消掉这一组拍会重新引入 2∶1 的拍 |

**可听对照。** 分别合成两条待比较的纯音，保持同样的包络和振幅。严格八度的 2∶1 比较约每 3.79 s 拍一次；消去这组拍后，4∶2 比较出现约 1.58 Hz 的拍。再把 4∶2 调准，2∶1 又有约 0.79 Hz 的拍。每段 14 s，由 `python -m scripts.octave_listening` 生成。三段都用同类纯音，把听辨集中到起伏速度上；组内可独立记录后再核对。

两根弦的刚度不同时，4∶2 不一定比 2∶1 要求更宽的八度。式 (2) 给出的 $2k\!:\!k$ 无拍目标 $d_k$，随 $k^2$ 的变化只取决于比值 $(1+4k^2 B_i)/(1+k^2 B_j)$；它对 $k^2$ 的导数与 $4B_i-B_j$ 同号。若 $B_j=4B_i$，所有这类分音可在同一个伸展量上同时无拍；若 $B_j>4B_i$，目标次序反过来。两琴键的 $B$ 必须分别估计。

沿一条以中音为锚的 2∶1 无拍八度链，每上一层加一个正的 $a_2(B_i)$，每下一层减一个。但只用八度会留下 12 条独立的音级链。Rigaud 等 [2, §II B.3–4] 先沿 A 音链递推，再插值到全琴；其非整数分音阶 $\rho$ 是表征折衷的拟合参数。我们想保留真正发声的整数分音，看看不用插值先验能把哪些冲突定位出来。

从律制问题 [14] 回到实琴，Giordano [3, §§II–IV] 用实琴分音的频率和强度估计感觉不协和度，所得调律曲线与该琴实测伸展相符。低音有多组强分音参与，高音常由少数峰主导。Jaatinen 与 Pätynen [8, §V] 则改变合成音的非谐性，分别测逐键调律和先后听出的八度；谐波化后，后一任务仍可出现伸展。因此我们把同时发声的拍、琴的实际调律和先后听出的八度分开比较。

**琴桥会如何改动调律？** 用可动端的谱，只需把每键的 $a_n$ 换成 $a_n+\delta a_n$。例如，4∶2 与 2∶1 的目标差将多出
$$
\delta(a_{i,4}-a_{i,2})-\delta a_{j,2}.
$$
两种比较共用同一个第一分音比，该项在差式中抵消。剩下的是两键各自的分音谱形；采用可动端模型时，两键各用自己的琴桥参数。录音检验从固定端近似开始。

<div class="pagebreak"></div>

### 2.1　环冲突：把「不能同时无拍」变成可计算的量

以 $x_i=1200\log_2(F_i/F_i^{\mathrm{ET}})$ 表示偏离十二平均律的音分。每个分音比较是一条有向边 $e=(i,j,p,q)$；它要求 $x_j-x_i=d_e$，其中
$$
d_e=1200\log_2(p/q)-100(j-i)+a_p(B_i)-a_q(B_j).
$$
对连接全部键的边集，在固定 A4 后最小化 $\sum_e w_e[(x_j-x_i)-d_e]^2$。令 $D$ 为入射矩阵、$W=\operatorname{diag}(w_e)$。连通性使锚定后的 $D$ 满列秩，因此唯一解由加权图拉普拉斯方程给出。记音分残差为 $r=(Dx)_e-d_e$，换算到拍频得到 $f_{i,p}|2^{r/1200}-1|$ Hz。

**环冲突命题。** 若 $z$ 是一个有向环（含同键对两种分音比较构成的平行边环），则最小平方残差满足
$$
E_{\min}\ge\frac{(z^\top d)^2}{z^\top W^{-1}z}.
$$
证明：$z^\top Dx=0$，故对任意 $x$，$z^\top(d-Dx)=z^\top d$，对左右因子 $W^{-1/2}z$ 与 $W^{1/2}(d-Dx)$ 用 Cauchy–Schwarz 即得。反过来，如果所有环差都为零，沿任意生成树累加 $d$ 所得的键偏移也满足非树边，故可同时无拍。单个环给出一个下界；多个环共享边时，下一式统一计算它们的代价。

把所有环合在一起，令 $Z$ 的列为 $\ker D^\top$ 的一组基。最优残差 $e=d-Dx_*$ 满足 $We\in\ker D^\top$、$Z^\top e=Z^\top d$，联立即得精确代价
$$
E_{\min}=(Z^\top d)^\top (Z^\top W^{-1}Z)^{-1}(Z^\top d).
$$
它给出一个复算交叉检查：直接消元与从基本环重建的边残差应相同。只用上面两种八度边、权重 4 和 2 时，最小代价约为 $12.82$ 加权音分平方。

**数值对照。** 用指定的合成 $B_i$、88 键、316 条边，A4 固定为 440 Hz；2∶1、4∶2、五度、四度的权重分别为 4、2、1、1。同一目标下，加权 RMS 从平均律的 **1.795** 降到 **1.166 cent**；A0/C8 的偏移为 **−5.80 / +6.16 cent**。把 4∶2 的权重单独提高到 20，两端变为 −9.05 / +8.66 cent。伸展方向有明确机制，伸展量仍是折衷的结果。

![图 1　88 键合成模型的加权最优调律。](figures/tuning-compromise.svg){width=76%}

<div class="pagebreak"></div>

### 2.2　公开录音：留出偶数分音检验式 (1)

取 Iowa MIS 的 Steinway & Sons Model B 弱奏 A1–A7 样本 [4]。根据麦克风位置预先固定主声道（A1–A4 左，A5–A7 右），另一声道作敏感性对照。跳过起音，对时窗做 Hann 加窗频谱；在事先固定的阶次频带取最强局部峰，奇数分音拟合 $F,B$，偶数分音**用于留出预测**。下表比较留出峰的 RMS 误差（cent）：

| 音 | 拟合 $B$ | 理想谐波 | 刚性弦 |
|:---|---:|---:|---:|
| A1 | 0.000287 | 17.04 | 22.19 |
| A2 | 0.000265 | 3.99 | 2.94 |
| A3 | 0.000229 | 4.70 | 0.54 |
| A4 | 0.000754 | 15.49 | 0.42 |
| A5 | 0.001852 | 22.14 | 1.02 |
| A6 | 0.005996 | 50.23 | 98.19 |
| A7 | 约 0，触到约束边界 | 104.94 | 104.94 |

![图 2　同一批公开钢琴录音的留出误差。表中列出全部七音；高音的可用分音较少。](figures/iowa-pilot.svg){width=86%}

A3–A5 的主声道误差下降，A1、A6 的误差上升；A4 的优势随声道而变。弱分音、峰归属、同音弦和话筒位置都会影响比较，频率分辨率由窗长限制。A7 的最优值落在约束边界。以下用四窗一致性复核峰的位置。

**峰的复核。** 每声道分别取起音后 0.08–0.43 s、0.43–0.78 s。只保留四窗频差不超过 6 cent、每窗峰高至少为基频峰高 0.3% 的阶次；拟合预测不参与筛峰。A2、A3、A4 筛后刚性/谐波留出 RMS 为 0.95/2.36、0.83/8.08、0.33/2.46 cent；其余四音通过筛查的分音较少，暂列为不可评。把频差门槛改为 4、6、8 cent、峰高门槛改为 0.2%、0.3%、0.4%，九种设定中这三音分别有 9、6、6 次可评，均优于谐波模型。A5 只有两次可评。见 [Iowa 实录记录](docs/IOWA_PILOT.md)。

**换一台实琴。** 不改筛查和拟合规则，对 Yamaha 立式 A2–A4 三种力度的 9 条 MAPS 录音 [9] 复算。两条 A2 不可评；其余 7 条在九组门槛下均由刚弦模型胜出。再用四个没参加拟合的偶阶分音，直接比较 8∶4 和 4∶2 的伸展差：A3–A4 中强奏实录为 **2.39 cent**，模型预测 **2.51 cent**；两键的窗口独立重配仍为正（0.27–4.37 cent），逐峰极值则给出跨零区间；另取不重叠的衰减末段，高键第二分音未过筛。点估计相差 0.12 cent；误差尺度还需看窗口重配和逐峰敏感性，见 [完整结果](docs/MAPS_CROSSCHECK.md)。

<div class="pagebreak"></div>

**校园实测。** 同一键先看分音比例，再用留出的独立击键预测八度两端的无拍目标；最后把这些目标与这台琴的实际八度宽度放在一起。B2 预先列为诊断键，同时报告保留与去掉它的结果。若能独立量到振动段长和裸钢丝直径，再用拟合斜率估计 $E/\rho$；绕弦单列。采集、分音筛选和画图步骤见[校园实测方案](docs/CAMPUS_PIANO_PROTOCOL.md)。

### 2.3　最坏的一拍：从调律算法反过来看模型

加权音分平方小，是否也意味着最突出的拍慢？固定分音形状，记 $H$ 的边 $(i,j,p,q)$ 行在 $i,j$ 列为 $-p2^{a_p(B_i)/1200}$、$q2^{a_q(B_j)/1200}$。于是 $|(HF)_e|$ 就是这条边的拍频，单位 Hz，没有小量近似。固定 A4，把 $HF=AF_{\rm free}+b$，求所有边都满足 $|(HF)_e|\le t$ 的最小 $t$。这是线性规划。任取 $A^\top y=0$、$\|y\|_1\le1$，便有
$$
 t\ge y^\top HF=y^\top b .
$$
因此给出一套调律与一组带符号的边权 $y$ 就可以双向核算：前者给上界，后者给下界。两界吻合时即得到最优值。

先只算 A3–A4 的 2∶1 和 4∶2：低键固定为 220 Hz，两键取 $B=0.0004$。移动高键直到两组拍同速，得到 440.790 Hz，**至少留 0.526 Hz**；这里平衡的是两组以 Hz 计的拍。

| 同一合成整琴，A4 = 440 Hz | 最坏拍频（Hz） | 加权 RMS（cent） |
|:--|--:|--:|
| 十二平均律 | 24.619 | 1.795 |
| 最小化加权音分平方 | 10.419 | 1.166 |
| 最小化最坏拍频，所有键限于平均律 ±10 cent | 6.253 | 2.169 |

不加音高限制，优化器甚至可给出某键偏低超过 200 cent 的同样最优解；加上 ±10 cent 仍达到同一个 6.253 Hz 对偶下界。**最大拍目标给出可达到的下界；音高约束决定哪些调律可接受。** 高声部相同音分对应更快的赫兹拍，而分音振幅与听觉随音区也会变。若调弦时允许张力改变，直接对基频平方传播每条拍频容差。一个跨五度、四度和八度的 13 边环就能证明 6.226082 Hz 不可行，另一套调律逐边核验后低于 6.226083 Hz。这给出了合成模型的最优值区间。[具体哪 13 条边与证书](docs/TUNING.md)。

**拍频与响度起伏。** 把同一 A3–A4 模型的 4∶2 振幅比从 1∶1 改成 1∶4，频率模型完全不动。扣除自然衰减和静态干涉后，随机初相的相对强度起伏为
$$
J_\infty(b)=\Lambda\,\frac{2\pi b}{\sqrt{a^2+(2\pi b)^2}},
\qquad a=2(\gamma_1+\gamma_2),
$$
这里 $b$ 是拍频，$\gamma_1,\gamma_2$ 为振幅衰减率，$\Lambda$ 由两分音的强弱和衰减比决定。以这个指标替代拍频，最优 A4 从 440.790 移到 440.541 Hz，最大起伏指标从 0.451 降至 0.283，最坏拍反从 0.526 增至 1.024 Hz。Viemeister [12] 的慢调幅实验也提醒我们注意听音时长，但其载波是噪声。另取这两个拍率做三秒听辨。0.526 Hz 的等幅组和 1.024 Hz 的 1∶4 组，若初相独立，指标排序可以反过来；[两段共用初相](docs/BEAT_ENVELOPE.md)时，慢拍组的指标平方在所有初相下都更大，最小差约 0.02868。尚未收集听者结果。

**反过来检验分音。** 之前 A4 第二分音在晚窗不稳，我们把三种力度录音都拿来问：一个早窗拟合的双衰减模型，能否预测后面的复包络？强奏的双极点模型使训练相对误差从 0.362 降到 0.164，第一次留出却从 0.873 升到 1.049；中强、弱奏也未在两个留出窗同时改善。两个已知极点的合成对照通过了同一流程；单条缓慢变频的合成线也能让双极点训练误差下降。在目前这组录音上，晚窗结果支持保留单极点作为基线。[三个力度、两个声道及反例](docs/OBSERVABILITY.md)。

<div class="pagebreak"></div>

## 3　击弦、拨弦、拉弦，改变的究竟是什么？

先在同一根理想弦上做对照。点力 $F(t)$ 施于 $x=a$，则第 $n$ 个正弦模态满足
$$
\ddot q_n+\omega_n^2q_n=\frac{2}{\mu L}\sin(k_na)F(t).
$$
这使激励的作用和自由模态的作用可以分开比较。

| 激励 | 数学控制量 | 对声音频谱的影响 |
|:---|:---|:---|
| 击弦 | 短时力；理想冲量 $J$ 给初速度 $2J\sin(k_na)/(\mu L)$ | 位移振幅还要除以 $\omega_n$；有限接触时间和槌毡改变高分音的权重 |
| 拨弦 | 释放前弦形；理想三角形的低阶系数正比于 $\sin(k_na)/n^2$ | 某阶节点靠近拨点时该阶受到抑制；有限的拨弦接触区会把理想尖角磨平，削弱高阶尾部 |
| 拉弦 | 弓向弦持续供能；粘着和滑移提供依赖弦速的反馈 | 稳定的单周期运动把谱线排在同一基频的整数倍上 [5] |

击、拨结束后，线性响应只剩自由谱；换击点或拨点改变各自由模态的权重，因而改变音色。拉弦有持续反馈，甚至起振那一刻就不同。沿用 Debut 等 [13] 的稳态滑动线性化，在速度弱化段，弦在弓点多动一点，摩擦对它的推力也增大一点。令 $p_j=\sin(j\pi a/L)$，除以共同模态质量 $m_*=\mu L/2$，运动方程为
$$
\ddot q+(D_0-gpp^\top)\dot q+Kq=0,\qquad g=-N\mu_f'(V)/m_*>0 .
$$
这里 $N$ 是弓的法向力，$V$ 是未扰动的相对滑速；这恰好是 §1.3 校准阻尼项的反号。把同一根弦的被动角频率定为 $(1,2.1)$、阻尼系数定为 $(0.02,0.03)$，只换弓点：在 $L/4$ 最先增长的是角频率约 $2.100$ 的振动，在 $L/3$ 却是约 $1.000$。两处都避开了节点。[导纳的三次根检验](docs/BOW_ONSET.md)验尽了临界点；在两处之间还有一个可精确求出的弓点，两对振荡根同时到达虚轴。

后续若进入周期 $2\pi/\Omega$ 的稳定运动，傅里叶谱自然在 $m\Omega$ 格点上，它们来自运动的共同周期；自由模态仍服从式 (1)。线性方程给出最先增长的频率；最终周期由后续的粘滑动力学决定 [5]。

## 4　延伸：加大振幅时，线性解释的适用范围

一维坐标 $x$ 上有两种横向偏振。在本节的固定端近似中保留弦的伸长。忽略轴向惯性时，两个偏振共享
$$
\Delta T(t)=\frac{EA}{2L}\int_0^L(y_x^2+z_x^2)\,dx.
$$
取 $z=0,\ y=u(t)\sin(k_nx)$，伸长力投影回同一模态，得到 $\ddot u+\omega_n^2u+\beta_n u^3=0$，其中 $\beta_n=EAk_n^4/(4\mu)$。令峰振幅为 $A_0$。从一维守恒能量积分周期，可得
$$
\frac{\Omega_n-\omega_n}{\omega_n}=\frac{3}{8}
  \frac{\beta_n A_0^2}{\omega_n^2}+O(A_0^4).
$$
这把刚度频移（小振幅截距）与伸长变调（对 $A_0^2$ 的斜率）区分开来。按示例钢丝参数，基模峰振幅约 1.09 mm 时，频率升高 1 cent。近简并的另一偏振还可受时变张力驱动 [6]；[轴向惯性](docs/AXIAL_INERTIA.md)在离共振的 440 Hz 示例中修正约 −0.005 cent；接近轴向共振时响应会放大 [7]。多模态击弦需回到共享张力方程。

<div class="pagebreak"></div>

## 结论

抗弯刚度令高阶分音高于严格倍频；端点运动也会移动频率，低阶分音斜率给出两种效应的组合。消除某组八度拍会拉开基频之比，但其它分音可能要求不同的拉伸量；调律是在不可同时满足的条件中作折衷。环差能定位冲突，最坏赫兹拍的对偶下界能量出它的代价；音分平方与最大拍频的最优调律不同。录音中，刚性弦提高了若干键的留出预测精度；对不稳定的分音，双极点模型在晚窗没有改善。三种激励之间最重要的区别是：击拨主要选取自由模态的权重，弓弦的持续反馈则可能改变实际谱线的组织方式。

### 复算与证据定位

- 谱与激励：[推导及边界检验](docs/MATHEMATICS.md)；程序 `scripts/inharmonicity_study.py`。
- 调律与环：[完整模型及证明](docs/TUNING.md)；程序 `scripts/tuning_graph.py`；[逐键数值](data/synthetic-tuning.csv)和[分音约束](data/synthetic-tuning-edges.csv)。
- 录音留出：[Iowa 协议与数据](docs/IOWA_PILOT.md)、[MAPS 协议与数据](docs/MAPS_CROSSCHECK.md)。四个实录分音给出两种无拍伸展的差值（音分）：
  $$
  \Delta = 1200\log_2\frac{f_{i,8} f_{j,2}}{f_{i,4} f_{j,4}}.
  $$
- 非线性：[PDE 与截断界](docs/NONLINEAR_PDE.md)、[双偏振](docs/VECTOR_POLARIZATION.md)、[纵向惯性](docs/AXIAL_INERTIA.md)。模型数据与声学测量分开标注。
- PDF 内的相对路径对应[项目仓库审阅分支](https://github.com/lbotao399-stack/music-and-math-homework-piano-string-inharmonicity-and-tuning/tree/research/stiff-string-and-tuning)。两套原录音均可由文献所列数据源下载。复算前安装 `requirements.txt`。

### 参考文献与数据

1. H. Fletcher, [Normal Vibration Frequencies of a Stiff Piano String](https://physics.byu.edu/download/publication/1501), *J. Acoust. Soc. Am.* **36**, 203–209 (1964)。题面指定教材另见 N. H. Fletcher、T. D. Rossing, *The Physics of Musical Instruments*, 第 1 版，Springer (1991)，第 2、5、10、12 章。
2. F. Rigaud, B. David, L. Daudet, [A parametric model and estimation techniques for the inharmonicity and tuning of the piano](https://www.institut-langevin.espci.fr/biblio/2020/3/5/916/files/2013_a_parametric_model_and_estimation_techniques_for_the_inharmonicity_and_tuning_of_the_piano.pdf), *J. Acoust. Soc. Am.* **133**, 3107–3118 (2013)。
3. N. Giordano, [Explaining the Railsback stretch in terms of the inharmonicity of piano tones and sensory dissonance](https://doi.org/10.1121/1.4931439), *J. Acoust. Soc. Am.* **138**, 2359–2366 (2015)。
4. University of Iowa, [Musical Instrument Samples: Piano](https://theremin.music.uiowa.edu/MISpiano.html)，Evan Mazunik 演奏，Steinway & Sons Model B，2001 年。
5. M. E. McIntyre, R. T. Schumacher, J. Woodhouse, [On the oscillations of musical instruments](https://www.damtp.cam.ac.uk/user/mem2/papers/MUS-ACOUST/mci-schu-woodh-jasa83.pdf), *J. Acoust. Soc. Am.* **74**, 1325–1345 (1983)。
6. J. J. Tan, C. Touzé, B. Cotté, [Double polarisation in nonlinear vibrating piano strings](https://viennatalk2015.mdw.ac.at/proceedings/ViennaTalk2015_submission_58.pdf), *Vienna Talk on Music Acoustics* (2015)，式 (22)、(25)，图 4。
7. B. Bank, L. Sujbert, [Generation of longitudinal vibrations in piano strings: From physics to sound synthesis](https://doi.org/10.1121/1.1868212), *J. Acoust. Soc. Am.* **117**, 2268–2278 (2005)，§II 与附录。
8. J. Jaatinen, J. Pätynen, [Effect of inharmonicity on pitch perception and subjective tuning of piano tones](https://doi.org/10.1121/10.0013572), *J. Acoust. Soc. Am.* **152**, 1146–1157 (2022)，§III C、§V。
9. V. Emiya, N. Bertin, R. Badeau, [MAPS v0.4, ENSTDkCl](https://doi.org/10.5281/zenodo.18160555)，Yamaha Disklavier Mark III 立式琴。
10. K. Ege, A. Chaigne, [End conditions of piano strings](https://arxiv.org/abs/1101.4511), ISMA (2007)，图 6 下表与图 7：钢梁加载的频移、衰减及导纳对照。
11. G. Weinreich, [The coupled motion of piano strings](https://www.speech.kth.se/music/5_lectures/weinreic/strings.html), *Five Lectures on the Acoustics of the Piano* (1990)，双弦的局部位移实验及[失谐锁频](https://www.speech.kth.se/music/5_lectures/weinreic/mistuned.html)。
12. N. F. Viemeister, [Temporal modulation transfer functions based upon modulation thresholds](https://doi.org/10.1121/1.383531), *J. Acoust. Soc. Am.* **66**, 1364–1380 (1979)，时长实验用正弦调幅噪声。
13. V. Debut, J. Antunes, O. Inácio, [Linear modal stability analysis of bowed-strings](https://doi.org/10.1121/1.4976092), *J. Acoust. Soc. Am.* **141**, 2107 (2017)，从稳态滑动做模态稳定性分析。
14. A. D. Bernstein, [Tuning the ill-tempered clavier](https://pubs.aip.org/aapt/ajp/article/46/8/792/1050961/Tuning-the-ill-tempered-clavier), *Am. J. Phys.* **46**, 792–795 (1978)，调律与律制的历史阅读。
