# 美赛集训第 1 题 · 项目背景

本项目用于杭州电子科技大学美国大学生数学建模竞赛（MCM，美赛）赛题训练。三名队员通过 GitHub 协作，使用 Python 和 MATLAB 完成从理解题意、分析数据、建立模型到检验结果和制作图表的全过程。目标是让队友能复现计算，并能解释模型为什么适合这道题。

- **私有仓库** [Zhang-QianBin/MCM_training1](https://github.com/Zhang-QianBin/MCM_training1)
- **Git 远程地址** `https://github.com/Zhang-QianBin/MCM_training1.git`
- **主分支** `main`，用于汇总团队确认过的成果。

## 新会话如何接着做

1. 阅读 [README.md](README.md)，用 `git status -sb` 和 `git log -5 --oneline` 查看当前分支、未提交的工作和最近进展。保留队友已有的修改。
2. 根据用户当前任务查找题面、附件、[数据说明](data/README.md)和相关代码。区分题目明确给出的条件、团队的建模假设和已经验证的结果。
3. `data/sample.csv` 与两个 `run_example` 脚本只用于检查环境。协作指南中的“第一问”、线性回归和随机森林都是操作示例。实际题号、年份、数据和算法以题面、当前文件和用户说明为准。
4. 默认用中文沟通。解释模型时说明变量含义、单位、关键假设和验证方法。涉及计算时给出输入、运行方式和可复现的结果，注明哪些步骤尚未实际运行。

## 代码与数据

- `python/` 存放 Python 脚本和 Jupyter 笔记本，`matlab/` 存放 MATLAB 脚本和函数。沿用当前任务使用的语言和工具。
- `data/` 存放可共享的数据和来源说明，`data/local/` 存放仅供本机使用的数据。使用相对仓库的路径，保留原始数据。
- `outputs/` 存放可重新生成的中间结果，`figures/` 存放要交给队友使用的图表。`data/local/` 和 `outputs/` 下的工作文件由 Git 忽略。

## 团队协作

两位协作者刚开始使用 GitHub。解释操作时写清当前分支和目标分支，必要时提供网页或 GitHub Desktop 的步骤。详见 [CONTRIBUTING.md](CONTRIBUTING.md)。

独立任务通常从最新的 `main` 建分支。比较多种方案时，可以从同一个个人分支分别创建实验分支，再将选中的方案合回个人分支。开 PR 时，`base` 选接收改动的分支，`compare` 选提供改动的分支。个人任务完成后再向 `main` 提交 PR。
