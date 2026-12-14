# 研究评分与验收（原始上限 106）

分数衡量仓库里可复核的证据，不是课程预测分，也不是可发表性的认证。每一行是固定上限的独立门槛；可部分得分，但需在下方解释已完成的具体子项。不能用排版或多张图重复计入同一数学结论。模拟、文献拟合参数与真实音频测量必须明确区分。十六项原始上限合计 106，百分制展示为原始分乘以 `100/106`，保留两位小数。旧标题误标满分 100；修正分母不改变任何历史得分，不算进步。

| 编号 | 分值 | 验收标准 |
|---|---:|---|
| M1 | 6 | 张力梁方程、能量或力学推导；分别写明四个边界条件及其适用性 |
| M2 | 7 | 铰支谱与模态推导；基频归一化、理想极限、量纲与圆截面参数 |
| M3 | 6 | 分析另一种边界条件，给出可检查的谱修正或上下界 |
| M4 | 7 | 刚度反演、可辨识性、不确定度或对模型失配的可检验诊断 |
| T1 | 8 | 从实际基频严格推导 2:1、4:2 等拍频与音分；给出可复算数例 |
| T2 | 7 | 严格区分八度伸展与整琴 Railsback 曲线，每个结论标明假设和反例 |
| T3 | 9 | 给出整琴不同准则的可解优化模型、存在唯一性及基准比较 |
| R1 | 9 | 原创性候选：例证、一般定理、失配证书和明确的检验预测 |
| R2 | 6 | 敏感性或稳健推断；用独立数值或解析方法交叉核验 |
| R3 | 6 | 核查直接相关文献和已有方法；准确定位新增与限制 |
| A1 | 6 | 击弦、拨弦的激发模型及其共用自由频谱；给出位置依赖 |
| A2 | 6 | 拉弦反馈、周期锁定条件与失败情形；区分受迫对照与真实弓弦 |
| N1 | 5 | 输出带单位、可复现的图和数据；控制参数、噪声与反例 |
| N2 | 7 | 有来源的实琴参数或实测输入；留出实测检验与可辨识性/误差报告 |
| N3 | 5 | 从干净环境运行；自动测试，记录依赖、数据来源和假设 |
| P1 | 6 | 提交版把三问、方法、结论与图串联，提供完整参考文献及局限 |

## 记录

- 初始快照 `ab158f4`：**0/106 原始分（研究产出）**。原仓库是题目原文与一本参考书，不应给尚未做的解答计分。
- 研究推进应先完成三问的可核验解答，再用扩展定理与数据验证加分。特别是 P1 只计提交完成度，不替代科学贡献。

## 历史基线：86/106 原始分（折算 81.13/100）

| 编号 | 已得 | 证据与剩余缺口 |
|---|---:|---|
| M1 | 6/6 | 变分、边界项、能量、假设全部明确 |
| M2 | 7/7 | 铰支模态完备性、无刚度极限、基频归一化和几何标度 |
| M3 | 5/6 | 固支特征方程、转动弹簧的单调性和变分夹界；没有实琴琴桥阻抗的校准 |
| M4 | 6/7 | 两分音精确反演、条件性、区间线性规划、Fisher 设计；由实录估计频带的同时置信区间未实现 |
| T1 | 8/8 | 两种八度、非恒定刚度的符号反例、拍频公式及数值检查 |
| T2 | 7/7 | 分清八度链和整琴、明确锚点与假设、实录不冒充整琴实测 |
| T3 | 8/9 | 连通性和唯一性证明、88 键优化及与平均律比较；尚未拟合真实听觉代价 |
| R1 | 5/9 | 精确环冲突证书、共享边修正与可检验预测；尚无跨乐器验证或对已有方法的完整新颖性核查 |
| R2 | 4/6 | 解析扰动界、独立 SVD 投影、权重对照和声道敏感性；未进行稳健峰跟踪与实录误差传播 |
| R3 | 3/6 | 涵盖主要公开论文并标明标准数学与本项目扩展；仍需更系统的现有整琴优化法对照 |
| A1 | 6/6 | 点冲量、三角初位移、节点及高阶平滑边界 |
| A2 | 5/6 | 明确稳态周期谱和自激反馈的区别；未对真实弓弦实现非线性数值稳定性图 |
| N1 | 5/5 | 三张可复现 SVG、完整 CSV 与合成控制 |
| N2 | 4/7 | 七个真实 A 音、双声道、奇偶分音留出、保留失败案例；没有独立琴或全 88 键的实录对照 |
| N3 | 4/5 | 依赖与下载源、SHA-256、13 个自动测试；尚无托管 CI |
| P1 | 3/6 | 三问解答、证据和参考文献已串联；尚未排成最终课程报告或论文稿 |

