"""English submission and a synchronized Chinese reading edition."""
import re
import front, part_a1, part_a2, part_c, memo, b_ac, b_cluster
import q3_revision
import zh_front, zh_a1, zh_a2, zh_c, zh_memo
import b_ac_zh, b_cluster_zh
base_sections=[
 (3,'1. Question','1. 问题'),
 (3,'2. Sample','2. 样本'),
 (3,'3. Notation and Assumptions','3. 符号与假设'),
 (3,'4. Data Preparation and Exploration','4. 数据预处理与探索分析'),
 (3,'4.1 Data Audit and Field Coverage','4.1 数据核查与字段覆盖'),
 (4,'4.2 Missingness, Outliers and Imputation','4.2 缺失机制、异常值与插补'),
 (5,'4.3 Scale Distributions and Growth','4.3 规模分布与增长'),
 (7,'5. Statistical Modeling of Citation Impact','5. 引用影响力的统计建模'),
 (7,'5.1 Multiple Regression and Diagnostics','5.1 多元回归与残差诊断'),
 (8,'5.2 Collinearity and Variable Selection','5.2 共线性与变量筛选'),
 (9,'5.3 Time Trends and Multiple Imputation','5.3 时间趋势与多重插补'),
 (10,'6. Frontier Models, Clusters and Weight Access','6. 前沿模型、技术聚类与权重开放'),
 (10,'6.1 Frontier Classification and Class Imbalance','6.1 前沿模型识别与类别不平衡'),
 (11,'6.2 Screening Performance and Odds Ratios','6.2 筛查表现与比值比'),
 (12,'6.3 Validation Across Families, Time and Disclosure','6.3 模型系列、时间和披露情况的检验'),
 (13,'6.4 Clustering by Training Scale','6.4 按训练规模聚类'),
 (14,'6.5 Technical Profiles and Sensitivity to Sample Selection','6.5 技术特征与样本选择的影响'),
 (15,'6.6 Training Compute at Comparable Parameter Counts','6.6 同等参数量下的训练计算量'),
 (16,'6.7 Compute Ratios and Robustness','6.7 计算量比及稳健性检验'),
 (17,'6.8 Architecture and Matched Comparisons','6.8 架构差异与匹配比较'),
 (18,'7. Modeling AI Scale Growth and Training Tokens','7. AI 模型规模增长与训练词元估计'),
 (18,'7.1 Time Series and Model Selection','7.1 年度序列构建与模型选择'),
 (19,'7.2 Fitted Models and Forecasts Through 2030','7.2 拟合方程与 2026–2030 年预测'),
 (20,'7.3 Diagnostics, Interval Coverage and Sensitivity','7.3 诊断、区间覆盖率与敏感性'),
 (21,'7.4 Token Estimates for Dense Transformers','7.4 稠密 Transformer 的词元估计'),
 (22,'7.5 Scaling Relationships and Family Effects','7.5 规模关系与模型系列的影响'),
 (22,'8. Model Evaluation and Conclusions','8. 模型评价与结论'),
 (23,'9. Memorandum','9. 备忘录'),
 (25,'References','参考文献'),
 (26,'Report on Use of AI','AI 使用报告')]
