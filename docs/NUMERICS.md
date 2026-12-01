# 可复现数值实验：谱线偏移、参数反演与激励机制

下面的图和 CSV 都由模型生成，**不是本项目的实测音频或实测泛音**。图 A 中 A0、A2 的两个无量纲 $B$ 数值来自 Anderson–Strong 论文对实测琴音的拟合；图上的曲线是把这些 $B$ 代入公式所得的预测。图 B–D 使用合成数据或解析控制，不代表特定乐器。第一基频 $F$ 指实际振弦的频率，而不是去掉刚度后的外推频率。

![四部分合成数值研究](../figures/inharmonicity-study.svg)

## 复现

在仓库根目录执行（需 NumPy、SciPy、Matplotlib）：

```sh
python scripts/inharmonicity_study.py
python -m unittest discover -s tests -p 'test_inharmonicity_study.py'
```

`--out /some/path` 可指定输出目录；`--trials` 可改变每种蒙特卡洛设计的重复次数（默认 400）。固定随机种子 618349。输出包括上图、[合成频率及训练/留出标签](../data/synthetic-inharmonicity-study.csv)和[汇总指标](../data/synthetic-inharmonicity-summary.csv)。不依赖音频下载。

## A/B：拟合基频和刚度，而不是把第一条谱线当成无噪声数据

对于编号已知的频率观测 $y_n$，假设每条谱线的测量误差按 cents 计独立、零均值、标准差已知。令

$$
z_n=\log(y_n/n),\qquad
g_n(B)=\tfrac12[\log(1+Bn^2)-\log(1+B)].
$$

以方差倒数为权，目标函数是 $\sum_n w_n[z_n-a-g_n(B)]^2$，其中 $a=\log F$。固定 $B$ 时的精确最优截距是 $a(B)=\overline{z-g(B)}_w$，因此只需对一个有界标量参数作数值优化，且显式比较两端点。这里的 bounded solver 是本合成实验的数值方法，不宣称所有噪声样本上的损失都单峰；实验也没有模拟错标、分裂或重叠的谱峰。

固定设计 $F=220$ Hz、$B=4.53\times10^{-4}$；注意 220 Hz 是选择的合成基频，不是论文 A0 音高。生成 $0.35$ cents 高斯噪声，使用 1、2、3、5、7、9、12 阶拟合；4、6、8、10、11 阶只用于留出检验。谐和零模型 $B=0$ 使用同一训练集估计 $F$。

| 量 | 合成检验结果 |
|---|---:|
| 拟合 $F$ | 219.992258 Hz |
| 拟合 $B$ | $4.49124\times10^{-4}$ |
| 刚性弦：留出均方根偏差 | 0.662 cents |
| 谐和零模型：留出均方根偏差 | 16.992 cents |

这是从同一生成模型回收参数的检验，不能替代用实际录音做外部验证。图 B 阴影表示观测噪声的标准差，并不是留出预测的置信区间。图 A 表示**单条谱线**相对 $nF$ 的偏差，并非键盘调音曲线或听觉音高偏差。

## C：为什么高阶谱线能显著改进 $B$ 的可辨识度？

令 $v_n=g'_n(B)=\tfrac12[n^2/(1+Bn^2)-1/(1+B)]$。在独立高斯误差模型下，消去截距后，局部 Fisher 信息和标准差分别是

$$
I_{B\mid a}=\sum_n w_n(v_n-\bar v_w)^2,\qquad
\mathrm{sd}_{\rm lin}(B)=I_{B\mid a}^{-1/2}.

$$

同样只用四条谱线，把 1、2、3、4 阶改成 1、4、8、12 阶，将线性化标准差从 $3.59\times10^{-5}$ 降到 $3.87\times10^{-6}$，约 **9.3 倍**；400 次模拟所得标准差分别为 $3.56\times10^{-5}$ 和 $3.85\times10^{-6}$。这是编号杠杆效应，而不是增加样本数的效果。真实的高阶谱线可能较弱、衰减较快或难以分辨；若方差随阶数增大，权重下降，不能直接照搬上述倍数。

## D：同一根弦，不同驱动的谱线

取相同的线性刚性弦、点读出 $x/L=0.29$，应区分**固有频率、模态振幅和声源谱线**：

- 理想瞬时击弦在 $a/L=1/8$ 施加点冲量，位移模态振幅与 $\sin(n\pi a/L)/\omega_n$ 成正比，再乘读出因子；第八阶因击点为节点而消失，其他固有频率不变。
- 三角初位移拨弦在 $a/L=1/5$ 形成折角，与模态的重叠正比于 $\sin(n\pi a/L)/n^2$，再乘读出因子。这是简谐铰支的空间投影，不需要假定时间频率严格谐和。第五阶振幅为零不是频率移位。
- 在 $mF$ 的谐波上施加外部周期力，每条驱动线乘上
  $$
  H_n(\omega)=\frac{1}{\omega_n^2-\omega^2+2i\gamma_n\omega}
  $$
  后对模态求和。稳定的线性系统在瞬态消失后只在外力的频率上响应，故输出的谱线精确地落在 $mF$，即使系统的固有频率不是谐和的。图中的激励幅度按 $1/m$ 选取、$\gamma_n=\omega_n/200$，各行单独归一化并以幅度的 0.35 次幂显示，**不能横向比较绝对响度**。两条自由谱用无阻尼固有频率；阻尼只用于周期力传递函数控制。

真实运弓没有外部节拍器强制 $F$；弓毛与弦的自激黏滑反馈才决定是否出现近周期的 Helmholtz 区域。周期力图只隔离「周期驱动和固有模态可有不同频谱」这一机制，并不模拟自锁、起音、失稳或狼音。

## 文献锚点

- B. E. Anderson & W. J. Strong, *The effect of inharmonicity on the pitch of piano tones*, JASA 117 (2005), 3268–3272，[论文 PDF，式 (3) 与表 I](https://physics.byu.edu/docs/publication/1516)。A0 与 A2 的 $B$ 来自表 I；没有复制、拟合或重建该文的原始谱线或听觉试验。
- H. Fletcher, *Normal Vibration Frequencies of a Stiff Piano String*, JASA 36 (1964), 203–209，[原始论文 PDF](https://howtotunepianos.com/wp-content/uploads/2019/07/Harvey_Fletcher_Inharmonicity_JASA_V36_N1_Jan_1964.pdf)。
- J. Woodhouse, *On the Stability of Bowed String Motion*, Acustica 80 (1994), 58–72，[原始论文 PDF](https://euphonics.org/wp-content/uploads/2022/03/Stability.pdf)，论述稳定性与不同运弓周期状态。
