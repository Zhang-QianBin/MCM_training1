"""English submission and a synchronized Chinese reading edition."""
import re
import front, part_a1, part_a2, part_c, memo, b_ac, b_cluster
import zh_front, zh_a1, zh_a2, zh_c, zh_memo
import b_ac_zh, b_cluster_zh
base_sections=[
 (3,'1. Introduction','1. 引言'),
 (3,'2. Problem Analysis','2. 问题分析'),
 (3,'3. Notation and Assumptions','3. 符号与假设'),
 (3,'4. Data Preparation and Exploration','4. 数据预处理与探索分析'),
 (3,'4.1 Data Audit and Field Coverage','4.1 数据核查与字段覆盖'),
 (4,'4.2 Missingness, Outliers and Imputation','4.2 缺失机制、异常值与插补'),
 (5,'4.3 Scale Distributions and Growth','4.3 规模分布与增长'),
 (7,'5. Statistical Modeling of Citation Impact','5. 引用影响力的统计建模'),
 (7,'5.1 Multiple Regression and Diagnostics','5.1 多元回归与残差诊断'),
 (8,'5.2 Collinearity and Variable Selection','5.2 共线性与变量筛选'),
 (9,'5.3 Stability After 2015 and Multiple Imputation','5.3 2015 年后的稳定性及多重插补'),
 (10,'6. Frontier Models, Clusters and Weight Access','6. 前沿模型、技术聚类与权重开放'),
 (10,'6.1 Frontier Classification and Class Imbalance','6.1 前沿模型识别与类别不平衡'),
 (11,'6.2 Screening Performance and Odds Ratios','6.2 筛查表现与比值比'),
 (12,'6.3 Validation Across Families, Time and Disclosure','6.3 模型系列、时间和披露情况的检验'),
 (13,'6.4 Clustering by Training Scale','6.4 按训练规模聚类'),
 (14,'6.5 Technical Profiles and Sensitivity to Sample Selection','6.5 技术特征与样本选择的影响'),
 (15,'6.6 Training Compute at Comparable Parameter Counts','6.6 同等参数量下的训练计算量'),
 (16,'6.7 Compute Ratios and Robustness','6.7 计算量比及稳健性检验'),
 (17,'6.8 Architecture and Matched Comparisons','6.8 架构差异与匹配比较'),
 (18,'7. Scale Growth and Training Tokens','7. 规模增长与训练词元'),
 (18,'7.1 Choosing an Annual Growth Model','7.1 年度增长模型的选择'),
 (19,'7.2 Parameter Estimation and Forecasts Through 2030','7.2 参数估计与 2030 年前的预测'),
 (20,'7.3 Diagnostics, Interval Coverage and Sensitivity','7.3 诊断、区间覆盖率与敏感性'),
 (21,'7.4 Token Estimates for Dense Transformers','7.4 稠密 Transformer 的词元估计'),
 (22,'7.5 Scaling Relationships and Family Effects','7.5 规模关系与模型系列的影响'),
 (22,'8. Model Evaluation and Conclusions','8. 模型评价与结论'),
 (23,'9. Memorandum to the University Research Office','9. 致高校科研管理部门的备忘录'),
 (25,'References','参考文献'),
 (26,'Appendix. Report on Use of AI','附录　AI 使用报告')]
