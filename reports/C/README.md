# 任务 C 交付与复现

## 数据与软件环境

- 本题源文件放置在仓库根目录下的 `data/local/notable_ai_models(1950-2026).csv`。原始题包 1,102 行 × 62 列，数据截止日为 2026-11-10。交付包不含该原始文件、A 公共清洗表或本地验收目录，使用前请将原题附件放入指定路径。
- A 的公共数据接口为 `data/models_clean.csv`（1,102 行 × 74 列），保留原始观测列。可按[完整复现包](../2026_MCM_training/2026_MCM_training_Analysis.zip)中的指引从原始附件重新生成。第 3 问的验证说明见 [Q3 验收记录](../../docs/q3_review.md)。
- 在仓库根目录 PowerShell 执行。Python 3.12，numpy 2.5.5、scipy 1.18.1、matplotlib 3.11.2，依赖见 `python/requirements-q4a.txt`。C 中计算与制图是确定性的，不使用随机种子。
- A 的全样本 MICE 结果没有用于本次第 4 问预测，避免未来信息进入滚动回测。

```powershell
py -3.12 -m venv .venv
& .venv/Scripts/python.exe -m pip install -r python/requirements-q4a.txt
& .venv/Scripts/python.exe python/q4a_final.py
& .venv/Scripts/python.exe python/q4b.py
& .venv/Scripts/python.exe python/q5.py
& .venv/Scripts/python.exe python/q5_plot.py
& .venv/Scripts/python.exe python/q5_memo_pdf.py
```

若本机已安装 Python 3.12 且可通过 python 命令启动，也可用 python -m venv .venv 创建环境。已有 .venv 时前两行无需重复执行。备忘录 PDF 由 Markdown 生成，使用 Windows 自带的微软雅黑字体，其嵌入字体临时文件位于 outputs/q5。按上面的命令顺序运行即可使用原始附件完成任务 C。定稿入口 q4a_final.py 依赖 python/q4a.py 中的年度统计及数据读写函数，须一并保留。原有 q4a.py 直接运行结果及教学笔记中的预测仅供学习和比较，论文采用 q4a_final.py 的结果。若已获得 A 的公共清洗文件，另行运行以下命令交叉验证并保留原始结果。

```powershell
& .venv/Scripts/python.exe python/q4a_final.py --source data/models_clean.csv --out outputs/q4a_final/clean --no-figures
```

## 交付内容

| 内容 | 正文与代码 | 数据和图 |
| --- | --- | --- |
| 4(a) 增长与预测 | [4a.md](4a.md)，[q4a_final.py](../../python/q4a_final.py) | `outputs/q4a_final` 中 annual、forecast、forecast_include2026、adaptive_backtest、model_comparison、diagnostics、sensitivity 七张表；[最终预测图](../../figures/q4a_final_forecast.png) |
| 4(b) 词元估算 | [4b.md](4b.md)，[q4b.py](../../python/q4b.py) | [架构证据](../../data/q4b_dense_evidence.csv)，`outputs/q4b/estimates.csv`、`leave_one_family_out.csv`、`summary.json`；[词元规模图](../../figures/q4b_scaling.png) |
| 5 政策备忘录 | [5_memo.md](5_memo.md)，[两页 PDF](5_memo.pdf)，[q5.py](../../python/q5.py)，[q5_plot.py](../../python/q5_plot.py) | `outputs/q5` 中院校、地域统计表；[高校与地域图](../../figures/q5_affiliation.png) |

## 关键验收数字

- 4(a)：1990–2026 年 1,059 个模型，参数和算力记录分别 707、523 条，两项均有 463 条。以 2025 年为主预测截止年，2030 参数量点值约 1.685×10¹²（经验预测带 2.106×10¹⁰ 至 1.348×10¹⁴）；算力约 2.538×10²⁷ FLOP（1.770×10²⁴ 至 3.641×10³⁰）。详见预测表与历史覆盖率。
- 4(b)：正有限参数和算力共 481 条；来源确认 9 例稠密文本预训练模型。词元估算中位值约 1.406 万亿。8 例资料可供核对，因训练计算量可能由词元反推，误差不可当作公式的独立验证。
- 5：高校参与使用题给 `has_academia`，包含高校参与产学合作；机构类型未知 20 条，表中同时给全样本与已知分母。2015–2019 年 121/237（51.05%），2023–2025 年 70/328（21.34%）。国家字符串按分号切分、去空和重复；每条有 k 个不同国家的模型给各国 1/k 份，故各国份额和等于国家已知记录总数。国家未知 20，168 个模型涉及多个国家。2026 年之前的完整年段用于近期参与变化比较。原始数据与 A 公共表重新运行所得五张 CSV 的 SHA-256 逐文件完全相同。任何国家的参与数是涉及该国的模型数，故跨国模型可能计入多个国家参与数；首国对照使用原始 `primary_country`。高校参与模型的地域表描述其模型合作涉及的全部国家，无法单凭所在国列表识别哪一国的参与机构是高校。2026 仅至 11 月 10 日。图 A 仅显示已观测年份，年度全无已知机构/国家的比例留空；图 B 以已知国家模型作分母。

统计表：`annual_academia.csv` / `period_summary.csv` 是按年及按时段的高校与跨国合作汇总；`country_annual.csv` / `country_period.csv` 给各国家逐年和时段份额、参与数、首国数；`country_academia_period.csv` 限高校参与记录。图表不将未知机构或国家默认为已知类别。

## AI 使用记录

使用 OpenAI GPT-6.2 Sol 辅助拟定模型、生成与修订 Python 代码、数据统计、撰写报告与生成图表；主会话按题面、原始数据与 A/B 交接材料验收。4(b) 使用模型作者原始论文进行架构和词元证据核对，具体来源见架构证据 CSV。[英文合稿](../2026_MCM_training/2026_MCM_training.pdf)的最后一页单列 AI 使用披露。
