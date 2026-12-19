# 同一输入上的文献整琴调律对照

## 复现方法

采用同一合成 88 键的逐键 $B$、A4 = 440 Hz、同一组 316 条拍频约束、同一组音分权重。比较十二平均律、原仓库音分最小二乘和 [Rigaud、David 与 Daudet (2013)](https://doi.org/10.1121/1.4799806) 的八度插值。该基准严格复现其 [作者存档正文](https://www.institut-langevin.espci.fr/biblio/2020/3/5/916/files/2013_a_parametric_model_and_estimation_techniques_for_the_inharmonicity_and_tuning_of_the_piano.pdf) §II.B.1、B.3–4 的调律步骤，不复现其 §III 的录音参数估计：

1. 以 A4 定标，按等式 (6) 用有效阶次 $2\rho:\rho$ 在 A 音链上双向确定各锚点。正文中的 $F_0$ 是无刚度频率；将其变换为实际第一分音之后，每个上行八度的音分增量是 $a_{2\rho}(B_i)-a_\rho(B_{i+12})$，其中 $a_n(B)=600\log_2[(1+n^2B)/(1+B)]$。非整数阶不是测到的分音。
2. 将八个 A 音锚点（MIDI 21、33、45、57、69、81、93、105）的实际基频偏差作全局 Lagrange 多项式插值，包括锚点范围外三键的外推。选择论文 §III.A.2(b) 给出的典型**初始化**参数 $\kappa=3.5,m_0=60,\alpha=25$，用式 (9) 算 $\rho(m)$。固定 $\rho=1$ 的一行是同一算法的控制，不是另一台琴的拟合。
3. 所有曲线都直接用模型分音差的绝对值求 Hz 拍频，用原权重求残差音分 RMS。脚本不优化参照参数，不将曲线裁剪到频率盒中；越盒就是该曲线在这个约定下的计算结果。已有冻结谱形 LP 的盒内一行来自 [独立对偶证书](../data/beat-minimax.json)，不用变张力区间混比。

| 调律 | 加权 RMS（cent） | 无权拍频 RMS（Hz） | 最坏拍频（Hz） | A0 / C8（cent） |
| --- | ---: | ---: | ---: | ---: |
| 十二平均律 | 1.795006 | 4.613102 | 24.619281 | 0 / 0 |
| 仓库：音分最小二乘 | 1.166346 | 2.404590 | 10.418801 | −5.803230 / +6.162204 |
| 文献典型参数，未拟合 | 6.752365 | 3.115579 | 16.100718 | −45.046634 / +5.191415 |
| 文献插值，固定 $\rho=1$ | 1.358048 | 3.253274 | 16.611772 | −2.409211 / +3.316118 |
| 仓库：冻结谱形 Hz 极小极大，±10 cent | 2.169444 | 2.623921 | 6.252987 | 见证书 |

**不是单向胜负。** 固定 $\rho=1$ 的文献控制把全体 2:1 八度边的最大拍从音分最小二乘的 3.478209 Hz 降至 0.004418 Hz，却把该输入的全图最坏边变成 MIDI 101–108 的 3:2 五度，达到 16.611772 Hz。未经重拟合的典型 $\rho$ 在合成琴低端超出 ±10 cent；这说明该参数和输入的目标及约束不同，并不评价原论文的实际拟合能力。此处没有新的听觉实验或实琴调律测量，本项目目标函数也不是听觉指标。把拍频最大值拿作评分时，极小极大解的优势本就是设计目标。

**同盒对照。** 另外固定论文初始化的 $m_0=60$、$\alpha=25$，在 $\kappa=0,0.025,\ldots,3.5$ 的 141 个点中筛选 88 键全部满足 ±10 cent 的曲线。44 个点可行；扫描中最小加权音分 RMS 是 1.246196 cent（$\kappa=0.55$），最小的全图最大拍是 16.469295 Hz（$\kappa=1.075$），两者不是同一点。这是有限网格对照，既不证明连续参数的全局最优，也不重拟合文献的其余参数。

## 原创性边界

| 先例 | 已经做到的事 | 本作业不重复主张什么 |
| --- | --- | --- |
| [Rigaud、David、Daudet 2013，§II.B、III](https://doi.org/10.1121/1.4799806) | 结合全键盘刚度和逐八度有效阶次、A 音链插值，并从实录估计参数。 | 不声称首先提出全键盘伸展、连续阶次或录音拟合。 |
| [Hinrichsen 2012，§4、§6 与附录](https://doi.org/10.1590/S1806-11172012000200004) | 以全琴预处理合成谱的 Shannon 熵为目标，用逐键随机移调搜索。 | 不声称首先用记录谱进行整琴目标优化；熵不是指定分音对的最坏拍频。 |
| [Giordano 2015，§§IV、VI.C–D](https://doi.org/10.1121/1.4931439) | 用实录分音频率和强度估计感知不协和，对音程的偏移求最小值，比较与 Railsback 曲线的符合程度。 | 不将近零的物理残差当成人耳偏好，不声称首先量化多对分音冲突。 |

这些先例的目标都不同。本文能清楚归属的是：在写明被比较分音和单位之后，用具体环给出对**任何**指定盒内调律都成立的拍频下界，再以逐边验收的频率向量给上界。入射矩阵的投影、冻结谱形的线性规划以及先验最优性都不是新数学。这是对所核查文献的有限范围区别，不是首创声明。下一步应在先固定的真实留出音程上比较环预测和实录，不能只凭合成模型判优。

```sh
python scripts/rigaud_baseline.py --output data/rigaud-baseline.json
```

## Additional benchmarks

- [Same-input entropy objective](HINRICHSEN_BASELINE.md): nine audited discrete local optima on a shared 88-key synthetic input.
- [Published perceptual benchmarks](PERCEPTUAL_BENCHMARKS.md): measured tuning, sequential octave matching, and modeled dissonance are separate outcomes.
- [Common-metric comparison](TUNING_COMPARISON.md): 14 rows including a [Giordano dissonance comparator](GIORDANO_BASELINE.md) and explicit in-box/out-of-box status.
