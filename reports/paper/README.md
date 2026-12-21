# 2027 MCM Training · Problem C

本目录包含英文论文的排版源码、17 张已定稿的图和计算缺失情况所需的两份汇总表。单独解压即可生成 PDF，无需访问 GitHub，也不需要题目的原始数据。完整模型及计算过程位于另一个压缩包 `MCM_Problem_C_Analysis.zip`。

## 在 Windows 上重新排版

建议使用 Python 3.12。在解压后的本目录打开 PowerShell 并运行

```powershell
py -3.12 -m venv .paper-env
& .paper-env/Scripts/python.exe -m pip install -r requirements.txt
& .paper-env/Scripts/python.exe build.py
```

默认输出为同目录的 `MCM_Problem_C.pdf`。可传入自定义输出路径，例如 `build.py revised.pdf`。字体默认取自 Windows Fonts 中的 Cambria、Calibri 和 Georgia（含粗斜体）。如使用其他目录，请先设置环境变量 `PAPER_FONTS` 指向含相同文件名的字体目录。包内不分发字体。

## 编辑与复核

| 文件 | 内容 |
| --- | --- |
| front.py | 标题、摘要、研究设计、参考文献、AI 使用披露 |
| part_a1.py | 第 1 问，第 4–8 页 |
| part_a2.py | 第 2 问，第 9–11 页 |
| part_b.py | 第 3 问，第 12–16 页 |
| part_c.py | 第 4 问，第 17–21 页 |
| memo.py | 第 5 问，两页政策备忘录 |
| build.py | 页面布局、目录跳转、摘要与样本条形图、第 5 页字段审计和 Cramér’s V 计算 |
| figures/ | 论文图 1–17 的原始 PNG |
| data/ | 全部 62 个字段的缺失情况及分组汇总 |

当前版计入页数 24 页，包含摘要、目录、正文、备忘录和文献。第 25 个物理页面为单独编号的 AI 使用报告。每页内容按固定页码组织，修改文本后请检查控制台输出的正文字号、底部间距和渲染结果。更换数据时请同时复核正文数字、表格和图注。

训练稿按题面使用英文，未提供参赛队号。AI 披露仅涵盖本次协作中可确认的使用情况。
