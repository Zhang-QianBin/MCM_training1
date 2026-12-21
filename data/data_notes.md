# 2027 MCM Problem C — 公共数据清洗与接口说明 (`data_notes.md`)

- **维护人**：任务 A（数据处理与影响力分析）
- **数据版本**：`v1.0`（基于官方 `notable_ai_models(1950-2026).csv`）
- **数据截止日期**：`1950-07-02` 至 `2026-11-10`（共 **1,102** 行 × **74** 列，前 62 列与原始文件完全一致）
- **文件编码**：UTF-8（`models_clean.csv`、`change_log.csv`）
- **清洗脚本入口**：`python/01_clean_and_eda.py`（在仓库根目录运行 `python python/01_clean_and_eda.py`）

---

## 1. 交付文件清单

| 文件路径 | 说明 |
| :--- | :--- |
| `data/models_clean.csv` | 公共主表（一行一模型）。保留原始 62 列与原始缺失值，额外追加 12 个清洗/分组/异常标记与 MICE 插补列，供 B、C 队友按各自小问动态筛选。 |
| `data/change_log.csv` | 逐行变更与审计记录（45 条），记录近似重复核查与统计异常值标记的模型名、字段、旧值/新值、判定理由及来源。 |
| `data/data_notes.md` | 本文档，说明字段口径、单位、缺失编码、去重与异常值判定准则。 |

---

## 2. 关键字段接口核对

| 用途 | 字段名 | 口径与核对结果 |
| :--- | :--- | :--- |
| **主键与时间** | `model`, `publication_date`, `publication_year` | `model` 100% 唯一（1,102 个）；无越界日期，严格落在 `1950-07-02` 至 `2026-11-10`。 |
| **规模指标** | `parameters`, `training_compute_flop` | 总参数个数与总训练 FLOP（非 FLOP/s）；所有非缺失值严格 `> 0`（546 条算力，734 条参数）。 |
| **标签与开放** | `is_frontier_model`, `is_open_weights`, `open_model_weights` | 前沿模型按题给值（124 个 True）；`is_open_weights` 与 `open_model_weights` 100% 一致（True/Yes=350，False/No=498，**未知 254 条保留为空 `NaN`**）。 |
| **领域与机构** | `primary_domain`, `organization_type`, `has_industry`, `has_academia` | 保留原列，企业与高校联合参与时两项均为 `True`；新增标准化列 `org_category` 与 `domain_grouped` 便于分组建模。 |
| **成本与数据** | `training_compute_cost_2023_usd`, `training_dataset_size` | 成本统一为 2023 年不变美元（缺失率 83.7%，**切勿全局删行**，请仅在涉及成本的小问单独筛选）；**注意**：`training_dataset_size` 跨模态单位不同（tokens/images/samples），跨模态比较需谨慎。 |
| **复核与分组** | `confidence`, `is_finetune`, `base_model`, `active_parameters`, `training_code_accessibility` | 全部原样保留，便于 Task 3/4 区分估算可信度、微调模型、稀疏 MoE 架构及训练代码开放状态。 |

---

## 3. 新增列说明（`models_clean.csv` 第 63–74 列）

- `org_category`：按**企业/高校二维参与情况**归纳的互斥分类，用于第 1、2 问回归与分组：
  - `Industry Only`：有企业参与且无高校参与（其中 7 条同时含政府或研究团体）；
  - `Academia Only`：有高校参与且无企业参与（其中 11 条同时含政府或研究团体）；
  - `Industry-Academia Collab`：企业与高校共同参与；
  - `Government/Collective`：既无企业也无高校，仅含政府或研究团体；
  - `Unknown`：原始 `organization_type` 缺失。
  - **重要提示**：统计高校总参与率或企业总参与率时，请直接使用原始布尔列 `has_academia` / `has_industry`。
- `domain_grouped`：Top 8 主领域 + `Other`。
- `era_bin`：年代分段（`1950-1999`, `2000-2011`, `2012-2017`, `2018-2021`, `2022-2026`）。
- `log10_citations_p1`：$\log_{10}(\text{citations} + 1)$，妥善处理 3 条 `citations == 0` 记录。
- `anomaly_flag`, `anomaly_reason`：对数尺度 Tukey IQR（1.5×IQR）与 MAD Modified Z-score（$|M_i| > 3.5$）**取并集（任一命中即标记）**检测出的统计极值标记，共 31 个模型 41 条记录（精确构成：**19 条低参数量 + 19 条低训练计算量 + 3 条零引用**）。所有记录均已核验并保留，**请下游按触发字段分别判断是否处理，切勿因零引用或单字段标记而整行删除有效规模记录**。
- `log10_parameters_imputed_mice`, `log10_compute_imputed_mice`, `log10_citations_p1_imputed_mice`：第 1 问方案 C 的五份插补对数值逐格平均，**仅作描述统计对照**。主分析保留原始观测。均值列不能体现插补间不确定性，禁止以单次回归替代第 2 问的合并推断。
  - **插补配置**：目标列为上述 3 个对数指标；辅助特征为 `publication_year`, `domain_grouped`, `org_category`, `is_frontier_model`, `has_industry`, `has_academia`, `log10_training_dataset_size`（辅助特征缺失以中位数填补）；随机种子 `seed=2027`，链式迭代 `max_iter=15`，采用 Bayesian Ridge-like 后验抽样生成 $m=5$ 套完整数据并逐格取算术平均。
  - **物理下界与适用性**：已对插补值施加物理下界约束（$\log_{10}(\text{parameters}) \ge 0$、$\log_{10}(\text{compute}) \ge 0$、$\log_{10}(\text{citations}+1) \ge 0$），避免早期非神经网络/规则系统（如 1968 年 `GLEE`）出现 `< 1` 个参数的非物理估计；同时需注意早期符号系统本身未必适用现代参数量口径。
  - **滚动回测防泄漏提示**：当前表中的 `*_imputed_mice` 基于 1950–2026 全样本拟合；第 4 问主分析使用原始观测。若要在滚动回测中比较插补方案，请在每轮中仅使用训练截止年及以前样本调用 `run_mice_imputation()` 重新拟合，避免引入未来信息。