sections=base_sections[:7]+[(6,'4.4 Scale and Weight Access','4.4 规模与权重开放状态')]+base_sections[7:11]+[(10,'5.4 What Citations Miss','5.4 引用次数的局限')]+base_sections[11:]
def page_text(zh):
    A=zh_a1.pages if zh else part_a1.pages
    B=zh_a2.pages if zh else part_a2.pages
    C=zh_c.pages if zh else part_c.pages
    M=zh_memo.pages if zh else memo.pages
    data=zh_front if zh else front
    ac=b_ac_zh if zh else b_ac
    cl=b_cluster_zh if zh else b_cluster
    def P(e,z):return ('p',z if zh else e)
    def H(i):return ('section' if i in (0,1,2,3,7,11,20,26,27) else 'head',base_sections[i][1+zh])
    pages={}
    pages[1]=data.summary
    pages[3]=[
     H(0),P('When a university plans a compute budget, a large open-weight release raises two questions. Does its scale reflect a general growth trend? Would a comparable model with different access conditions require more compute? We use 1,102 notable models to study these questions alongside scholarly influence and frontier status.',
          '高校规划算力预算时，面对一个大型权重开放模型，需要判断其规模是否反映普遍增长趋势，并估计同等规模、不同开放状态的模型需要多少计算量。我们用 1,102 个知名模型研究这些问题及其与学术影响力、前沿标签的关系。'),
     H(1),P('The Epoch AI snapshot [R1] selects releases by performance, usage, citations, cost, historical importance and editorial judgment. Each row describes one model. We use task-specific samples, keep related releases together in grouped validation and aggregate each available indicator separately for forecasting.',
          '题目提供的 Epoch AI 数据 [R1] 依据性能、使用、引用、成本、历史地位和编辑判断筛选模型，每行对应一个模型。各问按所需字段选取样本，分组验证时把关联模型置于同一组，预测时按指标分别汇总。'),
     H(2),P('P denotes the total parameter count and C denotes training compute in floating-point operations (FLOP). We treat recorded estimates as usable observations and preserve unknown access as a separate category. Costs use 2023 US dollars. Comparisons are conditional associations. Forecasts assume that recorded cohorts remain informative for future releases.',
          'P 表示总参数量，C 表示以浮点运算次数（FLOP）计的训练计算量。保留题目给出的估计值，权重开放状况未知单列一类。成本按 2023 年不变美元计价。比较结果表示条件关联，预测以既往有记录模型对未来仍有参考价值为前提。'),
     H(3),H(4),
     P('We checked all 62 fields. Dates span July 2, 1950 through November 10, 2026 and agree with release years. No rows or model names repeat. Normalizing names flagged DeepLabV3/DeepLabV3+ and PointNet/PointNet++. We kept these distinct releases and models sharing one paper. The two weight indicators agree. All recorded sizes and costs are positive. Three citation counts are zero. Year, domain and institution each have less than 2% missing. Training cost is missing for 83.67% of releases. Requiring cost at this stage would discard most of the catalog, so we examine it separately in the clustering analysis.',
          '核查全部 62 个字段。发布日期自 1950 年 7 月 2 日至 2026 年 11 月 10 日，与发布年份一致。未发现重复行或重名模型。名称规范化后识别出 DeepLabV3/DeepLabV3+ 与 PointNet/PointNet++ 两组近似名称，核实为不同版本后保留。出自同一论文的不同模型也予以保留。两项权重指标一致，有记录的规模和成本均为正，引用次数有三个零值。年份、领域与机构的缺失率均低于 2%，而训练成本缺失率达 83.67%。若从一开始就要求成本有记录，将丢失多数样本，因此在聚类时另行检验成本的作用。'),
     A[0][3],
     P('Parameter counts are missing for 9.4% of open-weight releases and 44.8% of non-open releases. Missing citations rise from 37.1% in 2000–2011 to 65.2% in 2022–2026. Of 62 fields, 42 have gaps. The full field audit in <i>support/outputs/tables/table1a_missingness_atlas.csv</i> reports five eras and Cramér’s V = √(χ²/n) for known groups. Citation gaps are most associated with era (0.47), parameter gaps with access (0.38).',
          '权重开放组参数量缺失率为 9.4%，未开放组为 44.8%。引用缺失率由 2000–2011 年的 37.1% 升至 2022–2026 年的 65.2%。62 个字段中 42 个存在缺失。支撑材料 support/outputs/tables/table1a_missingness_atlas.csv 列出五个时期的完整统计和已知组的 Cramér’s V = √(χ²/n)。引用缺失与年代关联最强（0.47），参数缺失与权重开放状态关联最强（0.38）。')]
    pages[4]=[H(5),
     P('For each core field let M = 1 denote a missing value. We compare release years by Mann–Whitney U tests and categories by chi-square tests, using a continuity correction for 2 × 2 tables. Logistic regression estimates adjusted odds ratios (OR). Let YR be decades since 2020, I industry-only affiliation, O open weights, U unknown weight status and F the frontier flag.',
      '各核心字段缺失时令 M = 1。以 Mann–Whitney U 检验比较年份，以卡方检验比较类别，2 × 2 表采用连续性校正。逻辑回归估计调整后的比值比（OR）。YR 表示相对于 2020 年的十年数，I、O、U、F 分别指示纯企业、权重开放、权重状态未知和前沿模型。'),
     ('eq','logit Pr(M = 1) = α + β<sub>1</sub>YR + β<sub>2</sub>I + β<sub>3</sub>O + β<sub>4</sub>U + β<sub>5</sub>F'),
     A[0][2],
     P('For open weights the fitted odds of missing P and C are 87.8% and 70.0% lower than for verified non-open weights. Industry-only models have 2.971 times the reference odds of missing citations. The adjusted year effect on citation missingness is weak (p = 0.418), as is the unadjusted frontier comparison (p = 0.805). The associations argue against completely random missingness. They cannot distinguish missing at random from missing not at random.',
      '相对于明确未开放权重的组，开放组参数量和计算量的缺失发生比分别低 87.8% 和 70.0%。纯企业组的引用缺失发生比为参照组的 2.971 倍。引用缺失的调整后年份效应（p = 0.418）和未调整前沿组比较（p = 0.805）均证据较弱。整体结果不支持完全随机缺失，但无法区分随机缺失与非随机缺失。'),
     P('<b>Outliers.</b> We take base-10 logs of P, C, cost and (citations + 1). We flag values beyond Tukey’s 1.5 IQR fences or with |0.6745(x − median)/MAD| &gt; 3.5, using the median absolute deviation. Among 31 models we flag 19 small parameter counts, 19 low compute values and three zero citation counts. We retain plausible historical extremes.',
      '<b>异常值。</b>对参数量、训练计算量、成本及（引用次数 + 1）分别取常用对数。越过四分位数外 1.5 倍四分位距或满足 |0.6745(x − 中位数)/MAD| &gt; 3.5 即作标记。MAD 为绝对中位差。31 个模型的 41 项标记含 19 项低参数量、19 项低计算量及三项零引用，考虑历史差异均保留。'),
     P('<b>Treatments.</b> A uses only records with the fields required for each analysis. B fills log values by medians in era-by-domain strata (eight leading domains plus Other), falling back to era and then global medians. C averages five stochastic chained-equation completions cellwise (15 iterations, seed 2027). Predictors include the other targets, year, domain, affiliation, frontier status and log training data size. We draw via Cholesky decomposition, bound logs below by zero and omit weight status here. D regresses each log scale on the other, filling one missing scale when its counterpart is known.',
      '<b>处理方案。</b>A 使用有效观测。B 按年代与领域分层（前八类及其他），用层内中位数填补对数值，不足时退回年代再退回总体。C 逐单元平均五套链式方程插补值（15 次迭代，种子 2027）。用其余目标、年份、领域、机构、前沿状态及训练数据规模对数作预测变量。以 Cholesky 分解抽样，对数下界为零，此处不含权重状态。D 在两个对数规模变量间分别回归，仅一项有记录时用于填补另一项。'),
     A[2][6],
     P('For releases from 2010 onward, the annual log-compute slope falls from 0.6257 (484 records) under A to 0.5348 (976) under C. Across all years the log-compute standard deviation falls from 4.354 to 4.198. Both sample composition and shrinkage could explain these changes. The mean log citation measure barely moves. D strengthens the scale correlation by construction. We favor A to avoid imposing such relationships, checking sensitivity to selective disclosure. Section 5.3 pools separate imputations for inference.',
      '对于 2010 年以来的模型，计算量对数的年增长斜率从方案 A 的 0.6257（484 条）降至方案 C 的 0.5348（976 条）。全时期计算量对数的标准差从 4.354 降至 4.198，可能受样本构成和收缩共同影响。对数引用均值变化很小。D 会因构造方式增强规模相关性。主分析采用 A 以免人为引入关系，另检验披露偏差。第 5.3 节对独立插补结果合并推断。')]
    pages[5]=[H(6),A[3][1],
     P('Arithmetic means for the four scale and influence measures are 7.90 to 3,204 times their medians. Taking logarithms reduces skewness from 5.01–14.47 to between −1.24 and −0.03 and makes multiplicative changes additive. Adding one retains zero citations.',
      '规模和影响力的四项指标均值达到中位数的 7.90 至 3,204 倍。对数变换使偏度从 5.01 至 14.47 变为 −1.24 至 −0.03，并将倍数变化转为加法变化。引用次数加一保留零值。'),
     A[3][2],
     P('Releases accelerate after 2012. From 2010 onward the observed model-level slope implies 4.22-fold annual growth. Compute reaches 9.4 × 10<super>26</super> FLOP. The 2026 count covers only part of the year. This fit gives every reporting model equal weight. Section 7 instead gives each observed year one median, so years with many releases no longer dominate the trend.',
      '2012 年后发布增多。按 2010 年以来模型层面的拟合斜率，训练计算量平均每年变为原来的 4.22 倍，单模型最高达 9.4 × 10<super>26</super> FLOP。2026 年发布数仅覆盖部分月份。此处每个有记录的模型权重相同。第 7 节每个有效年份仅取一个中位数，可避免发布较多的年份主导趋势。'),
     A[3][4],A[3][5]]
    pages[6]=[('head','4.4 规模与权重开放状态' if zh else '4.4 Scale and Weight Access'),
     A[4][0],('fig',A[4][1][1],225,A[4][1][3]),
     P('The paired log-scale correlation is 0.922. Frontier models tend to lie at higher compute levels, though the scale associated with a frontier label changes over time. Shared variation between P and C motivates the collinearity check in Section 5.2.',
       '配对样本的对数相关系数为 0.922。前沿模型多位于高计算量区域，前沿标签所对应的规模也会随时间而变化。P 和 C 的共同变动促使我们在第 5.2 节检验共线性。'),
     A[4][3],A[4][5],
     P('Weights are open for 350 models, non-open for 498 and unknown for 254. Of 848 known cases, 592 report parameters, 449 compute and 438 citations. Open-weight medians are higher for all three indicators. The rank tests detect distributional differences, but unequal reporting and the mix of release years can also shift these distributions. At the 95th percentile the compute ordering reverses, with 6.87 × 10<super>24</super> FLOP for open and 2.58 × 10<super>25</super> for non-open weights. We therefore compare like-sized releases in Section 6.6, controlling for year, domain and affiliation.',
       '权重开放、未开放和状态未知的模型分别有 350、498 和 254 个。已知状态的 848 个模型中，592 个记录参数量、449 个记录计算量、438 个记录引用。开放组各项中位数均较高。秩检验显示分布有差异，披露率及年份构成不同也会产生这种差异。计算量第 95 百分位的顺序相反，开放组为 6.87 × 10<super>24</super> FLOP，未开放组为 2.58 × 10<super>25</super> FLOP。因此第 6.6 节控制年份、领域及机构类型，在相同参数量下进行比较。')]

    for j,g in enumerate(B):pages[7+j]=([H(7)] if j==0 else [])+[H(8+j)]+g[1:]
    for j,g in enumerate(ac.a+cl.b+ac.c):pages[10+j]=([H(11)] if j==0 else [])+[H(12+j)]+g[1:]
    for j,g in enumerate(C):pages[18+j]=([H(20)] if j==0 else [])+[H(21+j)]+g[1:]
    pages[22]+= [H(26),P('Our strongest check is agreement across validation designs. Compute and year rank frontier cases well even when related releases stay together. The estimated saving for open weights is much less stable. At 100 billion parameters its direction reverses when known partial activation is excluded. Because disclosure and architecture vary together, we recommend measuring actual compute and active counts before comparing efficiency. The wide forecast bands support flexible funding commitments.',
    '不同验证设计下的一致结果最有说服力。即使将同系列模型放在同一折，计算量和年份仍能较好识别前沿模型。权重开放能否节省计算量则不够稳健。排除已知部分激活的模型后，千亿参数处的估计方向反转。鉴于披露状况和架构相互关联，建议先测量实际计算量与活跃参数量再比较效率。预测区间较宽，预算分配应保留弹性。')]
    pages[23]=[H(27)]+M[0]
    pages[24]=[('head','政策备忘录（续）' if zh else 'Memorandum to the University Research Office (Continued)')]+M[1]
    pages[26]=data.disclosure
    pages[12].insert(4,P('Pairing the two ranking models by split gives an AP gain for compute and year of 0.063 to 0.127, with median 0.094. The choice depends on review costs. If a missed case costs L and an unnecessary review costs r, the temporal test gives losses of 2L + 5r for the full model and 10r for the simpler model. At this threshold the simpler model has lower loss when L exceeds 2.5r. This is a retrospective comparison on ten positives.',
    '按相同划分逐次比较，仅用计算量和年份的模型比完整模型的 AP 高 0.063 至 0.127，中位差为 0.094。若漏掉一个前沿模型的代价为 L，一次误报复核的代价为 r，时间留出测试中完整模型的损失为 2L + 5r，简化模型为 10r。在此阈值下，L 大于 2.5r 时简化模型损失更小。这一比较来自仅含十个正例的历史样本。'))
    pages[17].insert(-1,P('Halving the log-band width reduces the largest within-cell parameter ratio from 1.98 to 1.38. It also drops 59 of the 143 matched observations. The narrower comparison improves size balance while losing just over two fifths of the matched sample. Its interval still spans substantial compute savings and substantial increases.',
    '对数分档宽度减半后，同一单元内的最大参数量比从 1.98 降至 1.38，同时 143 个匹配样本中有 59 个退出。更窄的区间改善了规模平衡，却损失了约四成匹配样本。其区间仍同时覆盖大幅节省与大幅增加计算量的情形。'))
    pages[7].insert(7,P('Relative to language, the coefficients are 0.6510 for vision, 0.5304 for multimodal models and 0.7127 for image generation (HC3 p &lt; 0.01 each). Unknown access has its own large coefficient (1.0322, p = 0.00033). Combining these 44 cases with verified non-open models would change the reference group.',
      '以语言模型为参照，视觉、多模态、图像生成的系数分别为 0.6510、0.5304 和 0.7127（HC3 检验 p 均小于 0.01）。权重状态未知组的系数也较大（1.0322，p = 0.00033）。若将这 44 个样本并入确定未开放组，参照组的构成将发生变化。'))
    tb=pages[8][4]
    pages[8][4]=('table',[.221,.078,.101,.14,.12,.11,.11,.12],[r[:2]+[v]+r[2:] for r,v in zip(tb[2],['R<super>2</super>','0.3655','0.3551','0.3366','0.3543'])],tb[3])
    pages[8].append(P('At the minimum cross-validation error, Lasso adds compute, other or government affiliation and games to the seven common indicators. Parameters and year remain absent. This difference matters for interpretation. With correlated scale measures, a small error penalty for dropping one variable does not imply that its underlying technical quantity is unimportant.',
      '交叉验证误差最小时，Lasso 在七项共同指标外还保留了计算量、其他或政府机构及游戏领域，仍未选入参数量和年份。规模变量相关性较强，即便剔除某个变量只使预测误差小幅增加，也不能据此判定该变量所代表的技术指标不重要。'))
    pages[9][6:]=[
     P('In the recent sample, adjusted R<super>2</super> reaches 0.3740. The compute coefficient rises from 0.1082 to 0.2244 (95% CI 0.1192–0.3297). The open-weight ratio for citations plus one rises from 3.11 (1.88–5.13) to 4.04 (2.53–6.44). The frontier coefficient falls from 0.4902 to 0.1395. The recent frontier and parameter estimates are imprecise.',
     '近期样本调整 R<super>2</super> 为 0.3740，计算量系数由 0.1082 升到 0.2244（95% 区间 0.1192–0.3297）。开放组与未开放组的引用次数加一的几何均值比从 3.11（1.88–5.13）升至 4.04（2.53–6.44）。前沿标签系数从 0.4902 降至 0.1395。近期的前沿标签与参数量系数估计均不够精确。'),
     P('Each later year corresponds to a fitted ratio of 0.588 in the recent sample (coefficient −0.2305, 95% CI −0.3232 to −0.1377). Newer models have less time to accumulate citations. Changes in reporting could also contribute. The samples overlap, so establishing a change in slope would require a separate interaction test.',
     '近期样本中，发布每晚一年，拟合的几何均值比为 0.588（系数 −0.2305，95% 区间 −0.3232 至 −0.1377）。新模型累积引用的时间较短，披露方式变化也可能产生影响。两个样本重叠，要判断斜率是否改变还需单独检验交互项。'),
     P('After pooling imputations, compute and open weights retain positive coefficients. For industry-only affiliation the pooled p-values are 0.0498, 0.0697 and 0.0526 under seeds 2027, 2028 and 2029 (20 imputations each). A significance claim at 5% would depend on the random draws.',
     '合并插补结果后，计算量与权重开放的系数仍为正。随机种子分别取 2027、2028、2029（各插补 20 次）时，纯企业组的合并 p 值分别为 0.0498、0.0697、0.0526。按 5% 进行显著性判断会受随机抽样影响。')]
    g=pages[10]
    pages[10]=[('head','5.4 引用次数的局限' if zh else '5.4 What Citations Miss'),
     P('Citations measure scholarly attention. The catalog lacks counts for 43.4% of models, and the adjusted odds of missing citations are 2.971 times as high for industry-only releases as for the remaining models. Commercial use without a conventional publication could explain some gaps, but these data do not record that mechanism. A missing count cannot be read as zero influence. The catalog itself selects some releases for high citation counts. Even a model that adjusts perfectly for disclosure within the catalog would not remove this initial selection effect.',
      '引用次数衡量学术关注度。目录中 43.4% 的模型缺少引用记录，纯企业模型缺失引用的调整后发生比为其余模型的 2.971 倍。未发表常规论文的商业部署或可解释部分缺口，但数据无法验证这一机制。缺少引用记录不能等同于没有影响力。高引用本身就是部分模型被收录的原因。即使完全校正目录内的披露差异，也无法消除最初的选择效应。'),
     P('For university funding decisions we would compare citations within fields and release cohorts, then track downstream reuse and downloads, capability per unit of compute, deployment and documented public applications separately. A model with few citations but many independent adaptations would warrant a different assessment from a model with little evidence of either kind. These measures require additional data.',
      '高校评估资助项目时，可先在同领域、同发布时期内比较引用，再分别跟踪下游复用与下载、单位计算量的能力表现、部署情况及有记录的公共应用。一个引用较少但有大量独立衍生版本的模型，与两类证据都很少的模型应分别评价。上述补充指标仍需另行采集。'),
     g[0],g[1],
     P('Of 1,102 releases, 124 carry the frontier label F [R1]. We find positive values of both P and C for 481 models (94 frontier). Of these, 466 have a recorded year, domain and institution (86 frontier). Requiring known weight access leaves 401 models from 2005–2026 (44 frontier). We keep observed scales, including source estimates. Section 4.2 imputations use F and the whole catalog, which would leak validation information.',
      '1,102 个模型中有 124 个标记为前沿模型 F [R1]。要求 P、C 均为正且有记录后剩 481 个（前沿 94 个），再要求年份、领域和机构已知剩 466 个（86 个），权重状态也已知后剩 2005–2026 年的 401 个（44 个）。保留原始记录及来源估计值。第 4.2 节的插补使用了 F 和全样本，若用于分类会造成信息泄漏。'),
     P('Let p be the frontier score, t release year and O the open-weight indicator. Z encodes language and vision relative to other domains, plus industry and academic participation. A joint release can have both affiliations.',
      '令 p 为分类得分，t 为年份，O 表示权重开放。Z 包含以其他领域为基准的语言和视觉指标，以及企业与学术界参与指标，合作项目的后两项可同时取 1。'),g[4],
     P('We standardize within training folds and use L2 logistic regression with inverse penalty strength 1 and an unpenalized intercept. Only 11.0% of cases are positive. Assigning each of the n<sub>c</sub> observations in class c a weight of n/(2n<sub>c</sub>) splits the total weight equally between classes within each training fold. Identical stratified fivefold splits (seed 42) compare weighted, unweighted and weighted no-compute fits at 0.50. Weighted scores support screening and need calibration for probability estimates.',
      '每折仅用训练数据标准化，采用 L2 惩罚的逻辑回归，正则化强度的倒数取 1，截距不惩罚。按训练折类别计数赋权 n/(2n<sub>c</sub>)。正例仅占 11.0%，按频率倒数加权使两类对训练损失的总权重各占一半。使用相同的分层五折划分（种子 42），按 0.50 阈值比较加权、未加权和去掉计算量的加权模型。加权得分用于筛查，解释为概率前需要校准。'),
     ('fig',g[6][1],182,'图 9. 折外筛查。A 为精确率与召回率曲线，圆点对应 0.50 阈值，虚线代表前沿比例（44/401）。B 为加权模型混淆矩阵，行是真实类别，列为预测类别，百分比按行计算。' if zh else 'Figure 9. Out-of-fold screening. (A) Precision–recall curves with dots at 0.50 and the prevalence baseline (44/401). (B) Weighted confusion matrix by actual class (rows, with row percentages) and prediction (columns).')]
    pages[11].insert(1,P('Precision is the fraction of flags confirmed and recall the fraction of frontier cases recovered. F1 takes their harmonic mean. Average precision (AP) weights precision by recall increments. ROC AUC measures how often a positive outranks a negative, counting ties as half.',
     '精确率表示标记结果中实际为前沿的比例，召回率表示前沿模型被识别的比例，F1 为二者的调和平均数。平均精确率（AP）按召回率增量对精确率加权。ROC AUC 衡量正例得分超过负例的概率，同分计一半。'))
    pages[18].append(P('We compare forecast errors on the log scale because the decision concerns proportional growth. For example, predicting twice the observed value and predicting half of it both incur an absolute error of log<sub>10</sub>2. A loss measured in raw FLOP would give the latest high-compute years far more influence.',
      '预测关注相对增长，因此采用对数尺度比较误差。例如预测值为观测值的两倍或一半，绝对对数误差同为 log<sub>10</sub>2。若直接计算以 FLOP 为单位的误差，近年来计算量较大的年份将主导模型选择。'))
    pages[20].insert(-1,P('The two forecasts respond differently to an incomplete final year. The random walk starts at the last observation, so the jump in the 2026 parameter median carries into every forecast. The compute trend fits all observed years. Adding 2026 lowers the 2030 compute forecast by about 10%, whereas shifting the breakpoint from 2010 to 2014 changes it by a factor of 7.69.',
      '两个模型对不完整年份的反应不同。随机游走从最后一次观测出发，2026 年参数量中位数的跃升会传递至每个预测年份。计算量趋势使用全部有效年份拟合，纳入 2026 年使 2030 年计算量预测降低约 10%，而将折点从 2010 年移至 2014 年，预测值则变为原来的 7.69 倍。'))
    pages[21].insert(6,P('For Chinchilla the calculation is 5.76 × 10<super>23</super>/(6 × 70 × 10<super>9</super>) ≈ 1.371 trillion tokens, close to the reported 1.400 trillion. We compute errors before rounding. A difference can arise from the training stages included in C, attention overhead or rounded parameter counts.',
      '以 Chinchilla 为例，5.76 × 10<super>23</super>/(6 × 70 × 10<super>9</super>) 约为 1.371 万亿词元，接近原文披露的 1.400 万亿。误差按未舍入值计算。计入计算量的训练阶段不同、注意力开销及参数量取整均可能导致差异。'))
    return pages
