# 88 键逐键检验：MAPS ENSTDkCl 强奏录音

在取波形前固定 MIDI 21–108，逐键取唯一的普通两秒强奏 F 样本，不按录音质量或结果选择。每个 WAV 样本通过 ZIP CRC、检查立体声格式并记录 SHA-256；88 个哈希均不同。只保存[数值表](../data/maps-full-keyboard-holdout.csv)，不重新分发录音。沿用原 MAPS 双声道双时窗、1–8 阶、6 cent/0.003 峰筛及奇数阶拟合／偶数阶留出。不同键的踏板条件不完全相同，本次不从中估计踏板或力度效应。

| MIDI 键区 | 可评 / 全部 | 刚弦胜 / 负 / 数值持平 |
|:--|--:|--:|
| 21–47 | 27 / 27 | 26 / 0 / 1 |
| 48–71 | 24 / 24 | 24 / 0 / 0 |
| 72–95 | 15 / 24 | 14 / 1 / 0 |
| 96–108 | 0 / 13 | — |
| 全部 | 66 / 88 | 64 / 1 / 1 |

把留出 RMS 差绝对值小于 1e−6 cent 视为数值持平：B0 两值仅差 2.7e−9 cent；F6 的误差确实由 0.547 升到 2.385 cent。22 个无法评估的键不算胜或负。音区越高，原峰筛越难得到足够的成对频率；高于奈奎斯特频率的阶次也不构成可测数据。九个门槛组合的逐键比较是敏感性诊断，不是独立实验（CSV 的胜负列按浮点严格大小，未作近零容差）。实际键的留出并不估计真实整琴调律师的偏好，也不是 88 个键实际调律偏移的测量；这里的模型仍仅在可评录音内检验偶数阶。

复算：`OPENBLAS_NUM_THREADS=1 python -m scripts.maps_full_keyboard_holdout --out data/maps-full-keyboard-holdout.csv --workers 8`。每个 worker 从原 MAPS ZIP 按字节范围读取所需成员，不下载全档案。范围请求、档案大小和 ZIP 完整性均由代码检查。单机任务可降低 worker 数，不会改变输出顺序。

For a separate piano and a different holdout design, see [the Plath concert-grand four-key benchmark](PLATH_CROSSCHECK.md).