- `parameters_source_flag`, `compute_source_flag`, `citations_source_flag`：标记每行对应指标为 `observed` 或 `imputed_mice`。

---

## 4. 去重与异常值判定准则

1. **去重检查**：全表 0 条完全重复行，0 条 `model` 主键重复。归一化模型名检测出 2 对近似命名（`DeepLabV3` vs `DeepLabV3+`、`PointNet` vs `PointNet++`），经核对均为不同年份发布的独立迭代版本，予以保留并记录于 `change_log.csv`；同一论文/链接下包含多个不同参数规模的模型（如不同尺寸的同家族模型）属于合理条目，予以保留。
2. **异常值处理原则**：AI 模型规模呈跨数量级指数扩张，直接删除高算力极值（如 `GPT-6 Astra` $9.4\times 10^{26}$ FLOP）会严重低估前沿趋势；因此采取**“标记保留 + 敏感性检验”**策略。

---

## 5. 运行环境与数值复现基准

- **原公共表生成环境**：Windows 10/11，Python `3.11.8`，`numpy==2.4.6`，`pandas==2.3.3`，`scipy==1.17.1`，`matplotlib==3.10.7`（脚本已将 `boxplot` 的 `labels=` 更新为 `tick_labels=`，兼容 Matplotlib `3.9`–`3.11+`）。
- **跨环境确定性改进**：MICE 后验参数抽样已由 `rng.multivariate_normal`（默认底层 SVD 分解，跨 BLAS/NumPy 版本存在奇异向量符号歧义）改为数学上唯一确定的 **Cholesky 分解**（`np.linalg.cholesky`），大幅提升跨环境数值一致性。
- **复核基准**：主分析以原始观测列为准（100% 确定性一致）；敏感性对照若需与本表完全逐格对齐，可直接读取已固化的 `data/models_clean.csv`。

## 6. 论文修订版复现

在仓库根目录安装 Python 3 和 python/requirements.txt 中的包。将题给原表放在 data/local 目录，然后依次执行以下命令。

~~~powershell
python -m pip install -r python/requirements.txt
python python/01_clean_and_eda.py
python python/02_influence_regression.py
python python/check_q1_q2.py
~~~

本轮核验环境为 Python 3.12.10、NumPy 2.3.5、pandas 3.0.1、SciPy 1.16.3、Matplotlib 3.10.7。两份公共 CSV 为 UTF-8，使用原发布版 CRLF 换行，以保持 B 依赖的文件指纹。表格输出到 outputs/tables，图表输出到 figures。第 2 问也可单独读取现成的公共表运行。

- 第 1 问的 table1a_missing_by_group.csv 按年份、年代、机构和权重状态分别列出 62 个字段的缺失数量与比例。table1c_weight_comparisons.csv 报告每个指标各自的有效组数、原单位中位数和双侧 Mann–Whitney 检验结果。
- 第 2 问的 table2b_diagnostics.csv 对应完整模型的拟合和诊断。table2b_model_comparison.csv 的 RMSE_in_sample 来自变量选择后的同样本 OLS 重拟合。完整模型用于条件关联解释，9 项精简模型用于辅助呈现。
- 第 2 问从原始观测重新插补。使用方案 C 的三个目标及辅助变量，并增加“开放权重”“权重状态未知”两个指示变量。种子 2027，每份 15 轮，独立生成 20 份完成数据，各自按完整模型回归。table2c_mi_draws.csv 保存各次估计及 HC3 标准误，table2c_mi_pooled.csv 列出平均系数、组内平均方差 U、组间样本方差 B、合并标准误、近似自由度、双侧 p 值和区间。按 Rubin 规则，合并方差为 U + 1.05B，自由度近似为 19(1+U/(1.05B))²。table2c_stability_comparison.csv 对应表 5。table2c_mi_seed_check.csv 另含种子 2028 和 2029 的两次完整复算。
- 插补依赖给定协变量后的缺失机制及模型假设。跨模态训练数据量的单位不一致，且未披露情况可能与未观测规模相关。因此插补仅供敏感性对照。预测和分类任务不可直接使用全时期、含标签的插补结果。

[第 1 问](../docs/q1/paper.md) · [第 2 问](../docs/q2/paper.md) · [合稿核对](../docs/q1_q2_review.md) · [第五问素材](../docs/q5_inputs_from_A.md)
