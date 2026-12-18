# 2027 MCM Problem C — 公共数据清洗与接口说明 (`data_notes.md`)

- **维护人**：任务 A（数据处理与影响力分析）
- **数据版本**：`v1.0`（基于官方 `notable_ai_models(1950-2026).csv`）
- **数据截止日期**：`1950-07-02` 至 `2026-11-10`（共 **1,102** 行 × **74** 列，前 62 列与原始文件完全一致）
- **文件编码**：UTF-8（`models_clean.csv`、`change_log.csv`）
- **清洗脚本入口**：`scripts/01_clean_and_eda.py`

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

- `org_category`：由 `has_industry` / `has_academia` / `organization_type` 归纳的互斥机构类别（`Industry Only` / `Academia Only` / `Industry-Academia Collab` / `Government/Collective` / `Unknown`）。
- `domain_grouped`：Top 8 主领域 + `Other`。
- `era_bin`：年代分段（`1950-1999`, `2000-2011`, `2012-2017`, `2018-2021`, `2022-2026`）。
- `log10_citations_p1`：$\log_{10}(\text{citations} + 1)$，妥善处理 3 条 `citations == 0` 记录。
- `anomaly_flag`, `anomaly_reason`：对数尺度 IQR（1.5×IQR）与 MAD Modified Z-score（$|M_i| > 3.5$）联合检测出的统计极值标记（共 31 个模型 41 条记录，均已核验为前沿大算力或早期历史小模型，**予以保留**，队友可按需做敏感性剔除测试）。
- `log10_parameters_imputed_mice`, `log10_compute_imputed_mice`, `log10_citations_p1_imputed_mice`：基于 MICE（$m=5$）在对数尺度下的多重插补合并值，**仅推荐用于稳健性检验**，主分析请使用原始观测列。
- `parameters_source_flag`, `compute_source_flag`, `citations_source_flag`：标记每行对应指标为 `observed` 或 `imputed_mice`。

---

## 4. 去重与异常值判定准则

1. **去重检查**：全表 0 条完全重复行，0 条 `model` 主键重复。归一化模型名检测出 2 对近似命名（`DeepLabV3` vs `DeepLabV3+`、`PointNet` vs `PointNet++`），经核对均为不同年份发布的独立迭代版本，予以保留并记录于 `change_log.csv`；同一论文/链接下包含多个不同参数规模的模型（如不同尺寸的同家族模型）属于合理条目，予以保留。
2. **异常值处理原则**：AI 模型规模呈跨数量级指数扩张，直接删除高算力极值（如 `GPT-6 Astra` $9.4\times 10^{26}$ FLOP）会严重低估前沿趋势；因此采取**“标记保留 + 敏感性检验”**策略。
