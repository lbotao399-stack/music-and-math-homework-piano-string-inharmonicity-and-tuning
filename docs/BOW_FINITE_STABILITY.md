# 曲率不为零时：有限振幅周期轨道的稳定性

沿用[二模态弦及局部正规形](BOW_SATURATION.md)，这次直接求解原四维方程。设 `q` 是两个模态的位移，`w` 是速度，`p=(sqrt(5/8),sqrt(15/16))`，弓点速度为 `v=pᵀw`。弓点力取 `F=(4/125+ε)v+βv²−v³`，所以 `q'=w, w'=−Kq−Dw+pF`，其中 `K=diag(1,4.41), D=diag(.02,.03)`。这些都是原合成模型的无量纲变量。

分别追踪靠近低、高频率起振的周期轨道。对于第 `j` 支，令初始主坐标为 `q_j=A>0`、初速度为零，检验这是该坐标的局部极大点。未知量是另一个坐标及其速度、轨道周期和增益；射击求一周后回到初态。以 `A` 而不是 `ε` 作为扫描参数，这样可以比较出现转折的区段。

沿周期轨道同时积分变分方程，得到一周线性映射。舍去时间平移对应的单位乘子，另一个实乘子与复共轭对的增长率 `log|μ|/T` 分别称为径向、横向指数。负值表示对应小扰动衰减。检查轨道闭合、单位乘子、Liouville 行列式及两次精细化。60 个样本的最大相对闭合残差为 `5.01e−11`，两次精细化变化最大为 `8.62e−10`。另在四个代表点上直接对一周流映射做对称差分，两种间距 Richardson 外推；四个指数与变分方程的差均小于 `4.6e−10`。靠近零的指数不用于断言稳定性。

| 主导分支 | β | A | ε (10⁻⁶) | 径向指数 (10⁻⁶) | 横向指数 (10⁻⁶) |
| :-- | --: | --: | --: | --: | --: |
| 低频 | 5.3 | .0060 | 1.099 | −.509 | −24.800 |
| 低频 | 5.3 | .0090 | 1.636 | −.0696 | −56.627 |
| 低频 | 5.3 | .0120 | .731 | +2.863 | −103.413 |
| 高频 | 5.0 | .0048 | 85.839 | −80.518 | −1.115 |
| 高频 | 5.3 | .0048 | 87.720 | −82.290 | +1.428 |

低频支的曲线出现有限振幅转折，同时出现径向失稳；这是原四维模型的数值证据，不是对精确分岔点的证明。高频支在相同截面振幅、不同曲率（因而这里增益也不同）的比较中，横向指数改变符号。结果没有模拟粘滑或 Helmholtz 运动，也不验证真实乐器或判断全局吸引域。

复算完整 [60 点表](../data/bow-finite-stability.csv) 与差分对照：

```sh
OPENBLAS_NUM_THREADS=1 python -m scripts.bow_finite_stability --csv data/bow-finite-stability.csv
OPENBLAS_NUM_THREADS=1 python -m scripts.bow_finite_stability_check
```

See also the [external real-attacks supplement](BOW_EMPIRICAL_PLAYABILITY.md). Its held-out playability result is not a validation of the periodic-orbit stability calculation above.