questions = {base_sections[j]: q for q, j in enumerate((3, 7, 11, 20, 27), 1)}
overview=(3,'1–3. Research Overview','1–3. 研究概览')
sections=[overview]+base_sections[3:7]+[(6,'4.4 Scale and Weight Access','4.4 规模与权重开放状态')]+base_sections[7:11]+[(10,'5.4 Selection and Citation Bias','5.4 样本选择与引用偏差')]+base_sections[11:]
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
    def T(en,cn):return cn if zh else en
    def G(fig,en,cn,cap=None):return ('fig',fig[1],cap or fig[2],T(en,cn))
    def intro(i, en, cn):
        return '<b>'+H(i)[1]+T('. ','。')+'</b>'+T(en,cn)
    pages[3]=[
     ('section',overview[1+zh]),
     ('p',T(' ','　').join([
        intro(0,'How should universities allocate compute?','高校如何分配算力？'),
        intro(1,'The 1,102 Epoch AI models [R1] were selected for performance, use, citations, cost, historical value or editorial interest.',
          'Epoch AI [R1] 按性能、使用、引用、成本、历史价值或编辑判断收录 1,102 个模型。'),
        T('<br/>','')+intro(2,'P is parameter count, C training compute in FLOP and t release year. We keep estimates, flag unknown access and assume comparable future cohorts.',
          'P 为参数量，C 为训练计算量（FLOP），t 为发布年份。保留估计值，开放状态未知单列，假设未来样本可比。')])),
     ('roadmap',),
     ('paired_head',H(3)[1],H(4)[1]),
     ('atlas',),
     P('Figure 1. Missing counts and percentages, 1950–2026. Darker cells indicate higher rates. Paired fields share gaps. The last columns give Cramér’s V = √(χ²/n) by era, institution and weight access for known groups. A dash denotes no variation.',
       '图 1. 缺失数及总体、分期缺失率（1950–2026 年）。颜色越深缺失率越高，同一行字段缺失位置相同。末三列为年代、机构和权重状态已知样本的 Cramér’s V = √(χ²/n)，横线表示无变异。'),
     P('Of 62 fields, 42 have gaps. The 20 complete fields cover name, date, year, institution, domain and task counts, industry, academic and multinational flags, eight domain flags, selection criteria, frontier status and fine-tuning.',
       '62 个字段中 42 个有缺失。完整的 20 个包括名称、日期、年份，机构、领域和任务数，产学参与及跨国标记、八个领域标记、入选依据、前沿及微调标记。')]
    a1=A[0][2]
    counts=[['0.122 [0.082, 0.183]','1.460 [1.073, 1.989]'],['0.300 [0.222, 0.405]','1.574 [1.176, 2.107]'],['0.618 [0.463, 0.825]','2.971 [2.250, 3.925]']]
    tbl1=[T(['Field','Year U p','Org. χ² p','Access χ² p','Open OR [95% CI]','Group I OR [95% CI]'],['字段','年份 U p','机构 χ² p','权重 χ² p','开放 OR [95% 区间]','I 组 OR [95% 区间]'])]
    tbl1 += [[r[0].replace('引用次数','引用')]+r[3:6]+v for r,v in zip(a1[2][1:],counts)]
    a2=A[2][6]
    tbl2=[list(r) for r in a2[2]]
    tbl2[3][0]=T('C. MICE','C. 链式插补')
    tbl2.insert(4,['C + O, U','1,102','19.909 (4.209)','8.621 (2.228)','1,102','3.032','0.5480','0.9284'])
    pages[4]=[H(5),
     P('Release dates agree with recorded years (July 1950 to November 2026). No rows or names repeat. We keep distinct versions such as PointNet and PointNet++. For each core field, M marks a missing value. We model its odds using decades since 2020, industry without academia (I), open or unknown access (O or U, relative to verified non-open weights) and frontier status (F).',
       '发布日期（1950 年 7 月至 2026 年 11 月）与年份一致，无重复行或同名模型，保留 PointNet 和 PointNet++ 等不同版本。M 表示核心字段缺失。模型纳入距 2020 年的十年数、有产业无学术参与（I）、权重开放或未知（O、U，以已知未开放为参照）和前沿标记（F）。'),
     ('eq','logit Pr(M = 1) = α + β<sub>1</sub>(t − 2020)/10 + β<sub>2</sub>I + β<sub>3</sub>O + β<sub>4</sub>U + β<sub>5</sub>F'),
     ('table',[.11,.117,.119,.14,.25,.264],tbl1,T('Table 1. Unadjusted Mann–Whitney and chi-square tests and adjusted odds ratios for missing data. Open weights are compared with verified non-open weights and I with all other records.',
     '表 1. 缺失的未调整 Mann–Whitney 和卡方检验及调整后比值比。开放组对比已知未开放组，I 组对比其余全部记录。')),
     P('Open models have 87.8% lower adjusted odds of missing P and 70.0% lower odds of missing C. In table order, the remaining odds ratios are 1.315, 1.276 and 0.936 per decade, 1.951, 3.579 and 0.387 for U, and 0.411, 0.037 and 0.960 for F. These associations argue against completely random missingness. They cannot distinguish missing at random from nonrandom reporting.',
       '开放组 P 和 C 缺失的调整后比值分别降低 87.8% 和 70.0%。按表中行序，每十年的比值比分别为 1.315、1.276、0.936，U 为 1.951、3.579、0.387，F 为 0.411、0.037、0.960。这些关联不支持完全随机缺失，也无法区分随机缺失和非随机缺失。'),
     P('Citation gaps rise from 20/234 in 2018–21 to 341/523 in 2022–26, including all 103 releases in 2026. Adding max(t − 2022, 0) lowers AIC from 1399.91 to 949.06. The industry odds ratio falls from 2.971 to 1.090 [0.769, 1.543], or to 1.20 and 1.13 with 2020 and 2021 knots. The apparent gap depends on the time trend.',
       '引用缺失由 2018–2021 年的 20/234 升至 2022–2026 年的 341/523，2026 年 103 条全部缺失。加入 max(t − 2022, 0) 后 AIC 从 1399.91 降至 949.06，I 组比值比由 2.971 降至 1.090 [0.769, 1.543]。折点换成 2020 或 2021 年为 1.20 和 1.13，可见组间差异取决于时间趋势设定。'),
     P('<b>Outliers.</b> We check base-10 logs of P, C, cost and (citations + 1) against 1.5 IQR fences and flag absolute modified z-scores above 3.5. The union flags 19 low P values, 19 low C values and three zero citations across 31 models. We retain credible historical extremes including Samuel Neural Checkers (16 parameters) and GNN (30).',
      '<b>异常值。</b>对 P、C、成本及（引用次数 + 1）取常用对数。超出 1.5 倍四分位距界限或修正 z 分数绝对值大于 3.5 即标记。31 个模型共 41 处，参数量和算力偏低各 19 处，另有三处零引用。保留合理的历史极值，如 Samuel Neural Checkers（16 个参数）和 GNN（30 个参数）。'),
     P('<b>Treatments.</b> A uses available cases. B fills missing log values with medians by era and grouped domain, falling back to era then global medians. C averages five chained-equation imputations cell by cell (15 iterations, seed 2027) using the other targets, year, field, affiliation, frontier flag and log dataset size. We repeat C with O and U. D predicts either missing log scale from the other by linear regression.',
      '<b>处理方案。</b>A 采用有效观测。B 按年代和领域填补对数中位数，依次回退至年代和总体。C 对五次链式插补逐格取均值（15 轮，种子 2027），预测变量为其余目标、年份、领域、机构、前沿标记与数据规模对数。另加入 O 和 U 重做 C。D 以一种对数规模线性预测另一项缺失值。'),
     ('table',[.184,.077,.164,.161,.09,.112,.108,.104],tbl2,T('Table 2. Base-10 logs. Slopes are orders of magnitude per year for releases since 2010.',
     '表 2. 各方案的常用对数统计。斜率表示 2010 年以来训练计算量每年增长的数量级。')),
     P('The slope changes from 0.6257 (484 observations) to 0.5348 or 0.5480 (976). With a fixed design, averaging completed logs gives the mean fitted slope. Changes in sample and predictors matter. We use A to avoid imposing a scale relation and pool inference separately in Section 5.3.',
     '斜率从 0.6257（484 条）变为 0.5348 或 0.5480（976 条）。固定样本与设计矩阵时，对数逐格平均后拟合的斜率等于各次斜率均值。样本和预测变量会影响结果。主分析采用 A 以避免人为引入规模关系，合并推断见第 5.3 节。')]
    pages[5]=[H(6),A[3][1],
     P('Across the four scale and influence measures, a few large values pull means to 7.90–3,204 times their medians. Base-10 logs reduce skewness from 5.01–14.47 to between −1.24 and −0.03 and turn ratios into differences. Adding one to citations retains zero counts.',
       '少数极端大值使四项规模与影响力指标的均值达到中位数的 7.90 至 3,204 倍。常用对数将偏度从 5.01 至 14.47 降至 −1.24 至 −0.03，并将倍数关系转化为差值。引用次数加一可保留零值。'),
     A[3][2],
     P('Releases grew faster after 2012. The model-level trend since 2010 implies a 4.22-fold annual increase in training compute, with a maximum of 9.4 × 10<super>26</super> FLOP. The 2026 count is partial. Years with more releases carry more weight in this fit. Section 7 gives each observed year one median to avoid this imbalance.',
       '2012 年后发布增多。按 2010 年以来模型层面的拟合趋势，训练计算量平均每年变为原来的 4.22 倍，单模型最高达 9.4 × 10<super>26</super> FLOP。2026 年仅覆盖部分月份。此处发布较多的年份权重更高，第 7 节每个有效年份取一个中位数以避免这种失衡。'),
     G(A[3][4],'Figure 3. Primary domains (A) and sector participation (B). Counts in parentheses include all releases within each period, including those with unknown affiliation.',
       '图 3. 主要领域（A）与机构参与构成（B）。括号内为各期全部记录数，包含机构类型未知的记录。'),A[3][5]]
    pages[6]=[('head',T('4.4 Scale and Weight Access','4.4 规模与权重开放状态')),
     P('Industry without academia accounts for 645 releases and academia without industry for 254. These groups include 7 and 11 releases involving government or research collectives, respectively. Both sectors participate in 174, neither in 9 and affiliation is unknown for 20. The two weight indicators agree wherever recorded. Among the 546 compute values, 323 are rated confident, 156 likely and 67 speculative.',
      '有产业无学术参与 645 个，有学术无产业参与 254 个，其中分别有 7 和 11 个还涉及政府或研究团体。产学共同参与 174 个，两者均无 9 个，机构类型未知 20 个。两项权重指标在有记录时一致。546 条计算量记录中，323 条为高可信，156 条为可能，67 条为推测。'),
     G(A[4][1],'Figure 4. (A) Raw observations and pooled least-squares fit for 481 models. (B) Each vertical segment joins the two group medians for one release year.',
      '图 4. （A）481 个模型的原始观测和全期最小二乘拟合线。（B）每条竖线连接同年两组训练计算量中位数。',195),
     P('Log P and log C correlate at 0.922. Frontier models had higher median compute in all 26 years with both groups. Pooling years reverses the comparison. The 94 frontier models have a median of 1.81 × 10<super>19</super> FLOP versus 4.21 × 10<super>21</super> for 387 others. Their median release years are 2014 and 2022. This imbalance motivates controlling for year in Section 6.1.',
      '参数量与计算量的对数相关系数为 0.922。两组均有记录的 26 个年份内，前沿组算力中位数每年均较高。合并各年后次序反转，94 个前沿模型为 1.81 × 10<super>19</super> FLOP，387 个其他模型为 4.21 × 10<super>21</super> FLOP。两组发布年份中位数分别为 2014 和 2022 年，因此第 6.1 节控制发布年份。'),
     G(A[4][3],'Figure 5. Recorded scale and citations by weight access. Boxes span the middle 50%.',
       '图 5. 按权重开放状态比较规模与引用。箱体覆盖中间 50% 的观测。'),A[4][5],
     P('Of 1,102 models, 350 have open weights, 498 have non-open weights and 254 lack this information. Open models have higher observed medians, yet their 95th percentile of compute is lower (6.87 × 10<super>24</super> versus 2.58 × 10<super>25</super> FLOP). Missing parameter rates differ too (9.4% versus 44.8%). Section 6.6 compares models of similar size after adjusting for year, domain and affiliation.',
       '1,102 个模型中，350 个权重开放，498 个未开放，254 个未知。开放组各项观测中位数较高，但计算量第 95 百分位较低（6.87 × 10<super>24</super> 与 2.58 × 10<super>25</super> FLOP）。参数量缺失率也有差异（9.4% 与 44.8%）。第 6.6 节控制年份、领域和机构后比较同规模模型。')]
    for j,g in enumerate(B):pages[7+j]=([H(7)] if j==0 else [])+[H(8+j)]+g[1:]
    for j,g in enumerate(ac.a+cl.b+ac.c):pages[10+j]=([H(11)] if j==0 else [])+[H(12+j)]+g[1:]
    for j,g in enumerate(C):pages[18+j]=([H(20)] if j==0 else [])+[H(21+j)]+g[1:]
    pages[22].extend([
        ('conclusion', H(26)[1]),
        P('Compute and release year helped identify frontier models, while the apparent saving from open weights at 100 billion parameters reversed when we excluded models with partial activation.',
          '训练计算量和发布年份有助于识别前沿模型，而千亿参数处开放组的计算量优势在剔除仅激活部分参数的模型后发生反转。'),
        P('Citation comparisons depend on which models enter the catalog, and two models with similar historical errors gave forecasts of 2030 training compute that differed by a factor of 6.77.',
          '引用量比较受样本入选条件影响，历史误差相近的两种预测模型对 2030 年训练计算量的预测值之比达 6.77。'),
        P('<b>Universities should assess capability independently, base purchases on campus GPU-hour demand and test the budget against both forecasts.</b>',
          '<b>高校应独立评估模型能力，按校内 GPU 卡时需求安排采购，并用两种预测情景检验预算能否满足需求。</b>')
    ])
    pages[23]=[H(27)]+M[0]
    pages[24]=[('head','备忘录（续）' if zh else 'Memorandum (Continued)')]+M[1]
    pages[26]=data.disclosure
    pages[12].insert(4,P('Pairing the two ranking models by split gives an AP gain for compute and year of 0.063 to 0.127, with median 0.094. The choice depends on review costs. If a missed case costs L and an unnecessary review costs r, the temporal test gives losses of 2L + 5r for the full model and 10r for the simpler model. At this threshold the simpler model has lower loss when L exceeds 2.5r. This is a retrospective comparison on ten positives.',
    '按相同划分逐次比较，仅用计算量和年份的模型比完整模型的 AP 高 0.063 至 0.127，中位差为 0.094。若漏掉一个前沿模型的代价为 L，一次误报复核的代价为 r，时间留出测试中完整模型的损失为 2L + 5r，简化模型为 10r。在此阈值下，L 大于 2.5r 时简化模型损失更小。这一比较来自仅含十个正例的历史样本。'))
    pages[17].insert(-1,P('Halving the log-band width reduces the largest within-cell parameter ratio from 1.98 to 1.38. It also drops 59 of the 143 matched observations. The narrower comparison improves size balance while losing just over two fifths of the matched sample. Its interval still spans substantial compute savings and substantial increases.',
    '对数分档宽度减半后，同一单元内的最大参数量比从 1.98 降至 1.38，同时 143 个匹配样本中有 59 个退出。更窄的区间改善了规模平衡，却损失了约四成匹配样本。其区间仍同时覆盖大幅节省与大幅增加计算量的情形。'))
    # Citations: keep the full specification and separate checks for sample and time.
    q=pages[9]
    q[1]=P('Among 272 releases after 2015, seven have unknown weight access. Refitting the full model raises R<super>2</super> to 0.4132 and lowers RMSE to 0.7410. The compute slope more than doubles to 0.2244 [0.1192, 0.3297], while the open-weight ratio rises from 3.11 to 4.04 [2.53, 6.44]. The samples overlap, so a change in slopes would require a formal interaction test. Each later release year multiplies the fitted geometric mean of citations plus one by 0.588, consistent with less time to accrue citations.',
       '2015 年后的 272 条记录中有 7 条权重状态未知。重拟合完整模型后 R<super>2</super> 升至 0.4132，RMSE 降至 0.7410。计算量系数增至原来的两倍多，达到 0.2244 [0.1192, 0.3297]。开放权重的调整后倍数从 3.11 升至 4.04 [2.53, 6.44]。两个样本重叠，判定斜率是否变化还需检验交互项。晚发布一年，引用次数加一的拟合几何均值为原来的 0.588 倍，与引用累积时间较短一致。')
    q[2:4] = [
        P('We fit the same model to each of 20 completed datasets of 1,102 records (seed 2027). Both imputation models use the predictors in Section 4.2 plus O and U. The second adds max(t − 2022, 0) to the imputation step alone. Rubin’s rules [R2] combine the mean HC3 variance W and the between-imputation variance B to estimate total variance V and approximate t degrees of freedom ν.',
          '对 1,102 条记录，分别在 20 份插补数据上拟合同一模型（种子 2027）。两种插补方案均在第 4.2 节的辅助变量中加入 O 与 U，第二种仅在插补阶段加入 max(t − 2022, 0)。用 Rubin 法则 [R2] 合并平均 HC3 方差 W 和插补间方差 B，得到总方差 V 和近似 t 自由度 ν。'),
        q[2],
    ]
    r=[list(row) for row in q[4][2]]
    r[0]=T(['Predictor','Full (316)','After 2015 (272)','MI, linear','MI, 2022 knot'],['变量','全样本 (316)','2015 年后 (272)','线性插补','2022 折点插补'])
    r[-1][0]=T('Industry (G<sub>1</sub>)','产业组 (G<sub>1</sub>)')
    header=r[0]
    r=[a+[b] for a,b in zip(r[1:],['−0.1316 (.0243)','0.0533 (.1984)','0.0039 (.6690)','0.4221 (&lt;.001)','0.6899 (&lt;.001)','0.1105 (.2491)'])]
    r=[[c.replace('(0.','(.').replace('(&lt;0.','(&lt;.') for c in a] for a in r]
    q[4]=('table',[.178,.20,.208,.204,.21],[header]+r,T('Table 7. (A) Six of 17 slopes with p-values. The first two fits use HC3. Both multiple imputation (MI) columns pool tests for the same outcome model with a linear year term.',
     '表 7. （A）从 17 个斜率中选列 6 项及括号内的 p 值。前两列采用 HC3，后两列为多重插补的合并检验，结果模型均含线性年份项。'))
    q[6:]=[P('For open weights, the pooled 95% interval moves from [0.227, 0.562] to [0.259, 0.585]. For G<sub>1</sub> it moves from [0.0002, 0.379] to [−0.078, 0.299]. The compute interval now crosses zero [−0.029, 0.136]. With all 2026 citations missing, both imputations extrapolate from earlier years. Across seeds 2027–29, only open weights among these three variables retain positive intervals under both specifications. Even with linear imputation, the industry p-value varies from 0.0498 to 0.0697.',
     '开放权重的合并 95% 区间由 [0.227, 0.562] 变为 [0.259, 0.585]。I 组由 [0.0002, 0.379] 变为 [−0.078, 0.299]，计算量的区间也跨过零 [−0.029, 0.136]。2026 年引用全部缺失，两种插补均须从早年外推。使用种子 2027、2028 和 2029 重复计算，在这三项变量中，仅权重开放在两种设定下的区间始终高于零。仅看线性插补，产业组 p 值也在 0.0498 至 0.0697 之间波动。')]
    g=pages[10]
    comp=[T(['Specification','n','Open ratio [95% CI]','Frontier ratio','Frontier p'],['设定','n','开放倍数 [95% 区间]','前沿倍数','前沿 p 值']),
       [T('Linear year','线性年份'),'316','3.11 [1.88, 5.13]','3.09','0.0022'],
       [T('2015 knot','2015 年折点'),'316','3.83 [2.38, 6.15]','1.70','0.146'],
       [T('Exclude sole high-citation entries','剔除仅靠高引入选者'),'271','2.71 [1.70, 4.31]','2.88','0.010'],
       [T('Exclude all high-citation tags','剔除所有含高引标签者'),'202','1.91 [1.20, 3.03]','0.90','0.860']]
    pages[10]=[('head',T('5.4 Selection and Citation Bias','5.4 样本选择与引用偏差')),
     ('table',[.355,.07,.253,.171,.151],comp,T('Table 7. (B) Adjusted geometric mean ratios for citations plus one, with HC3 inference.',
      '表 7. （B）引用次数加一的调整后几何均值比，采用 HC3 推断。')),
     P('Adding max(t − 2015, 0) lowers AIC from 806.33 to 772.45. High citations helped select 297 of 1,102 releases and 114 of our 316, including 45 selected on citations alone. Excluding all 114 leaves a positive open-weight association but reverses the frontier estimate. It removes 37 of 44 unknown-access cases, reducing their ratio from 10.77 to 0.98. This check cannot eliminate selection bias. Compare citations within cohorts and fields alongside reuse, deployment and capability per FLOP.',
       '加入 max(t − 2015, 0) 后 AIC 从 806.33 降至 772.45。1,102 条中 297 条因高引入选，316 条样本中有 114 条，其中 45 条仅因高引入选。剔除 114 条后，开放权重仍呈正关联，前沿估计方向反转。44 条权重未知记录中有 37 条被剔除，该组倍数从 10.77 降至 0.98。这项检验无法消除选择偏差。应在同年同领域比较引用，结合复用、部署及单位算力表现评价。'),
     g[0],g[1],
     P('Of 1,102 releases, 124 are frontier [R1]. Positive P and C leave 481 records (94 frontier). Requiring year, domain and institution leaves 466 (86), then known weight status leaves 401 (44) in 2005–26. We exclude label-informed imputations to prevent leakage.',
       '1,102 条中 124 条为前沿 [R1]。P、C 为正且有记录者 481 条（前沿 94 条）。要求年份、领域与机构类型已知后剩 466 条（86 条），再限定权重已知得 2005–2026 年 401 条（44 条）。排除使用标签的插补以防泄漏。'),
     P('For score p, Z indicates language and vision relative to other domains, plus industry and academic participation. Only six records have neither sector (two government, four research collectives).',
       '令 p 为得分。Z 指示相对其他领域的语言、视觉及产业和学术参与。仅六条两类机构均未参与（政府两条，研究团体四条）。'),g[4],
     P('We standardize within each training fold and fit L2 logistic regression (inverse strength 1, intercept unpenalized). Only 11% are positive. Class weights n/(2n<sub>c</sub>) balance the two classes. Identical stratified fivefold splits (seed 42) compare models at 0.50. Weighted scores need calibration before use as probabilities.',
       '在训练折内标准化，拟合 L2 逻辑回归（正则强度倒数为 1，截距不惩罚）。正例占 11%，按 n/(2n<sub>c</sub>) 加权平衡两类。采用相同的分层五折（种子 42）在阈值 0.50 比较模型。加权得分用作概率前须校准。'),
     G(g[6],'Figure 9. (A) Out-of-fold precision–recall curves. Dots mark 0.50 and the dashed line marks prevalence. (B) Weighted eight-variable predictions by true class (rows).',
       '图 9. （A）折外精确率–召回率曲线，圆点为阈值 0.50，虚线为正例占比。（B）八变量加权模型混淆矩阵，按真实类别分行。',178)]
    pages[11].insert(1,P('Precision is the fraction of flags confirmed and recall the fraction of frontier cases recovered. F1 takes their harmonic mean. Average precision (AP) weights precision by recall increments. ROC AUC measures how often a positive outranks a negative, counting ties as half.',
     '精确率表示标记结果中实际为前沿的比例，召回率表示前沿模型被识别的比例，F1 为二者的调和平均数。平均精确率（AP）按召回率增量对精确率加权。ROC AUC 衡量正例得分超过负例的概率，同分计一半。'))
    # Ranking and interpretation serve different purposes.
    q=pages[12]
    q[1]=P('The frontier label may reflect compute rank at release. Omitting compute drops fivefold AP to 0.435. We compare the eight-variable model with a weighted ranker using only log<sub>2</sub>C and year. In a full refit on 401 records, its odds ratios are 1.893 [1.798, 2.003] per doubling of compute and 0.235 [0.203, 0.267] per later year, using the 1,000 grouped bootstrap refits described in Section 6.2.',
     '前沿标签可能反映发布时的计算量排名。去掉计算量后五折 AP 降至 0.435。我们将八变量模型与仅使用计算量以 2 为底的对数和年份的加权排序模型比较。后者在 401 条记录上重拟合，按第 6.2 节分组自助重拟合 1,000 次，计算量翻倍的比值比为 1.893 [1.798, 2.003]，晚一年为 0.235 [0.203, 0.267]。')
    q[3]=('table',[.221,.16,.268,.155,.196],[
     T(['Predictors','5-fold AP<br/>Hits / FP','Grouped AP<br/>Median [Q1, Q3]','Later AP','Later hits / FP'],['预测变量','五折 AP<br/>命中 / 误报','分组 AP<br/>中位数 [Q1, Q3]','时间 AP','时间命中 / 误报']),
     [T('All eight','八变量'),'0.870<br/>41 / 32','0.858 [0.839, 0.867]','0.803','8 / 5'],
     [T('Compute, year','计算量、年份'),'0.956<br/>44 / 30','0.951 [0.944, 0.956]','0.950','10 / 10'],
     [T('Omit compute','去掉计算量'),'0.435<br/>32 / 67','0.423 [0.417, 0.429]','0.606','6 / 2']],
     T('Table 8. Ranking and screening. Hits and false positives (FP) use a score threshold of 0.50. The later test covers 2023–26. Grouped AP summarizes 30 splits.',
       '表 8. 排序与筛查。命中和误报按 0.50 阈值统计，时间测试覆盖 2023–2026 年。分组 AP 汇总 30 次划分。'))
    q[5:]=[
     P('Compute and year rank first in all 30 grouped splits. We recommend these two variables for triage and the eight-variable model for interpreting conditional associations. For the two-variable model, adding 65 records with unknown access to the 247 historical training cases leaves ten hits on the same 154 test cases. AP changes from 0.950 to 0.957, but false alarms rise from 10 to 31.',
     '双变量模型在 30 次分组检验中排序均居首位，适合安排复核优先级。八变量模型用于解释条件关联。对双变量模型，在 247 条训练记录中再加入 65 条开放状态未知的历史记录，对同一批 154 条测试样本仍命中 10 个，AP 从 0.950 变为 0.957，误报却从 10 增至 31。'),
     P('To test sensitivity to missing weight status, we also repeat fivefold validation with all 466 cases, retaining the original 401 fold assignments. The expanded eight-variable fit adds an unknown-access indicator. Its AP is 0.784 on 466 records and 0.598 on the original 401 held-out cases, down from 0.870. Of the 65 added records, 42 are frontier. Disclosure changes the class mix. Set a review threshold within the training period to match staff capacity, test it on new releases and assess capability with independent benchmarks.',
     '另以全部 466 个模型做五折检验，保持原 401 个模型的分折不变。扩展的八变量模型增加未知状态指标，466 条记录的 AP 为 0.784，在原 401 个折外样本上从 0.870 降到 0.598。新增的 65 条记录中有 42 个前沿模型，披露情况改变了类别构成。应在训练期按人力预算选定阈值，用新发布模型验证，再以独立基准衡量能力。')]
    pages[13][-1]=P('The two groups describe relative scale. The smaller group is older and mostly vision-oriented, the larger one language-oriented. Of 94 historical frontier models, 44 enter Section 6.1. Of 157 cost records, 151 belong to the larger group.',
       '两组描述相对规模。较小组发布较早，视觉居首，较大组以语言为主。94 个历史前沿模型中 44 个进入第 6.1 节。157 条有成本记录的模型中 151 个在较大组。')
    pages[14].insert(2,P('For K = 3 the ordered groups contain 46, 183 and 252 models, with median release years 1992, 2018 and 2023. Vision leads the first group and language the other two. Only 0, 48 and 109 have cost data. This coverage cannot establish a distinct low-cost open-weight class.',
       'K = 3 时按算力升序分为 46、183、252 个模型，发布年份中位数为 1992、2018、2023 年，首组视觉最多，其余两组语言最多。三组仅 0、48、109 个有成本记录，无法据此识别出独立的低成本权重开放类。'))
    q=pages[15]
    q[2]=P('Of 481 releases with positive P and C, we retain the 401 with known year, domain, organization type and weight status used in Task 3(a). This gives 221/350 open and 180/498 non-open cases. We exclude all 254 unknown statuses and keep reported estimates.',
      '在 P、C 均为正的 481 条记录中，先要求年份、领域与机构类型已知，再限定权重状态已知，得到与第 3(a) 问相同的 401 条。开放组为 221/350，未开放组为 180/498。排除 254 条状态未知的记录，保留原有估计值。')
    q[5]=P('Controls Z include year relative to 2020, language, vision, industry and academic participation. O indicates open weights. OLS gives R<super>2</super> = 0.804. The adjusted geometric mean ratio is R(P) = 2<super>δ+θx</super>, with δ = 0.341 (HC3 SE 0.380) and θ = −0.264 (SE 0.089, 95% CI −0.439 to −0.089, p = 0.003). Elasticities of 1.018 for open and 1.283 for non-open weights imply 2.03 and 2.43 times the compute per doubling of P.',
     'Z 控制相对 2020 年的年份、语言、视觉、产业与学术参与，O 表示开放权重。OLS 得 R<super>2</super> = 0.804。调整后几何均值比 R(P) = 2<super>δ+θx</super>，其中 δ = 0.341（HC3 标准误 0.380），θ = −0.264（标准误 0.089，95% 区间 −0.439 至 −0.089，p = 0.003）。开放与未开放的弹性为 1.018 和 1.283，参数量翻倍对应算力增至 2.03 和 2.43 倍。')
    q[6]=G(q[6],'Figure 13. (A) Points are observations. Lines show fitted geometric means at common control values. (B) Open/non-open ratio with pointwise (inner) and simultaneous (outer) 95% bands.',
     '图 13. （A）散点为原始观测，线为共同控制变量取值下的拟合几何均值。（B）开放与未开放计算量比，内外带分别为逐点和整条曲线的同时 95% 区间。')
    pages[16][5]=P('At one billion parameters, the ratio is 2.33. The 95% interval for that point alone is [1.168, 4.637]. Bonferroni adjustment for the three prespecified scales gives [1.003, 5.402]. Simultaneous coverage of the whole curve gives [0.984, 5.505], which includes 1. Excluding speculative estimates gives 2.01 [0.96, 4.20]. In language alone, only four open and three non-open observations are nearby.',
      '在 10 亿参数处，比值为 2.33。单点 95% 区间为 [1.168, 4.637]，对三个预设规模作 Bonferroni 校正后为 [1.003, 5.402]。整条曲线同时带为 [0.984, 5.505]，包含 1。排除推测性估计后为 2.01 [0.96, 4.20]。仅看语言模型，该规模附近只有 4 个开放和 3 个未开放样本。')
    q=pages[17]
    q[1]=P('All 14 releases from 2026 in the overlap sample are open. Requiring at least two models per access group in each year-by-domain stratum leaves 215 observations (127 open, 88 non-open) in 12 strata. Separate stratum intercepts yield a 100-billion ratio of 0.71 [0.37, 1.34]. With a quadratic year term, the slope interaction has p = 0.141.',
     '共同范围内 2026 年的 14 个模型均开放权重。每个年份与领域组合内要求开放、未开放各至少两个，保留 12 层、215 条记录（开放 127，未开放 88）。逐层设置截距后，千亿参数处比值为 0.71 [0.37, 1.34]。加入年份二次项时斜率交互项 p = 0.141。')
    q[6]=P('Halving the log-band width lowers the largest within-cell parameter ratio from 1.98 to 1.38 but drops 59 cases. The strict code-and-weights comparison retains only 15 open and 17 non-open models. Omitting one matched cell at a time shifts its ratio from 0.664 to 2.189, compared with 0.942 to 1.228 for the primary match. The 12-cell result is exploratory.',
       '对数分档宽度减半后，单元内最大参数量比从 1.98 降至 1.38，同时损失 59 条。严格限定权重与代码后只有 15 个开放与 17 个未开放模型。每次剔除一个匹配单元，比值范围为 0.664–2.189，主匹配为 0.942–1.228。仅含 12 个单元的严格匹配只作探索。')
    # Changes in available cohorts can affect both model choice and the target median.
    pages[18].append(P('The two best compute models differ by just 0.027 in log MAE, yet their 2030 forecasts differ by a factor of 6.77. To test whether this choice depends on an early year, we remove each of the 25 observed years through 2015 in turn, holding all 50 evaluation targets fixed. The segmented model wins 21 times and the random walk three times. Only omitting 2008 selects the ten-year trend.',
      '计算量预测误差最小的两种模型，对数 MAE 仅差 0.027，2030 年预测值之比却达 6.77。为检验选模是否依赖早期某一年，依次剔除截至 2015 年有算力记录的 25 个年份，保持 50 个评价目标不变。分段趋势胜出 21 次，随机游走 3 次，仅略去 2008 年时选中近十年趋势。'))
    pages[19][7]=G(pages[19][7],'Figure 15. Historical fits use elapsed drift since the last observation (A) or the segmented trend (B). Shading marks nominal 95% bands. Diamonds mark partial 2026 data.',
       '图 15. 历史拟合采用前次观测加间隔期漂移量（A）或分段趋势（B）。阴影为名义 95% 预测区间，菱形表示 2026 年部分观测。',286)
    q=pages[20]
    q[4]=P('At each origin in 2015–24 we reselect with the preceding ten target years and calibrate on twelve. Through 2025, 33/40 P bands (82.5%) and 40/40 C bands (100%) cover realized medians. Just one P forecast uses drift and five C forecasts use the 2012 trend. This tests the selection procedure. Forecasts overlap, and each final horizon has only 12 calibration errors.',
      '在 2015–2024 年各起点用过去十个目标年重选模型，取十二年校准。到 2025 年，P、C 的区间分别覆盖 33/40（82.5%）、40/40（100%）。仅一个 P 预测使用漂移模型，五个 C 预测使用 2012 年分段模型。这检验的是重选流程。预测相互重叠，最终每个步长只有 12 项校准误差。')
    q[5]=P('From 2025 to partial 2026 the median P rises 4.77-fold to 600 billion. Of 60 and 45 reported totals, 35 and 39 show partial activation. Among 57 and 43 releases reporting both counts, active medians rise from 23 to 32 billion. Both 2026 medians (P and 5.319e24 FLOP) fall inside the one-step bands. Updating through November raises the 2030 P forecast 3.18-fold. Calibration still ends in 2025.',
       '2025 年至 2026 年部分年度，P 中位数增至 6,000 亿，为原来的 4.77 倍。各有 60、45 条总量记录，其中 35、39 条明确只激活部分参数。在两项齐全的 57、43 条中，活跃参数中位数仅从 230 亿增至 320 亿。2026 年的 P 与算力中位数（5.319e24 FLOP）均在一步预测区间内。纳入当年记录后 2030 年 P 预测变为原来的 3.18 倍，区间仍只校准至 2025 年。')
    t=q[6]
    rows=[list(row) for row in t[2]]
    rows[0]=T(['2030 scenario','P estimate','C (FLOP)','C MAE'],['2030 年情景','P 预测值','C（FLOP）','C 的 MAE'])
    for i,r in enumerate(rows[1:],1):r.append({1:'1.059',5:'2.143',6:'1.186'}.get(i,'—'))
    rows[2][0]=T('Partial 2026 update','纳入 2026 年部分记录')
    rows[3][0]=T('Updated 95% band','更新的 95% 区间')
    rows[7][0]=T('Annual maximum','改用年度最大值')
    rows[8][0]=T('C knot at 2010','C 折点取 2010 年')
    rows[9][0]=T('C knot at 2014','C 折点取 2014 年')
    rows[2:2]=[[T('C random walk with drift','C 带漂移随机游走'),'—','3.747e26','1.086'],
      [T('Omit 2008, fixed knot','去掉 2008 年，固定折点'),'—','7.484e26','1.112'],
      [T('Omit 2008, refit 10-year trend','去掉 2008 年，重选十年趋势'),'—','2.320e28','1.039'],
      [T('C excluding speculative values','C 排除推测性估计'),'—','2.290e27','0.975']]
    q[6]=('table',[.365,.257,.257,.121],rows,T('Table 13. Forecast sensitivity and rolling log errors. Dashes denote unreported quantities.',
     '表 13. 预测敏感性与滚动对数误差。横线表示该项未列出。'))
    q[7:]=[P('Only GNN reports compute in 2008 (1/6). Its median has the same weight as the 41 observations summarized in 2025. Omitting 2008 cuts the segmented forecast by 70.5%, but reselecting reverses the direction. Excluding speculative estimates leaves 437/497 records and retains the knot. This changes the target medians, so the lower MAE cannot establish superior accuracy.',
       '2008 年仅 GNN 有算力记录（1/6），该年的中位数与 2025 年 41 条观测形成的中位数等权。略去 2008 年，固定分段模型的预测下降 70.5%，重选模型却使预测上升。排除推测性估计后保留 437/497 条，仍选分段模型，但评价目标也改变，较低 MAE 不能证明精度提高。')]
    q=pages[21]
    q[4]=P('Of 481 models with positive P and C, 239 appeared in 2020–24. Restricting to language leaves 128, excluding fine-tunes leaves 107, and requiring equal or unreported active counts leaves 100. Of these, 70 lack active counts. We chose nine cases from six families with primary reports documenting dense text pretraining and identifiable training runs. They span different scales and include both within-family and similar-compute comparisons. This purposive sample does not classify the other 91 as sparse. OPT reports corpus size, which cannot establish cumulative tokens processed.',
      'P 和 C 完整的 481 个模型中，239 个发布于 2020–2024 年。限定语言领域得 128 个，排除微调后为 107 个，再要求活跃量等于总量或未报告，剩 100 个，其中 70 个缺少活跃量。选取原始报告可确认稠密文本预训练和具体训练任务的六个系列九个案例，覆盖不同规模，便于在系列内及相近算力下比较。这是目的性选样，其余 91 个的架构仍待核实。OPT 披露的是语料库大小，据此无法确定实际处理的累计词元数。')
    pages[21].insert(6,P('For Chinchilla the calculation is 5.76 × 10<super>23</super>/(6 × 70 × 10<super>9</super>) ≈ 1.371 trillion tokens, close to the reported 1.400 trillion. We compute errors before rounding. A difference can arise from the training stages included in C, attention overhead or rounded parameter counts.',
      '以 Chinchilla 为例，5.76 × 10<super>23</super>/(6 × 70 × 10<super>9</super>) 约为 1.371 万亿词元，接近原文披露的 1.400 万亿。误差按未舍入值计算。计入计算量的训练阶段不同、注意力开销及参数量取整均可能导致差异。'))
    q=pages[22]
    q[3]=G(q[3],'Figure 16. Training compute (A) and estimated tokens (B) against total parameters. Model numbers follow Table 14.',
      '图 16. 训练计算量（A）与估计词元数（B）对总参数量的关系。编号遵循表 14 的行序。')
    q[4]=P('At similar compute, Chinchilla uses one quarter of Gopher’s parameters. Its token count is 3.65 times Gopher’s by the formula and 4.67 times by author disclosures. The annual C and P medians can refer to different models. Dividing them does not identify a dense model’s token needs.',
     '相近算力下，Chinchilla 的参数量为 Gopher 的四分之一。两者词元数之比按公式估算是 3.65，按作者披露值则为 4.67。C 和 P 的年度中位数可能来自不同模型，用两者相除无法确定某个稠密模型的词元需求。')
    q3_revision.revise(pages, zh)
    return pages
