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

## 2. 关键字段接口核对（对齐 `A任务.docx`）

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
- `log10_parameters_imputed_mice`, `log10_compute_imputed_mice`, `log10_citations_p1_imputed_mice`：基于 MICE（$m=5$）在对数尺度下的多重插补合并值，**仅推荐用于全样本截面敏感性对照**，主分析请使用原始观测列。
  - **插补配置**：目标列为上述 3 个对数指标；辅助特征为 `publication_year`, `domain_grouped`, `org_category`, `is_frontier_model`, `has_industry`, `has_academia`, `log10_training_dataset_size`（辅助特征缺失以中位数填补）；随机种子 `seed=2027`，链式迭代 `max_iter=15`，采用 Bayesian Ridge-like 后验抽样生成 $m=5$ 套完整数据并取 Rubin 均值合并。
  - **物理下界与适用性**：已对插补值施加物理下界约束（$\log_{10}(\text{parameters}) \ge 0$、$\log_{10}(\text{compute}) \ge 0$、$\log_{10}(\text{citations}+1) \ge 0$），避免早期非神经网络/规则系统（如 1968 年 `GLEE`）出现 `< 1` 个参数的非物理估计；同时需注意早期符号系统本身未必适用现代参数量口径。
  - **滚动回测防泄漏提示**：当前表中的 `*_imputed_mice` 基于 1950–2026 全样本拟合；若第 4 问使用插补数据做**滚动回测（Rolling Backtest）**，请在每轮回测中仅使用训练截止年及以前样本调用 `run_mice_imputation()` 重新拟合，避免引入未来信息。
- `parameters_source_flag`, `compute_source_flag`, `citations_source_flag`：标记每行对应指标为 `observed` 或 `imputed_mice`。

---

## 4. 去重与异常值判定准则

1. **去重检查**：全表 0 条完全重复行，0 条 `model` 主键重复。归一化模型名检测出 2 对近似命名（`DeepLabV3` vs `DeepLabV3+`、`PointNet` vs `PointNet++`），经核对均为不同年份发布的独立迭代版本，予以保留并记录于 `change_log.csv`；同一论文/链接下包含多个不同参数规模的模型（如不同尺寸的同家族模型）属于合理条目，予以保留。
2. **异常值处理原则**：AI 模型规模呈跨数量级指数扩张，直接删除高算力极值（如 `GPT-6 Astra` $9.4\times 10^{26}$ FLOP）会严重低估前沿趋势；因此采取**“标记保留 + 敏感性检验”**策略。

---

## 5. 运行环境与数值复现基准

- **生成环境**：Windows 10/11，Python `3.11.8`，`numpy==2.4.6`，`pandas==2.3.3`，`scipy==1.17.1`，`matplotlib==3.10.7`（脚本已将 `boxplot` 的 `labels=` 更新为 `tick_labels=`，兼容 Matplotlib `3.9`–`3.11+`）。
- **跨环境确定性改进**：MICE 后验参数抽样已由 `rng.multivariate_normal`（默认底层 SVD 分解，跨 BLAS/NumPy 版本存在奇异向量符号歧义）改为数学上唯一确定的 **Cholesky 分解**（`np.linalg.cholesky`），大幅提升跨环境数值一致性。
- **复核基准**：主分析以原始观测列为准（100% 确定性一致）；敏感性对照若需与本表完全逐格对齐，可直接读取已固化的 `data/models_clean.csv`。
