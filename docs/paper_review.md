# 全球 AI 模型研究　五问合稿说明

建议保留五问的完整论证，优先修正摘要措辞、跨模态插补说明和预测风险披露。第三问的模型、结果和六张图已收入合稿，最该补回的是读图方法与适用范围。本说明区分现稿结论和本次新增的敏感性分析，所有英文建议均供团队核对。

## 先改哪几处

参阅[任务 A 合稿说明](q1_q2_review.md)和[第三问合稿说明](q3_review.md)。

审查对象为 C 上传的英文 PDF、正文源码和分析包。页码按该 PDF。[查看原版 PDF](https://github.com/Zhang-QianBin/MCM_training1/blob/8a966433df75d7928123f3b6ad1bbc83fddebb2e/reports/MCM_Problem_C.pdf)　[查看审查版本](https://github.com/Zhang-QianBin/MCM_training1/commit/8a966433df75d7928123f3b6ad1bbc83fddebb2e)　英文段落均为建议稿。

| 优先级与负责人 | 页码与发现 | 建议动作及验收条件 |
| --- | --- | --- |
| 交稿前 · 三人 | 第 25 页只覆盖共享会话。第 24 页参考文献和前文没有对应的 AI 工具著录、夹注。 | 三人逐项核实实际用过的工具、模型、用途和人工复核。对照项目内规范译文补齐引用与团队实际使用范围。 |
| 高 · A 与 C | 第 3 页称避免合并不同模态计数。第 6、11 页的插补实际共用训练集大小变量。 | 明确区分直接比较与辅助插补，增加剔除该辅助变量的敏感性结果。原观测主分析保持不变。 |
| 高 · B 与 C | 第 1 页前沿识别小标题容易使人把参数量当作前沿识别的核心依据。第 13 页的参数胜算比区间含 1。 | 写成“计算量和年份最能复现给定标签”。保留 41 次命中与 32 次误报，区分标签筛查和实际能力。 |
| 高 · C | 第 17–19、22 页给出名义预测带和总覆盖率，尚未说明七次未覆盖集中在最后两个完整年份。 | 说明实际值高于上界和滚动重选机制。增加同一目标下两个相近模型的 2030 年差距，避免按单点规划算力。 |
| 高 · B | 第 14–16 页图 11、12、14 的符号及严格口径对照组解释被简化。 | 补回 ARI 的中间 50%、按计算量排序的类别、横线与竖线含义、超出共同范围的情形。见下方建议图注。 |
| 中 · A 与 C | 第 6 页表 2 缺 P 的样本数。第 23 页两国份额切换了时间段。 | 改成分母明确的列名，给出同一时期的合计值。避免把 59.1% 与 15.6% 误加成 84.7%。 |

本次复算支持五问的主要结论。最值得补充的是会影响读者判断的证据，尤其是样本选择、预测失败的时间和同等审核预算下的比较。

## 第三问在合稿中的位置

【实算与文件核对】审查时的 [main 基线 e6fd069](https://github.com/Zhang-QianBin/MCM_training1/tree/e6fd069df21046406279d751df13723559aa66f0) 已有原版第三问。[PR #12](https://github.com/Zhang-QianBin/MCM_training1/pull/12) 的分支 `fix/q3-review-followup` 指向 `6fe93fc`，本版本检查时仍开放。C 的 [codex/problem-c-paper](https://github.com/Zhang-QianBin/MCM_training1/tree/codex/problem-c-paper) 上有五问合稿和两份独立 ZIP。两支从同一主线起步，改动文件没有重叠。

| 原成果 | 合稿位置 | 实际保留的证据 |
| --- | --- | --- |
| 3(a) · B1、B2 | [第 12–13 页](https://github.com/Zhang-QianBin/MCM_training1/blob/8a966433df75d7928123f3b6ad1bbc83fddebb2e/reports/MCM_Problem_C.pdf#page=12) · 图 9、10，表 8 | 加权逻辑回归、混淆矩阵、胜算比、家族分组验证、时间外检验、缺失敏感性。 |
| 3(b) · B3、B4 | [第 14 页](https://github.com/Zhang-QianBin/MCM_training1/blob/8a966433df75d7928123f3b6ad1bbc83fddebb2e/reports/MCM_Problem_C.pdf#page=14) · 图 11、12，表 9 | 轮廓系数、ARI、类别画像、成本与数据集规模敏感性，近期样本重分组。 |
| 3(c) · B5、B6 | [第 15–16 页](https://github.com/Zhang-QianBin/MCM_training1/blob/8a966433df75d7928123f3b6ad1bbc83fddebb2e/reports/MCM_Problem_C.pdf#page=15) · 图 13、14，表 10 | 交互项、共同参数范围、三档参数量、稳健性、激活参数和匹配分析。结论又出现在摘要和第 23 页。 |

**版本说明**  C 把 B 的成果编入了英文稿，正文见 [reports/paper/part_b.py](https://github.com/Zhang-QianBin/MCM_training1/blob/8a966433df75d7928123f3b6ad1bbc83fddebb2e/reports/paper/part_b.py)。#12 主要涉及数据入口和符号，合稿已经用 F 表示前沿标签、C 表示计算量。合并 #12 不会自动重写 PDF 或 ZIP。当前分析包明确传入本地清洗表，已经独立运行通过。

## 第一、二问　观测数据与引用量

### 第 3–8 页　表 1–4 与图 1–5

【实算与文件核对】1,102 条、62 字段，42 列有缺失，20 列完整。参数量 P、训练计算量 C、引用量、2023 年美元成本分别有 734、546、624、180 条观测。无整行或模型名重复，41 个被标记的单元涉及 31 个模型，保留记录的理由已写明。第 4 页机构检验计入未知组，第 5 页 Cramér’s V 排除未知组，两个量回答的问题不同。保留“现有资料无法区分 MAR 与 MNAR”的限定。

【编辑建议】表 2 把 C 的样本数放在 P 的均值旁。建议把首列数字改成 **n(P) / n(C)** ，四行对应 734 / 546、1,102 / 1,102、1,102 / 1,102、799 / 799。观测相关系数 0.9216 用 481 对。增长率 0.6257 的分母是 2010 年以来有计算量的 484 条。表头标清起始年即可避免读者误用 546。

### 跨模态计数的敏感性检查

【实算与文件核对】数据字典说明 `training_dataset_size` 可能以 token、图像或样本计量。`python/q1_imputation.py` 的 AUXILIARY 把其对数当作共享连续变量。控制领域可以允许不同截距，仍假定相同斜率。直接描述、主回归和年度预测都没有把它当作统一的训练 token 数。

| 辅助变量 | 2010 年起 C 斜率 | 计算量系数 | 开放权重系数 | 引用量加一的调整比 |
| --- | --- | --- | --- | --- |
| 原设定 | 0.5348 | 0.0927 | 0.3944 | 2.48 |
| 去掉训练集大小 | 0.5453 | 0.0915 | 0.3794 | 2.40 |

审查新增实验，种子 2027。斜率取五次插补后的单元格均值，单位为每年 log₁₀ FLOP。回归用 20 次插补分别拟合再按 Rubin 法合并。种子 2027、2028、2029 去掉该变量后，三次开放权重调整比为 2.40、2.33、2.36。改变变量维数会改变随机抽样路径，差值同时含模拟波动。见复算输出 `q1_q2_auxiliary.csv`。

【编辑建议】可将第 3 页关于计量单位的表述改为下文。新增实算在文末附有复核方法。

> We compare dataset sizes only within the language subset in the clustering sensitivity analysis. For imputation, we also check the effect of excluding log dataset size because units vary across modalities. The pooled open-weight coefficient changes from 0.394 to 0.379 at seed 2027.

### 第 9–11 页　回归、选择与复核

【实算与文件核对】316 条回归记录包含 44 条权重状态未知，272 条 2015 年后记录包含 7 条未知。结果变量是 log₁₀(引用量+1)。调整 R² 为 0.3293，计算量的 VIF 为 8.868，异方差检验 p = 0.0122。逐步法与 AIC 同选 9 个变量，BIC 与 Lasso 一标准误规则同选 7 个。表 6 是选变量后再拟合 OLS 的样本内表现。正文对主解释模型、精简模型和拟合表现的区分值得保留。

【编辑建议】摘要里“rises to”可能被读成同一群体随时间增长。两个样本重叠，建议写成如下两句，保留因变量的加一和几何均值解释。

> For open versus non-open weights, the adjusted geometric mean ratio for citations plus one was 3.11 among 316 observed cases and 4.04 in the overlapping post-2015 subset of 272. Both estimates describe associations within the catalog.

【实算与文件核对】新增复核沿用第三问的标题、链接和基座模型分组，在相同 OLS 上按组估计 CR1 稳健标准误，使用组数减一的 t 自由度。全样本 272 组，开放权重比 3.11，95% 区间 1.82–5.30。近期样本 233 组，4.04，区间 2.45–6.65。方向保持一致。分组是近似关系，仍有选择偏差和引用时长差异。见复算输出 `q2_grouped.csv`。

分组稳健标准误处理同组残差相关，原文的 HC3 处理异方差。两类区间请标明方法，避免将不同计算口径的上下界混用。

## 跨问核对　三个看似冲突的结果

- **开放组原始计算量更高，固定规模后却可能更低。**  表 4 在各组有记录的模型中比较原始中位数，分别为 1.97 × 10²² 和 5.50 × 10²¹ FLOP。表 10 限定共同参数范围、调整年份等因素后比较条件几何均值。模型构成、统计量和研究问题都变了，不能把两者解释成互相推翻。
- **第 2 问与第 3 问给出不同的“开放”关联。**  更多引用可能来自更容易获得、复用与传播，也可能与年份、领域和选择披露有关。它无法证明训练更省算力或能力更强。第 2 问保留未知组，第 3 问主比较仅用已知组，结果不宜直接相乘或折算。
- **第 3 问的整体规模分组与第 4 问的稠密案例范围不同。**  第 3 问按总参数量分组，部分激活模型会改变固定总参数量下的比较。第 4 问的 6PT 仅用于有证据的稠密预训练模型。不能把两个不同样本的年度中位数相除来推算行业典型训练 token 数。

> Open-weight releases had higher unadjusted median compute in the observed catalog. Comparisons at fixed parameter counts address a different question. The adjusted ratios vary with scale and architecture, while the citation association concerns research visibility.

## 第三问　标签识别、技术分组和等规模计算量

### 3(a)　计算量与年份最能复现前沿标签

【实算与文件核对】124 个前沿模型中，P 和 C 都有记录的有 94 个，再要求年份、领域和机构可得剩 86 个，再要求权重状态已知剩 44 个。最后一次筛选排除 65 个模型，其中 42 个是前沿。**93.2% 召回率仅指 401 条合格记录里的 41/44。**  不能换成全库 124 个前沿的识别率。

加权模型在 0.50 阈值下的真阳性、假阳性、假阴性、真阴性为 41、32、3、325。若人工只能核查排名前 73 个，加权与未加权分别命中 41 和 42 个。固定阈值与固定审查预算回答不同问题。第 23 页应明确建议按预算排序并保留人工复核。

在 30 次分组五折验证中，计算量加年份的 AP 中位数为 0.951，完整模型为 0.858，去掉计算量为 0.423。时间外检验只有 10 个正例，前两者分别命中 10 个、误报 10 个和命中 8 个、误报 5 个。参数量翻倍的 OR 为 1.13，区间 0.99–1.28。数据字典只说明标签由 Epoch AI 标注，不能据此断言具体贴标算法。

> Compute and release year best reproduced the supplied frontier label in grouped validation. At a threshold of 0.50, the full weighted model flagged 73 of 401 eligible releases, recovering 41 of 44 frontier cases with 32 false alarms. Capability assessment requires independent benchmarks.

### 新增复核　相同审核名额下，谁更适合排优先级

【实算与文件核对】表 8 对不同方法使用同一个 0.50 阈值，完整模型标记 13 个，计算量加年份标记 20 个。两者审查量不同。将 2023–2026 年的 154 个留出模型分别按分数降序排列，让每种方法核查相同数量，得到以下结果。每个单元格依次为命中数和误报数，留出集共 10 个正例。

| 核查数量 | 计算量加年份 | 完整八变量 | 去掉计算量 |
| --- | --- | --- | --- |
| 10 | 9 / 1 | 8 / 2 | 6 / 4 |
| 13 | 10 / 3 | 8 / 5 | 6 / 7 |
| 20 | 10 / 10 | 8 / 12 | 8 / 12 |

【编辑建议】在这批记录上，两变量模型适合按分数排序，完整模型适合解释条件关联。10 对应已知正例数，13 和 20 取自阈值 0.50 下两种模型的标记数。这些名额在看过留出集后选定，只能算事后敏感性分析。不能把它们当作最优名额，也不能将这批数据当作新的独立验证。见复算输出 `q3_budget.csv`。

> In a post hoc comparison at the same review budget, the compute-and-year model recovered all 10 frontier cases among its top 13 scores, compared with eight for the full model. The small temporal holdout warrants validation on later releases.

### 3(b)　两类有清晰尺度差异，边界随样本移动

【实算与文件核对】K=2 的轮廓系数 0.558 最高。K=5 为 0.473，ARI 中位数反而略高，0.966 对 0.965，且中间 50% 更窄。选择 K=2 的依据是分离度与可解释性。图 11 的星号是距质心最近的实测模型，橙菱形标示选中的 K。表 8 和第 14 页把区间直接写成第 25–75 百分位会比 IQR 更清晰，第 6 页已经把 IQR 定义为 Q3−Q1。

两处 357 指向不同对象。全时期大规模组有 357 个，2018–2026 年子样本也有 357 个，交集 332 个。按训练计算量质心从低到高对齐标签后，近期重拟合使 140/357 个模型换组，剔除推测值仅有 0/432 个换组，剔除微调记录有 2/420 个换组。BERT-Large 从较大组转入较小组。限制到有成本记录的 157 个模型使 82 个换组，在同批记录上再加成本只改变 8 个。这里最有价值的是分开量化换样本与加特征的影响。

> We selected two clusters for their stronger separation. The five-cluster solution had a slightly higher median ARI and less dispersion. After refitting on 2018–2026 releases, BERT-Large moved from the larger to the smaller group, illustrating how the scale boundary depends on the comparison cohort.

### 3(c)　斜率更低不能推出任何规模都节省算力

【实算与文件核对】主分析有 335 条，开放 199、非开放 136。主分析按两组参数量各自第 5–95 百分位的交集筛选，两组保留观测的共同范围为 2,100 万到 5,600 亿参数。权重状态表示权重是否公开。严格比较的两端为“开放权重且训练代码开源”和“非开放权重且训练代码未发布”。严格样本 142 条，共同支持上限为 320 亿参数。数据集中另有 123 条开放权重但未发布训练代码的记录，不能把公开权重直接等同于完整开源。

| 固定参数量 | 开放 / 非开放计算量 | 逐点 95% HC3 区间 | 解读 |
| --- | --- | --- | --- |
| 1B · 10 亿 | 2.33 | 1.17–4.64 | 主模型估计更高。排除推测计算量后变为 2.01，区间 0.96–4.20。 |
| 10B · 100 亿 | 1.27 | 0.76–2.12 | 区间包含 1，方向尚不确定。 |
| 100B · 1,000 亿 | 0.69 | 0.37–1.28 | 8 个可估规格均含 1。排除已知部分激活模型后为 1.30，区间 0.64–2.66。 |

【编辑建议】第 15 页加入严格定义的对照组。第 16 页保留“143 条、41 个匹配单元”的 1.12 [0.51, 2.44]，这是多规模汇总，不宜与 100B 的 0.69 逐点比较。仍有 205 条激活参数未知或不适用，剔除已知部分激活后不可称作全稠密样本。

> The strict comparison pairs open weights and open-source training code with non-open weights and unreleased training code. At 100 billion parameters, all eight estimable intervals include parity. The data permit both savings and higher compute, so equivalence remains unproven.

### 新增复核　为什么图 13 的两层区间可能给出不同判断

【实算与文件核对】在 10 亿参数处，主模型比值 2.327 的逐点 95% 区间为 1.168–4.637。对预设的三个参数规模做 Bonferroni 校正后为 1.003–5.402，下界极接近 1。若同时考察整条曲线，相同位置的近似 95% 同时置信带为 0.984–5.505，包含 1。三种方法控制的比较范围不同。完整曲线的带宽按开放权重主效应和交互项的联合协方差及自由度为 2 的卡方临界值计算。

重新计算图 13 的 201 个网格点，外带上界最小约 1.224。在这些参数规模上，外带均未完全落在 1 以下。这里说明数据不足以支持确定的节省区间，仍允许某些参数规模存在真实差异。不要通过不断挑选规模来寻找显著结果。见复算输出 `q3_intervals.csv`。

> At one billion parameters, the pointwise 95% interval is 1.17–4.64, while the simultaneous band spans 0.98–5.50 at that scale. Across all 201 plotted scales, the simultaneous upper limit remains above one. The analysis identifies no range with a demonstrated compute saving for open weights.

源文件位置为 `reports/paper/part_b.py` 第 9、15、29、39、49、60 行。图注建议见下方图 9–14。数值来自分析包的 outputs/q3a、q3b、q3c、q3_limits。

## 第四、五问　预测能支持什么决策

### 第 17–19 页　同一目标的模型差异应放在表 13

【实算与文件核对】1990–2026 年共有 1,059 条，P 有 707 条，C 有 523 条，两项都有 463 条。年度序列先在原单位内取中位数再取十进对数，2002 年保留缺口。2026 年只到 11 月 10 日，主模型训练到 2025 年。第 6 页的 0.6257 是逐条模型的 2010 年起趋势，第 18 页的 0.62861 是年度中位数在 2012 年后的分段斜率。数值接近，权重和年份范围不同。

表 11 按 2016–2025 年目标的 50 条重叠预测误差选型。计算量的 2012 年分段趋势与带漂移随机游走 MAE 为 1.059 与 1.086。两者的 2030 年中位数预测为 2.538 × 10²⁷ 和 3.747 × 10²⁶ FLOP，相差约 6.8 倍。分段趋势在这 50 次预测中的平均有符号误差为 +0.925 log₁₀ 单位，按实际减预测定义，说明该评价窗内存在整体低估倾向。不能只凭微小 MAE 优势假设未来会稳定延续同一增速。

【编辑建议】表 13 增加一行“Random walk with drift”，在 P 栏写“same as primary”，C 栏写 3.747e26。最大值本身改了预测对象，无法衡量相同中位数目标的模型分歧。

> The segmented trend narrowly led the drift model in rolling compute MAE (1.059 versus 1.086 log units), yet their 2030 medians differ by a factor of 6.8. Capacity planning should consider both scenarios.

【实算与文件核对】表 12 的 2030 年 P 为 1.685 × 10¹²，名义 95% 预测带为 2.106 × 10¹⁰ 至 1.348 × 10¹⁴。C 为 2.538 × 10²⁷ FLOP，带为 1.770 × 10²⁴ 至 3.641 × 10³⁰。把尚未完整的 2026 年加入后 P 预测变为 5.366 × 10¹²，约为原来的 3.18 倍。第 19 页应保留该更新和欠覆盖警告。

| 回测覆盖 | 提前 1 年 | 2 年 | 3 年 | 4 年 | 5 年 | 合计 |
| --- | --- | --- | --- | --- | --- | --- |
| 参数量 | 9/10 | 7/9 | 6/8 | 5/7 | 6/6 | 33/40 |
| 训练计算量 | 10/10 | 9/9 | 8/8 | 7/7 | 6/6 | 40/40 |

40 次来自不同起点和预测期，多次预测指向同一目标年。7 次未覆盖实际参数量的预测中，4 次对应 2024 年、3 次对应 2025 年，全部实际值高于上界。这七次预测中滚动流程选的都是近期 20 年趋势。**33/40 衡量逐期重新选模型的流程** ，不能归到最终选中的随机游走单一模型上。五年期仅 6 次，不能承诺 2030 年有 95% 的实证覆盖率。见复算输出 `q4_horizon.csv`。

> All seven missed parameter bands fell below the observed medians for 2024 or 2025. At those origins the rolling procedure selected the 20-year trend. The 33/40 coverage rate describes the adaptive procedure, and only six forecasts tested the five-year horizon.

### 第 20–21 页　保留 9 个稠密案例和去家族检验

【实算与文件核对】在 481 条 P、C 齐全记录中选 9 个有文献依据的稠密权重模型，8 个有可比披露。按 T* = C/(6P) 估计的中位数为 1.406 万亿 token。8 个绝对百分比误差的中位数为 0.48%，均值为 4.01%。Gopher 偏差 +25.20%。移除 4 个 Llama 后，参数与计算量的对数相关系数从 0.691 降到 0.095。应保留表 15 和“计算量可能由 token 反推”的说明，避免把公式造成的相关性当独立验证。

【编辑建议】第 21 页局部以 t 表示 log₁₀ T*，第 2 页 t 表示年份。可改用 τ 表示对数词元数。表 15 最后两列可改为“slope of c on p”和“slope of τ on p”，避免误读成两个数的比值。第 20 页的“no fine-tuning”应限定在所用的预训练记录，避免暗示整个系列没有微调版本。

> We use pretraining records for nine dense-weight text models. Agreement with disclosed token counts checks consistency only, since some catalog compute estimates may use the same inputs. The selected models do not establish a universal scaling law.

披露值核对　[GPT-3 表 2.1](https://arxiv.org/pdf/2005.14165#page=8) 与 [Gopher 第 3 节](https://arxiv.org/pdf/2112.11446#page=6) 各约 0.3 万亿。[Chinchilla](https://arxiv.org/pdf/2203.15556) 与 [LLaMA-65B](https://arxiv.org/pdf/2302.13971#page=3) 各约 1.4 万亿。[Llama 2 7B](https://huggingface.co/meta-llama/Llama-2-7b-hf)、[70B](https://huggingface.co/meta-llama/Llama-2-70b-hf) 的 2 万亿用 Meta 模型卡核对，原论文 PDF 此次未直接取得。[Llama 3 的 405B 模型](https://arxiv.org/pdf/2407.21783) 约 15.6 万亿，[Falcon-180B 表 1](https://arxiv.org/pdf/2311.16867#page=2) 为 3.5 万亿。[OPT 的约 1,800 亿](https://arxiv.org/pdf/2205.01068#page=2) 描述语料库规模，维持披露栏空缺。以上公开材料不能验证厂商内部的实际训练日志。

### 第 22–23 页　政策建议的统计分母与行动条件

【实算与文件核对】四类建议覆盖趋势监测、透明披露、开放与前沿解读、学术及地域多样性。第 7 页用各时期所有记录计算学术参与率，第 23 页只用机构类型已知的记录。2015–2019 年为 121/237，2023–2025 年为 70/328。两处时段与分母均不同。第 23 页 1,082 条已知国家记录中有 168 条跨国，按国家均分归属，全期美国和中国合计 74.7%，2023–2025 年合计 84.7%。

> Across the full catalog with known country affiliations, the United States and China jointly account for 74.7% of fractional credit (59.1% and 15.6%). Their combined share is 84.7% among the 329 releases with known affiliations in 2023–2025.

【编辑建议】保留一年试点、责任办公室、复核频次和保密汇总。再加两条可执行的限定。第一，硬件采购根据实际 GPU 小时、可用率及排队压力复核，全球模型的 FLOP 中位数仅提供情景。第二，评分优先级按人工复核容量定，另外统计因缺失无法评分的模型，避免低披露群体被系统性忽视。

> Use observed campus GPU hours, utilization and waiting times to revise quarterly capacity plans. Report how many releases could not be scored and reserve manual review capacity for those with incomplete disclosure.

## 图 1–17　可直接替换的英文图注

【编辑建议】图 7、11、12、14 最容易误读。以下逐图按生成代码核对，说明每个点、线、误差棒或分母的统计含义。

| 页码 | 关键解释 | 建议英文图注 |
| --- | --- | --- |
| [图 1 · p.4](https://github.com/Zhang-QianBin/MCM_training1/blob/8a966433df75d7928123f3b6ad1bbc83fddebb2e/reports/MCM_Problem_C.pdf#page=4) | 明确各组的分母和未知类别。 | Figure 1. Bars show the share of records missing each measure within release periods (A) and weight-access groups (B). Unknown access is shown separately. |
| [图 2 · p.7](https://github.com/Zhang-QianBin/MCM_training1/blob/8a966433df75d7928123f3b6ad1bbc83fddebb2e/reports/MCM_Problem_C.pdf#page=7) | 区分散点覆盖期与趋势拟合期。 | Figure 2. Annual releases by frontier label (A) and reported log₁₀ training FLOP by model (B) from 1990. The dashed trend uses records from 2010 onward. Shading marks incomplete 2026 data. |
| [图 3 · p.7](https://github.com/Zhang-QianBin/MCM_training1/blob/8a966433df75d7928123f3b6ad1bbc83fddebb2e/reports/MCM_Problem_C.pdf#page=7) | 图内类别互斥，正文的参与口径可以重叠。 | Figure 3. Primary-domain counts (A) and mutually exclusive institution categories by era (B). Joint releases count toward both participation rates discussed in the text. |
| [图 4 · p.8](https://github.com/Zhang-QianBin/MCM_training1/blob/8a966433df75d7928123f3b6ad1bbc83fddebb2e/reports/MCM_Problem_C.pdf#page=8) | 虚线是回归趋势线。 | Figure 4. Each point is one of 481 models with both measures. Colors distinguish frontier status. The dashed line fits log₁₀ compute to log₁₀ parameters by ordinary least squares. |
| [图 5 · p.8](https://github.com/Zhang-QianBin/MCM_training1/blob/8a966433df75d7928123f3b6ad1bbc83fddebb2e/reports/MCM_Problem_C.pdf#page=8) | 须线按 1.5 倍四分位距计算。 | Figure 5. Distributions by weight access on log₁₀ scales. Boxes span the middle 50%, center lines mark medians, and whiskers reach the outermost observations within 1.5 IQR of the box. Dots mark values beyond the whiskers. |
| [图 6 · p.9](https://github.com/Zhang-QianBin/MCM_training1/blob/8a966433df75d7928123f3b6ad1bbc83fddebb2e/reports/MCM_Problem_C.pdf#page=9) | 两条虚线各有不同含义。 | Figure 6. Residuals versus fitted log₁₀(citations + 1) with a zero line (A). Ordered residuals versus normal quantiles with a fitted reference line (B). |
| [图 7 · p.10](https://github.com/Zhang-QianBin/MCM_training1/blob/8a966433df75d7928123f3b6ad1bbc83fddebb2e/reports/MCM_Problem_C.pdf#page=10) | 误差棒是十折均值的一个标准误。 | Figure 7. Tenfold mean squared error with bars extending one standard error either side of the mean (A) and standardized coefficient paths (B). Vertical lines mark the minimum-error and one-standard-error penalties. |
| [图 8 · p.11](https://github.com/Zhang-QianBin/MCM_training1/blob/8a966433df75d7928123f3b6ad1bbc83fddebb2e/reports/MCM_Problem_C.pdf#page=11) | 系数的零线与比值图的 1 线不同。 | Figure 8. Circles and squares show full-sample and post-2015 coefficients, respectively. Horizontal bars give 95% HC3 intervals. The dashed vertical line marks zero. The samples overlap. |
| [图 9 · p.12](https://github.com/Zhang-QianBin/MCM_training1/blob/8a966433df75d7928123f3b6ad1bbc83fddebb2e/reports/MCM_Problem_C.pdf#page=12) | B1　矩阵按真实类别逐行计算。 | Figure 9. Out-of-fold precision–recall curves (A) and the weighted confusion matrix (B). Dots mark the 0.50 threshold. The horizontal baseline is 44/401. Percentages use each recorded class as the denominator. |
| [图 10 · p.13](https://github.com/Zhang-QianBin/MCM_training1/blob/8a966433df75d7928123f3b6ad1bbc83fddebb2e/reports/MCM_Problem_C.pdf#page=13) | B2　原解释基本完整。 | Figure 10. Points show adjusted odds ratios. Horizontal bars span the 2.5th to 97.5th percentiles of 1,000 grouped bootstrap refits. The dashed vertical line marks an odds ratio of one. |
| [图 11 · p.14](https://github.com/Zhang-QianBin/MCM_training1/blob/8a966433df75d7928123f3b6ad1bbc83fddebb2e/reports/MCM_Problem_C.pdf#page=14) | B3　误差棒给出重拟合的中间 50%，不能解释为置信区间或标准差。 | Figure 11. Stars mark observed models nearest the centroids (A). Diamonds mark K = 2, selected by mean silhouette (B). In panel C, points show median ARI and vertical bars span the 25th–75th percentiles of 30 refits on 80% subsamples. |
| [图 12 · p.14](https://github.com/Zhang-QianBin/MCM_training1/blob/8a966433df75d7928123f3b6ad1bbc83fddebb2e/reports/MCM_Problem_C.pdf#page=14) | B4　用同一批共有记录作分母。 | Figure 12. The diamond marks BERT-Large in the 2018–2026 refit (A). Bars show the fraction of shared records changing groups after ordering clusters by centroid compute (B). Labels give changed and compared counts. |
| [图 13 · p.15](https://github.com/Zhang-QianBin/MCM_training1/blob/8a966433df75d7928123f3b6ad1bbc83fddebb2e/reports/MCM_Problem_C.pdf#page=15) | B5　强调控制条件、坐标和等值线。 | Figure 13. Observed log₁₀ FLOP and fitted curves at common covariate means (A). The open/non-open ratio equals one on the dashed line (B). Inner shading gives pointwise 95% HC3 intervals and outer shading an approximate simultaneous 95% band. |
| [图 14 · p.16](https://github.com/Zhang-QianBin/MCM_training1/blob/8a966433df75d7928123f3b6ad1bbc83fddebb2e/reports/MCM_Problem_C.pdf#page=16) | B6　横线为区间，竖线为等算力，灰底只辅助对行。 | Figure 14. Diamonds mark primary ratios and circles mark alternatives. Horizontal bars show pointwise 95% HC3 intervals on a log axis. The dashed vertical line marks equal compute. The weights-and-code comparison ends at 32B parameters, leaving 100B outside overlap. |
| [图 15 · p.18](https://github.com/Zhang-QianBin/MCM_training1/blob/8a966433df75d7928123f3b6ad1bbc83fddebb2e/reports/MCM_Problem_C.pdf#page=18) | 实线、竖线、空心点和阴影各自不同。 | Figure 15. Solid lines trace observed annual medians, with a gap in 2002. The vertical line marks the 2025 cutoff. Dashed lines and shading show forecasts and nominal 95% empirical prediction bands. Hollow diamonds mark partial 2026 observations. |
| [图 16 · p.21](https://github.com/Zhang-QianBin/MCM_training1/blob/8a966433df75d7928123f3b6ad1bbc83fddebb2e/reports/MCM_Problem_C.pdf#page=21) | 两幅图中的同一编号对应同一模型。 | Figure 16. Training FLOP (left) and estimated tokens (right) versus parameter count on log scales. Numbers follow Table 14. Both panels use the same nine dense-weight models. |
| [图 17 · p.23](https://github.com/Zhang-QianBin/MCM_training1/blob/8a966433df75d7928123f3b6ad1bbc83fddebb2e/reports/MCM_Problem_C.pdf#page=23) | 左图分母随指标变化，右图展示两种地域归属。 | Figure 17. Panel A uses known institution types and known country affiliations as separate denominators. Shading marks partial 2026. Panel B compares equal fractional credit across distinct countries with full credit to the first country listed. |

## 研究过程和 AI 使用披露

项目附带的《2027美赛——AI使用规范及正文呈现规范（原版摘录译文）》还要求明确正文对应位置和工具著录。建议按实际工作逐项核对，特别是自行使用的工具和复算环节。

第 25 页说明只覆盖共享会话，列有具体子代理名称。仅凭仓库文件无法确认每位队员实际使用的版本。请 A、B、C 分别依据会话记录核对工具、可确认的模型、用途、涉及章节和人工验证，未核实的版本不要推测。B 可核查第三问的原理讲解、程序生成、分类与聚类检验、图注、英文写作和合稿复核。若采纳本次新增分析，也纳入披露。

将工具使用夹注放在实际涉及的章节。下面只给结构，方括号中的占位内容要据实填好，文献编号也需按终稿更新。工具引用用于披露写作过程，模型和数据依据继续引用原始资料。

> We used [verified tool and model] for [specific task] in Section [number] [AI1]. The team checked [specific output] against [data, code or primary source].

工具著录可记录提供方、工具名、可核实的版本、使用日期、用途和可公开访问的产品链接。避免发布私人会话链接、账号或凭证。按当前项目规范，最终确认由三人共同完成。

## 复核记录与待确认事实

【实算与文件核对】两个 ZIP 的完整性检查通过。用论文源码包在临时目录重新生成的 PDF 与提交版字节完全相同。PDF 的 SHA-256 为 `3cc6c74d8a70fc3c4a0350143960efd9e451420b11e2b979ddeb25975506ffce`。图 1–17、表 1–15 和正文使用的 R1–R14 均可定位。公开论文核查集中在第 4(b) 问的 token 披露，未逐条做全部方法文献的出版信息审计。

从赛题原始 CSV 重建的清洗表与仓库版一致。SHA-256 为 `55dedf8e5955929f1dfaef8a58c46fc6916b49897faee2a69979a98f4f7c8f31`。第一、二问运行观测、插补合并和政策统计数值检查，第三问运行三个验收脚本和补充实验，第四、五问重跑预测、词元、机构与绘图入口。

分析包的 outputs 目录共有 53 份参考文件，其中 50 份与复算结果逐字节相同。`q4a_final/diagnostics.csv`、`q4b/leave_one_family_out.csv` 和 `q4b/summary.json` 的浮点末位差异不影响正文精度。图 1–14 的复跑 PNG 与论文素材逐字节一致。C 的三幅图与仓库素材一致，复跑 PNG 有渲染差异。此次用 Python 3.12.10、NumPy 2.3.5、SciPy 1.16.3、Matplotlib 3.10.7、scikit-learn 1.7.2，未按 C 指定的 NumPy 2.5.5、SciPy 1.18.1、Matplotlib 3.11.2 做完全同环境复跑。

### 复现新增检查

在 C 的 [分析包](https://github.com/Zhang-QianBin/MCM_training1/blob/8a966433df75d7928123f3b6ad1bbc83fddebb2e/reports/MCM_Problem_C_Analysis.zip) 中按 README 分别运行第一至五问。随后使用 A、B 的环境运行 `extra_checks.py`（见文末），把解压根目录作为唯一参数。脚本读取该目录的清洗表和结果，向脚本所在目录写入五份汇总 CSV。使用独立复核目录，避免覆盖同名结果。全程无需将原题 CSV 提交到 GitHub。

### 仍需作者核实的事实

- A 确认是否把剔除训练集大小的结果列为补充检验，保留原来的观测值主模型。
- B 确认对给定标签的识别与能力测量分开表述，并区分同一阈值和同一审核数量下的结果。
- C 确认预测对象始终是有观测记录的模型年度中位数，区分历史滚动流程和最终预测模型，核查地域统计分母。
- 三人根据实际会话核实 AI 参与范围，补充可公开的工具名称及核验步骤。

<details>
<summary>附录　复算插补敏感性、分组区间、第三问补充检验和预测覆盖</summary>

将下方内容保存为独立目录中的 `extra_checks.py`，在分析包按说明生成基础结果后执行 `python extra_checks.py "分析包解压根目录"`。不要把原始 CSV 放入此文档所在目录。

```python
"""Extra manuscript checks. Run with the AB environment after the analysis ZIP.
python extra_checks.py PATH_TO_EXTRACTED_ANALYSIS
Writes aggregate CSV diagnostics beside this script. Never edits the analysis.
"""
from pathlib import Path
import sys
import importlib
import numpy as np
import pandas as pd
from scipy import stats

root = Path(sys.argv[1]).resolve()
out = Path(__file__).resolve().parent
sys.path[:0] = [str(root / "python"), str(root / "python/q3")]
import frontier
a = importlib.import_module("02_influence_regression")
df = pd.read_csv(root / "data/models_clean.csv")
assert len(df) == 1102 and df.model.is_unique
tables = root / "outputs"
def save(frame, name):
    frame.to_csv(out / (name + ".csv"), index=False, encoding="utf-8-sig", float_format="%.10g")
    print(name, frame.round(5).to_string(index=False), sep="\n")

# Keep the original observed-case OLS point estimates. Recompute uncertainty
# using a CR1 sandwich by the connected release groups already defined in Q3.
groups = pd.Series(frontier.group_ids(df), index=df.index)
rows = []
for label, data in [("all", df), ("post2015", df.loc[df.publication_year > 2015])]:
    predictors, y, sub = a.build_design_matrix(data)
    g = groups.loc[sub.index].to_numpy()
    unique = np.unique(g)
    X = np.column_stack((np.ones(len(y)), predictors.to_numpy()))
    n, k = X.shape
    m = len(unique)
    assert np.linalg.matrix_rank(X) == k and m > 1
    inv = np.linalg.pinv(X)
    b = inv @ y
    resid = y - X @ b
    scores = (inv * resid).T
    u = np.array([scores[g == j].sum(axis=0) for j in unique])
    cov = (m / (m-1)) * ((n-1) / (n-k)) * (u.T @ u)
    fit = a.fit_ols(predictors, y)["coef_df"].set_index("feature")
    for key in ("is_open_weights", "log10_compute", "is_frontier_model", "log10_parameters", "org_Industry_Only"):
        j = 1 + list(predictors).index(key)
        se = np.sqrt(cov[j,j])
        delta = stats.t.ppf(.975, m-1) * se
        np.testing.assert_allclose(fit.loc[key,"coef"], b[j])
        rows.append([label,n,m,key,b[j],fit.loc[key,"se_hc3"],se,2*stats.t.sf(abs(b[j]/se),m-1),10**b[j],10**(b[j]-delta),10**(b[j]+delta)])
save(pd.DataFrame(rows, columns="sample n groups term beta HC3_SE CR1_SE CR1_p ratio lo_ratio hi_ratio".split()),"q2_grouped")

# Two auxiliary-variable specifications. Work only in process memory.
original = list(a.AUXILIARY)
rows = []
for mode, aux in [("as_published",original),("drop_dataset_size",[s for s in original if s!="log10_training_dataset_size"])]:
    a.AUXILIARY = aux
    for seed in (2027,2028,2029):
        _, avg = a.run_mice_imputation(df, a.TARGETS, aux, m=5, max_iter=15, seed=seed, lower_bounds=dict.fromkeys(a.TARGETS,0.0))
        idx = df.publication_year >= 2010
        slope = stats.linregress(df.publication_year[idx],avg.loc[idx,a.TARGETS[1]]).slope
        _, pooled = a.imputation_sensitivity(df, m=20, seed=seed)
        tab = pooled.set_index("feature")
        co = tab.loc["log10_compute"]
        op = tab.loc["is_open_weights"]
        rows.append([mode,seed,slope,co.coef,co.p_pooled,op.coef,10**op.coef,op.p_pooled])
a.AUXILIARY = original
save(pd.DataFrame(rows,columns="mode seed trend_2010 compute_beta compute_p open_beta open_ratio open_p".split()),"q1_q2_auxiliary")

# Are the two 357-record samples the same? Distinguish group from calendar cohort.
q = pd.read_csv(tables / "q3b/assignments.csv")
all_fit = q[q.scenario=="base_2"].set_index("model")
recent = q[q.scenario=="recent"].set_index("model")
large = all_fit[all_fit.cluster==2]
print("larger, recent, overlap, changed",len(large),len(recent),len(large.index.intersection(recent.index)),int((all_fit.loc[recent.index,"cluster"]!=recent.cluster).sum()))
print("BERT-Large",all_fit.loc["BERT-Large","cluster"],recent.loc["BERT-Large","cluster"])

# Compare equal review budgets in the later sample as a post hoc diagnostic.
pred = pd.read_csv(tables / "q3_limits/screening_predictions.csv")
pred = pred.loc[pred.split == "2023_2026"]
budget = []
for key, g in pred.groupby("scenario"):
    assert len(g)==154 and g.truth.sum()==10
    u = g.sort_values("score",ascending=False)
    for k in (10,13,20):
        assert u.score.iloc[k-1] != u.score.iloc[k]
        hits = int(u.truth.head(k).sum())
        budget.append([key,k,hits,k-hits,hits/k,hits/10])
save(pd.DataFrame(budget,columns="model budget hits false_alarms precision recall".split()),"q3_budget")

# At three fixed scales distinguish pointwise, three-anchor and entire-curve intervals.
import open_gap as gap
obs = df.dropna(subset=[gap.P,gap.F,gap.T,gap.D,gap.H,gap.O])
main,_,_ = gap.overlap(obs)
assert len(main)==335
X,y = gap.matrix(main,"primary")
beta,V,*_ = gap.estimate(X.to_numpy(),y,groups.loc[main.index].to_numpy())
grid = pd.read_csv(tables / "q3c/curves.csv")
critical = np.sqrt(stats.chi2.ppf(.95,2))
refit = np.array([gap.contrast(beta,V,p,critical) for p in grid.parameters])
np.testing.assert_allclose(refit,grid[["ratio","simultaneous_low","simultaneous_high"]],rtol=1e-8)
print("grid n, smallest simultaneous upper limit",len(grid),refit[:,2].min())
ratios = []
for p in gap.ANCHORS:
    r,l,h = gap.contrast(beta,V,p,stats.norm.ppf(.975))
    _,bl,bh = gap.contrast(beta,V,p,stats.norm.ppf(1-.05/(2*len(gap.ANCHORS))))
    _,sl,sh = gap.contrast(beta,V,p,critical)
    ratios.append([p,r,l,h,bl,bh,sl,sh])
save(pd.DataFrame(ratios,columns="parameters ratio lo hi bonf_lo bonf_hi sim_lo sim_hi".split()),"q3_intervals")

# Re-evaluate coverage from saved log errors and half-widths rather than assume 95%.
t = pd.read_csv(tables / "q4a_final/adaptive_backtest.csv")
t["inside"] = t.error.abs() <= t.radius
assert (t.inside == t.coverage).all()
assert set(t.metric) == {"参数量","训练计算量"}
t["metric"] = t.metric.map({"参数量":"P","训练计算量":"C"})
miss = t[~t.inside]
assert len(miss)==7 and miss.model.eq("recent20").all() and miss.error.gt(0).all()
t["target"] = t.origin+t.horizon
t["missed_year"] = t.target.where(~t.inside)
save(t.groupby(["metric","horizon"]).agg(n=("inside","size"),hits=("inside","sum"),coverage=("inside","mean"),missed_targets=("missed_year",lambda x:"/".join(str(int(y)) for y in x.dropna()))).reset_index(),"q4_horizon")
```

</details>