合计：**86/106 原始分（折算 81.13/100）**。最有价值的增量是让实录峰关联在不同声道和时窗下可核查，再验证这些峰能否独立预测全琴调律的局部取舍。该分数不代表已完成论文级新颖性或感知验证。

## 2026-12-12 独立验收：91/106 原始分（折算 85.85/100）

以 `8df84c5` 为起始快照，原始分 **86 → 91（+5）**。评分上限和其余各项保持原样。本轮只计算以下四行：

| 编号 | 前 → 后 | 新增证据与未完成项 |
|---|---:|---|
| N2 | 4 → 6 / 7 | [完整 88 键输入与失败表](docs/MAPS_FULL_KEYBOARD_HOLDOUT.md)；[真正留出琴键](docs/MAPS_NEIGHBOR_KEY_HOLDOUT.md)，偶数键刚度只由邻接奇数键给定，28/44 可评、27 改善、1 恶化。最高十三键没有足够可靠结果；不是跨设备或整琴调律验证。 |
| R2 | 4 → 5 / 6 | [同时频带与反例](docs/STIFF_BAND_VALIDATION.md)，原有录音的边缘相容不能保证联合相容；有理证书与独立线性规划交叉核对。这不是已校准的置信区间，也未重复计入 N2。 |
| R3 | 3 → 4 / 6 | [同一输入上的文献基准](docs/TUNING_BASELINES.md)，复算 Rigaud 等的八度插值，区分不同优化目标、初始参数和适用边界。没有以合成输入上的比较主张普遍优越。 |
| R1 | 5 → 6 / 9 | [稳健 12 边下界与全边上界](docs/TUNING_ROBUST_SHARED.md)，独立复算精度与模型局限；[名义二目标下界](docs/TUNING_ROBUSTNESS.md) 同项，不再计一次。 |

本轮不加 T3（没有听觉代价验证）、M4（没有校准置信区间）、N3（尚未验证托管 CI）、P1 或 A2。验收查看了代码与原始哈希，独立复跑了文献基准、区间模型与稳健证书，并另用高精度计算和频率向量复核 316 条约束。从干净起点运行基线 73 项测试；纳入本轮回归后 79 项测试通过。

## 2026-12-12 课程报告验收：93/106 原始分（折算 87.74/100）

**91 → 93（P1：3 → 5 / 6，+2）**。在现有 [报告正文](REPORT.md) 上整理三问、关键证据和局限，并实际构建 10 页 A4 PDF，逐页检查图表、公式、排版及可搜索中文。报告不填写未确认的组员及实际分工，也明确校园实测尚未采集、未有听辨结果。仍留最后 1 分给正式课程提交资料与封面要求核对；此处没有代交作业。

[离线复算与 PDF 入口](report/SUBMISSION.md) 在锁定的 Python 依赖中通过 81 项自动测试、五张数据表及两张独立再生成图的检查。托管工作流已配置，**未确认运行成功前不调整 N3**。另附经复算的[合成二模态弓弦稳定性](docs/BOW_FINITE_STABILITY.md)；它不是实测弓弦，不调整 A2。

## 2026-12-12 托管复现验收：94/106 原始分（折算 88.68/100）

