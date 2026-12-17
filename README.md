# 1　钢琴弦的非理想振动与调律

《音乐与数学》研究题，2026—2027 学年第一学期，2026 年 11 月 16 日，第 1–2 页。

理想柔顺弦的一维波动方程给出的各阶泛音频率严格为基频的整数倍。然而，真实钢琴琴弦具有不可忽略的抗弯刚度（bending stiffness），这会导致高频泛音偏离严格的整数倍关系，即产生“非谐性”（inharmonicity）。请围绕钢琴弦的物理声学模型与调律实践回答以下问题：

1. 研读参考文献的相关内容，从考虑抗弯刚度的欧拉-伯努利梁（Euler-Bernoulli beam）模型出发，讨论非理想刚性弦所满足的四阶偏微分方程：

   $$
   \frac{\partial^2 y}{\partial t^2}
   = c^2 \frac{\partial^2 y}{\partial x^2}
   - \kappa^2 \frac{\partial^4 y}{\partial x^4}
   $$

   试在合理的边界条件下推导其各阶振动模态的频率公式，并阐明非谐性系数 $B$ 与弦长、直径、张力及材料杨氏模量之间的物理关系；

2. 查找文献，研究钢琴调律中的“雷尔斯巴克曲线”（Railsback curve），定量说明为什么钢琴调律师在实际调律时需要将高音区调得偏高、低音区调得偏低，而不是严格按照 2 : 1 的理论基频比调音；

3. 在上述结果的基础上，对比讨论击弦乐器、拨弦乐器和持续激励的拉弦乐器在泛音谐和性上的本质区别在哪里.

## 参考文献

[1] Neville H. Fletcher, Thomas D. Rossing, *The physics of musical instruments*, Springer-Verlag, New York, 1991, 第 2 章、第 5 章、第 10 章、第 12 章.

---

## 研究进展
**完整 LaTeX 课程研究论文 PDF（14 页精炼版：无量纲几何单位与边界作用量谱理论、线性边界微扰双弦锁频、变张力 13 边环证书、三套公开实琴留出检验与本组 `C2–C6` 实琴测量整合版）：**
- [正式排版 PDF：`paper/钢琴弦的非理想振动与调律_课程大作业第1题.pdf`](paper/钢琴弦的非理想振动与调律_课程大作业第1题.pdf)
- [LaTeX 源码：`paper/piano_string_inharmonicity_and_tuning.tex`](paper/piano_string_inharmonicity_and_tuning.tex) 与 [矢量图生成脚本：`paper/generate_figures.py`](paper/generate_figures.py)

**简版报告与离线验收：** [报告正文](REPORT.md)与[复算和 PDF 构建说明](report/SUBMISSION.md)。[组内听辨说明](report/LISTENING_REVIEW.md)与正文分开；听辨材料是演示，不是已完成的感知实验。

- **调律：** [整琴拍频的 13 边证书](docs/TUNING.md)与[考虑分音幅度、衰减和时窗后的听辨对照](docs/BEAT_ENVELOPE.md)。
- **实录：** [Iowa Steinway B](docs/IOWA_PILOT.md)与 [MAPS Yamaha 跨琴复核](docs/MAPS_CROSSCHECK.md)。留出比较也保留了两极点模型没有胜出的一例。
- **弦的动力学：** [哪些模态能从录音识别](docs/OBSERVABILITY.md)、[弓位如何改变最先失稳的模态](docs/BOW_ONSET.md)。[非线性补充](docs/BOW_SATURATION.md)区分起振和起振后的模态竞争。

下面是原始推导和复算材料。

- [研究验收表（原始分与百分制折算）](SCORE.md)
- [第一、三问：刚性弦、边界条件、参数反演与激励](docs/MATHEMATICS.md)
- [第二问：拍频、Railsback 伸展与整琴环冲突定理](docs/TUNING.md)
- [合成数值实验：频谱、估计和激励](docs/NUMERICS.md)
- [独立实录：Iowa Steinway B 的七个 A 音及失败案例](docs/IOWA_PILOT.md)

复算：安装 `requirements.txt`，在仓库根目录运行 `python -m unittest discover -s tests -v`。合成图由 `python scripts/tuning_graph.py` 与 `python scripts/inharmonicity_study.py` 生成。实录另由 `python scripts/iowa_pilot.py` 生成，需要 ffmpeg 和源录音下载权限。SVG 和数值表已纳入仓库，不必联网也可以查看结果。

### 周一审阅：非线性扩展

- [PDE 推导与定理](docs/NONLINEAR_PDE.md)：轴向准静态消元、全局能量解、可估计的 Galerkin 误差、单模精确周期。
- [物理模型与数值](docs/NONLINEAR_MODEL.md)：钢丝参数、振幅变调、有限时激励与能量收支。激励是可复算的替代模型，不是标定过的真实琴槌。
- [跨模态稳定性](docs/FLOQUET_OCTAVE.md)：二次模态的 Floquet 失稳窗口在二阶才打开；解析边界与数值复核一致。示例窗口太窄、增长太慢，不足以解释普通琴音的可闻第二泛音。
- [两个横向偏振](docs/VECTOR_POLARIZATION.md)：向量弦 PDE；同阶正交偏振另有一阶失稳窗，并与真实琴马测振区分。
- [纵向惯性与适用范围](docs/AXIAL_INERTIA.md)：单模变调的误差量级、轴向共振失效判据与第三空间模态强迫。

复算扩展：`python scripts/nonlinear_string.py`、`python scripts/floquet_octave.py`。两篇推导的结论都依赖铰支、几何伸长及所列简化假设；尚未验证实琴的大振幅变调或跨模态增长。
