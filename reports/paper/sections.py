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
 (18,'7. Scale Growth and Training Tokens','7. 规模增长与训练词元'),
 (18,'7.1 Choosing an Annual Growth Model','7.1 年度增长模型的选择'),
 (19,'7.2 Parameter Estimation and Forecasts Through 2030','7.2 参数估计与 2030 年前的预测'),
 (20,'7.3 Diagnostics, Interval Coverage and Sensitivity','7.3 诊断、区间覆盖率与敏感性'),
 (21,'7.4 Token Estimates for Dense Transformers','7.4 稠密 Transformer 的词元估计'),
 (22,'7.5 Scaling Relationships and Family Effects','7.5 规模关系与模型系列的影响'),
 (22,'8. Model Evaluation and Conclusions','8. 模型评价与结论'),
 (23,'9. Memorandum to the University Research Office','9. 致高校科研管理部门的备忘录'),
 (25,'References','参考文献'),
 (26,'Appendix. Disclosure of AI Use','附录　AI 使用披露')]
sections=base_sections[:7]+[(6,'4.4 Scale and Weight Access','4.4 规模与权重开放状态')]+base_sections[7:11]+[(10,'5.4 Selection and Citation Bias','5.4 样本选择与引用偏差')]+base_sections[11:]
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
    def intro(i,e,z):return ('p','<b>'+H(i)[1]+T('.','。')+'</b> '+T(e,z))
    pages[3]=[
     intro(0,'Should universities use model scale or open weights to set research budgets? We examine 1,102 notable releases in the Epoch AI catalog [R1].',
     '高校应如何使用模型规模和权重开放信息分配科研预算？我们分析题给 Epoch AI 目录 [R1] 的 1,102 个知名模型。'),
     intro(1,'Selection reflects performance, use, citations, cost and historical or editorial interest. We examine disclosure before comparing models and forecasting annual medians.',
     '模型按性能、使用、引用、成本、历史价值或编辑判断入选。先核查披露情况，再比较模型并预测年度中位数。'),
     intro(2,'P is total parameters, C training FLOP and t release year. We retain source estimates, distinguish unknown access and assume future cohorts remain comparable.',
     'P 为总参数量，C 为训练计算量（FLOP），t 为发布年份。保留原有估计，开放状态未知单列，预测假设未来样本与既往具有可比性。'),
     H(3),H(4),
     ('atlas',),
     P('Figure 1. Missing counts and percentages by period (1950–99 to 2022–26). Darker cells indicate higher rates. Paired fields share a missingness pattern. The last three columns give Cramér’s V = √(χ²/n) by era, institution and weight access among known cases. A dash denotes no variation.',
       '图 1. 缺失数、总体和各时期缺失率（1950–1999 至 2022–2026 年，颜色越深缺失率越高）。同一行的字段缺失位置相同。末三列为年代、机构和权重状态已知样本的 Cramér’s V = √(χ²/n)，横线表示缺失指示量无变异。'),
     P('Of 62 fields, 42 have gaps. The other 20 are complete in every period. They cover model name, date, year, counts of institutions, domains and tasks, industry, academic and multinational flags, eight domain flags, selection criteria, frontier status and fine-tuning.',
       '62 个字段中 42 个存在缺失，其余 20 个各期均完整，包括模型名、日期、年份、机构数、领域数、任务数、企业参与、学术参与、跨国标记、八个领域标记、入选依据、前沿与微调标记。')]
    a1=A[0][2]
    counts=[['0.122 [0.082, 0.183]','1.460 [1.073, 1.989]'],['0.300 [0.222, 0.405]','1.574 [1.176, 2.107]'],['0.618 [0.463, 0.825]','2.971 [2.250, 3.925]']]
    tbl1=[T(['Field','Year U p','Org. χ² p','Access χ² p','Open OR [95% CI]','Group I OR [95% CI]'],['字段','年份 U p','机构 χ² p','权重 χ² p','开放 OR [95% 区间]','I 组 OR [95% 区间]'])]
    tbl1 += [[r[0].replace('引用次数','引用')]+r[3:6]+v for r,v in zip(a1[2][1:],counts)]
    a2=A[2][6]
    tbl2=[list(r) for r in a2[2]]
    tbl2[3][0]=T('C. MICE','C. 链式插补')
    tbl2.insert(4,['C + O, U','1,102','19.909 (4.209)','8.621 (2.228)','1,102','3.032','0.5480','0.9284'])
    pages[4]=[H(5),
     P('Dates agree with years (July 1950 to November 2026). No rows or model names repeat. We retain distinct versions such as PointNet and PointNet++. For missingness M, let I denote industry participation without academia, O open weights, U unknown access and F frontier status.',
       '发布日期（1950 年 7 月至 2026 年 11 月）与年份一致，无重复行或同名模型。PointNet 与 PointNet++ 等不同版本均保留。M 表示缺失，I 表示有产业无学术参与，O 为权重开放，U 为权重状态未知，F 为前沿标签。'),
     ('eq','logit Pr(M = 1) = α + β<sub>1</sub>(t − 2020)/10 + β<sub>2</sub>I + β<sub>3</sub>O + β<sub>4</sub>U + β<sub>5</sub>F'),
     ('table',[.11,.117,.119,.14,.25,.264],tbl1,T('Table 1. Unadjusted Mann–Whitney and chi-square tests and adjusted odds ratios for missing data. Open weights are compared with verified non-open weights and I with all other records.',
     '表 1. 缺失的未调整 Mann–Whitney 和卡方检验及调整后比值比。开放组对比已知未开放组，I 组对比其余全部记录。')),
     P('For the three core fields the tests argue against completely random missingness. A blank can reflect an inapplicable field, non-disclosure or an unavailable estimate. Observed associations cannot distinguish missing at random from nonrandom reporting. Citation gaps rise from 20/234 in 2018–21 to 341/523 in 2022–26, including all 103 releases in 2026. The p-values 0.418 and 0.805 test only the linear year term and the unadjusted frontier comparison, respectively.',
     '三项核心指标的结果不支持完全随机缺失。空白可能表示不适用、未披露或无法估计，观测关联无法区分随机缺失与非随机缺失。引用缺失由 2018–2021 年的 20/234 升至 2022–2026 年的 341/523，2026 年 103 条全部缺失。p = 0.418 仅检验线性年份项，p = 0.805 来自前沿标签的未调整比较。'),
     P('Adding max(t − 2022, 0) to the citation missingness model lowers AIC from 1399.91 to 949.06. The odds ratio for I falls to 1.090 [0.769, 1.543], or 1.20 and 1.13 with 2020 and 2021 knots. A persistent industry gap is therefore uncertain.',
      '在引用缺失模型中加入 max(t − 2022, 0)，AIC 从 1399.91 降至 949.06，I 组比值比降至 1.090 [0.769, 1.543]。折点换成 2020 或 2021 年为 1.20 和 1.13，产业组是否持续存在额外缺失仍不确定。'),
     P('<b>Outliers.</b> We check base-10 logs of P, C, cost and (citations + 1) against 1.5 IQR fences and flag absolute modified z-scores above 3.5. The union flags 19 low P values, 19 low C values and three zero citations across 31 models. We retain credible historical extremes including Samuel Neural Checkers (16 parameters) and GNN (30).',
      '<b>异常值。</b>对 P、C、成本及（引用次数 + 1）取常用对数。超出 1.5 倍四分位距界限或修正 z 分数绝对值大于 3.5 即标记。31 个模型共 41 处，参数量和算力偏低各 19 处，另有三处零引用。保留合理的历史极值，如 Samuel Neural Checkers（16 个参数）和 GNN（30 个参数）。'),
     P('<b>Treatments.</b> A uses available cases. B fills missing log values with medians by era and grouped domain, falling back to era then global medians. C averages five chained-equation imputations cell by cell (15 iterations, seed 2027) using the other targets, year, field, affiliation, frontier flag and log dataset size. We repeat C with O and U. D predicts either missing log scale from the other by linear regression.',
      '<b>处理方案。</b>A 采用有效观测。B 按年代和领域填补对数中位数，依次回退至年代和总体。C 对五次链式插补逐格取均值（15 轮，种子 2027），预测变量为其余目标、年份、领域、机构、前沿标记与数据规模对数。另加入 O 和 U 重做 C。D 以一种对数规模线性预测另一项缺失值。'),
     ('table',[.184,.077,.164,.161,.09,.112,.108,.104],tbl2,T('Table 2. Base-10 logs. Slopes are orders of magnitude per year for releases since 2010.',
     '表 2. 各方案的常用对数统计。斜率表示 2010 年以来训练计算量每年增长的数量级。')),
     P('The slope changes from 0.6257 (484 observations) to 0.5348 or 0.5480 (976). With a fixed design, averaging completed logs gives the mean fitted slope. Changes in sample and predictors matter. We use A to avoid imposing a scale relation and pool inference separately in Section 5.3.',
     '斜率从 0.6257（484 条）变为 0.5348 或 0.5480（976 条）。固定样本与设计矩阵时，对数逐格平均后拟合的斜率等于各次斜率均值。样本和预测变量会影响结果。主分析采用 A 以避免人为引入规模关系，合并推断见第 5.3 节。')]
    pages[5]=[H(6),A[3][1],
     P('Arithmetic means for the four scale and influence measures are 7.90 to 3,204 times their medians. Taking logarithms reduces skewness from 5.01–14.47 to between −1.24 and −0.03 and makes multiplicative changes additive. Adding one retains zero citations.',
      '规模和影响力的四项指标均值达到中位数的 7.90 至 3,204 倍。对数变换使偏度从 5.01 至 14.47 变为 −1.24 至 −0.03，并将倍数变化转为加法变化。引用次数加一保留零值。'),
     A[3][2],
     P('Releases accelerate after 2012. From 2010 onward the observed model-level slope implies 4.22-fold annual growth. Compute reaches 9.4 × 10<super>26</super> FLOP. The 2026 count covers only part of the year. This fit gives every reporting model equal weight. Section 7 instead gives each observed year one median, so years with many releases no longer dominate the trend.',
      '2012 年后发布增多。按 2010 年以来模型层面的拟合斜率，训练计算量平均每年变为原来的 4.22 倍，单模型最高达 9.4 × 10<super>26</super> FLOP。2026 年发布数仅覆盖部分月份。此处每个有记录的模型权重相同。第 7 节每个有效年份仅取一个中位数，可避免发布较多的年份主导趋势。'),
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
     P('Of 1,102 models, 350 are open, 498 non-open and 254 unknown. Open models have higher observed medians but a lower 95th percentile of compute (6.87 × 10<super>24</super> versus 2.58 × 10<super>25</super> FLOP). Parameter missingness also differs (9.4% versus 44.8%). Section 6.6 compares similarly sized models conditional on year, domain and affiliation.',
       '1,102 个模型中，350 个权重开放，498 个未开放，254 个未知。开放组各项观测中位数较高，但计算量第 95 百分位较低（6.87 × 10<super>24</super> 与 2.58 × 10<super>25</super> FLOP）。参数量缺失率也有差异（9.4% 与 44.8%）。第 6.6 节控制年份、领域和机构后比较同规模模型。')]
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
    # Citations: keep the full specification and separate checks for sample and time.
    ix=T('Industry without academia','有产业无学术参与')
    for number,index in [(7,5),(9,4)]:
        a=pages[number][index]
        rows=[list(row) for row in a[2]]
        rows[-1][0]=ix
        pages[number][index]=('table',a[1],rows,a[3])
    pages[7][4]=P('G and D encode institution and primary domain. The reference groups are academia without industry, language and verified non-open weights. The 17-predictor model has in-sample R<super>2</super> = 0.3655, adjusted R<super>2</super> = 0.3293 and log-scale RMSE = 0.8187.',
      'G 和 D 分别为机构与主要领域指示变量，参照组为有学术无产业参与、语言和已知权重未开放。17 个预测变量的完整模型样本内 R<super>2</super> 为 0.3655，调整 R<super>2</super> 为 0.3293，对数尺度 RMSE 为 0.8187。')
    pages[7][6]=P('At fixed covariates, multiplying compute by ten multiplies the fitted geometric mean of citations plus one by 10<super>0.1082</super> = 1.28. The ratios are 3.11 for open weights, 3.09 for frontier status and 2.27 for industry without academia. These estimates assume a linear year effect in the selected sample. Section 5.4 tests both assumptions.',
      '固定其他变量时，计算量增至十倍，引用次数加一的拟合几何均值变为 10<super>0.1082</super> = 1.28 倍。权重开放、前沿标签和有产业无学术参与的相应倍数为 3.11、3.09 和 2.27。估计取决于线性年份项与入选样本，第 5.4 节分别检验两者。')
    pages[7].insert(7,P('Relative to language, the vision, multimodal and image generation coefficients are 0.6510, 0.5304 and 0.7127 (HC3 p &lt; 0.01). The 316 models share 299 paper titles. Clustering by title with a finite-sample correction (CR1) changes the open-weight standard error from 0.1105 to 0.1118.',
      '以语言为参照，视觉、多模态和图像生成系数分别为 0.6510、0.5304 和 0.7127（HC3 检验 p 均小于 0.01）。316 个模型对应 299 个文献标题。按标题聚类并作有限样本修正（CR1）后，权重开放系数标准误从 0.1105 变为 0.1118。'))
    q=pages[8]
    q[2]=P('We compare stepwise OLS (enter at p &lt; 0.05, remove at p &gt; 0.10), greedy AIC and BIC selection and Lasso [R5]. AIC and BIC penalize twice the negative log likelihood by 2k and k ln(n) for k coefficients. Lasso penalizes the sum of absolute slopes. We compare the minimum-error penalty with the largest penalty within one standard error of that minimum.',
     '比较逐步 OLS（p 小于 0.05 时进入，大于 0.10 时移除）、贪心 AIC、BIC 筛选及 Lasso [R5]。AIC 与 BIC 在负二倍对数似然上加 2k 和 k ln(n)，k 为系数个数。Lasso 惩罚斜率绝对值之和。比较最小误差惩罚与误差在最小值一个标准误内的最大惩罚。')
    q[3]=G(q[3],'Figure 7. (A) Tenfold mean squared error by paper title (±1 SE). (B) Coefficient paths on standardized predictors in the full sample.',
     '图 7. （A）按文献标题分组的十折均方误差及上下一个标准误。（B）全样本标准化预测变量的系数路径。')
    t=q[4]
    rows=[r[:2]+[v]+r[2:] for r,v in zip(t[2],['R<super>2</super>','0.3655','0.3551','0.3366','0.3543'])]
    rows[-1][0]=T('Row CV, min.','按行，最小误差')
    rows.append([T('Title CV, min.','按标题，最小误差'),'12','0.3577','0.3323','0.8237','800.18','849.00','2.40'])
    q[4]=('table',[.230,.072,.095,.143,.12,.11,.11,.12],rows,T('Table 6. In-sample OLS refits (316 records). Both Lasso splits select the same seven variables under the one-standard-error rule (1SE).',
     '表 6. 同一批 316 条记录的 OLS 样本内重拟合结果。两种分折下 Lasso 的一个标准误规则（1SE）均选中相同的七项。'))
    q[5:]=[P('Of 15 shared titles, 14 crossed folds under the original row split. All models sharing a title have the same citation count. We shuffled the 299 distinct titles in first-appearance order (seed 2027), split them into ten folds and standardized predictors inside each training fold. No title crossed folds. The minimum-error model grew from 10 to 12 variables (λ = 0.0241).',
     '15 个重复标题中原有 14 个跨折，同标题的引用次数相同。按首次出现顺序取出 299 个标题，打乱（种子 2027）后分十折，仅在训练折内标准化。新划分无标题跨折，最小误差方案从 10 项增至 12 项（λ = 0.0241）。'),
     P('The 1SE model (λ = 0.0778) retains open and unknown access, frontier status, industry without academia, vision, multimodal and image generation. The 12-variable model adds compute, other or government affiliation, games, speech and other domains. Stepwise selection and AIC add just the two scale measures to the seven. This nine-variable summary minimizes AIC and retains both scales. Because it drops year and changes reference groups, we interpret the full model. Selection results are exploratory.',
     '1SE 模型（λ = 0.0778）保留权重开放与未知、前沿标签、有产业无学术参与、视觉、多模态及图像生成。12 项方案还包括算力、其他或政府机构、游戏、语音和其他领域。逐步法与 AIC 在七项上增加两个规模变量。九项方案 AIC 最低且保留两种规模，适合作简要概括，但省去年份且改变参照组，故用完整模型解释。变量筛选仅作探索。')]
    q=pages[9]
    q[1]=P('We refit the full regression after 2015 (272 records, seven with unknown access). R<super>2</super> rises to 0.4132 and RMSE falls to 0.7410. The compute coefficient rises to 0.2244 [0.1192, 0.3297]. The adjusted open-weight ratio rises from 3.11 to 4.04 [2.53, 6.44]. The later-year coefficient of −0.2305 implies a factor of 0.588 per year, consistent with shorter citation exposure. The samples overlap, so this comparison alone cannot establish a change of slope.',
      '在 2015 年之后的 272 条记录上重拟合完整回归（其中权重未知 7 条），R<super>2</super> 升至 0.4132，RMSE 降至 0.7410，计算量系数升至 0.2244 [0.1192, 0.3297]。开放权重的调整后倍数从 3.11 升至 4.04 [2.53, 6.44]。年份系数 −0.2305 表示晚发布一年，拟合几何均值为原来的 0.588 倍，与引用累积时间较短一致。样本重叠，单凭这项比较无法判定斜率改变。')
    q[2:4]=[P('For the 1,102 records, we fit the same regression separately in 20 completed datasets, using scheme C with O and U (seed 2027). A second set adds max(t − 2022, 0) only to the imputation equations. Rubin’s rules [R2] combine mean HC3 variance W with between-imputation variance B, using V for total variance and ν for approximate t degrees of freedom.',
     '对 1,102 条记录按包含 O、U 的方案 C 插补 20 次（种子 2027），逐次拟合同一回归。第二组仅在插补方程中增加 max(t − 2022, 0)。按 Rubin 规则 [R2] 合并平均 HC3 方差 W 与插补间方差 B，得到总方差 V 和近似 t 检验自由度 ν。'),q[2]]
    r=q[4][2]
    r[0]=T(['Predictor','Full (316)','After 2015 (272)','MI, linear','MI, 2022 knot'],['变量','全样本 (316)','2015 年后 (272)','线性插补','2022 折点插补'])
    r[-1][0]=T('Group I','I 组')
    r=[a+[b] for a,b in zip(r[1:],['−0.1316 (.0243)','0.0533 (.1984)','0.0039 (.6690)','0.4221 (&lt;.001)','0.6899 (&lt;.001)','0.1105 (.2491)'])]
    r=[[c.replace('(0.','(.').replace('(&lt;0.','(&lt;.') for c in a] for a in r]
    q[4]=('table',[.178,.20,.208,.204,.21],[q[4][2][0]]+r,T('Table 7. (A) Coefficients (p-values). The first two columns use HC3. Both multiple imputation (MI) columns use pooled tests and the same linear-year outcome model.',
     '表 7. （A）系数及括号内的 p 值。前两列采用 HC3，后两列为多重插补的合并检验，结果模型均含线性年份项。'))
    q[6:]=[P('For open weights, the pooled 95% interval moves from [0.227, 0.562] to [0.259, 0.585]. For group I it moves from [0.0002, 0.379] to [−0.078, 0.299]. The compute interval now crosses zero [−0.029, 0.136]. With all 2026 citations missing, both imputations extrapolate from earlier years. Across seeds 2027, 2028 and 2029 only open weights among these three variables retain positive intervals in both specifications.',
     '开放权重的合并 95% 区间由 [0.227, 0.562] 变为 [0.259, 0.585]。I 组由 [0.0002, 0.379] 变为 [−0.078, 0.299]，计算量的区间也跨过零 [−0.029, 0.136]。2026 年引用全部缺失，两种插补均须从早年外推。使用种子 2027、2028 和 2029 重复计算，在这三项变量中，仅权重开放在两种设定下的区间始终高于零。')]
    g=pages[10]
    comp=[T(['Specification','n','Open ratio [95% CI]','Frontier ratio','Frontier p'],['设定','n','开放倍数 [95% 区间]','前沿倍数','前沿 p 值']),
       [T('Linear year','线性年份'),'316','3.11 [1.88, 5.13]','3.09','0.0022'],
       [T('2015 knot','2015 年折点'),'316','3.83 [2.38, 6.15]','1.70','0.146'],
       [T('Exclude sole high-citation entries','剔除仅靠高引入选者'),'271','2.71 [1.70, 4.31]','2.88','0.010'],
       [T('Exclude all high-citation tags','剔除所有含高引标签者'),'202','1.91 [1.20, 3.03]','0.90','0.860']]
    pages[10]=[('head',T('5.4 Selection and Citation Bias','5.4 样本选择与引用偏差')),
     ('table',[.355,.07,.253,.171,.151],comp,T('Table 7. (B) Adjusted geometric mean ratios for citations plus one, with HC3 inference.',
      '表 7. （B）引用次数加一的调整后几何均值比，采用 HC3 推断。')),
     P('Adding max(t − 2015, 0) on the same 316 cases reduces AIC from 806.33 to 772.45. The high-citation tag applies to 297 of 1,102 releases and 114 of 316 regression cases. For 45 of the latter it is the sole criterion. Excluding them tests selection sensitivity. It cannot remove selection bias. The open-weight association stays positive while frontier estimates depend on timing and inclusion. Of the 44 unknown-access cases, 37 carry this tag. Their fitted ratio falls from 10.77 to 0.98 after exclusion, leaving just seven cases. Compare citations within cohorts and fields alongside reuse, deployment and capability per FLOP.',
      '在相同的 316 条记录上加入 max(t − 2015, 0)，AIC 从 806.33 降至 772.45。全库 1,102 条中有 297 条含高引标签。回归样本中有 114 条，其中 45 条仅因此入选。剔除检验能衡量选择敏感性，无法消除选择偏差。权重开放仍呈正关联，前沿估计依赖年份和入选条件。44 条未知权重记录中 37 条带有高引标签，剔除后仅余 7 条，相对未开放组的倍数由 10.77 降至 0.98。应在同年同领域比较引用，结合复用、部署及单位算力表现评价。'),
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
      '两个最佳算力模型的对数 MAE 仅差 0.027，2030 年预测却相差 6.77 倍。为检验选模是否依赖早期某一年，依次剔除截至 2015 年有算力记录的 25 个年份，保持 50 个评价目标不变。分段趋势胜出 21 次，随机游走 3 次，仅略去 2008 年时选中近十年趋势。'))
    pages[19][7]=G(pages[19][7],'Figure 15. Annual medians and nominal 95% forecast bands for parameters (A) and compute (B). Counts exclude missing values. Diamonds mark partial 2026 observations.',
       '图 15. 总参数量（A）和训练计算量（B）的年度中位数及名义 95% 预测区间。下方列出各年有效观测数，菱形表示 2026 年部分观测。',286)
    q=pages[20]
    q[3]=P('At each origin in 2015–24 we reselect with the preceding ten target years and calibrate on twelve. Through 2025, 33/40 P bands and 40/40 C bands cover realized medians. Just one P forecast uses drift and five C forecasts use the 2012 trend. This tests the selection procedure. Forecasts overlap, and each final horizon has only 12 calibration errors.',
      '在 2015–2024 年各起点用过去十个目标年重选模型，取十二年校准。到 2025 年，P、C 的区间分别覆盖 33/40、40/40。仅一个 P 预测使用漂移模型，五个 C 预测使用 2012 年分段模型。这检验的是重选流程。预测相互重叠，最终每个步长只有 12 项校准误差。')
    q[4]=P('From 2025 to partial 2026 the median P rises 4.77-fold to 600 billion. Of 60 and 45 reported totals, 35 and 39 show partial activation. Among 57 and 43 releases reporting both counts, active medians rise from 23 to 32 billion. Both 2026 medians (P and 5.319e24 FLOP) fall inside the one-step bands. Updating through November raises the 2030 P forecast 3.18-fold. Calibration still ends in 2025.',
       '2025 年至 2026 年部分年度，P 中位数增至 6,000 亿，为原来的 4.77 倍。各有 60、45 条总量记录，其中 35、39 条明确只激活部分参数。在两项齐全的 57、43 条中，活跃参数中位数仅从 230 亿增至 320 亿。2026 年的 P 与算力中位数（5.319e24 FLOP）均在一步预测区间内。纳入当年记录后 2030 年 P 预测变为原来的 3.18 倍，区间仍只校准至 2025 年。')
    t=q[5]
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
    q[5]=('table',[.365,.257,.257,.121],rows,T('Table 13. Forecast sensitivity and rolling log errors. Dashes denote unreported quantities.',
     '表 13. 预测敏感性与滚动对数误差。横线表示该项未列出。'))
    q[6:]=[P('Only GNN reports compute in 2008 (1/6). Its median has the same weight as the 41 observations summarized in 2025. Omitting 2008 cuts the segmented forecast by 70.5%, but reselecting reverses the direction. Excluding speculative estimates leaves 437/497 records and retains the knot. This changes the target medians, so the lower MAE cannot establish superior accuracy.',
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
     '相近算力下，Chinchilla 的参数量为 Gopher 的四分之一。两者词元数之比按公式估算是 3.65，按作者披露值则为 4.67。年度 C 和 P 中位数可能来自不同模型，用两者相除无法确定某个稠密模型的词元需求。')
    q[8]=P('Compute and year rank frontier labels well across validation designs. Open weights correlate with higher citations, but the magnitude varies with selection. At 100 billion parameters the compute comparison changes direction when known partial activation is excluded. These limits favor independent capability tests, measured training records and flexible budgets.',
     '计算量与年份在不同验证中均能较好地对前沿标签排序。权重开放与较高引用相关，幅度取决于入选条件。排除已知部分激活记录会使千亿参数处算力比较反向。因此应采用独立能力评测、实测训练记录和弹性预算。')
    q=pages[23]
    q[4]=P('<b>Evidence.</b> Only 41 of 111 releases in 2025 and 26 of 103 in partial 2026 report compute. The segmented trend projects a 2030 median of 2.54 × 10<super>27</super> FLOP [1.77 × 10<super>24</super>, 3.64 × 10<super>30</super>]. The near-tied random walk projects 3.75 × 10<super>26</super>. Historical 95% bands covered 40/40 compute and 33/40 parameter medians under rolling model selection. Only five compute forecasts used the final segmented specification.',
       '<b>证据。</b>2025 年 111 个模型有 41 个报告算力，2026 年部分年度 103 个中有 26 个。分段趋势预测 2030 年算力中位数为 2.54 × 10<super>27</super> FLOP，区间为 [1.77 × 10<super>24</super>, 3.64 × 10<super>30</super>]，误差接近的随机游走预测为 3.75 × 10<super>26</super>。滚动重选流程的名义 95% 区间在历史回测中覆盖算力 40/40、参数量 33/40，仅五个算力预测用了最终的分段设定。')
    q[5]=P('<b>Action.</b> Use global trends for stress tests. For each GPU type, multiply expected projects by GPU-hours per project and the local hourly rate. Sum across hardware and add storage and operations. The campus computing office should compare quarterly usage with this budget. Report annual medians, maxima, coverage and uncertainty by metric. Revisit forecasts if observations exceed the bands or coverage declines in successive periods.',
      '<b>行动。</b>全球趋势用于压力测试。针对每种 GPU，以预计项目数乘每项目所需同型号 GPU 卡时，再乘本校每卡时成本，汇总后另计存储和运维。校内计算服务部门每季度核对实际用量与预算。各指标逐年公布中位数、最大值、覆盖率及区间。观测超出区间或覆盖率连续下降时重新评估。')
    q=pages[24]
    q[2]=P('<b>Evidence.</b> At 0.50 in fivefold testing, compute and year found 44/44 frontier releases with 30 false alarms. The eight-variable model found 41/44 with 32. On 154 later cases the two models found 10/10 and 8/10, with 10 and 5 false alarms. At 100 billion parameters the adjusted open/non-open compute ratio is 0.69 [0.37, 1.28]. The open/non-open geometric mean ratio for citations plus one falls from 3.11 to 1.91 when we exclude all releases tagged as highly cited.',
       '<b>证据。</b>五折检验在 0.50 阈值下，算力与年份模型命中前沿模型 44/44，误报 30 个；八变量模型命中 41/44，误报 32 个。在随后 154 条记录中，两者分别命中 10/10 和 8/10，误报 10 和 5 个。千亿参数处开放相对未开放的调整算力比为 0.69 [0.37, 1.28]。剔除全部高引标签后，引用次数加一的几何均值比从 3.11 降至 1.91。')
    q[3]=P('<b>Action.</b> Rank reviews by compute and year, choose the threshold on historical workloads and use the eight variables for interpretation. Assess capability independently. Track licenses, code, data access, reproducibility, downstream use and citations normalized by age and field. Avoid awarding an efficiency premium solely for open weights.',
      '<b>行动。</b>用算力与年份安排复核顺序，按历史复核负荷选择阈值，八变量模型用于解释。能力另行评测。跟踪许可证、代码、数据获取、复现、下游使用及按时间和领域调整的引用。不能仅凭权重开放认定算力效率更高。')
    q[5]=P('<b>Evidence.</b> Among known affiliations, academic participation fell from 121/237 (51.1%) in 2015–19 to 70/328 (21.3%) in 2023–25. Only 17 of those 70 report constant-dollar cost. Of 1,082 releases with known countries, 168 are multinational. Fractional shares are 59.1% for the United States and 15.6% for China. Together they account for 84.7% of 329 releases with known countries in 2023–25.',
     '<b>证据。</b>在机构已知记录中，学术参与率从 2015–2019 年的 121/237（51.1%）降到 2023–2025 年的 70/328（21.3%），其中仅 17 个报告不变价成本。全期国家已知的 1,082 个模型中有 168 个跨国。按国家等分，美国占 59.1%，中国占 15.6%。2023–2025 年的 329 个国家已知模型中两国合占 84.7%。')
    from q3_revision import revise
    revise(pages, zh)
    return pages