**93 → 94（N3：4 → 5 / 5，+1）**。源码快照 `01361d39d7358d0a504f97ea7ccb1b27117fc0dc` 的 [PR 工作流](https://github.com/lbotao399-stack/music-and-math-homework-piano-string-inharmonicity-and-tuning/actions/runs/48987594644) 和 [push 工作流](https://github.com/lbotao399-stack/music-and-math-homework-piano-string-inharmonicity-and-tuning/actions/runs/48987590668) 均完整成功：安装锁定 Python 依赖，离线复算通过 82 项测试并验证数据与图，构建并上传十页 PDF。先前暴露的两个问题分开修复：显式安装 PDF 所需字体包，以及对双弦 Ritz 本征问题进行质量白化和时间无量纲化，并以更高截断阶数做近重极点的收敛检查。没有放宽原测试误差门槛。这一分只计复现，不重复计入 P1 或物理推断。

## 2026-12-14: 96/106 raw (90.57/100 normalized)

**94 → 96 (+2)** on the unchanged rubric. This is a repository evidence score, not a course grade.

| Criterion | Before → after | Independently checked evidence |
|---|---:|---|
| R2 | 5 → 6 / 6 | [Conditional propagation of real peak uncertainty](docs/PEAK_ERROR_PROPAGATION.md) into held-out prediction error for competing models. The result certifies a stiff-string advantage for 6/10 evaluable takes at the observed box and for 2/10 after a one-cent expansion. The Iowa A4 ranking reverses between coherent early and late views. This is not a confidence interval or new instrument coverage. |
| R3 | 4 → 5 / 6 | [Shared-input Hinrichsen entropy comparator](docs/HINRICHSEN_BASELINE.md), with 1,566 independent one-cent neighbor checks and all 316 physical beat edges replayed per solution, and a [primary-source comparison](docs/PERCEPTUAL_BENCHMARKS.md) separating realized tuning from pairwise perception and modeled dissonance. This is not a measured preference fit, a global entropy minimum, or a reproduction of the original recording. |

No credit is added for T3, M4, N2, or final course packaging on the strength of these results.

## 2026-12-14: 98/106 raw (92.45/100 normalized)

**96 → 98 (+2)** on the unchanged rubric.

| Criterion | Before → after | Independently checked evidence |
|---|---:|---|
| R3 | 5 → 6 / 6 | The [Giordano octave comparator](docs/GIORDANO_BASELINE.md) adds a different physical/perceptual objective to the [14-row shared-input comparison](docs/TUNING_COMPARISON.md) with Rigaud and Hinrichsen. Independent scalar code rechecked 21 octave minima and all 316 beat edges per power family. The comparison reports out-of-box solutions rather than clipping them, and does not infer listener preference. |
| M3 | 5 → 6 / 6 | [Direct driving-point measurements on an external upright F3](docs/CHAIGNE_F3_BRIDGE.md) constrain the endpoint model. Two coherence-screened frequency readings give disjoint real-mobility bands, rejecting a constant-mobility dashpot, and bound the leading load-induced decay and magnitude of the frequency shift. Two independent graph reads were reconciled with a conservative widening. This is local, not a fit of the project recordings or a measurement of shifted poles. |

Neither result changes the course packaging, listening-calibration, or cross-instrument prediction rows.

## 2026-12-14: 99/106 raw (93.40/100 normalized)

**98 → 99 (N2: 6 → 7 / 7, +1)**. An [independent concert-grand recording set](docs/PLATH_CROSSCHECK.md) provides a fixed four-key-by-five-strike test. All 20 strikes improve on held-out even partials when stiffness is transferred from the other strikes of the same key and only scale is fitted to the test strike's odd partials. Pooled RMS decreases from 15.045905 to 1.846125 cents. The raw-source roster, hashes, frozen extracted peaks and offline fold replay are retained; an independent scalar fit rechecked all 20 folds. This is one additional instrument, not 20 independent instruments, not training on another piano, and not a Railsback measurement. No duplicate R1 credit.
