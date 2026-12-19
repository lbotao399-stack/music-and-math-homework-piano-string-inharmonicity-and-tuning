# 课程报告：提交与复算

[报告正文](../REPORT.md)按题面三问组织；[组内听辨说明](LISTENING_REVIEW.md)和原始推导另附。报告的数据与图标明来源：合成模型、公开钢琴录音、听辨演示。原始录音不随仓库分发；公开数据集的来源和复算入口见正文。组员姓名、课程要求的分工或听辨记录，须由实际组员另行确认，不在自动构建中填写。

## 离线复现

从仓库根目录创建 Python 3.12 虚拟环境：

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install --only-binary=:all: -r requirements-ci.txt
bash report/replay_offline.sh
```

脚本执行已有测试、对照已收录的数据，并在临时目录重建两组核心合成结果。测试阶段不下载录音；从原始音频复算是另一层验证，需另外下载数据。

## 构建提交 PDF

在 Ubuntu 上安装 `pandoc texlive-xetex texlive-latex-extra texlive-fonts-recommended lmodern inkscape fonts-noto-cjk poppler-utils`。在仓库根目录运行：

```sh
bash report/verify_pdf.sh /tmp/music-report
```

输出为 `音乐与数学-第1题-课程报告.pdf`。检查文件可在 Poppler 中读取、三问和文献均出现在提取文本中。手动提交前再确认课程封面要求、作者信息和文件名；本仓库不代填未确认的身份信息。

CI 构建的 PDF 将其仓库链接指向该次执行的提交；本地也可用 `REPORT_REF=<提交 SHA>` 固定引用。若未设置，PDF 里的链接指向报告分支。
