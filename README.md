# MCM_training1

杭州电子科技大学 MCM 集训赛题 1 · Python 和 MATLAB 协作仓库

**第一次用 GitHub？** 先接受仓库邀请，再看[第一次提交指南](CONTRIBUTING.md)。只改文字可以直接用网页，写代码推荐用 GitHub Desktop。

## 我们会用到的 GitHub 功能

我们把大家确认过的版本放在 `main` 主分支。开始一项独立任务时，先同步 `main`，再从它建自己的分支。比如一个人在 `data/clean` 清洗数据，另一个人在 `model/q1` 写第一问的模型，两边可以同时进行。

| 操作 | 什么时候用 |
| --- | --- |
| **Pull（拉取）** | 开工前，把 GitHub 上当前分支的更新拉到电脑。 |
| **Branch（分支）** | 选一个已有分支作为起点，开一条新分支，专门做一件事。合并前，你在新分支上的提交不会改变原分支。 |
| **Commit（提交）** | 完成一小步就记一个版本，写清改了什么，比如“补齐缺失日期”。 |
| **Push（推送）** | 把本地提交上传到 GitHub，队友就能在你的分支看到它。网页上提交时这一步已完成。 |
| **Pull Request（PR，合并请求）** | 请队友检查改动。`base` 选要合入的目标分支，`compare` 选带着改动的来源分支。 |
| **Merge（合并）** | 大家确认后，把改动并入目标分支。要交给全队使用时，目标选 `main`。 |

**个人分支也能再开分支。** 比如你在 `model/q1` 写好了基础模型，想比较两种算法，就可以从这个版本分别开两个实验分支。选好方案后，先合回 `model/q1`，再把完整的第一问合入 `main`。[查看分支示例和 PR 方向](CONTRIBUTING.md#从自己的分支再开分支)

**改文件前，先确认自己在任务分支上。** 如果两人都要改同一个文件，先约好各自负责哪一段。遇到冲突，保留双方的修改，找队友一起处理。

## 跑通第一个例子

克隆后，打开能同时看到 `python`、`matlab` 和 `data` 的文件夹，这就是仓库根目录。任选一种方式读取[演示数据](data/sample.csv)，无需第三方 Python 包或额外的 MATLAB 工具箱。

| 工具 | 在仓库根目录运行 |
| --- | --- |
| [Python 3](python/run_example.py) | 在终端输入 `python python/run_example.py`。如果找不到 `python`，用已安装的命令替换它，比如 `python3.12 python/run_example.py` 或 `python3 python/run_example.py`。 |
| [MATLAB](matlab/run_example.m) | 在命令窗口输入 `run('matlab/run_example.m')`，或直接打开该脚本点 **Run**。 |

两边的预期输出都是 `n = 3, mean = 12.00`。样本值为 10、12、14，仅用于检查环境。

## 文件放在哪里

| 目录 | 放什么 | 新文件会出现在 Git 的改动列表中吗 |
| --- | --- | --- |
| [python/](python/) | Python 脚本和 Jupyter 笔记本 | 是 |
| [matlab/](matlab/) | MATLAB 脚本和函数 | 是 |
| [data/](data/) | 可共享的小样本和[数据说明](data/README.md) | 是，`local/` 除外 |
| [data/local/](data/local/) | 只在本机使用的数据 | 否 |
| [outputs/](outputs/) | 运行生成的临时图表、模型和中间结果 | 否 |
| [figures/](figures/) | 筛选后要交给队友使用的图 | 是 |

[.gitignore](.gitignore) 会让本地 Git 忽略虚拟环境、自动备份和上面标为“否”的内容。已被 Git 跟踪的文件仍会记录修改。手动在网页上传文件时，也要自己检查，别把密钥、私有数据或整个虚拟环境传上来。
