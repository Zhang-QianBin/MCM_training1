# 第一次把修改交给队友

先用收到邀请的 GitHub 账号接受邀请，打开[集训仓库](https://github.com/Zhang-QianBin/MCM_training1)。如果看到 404，先核对账号和邀请状态。

**网页和 GitHub Desktop 任选一种。** 提交后，两种方式都在网页上开 PR。

## 方式一　在网页上改一段文字

两个人可以各选一行练习，避免改到同一处。

| 新分支名 | 修改哪个文件 | 练习内容 |
| --- | --- | --- |
| `docs/data-notes` | `data/README.md` | 补充样本中 `value` 的最小值和最大值 |
| `docs/run-notes` | 根目录的 `README.md` | 在“跑通第一个例子”下记录使用的工具版本和运行结果 |

下面以第一行为例。选第二行的同学换成自己的分支名、文件和提交说明即可。

1. 在仓库的 **Code** 页，点文件列表上方的 `main`，输入 `docs/data-notes`。选择从 `main` 创建这个新分支的 **Create branch**。
2. 确认左上角已经显示 `docs/data-notes`。从当前文件列表依次打开 `data` → `README.md`，点铅笔图标。在第一段末尾补上“示例值最小为 10，最大为 14。”
3. 点 **Commit changes…**，写一句“补充样本取值范围”。确认提交到 `docs/data-notes`，再点 **Commit changes**。接着跳到下方的“在网页上开 PR”。

## 方式二　用 GitHub Desktop 写代码

第一次先装好 [GitHub Desktop](https://desktop.github.com/)，登录受邀账号。在仓库网页点绿色的 **Code** → **Open with GitHub Desktop**，选一个本地目录，点 **Clone**。这一步会把仓库复制到电脑，只做一次。

1. **同步主分支。** 在 Desktop 顶部点 **Current Branch**，选 `main`。点 **Fetch origin** 检查更新。如果出现 **Pull origin**，再点它下载更新。
2. **建自己的分支。** 点 **Current Branch** → **New Branch**，从 `main` 创建分支。比如写第一问模型就叫 `model/q1`。确认顶部分支名已经切换。
3. **修改并运行。** 用编辑器打开刚才克隆的目录。保存代码并运行，检查数值或图表是否符合预期。
4. **提交到电脑。** 回到 Desktop 的 **Changes**，逐个看差异，只勾选这次需要的文件。在 **Summary** 写“加入第一问的基准模型”，确认提交按钮指向自己的分支，再点 **Commit**。
5. **上传到 GitHub。** 新分支第一次点 **Publish branch**，后续有新提交时点 **Push origin**。此时队友可以看到你的分支，`main` 还没变。

## 在网页上开 PR

1. 打开仓库的 **Pull requests** → **New pull request**。如果看到 **Compare & pull request**，也可以直接点它。
2. 看清方向。左边 **base** 选要接收改动的分支，上面的例子里选 `main`。右边 **compare** 选你刚才修改的分支。往下看差异，绿色表示新增，红色表示删除。
3. 点 **Create pull request**，填标题和说明。写清改了什么、队友怎么验证、哪里需要帮忙。再点 **Create pull request**，把 PR 链接发给队友。
4. 队友在 **Files changed** 检查改动并留言。需要修改时，在**原分支**继续提交并推送，PR 会自动更新。无需再开一个。
5. **只做练习**时，标题前标上“练习”，看完差异点 **Close pull request**，练习内容就不会进 `main`。**正式改动**经大家确认后，由商量好的队友点 **Merge pull request** → **Confirm merge**。看到 **Merged** 就说明改动已经进了 **base** 指定的分支。
6. 合并后切回目标分支查看结果。网页刷新即可，Desktop 用户再做一次 **Fetch origin** 和必要的 **Pull origin**。

## 从自己的分支再开分支

假设你在 `model/q1` 上写好了第一问的数据处理和评估代码，想用同一批数据比较线性回归和随机森林。先在 `model/q1` 提交并推送基础代码，再从同一个版本分别开两个实验分支。

```text
main
└── model/q1        第一问的基础代码
    ├── exp/linear  试线性回归
    └── exp/forest  试随机森林
```

- **网页**　先切到 `model/q1`，再打开分支菜单，输入 `exp/linear`。确认创建选项里写着从 `model/q1` 创建。
- **GitHub Desktop**　切到 `model/q1`，点 **Current Branch** → **New Branch**，在 **Create branch based on…** 中选 `model/q1`。新分支第一次上传时点 **Publish branch**。

**建第二条分支前，记得切回 `model/q1`**，再创建 `exp/forest`。这样两种算法都从相同的基础代码起步。图中的连线表示从哪里开始，各分支后续的提交不会自动同步。

如果最后选了随机森林，可以分两次开 PR。

| 目的 | 左边 base（合到哪里） | 右边 compare（改动来自哪里） |
| --- | --- | --- |
| 先把选中的算法合回个人分支 | `model/q1` | `exp/forest` |
| 确认第一问完整可用后，再交给全队 | `main` | `model/q1` |

第一次合并后，`main` 还没变。没选中的 `exp/linear` 可以保留作对照，无需合并。

## 遇到问题先看这里

| 现象 | 处理办法 |
| --- | --- |
| 我提交了，队友却看不到 | Desktop 里检查是否还要点 **Publish branch** 或 **Push origin**。请队友在网页切到你的分支，或直接打开 PR。 |
| 写到一半才发现自己在 `main`，还没提交 | 在 Desktop 从当前 `main` 创建自己的分支。如果弹窗询问，选择 **Bring my changes** 把修改带过去，再核对 **Changes**。 |
| 队友的改动已合并，但我的旧分支里没有 | 老分支不会自动同步 `main`。先提交自己的工作，切到 `main` 拉取更新，再切回自己的分支，在 **Current Branch** → **Choose a branch to merge into …** 中选 `main`，合并后推送。 |
| PR 显示 **conflicts** | 两边的改动需要人工确认。把 PR 链接和冲突文件名发给队友，一起决定怎么保留。先别丢弃修改或强制推送。 |

同一份 `.mlx`、`.mat` 或 `.xlsx` 很难按行合并。建议先说好谁来改，能拆分的 MATLAB 代码优先放进不同的 `.m` 文件。

更多图解见 GitHub 官方的[网页操作](https://docs.github.com/zh/get-started/using-github/hello-world)、[桌面端分支管理](https://docs.github.com/en/desktop/making-changes-in-a-branch/managing-branches-in-github-desktop)、[创建 PR](https://docs.github.com/zh/pull-requests/how-tos/create-pull-requests/creating-a-pull-request)和[同步分支](https://docs.github.com/en/desktop/working-with-your-remote-repository-on-github-or-github-enterprise/syncing-your-branch-in-github-desktop)。
