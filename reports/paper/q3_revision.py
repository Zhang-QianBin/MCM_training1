"""Task B only. Each pair contains matching English and Chinese paragraphs.
Table numbers follow the internal sequence used by paper.display.
"""
def revise(pages, zh):
    def t(en, cn):
        return cn if zh else en

    def p(en, cn):
        return ('p', t(en, cn))

    def eq(s):
        return ('eq', s)

    def fig(block, height, en, cn):
        return ('fig', block[1], height, t(en, cn))

    def tab(block, widths, rows, en, cn):
        return ('table', widths or block[1], rows, t(en, cn))

    old = pages.copy()
    # The first three blocks on p.10 belong to Task 2. Keep them and both headings.
    assert old[10][3][1].startswith('6.') or '6.' in old[10][3][1]
    a = old[10]
    # Equations and coefficient panels share the same estimates.
    # Coefficients use original units after reversing fold standardization.
    names = ['x', 'c', 'u', 'L', 'V', 'B', 'A', 'O']
    def model(features, values):
        keys = ['1'] + list(features)
        assert len(keys) == len(values) == len(set(keys))
        return dict(zip(keys, values))

    def number(value):
        return f'{value:.6f}'.replace('-', '−')

    def linear(fit, terms):
        parts = []
        for k in terms:
            v = fit[k]
            if k == '1':
                parts.append(number(v))
            else:
                parts.append(('− ' if v < 0 else '+ ') + number(abs(v)) + k)
        return ' '.join(parts)

    full = model(names, [-41.262198, .123240, .559899, -1.494091, .497498, -.074858, .257240, .054670, -.474984])
    plain = model(names, [-33.428515, .094937, .431925, -1.146271, .499878, .137396, .365961, -.102485, -.656924])
    omit = model('xuLVBAO', [.482558, .422009, -.833643, -.024906, -.096576, .999652, -.710762, -.563700])
    short = model('cu', [-46.833098, .638022, -1.448256])

    pages[10] = a[:5] + [
        p('A rule that labels all 401 releases non-frontier gets 357 right but misses every frontier case. We therefore ask how many frontier releases the screen finds and how many false alarms reviewers must check.',
          '把 401 个模型一律判为非前沿，能答对 357 个，却会漏掉全部 44 个前沿模型。因此，我们更关心找回了多少前沿模型，以及复核人员还要排除多少误报。'),
        p('The catalog [R1] marks 124 of 1,102 releases as frontier (F = 1). Positive P and C leave 481 models (94 frontier). Requiring year, domain and affiliation leaves 466 (86), then known weight access leaves 401 (44) from 2005–26. We exclude values imputed using F.',
          '题给数据库 [R1] 的 1,102 个模型中有 124 个前沿模型（F = 1）。参数量 P 和训练计算量 C 都为正的有 481 个，其中 94 个前沿。再要求年份、领域、机构信息齐全，剩 466 个，其中 86 个前沿。权重状态也已知的有 401 个，发布于 2005 至 2026 年。我们不使用由标签 F 插补的数值。'),
        p('Let x = log<sub>2</sub>(P/10<super>10</super>), c = log<sub>2</sub>C and u = t − 2020. Indicators L and V mark language and vision, B and A mark industry and academic participation, and O marks open weights. Both affiliation flags can be one. The logistic score p uses eight predictors and an intercept.',
          '记 x = log<sub>2</sub>(P/10<super>10</super>)，c = log<sub>2</sub>C，u = t − 2020。L、V 分别表示语言和视觉领域，B、A 分别表示企业和学术机构参与，O 表示权重开放。产学合作时 B 和 A 都为 1。逻辑回归有八个预测变量，含截距共九个系数。'),
        eq('z = β<sub>0</sub> + β<sub>1</sub>x + β<sub>2</sub>c + β<sub>3</sub>u + β<sub>4</sub>L + β<sub>5</sub>V + β<sub>6</sub>B + β<sub>7</sub>A + β<sub>8</sub>O,     p = 1/(1 + e<super>−z</super>)'),
        p('We standardize within each training fold and weight each class-j record by n/(2n<sub>j</sub>) using fold counts. Only slopes receive the L2 penalty (inverse strength 1). Refitting on all 401 records and reversing standardization gives',
          '每折只用训练样本做标准化。训练折有 n 条记录，第 j 类有 n<sub>j</sub> 条，每条赋权 n/(2n<sub>j</sub>)，使两类总权重相同。仅斜率受 L2 惩罚，逆强度为 1。用全部 401 条记录重拟合并还原标准化后，得到'),
        eq('z<sub>8</sub> ≈ ' + linear(full, '1xcu')),
        eq(linear(full, 'LVBAO')),
        fig(a[9], 161, 'Figure 9. Five stratified folds (seed 42). (A) Dots mark p = 0.50. The dashed line marks 44/401. (B) True labels run down the rows. The full weighted model finds 41 of 44.',
            '图 9. 分层五折验证，种子 42。（A）点对应阈值 0.50，虚线表示前沿占比 44/401。（B）行是真实类别，列是预测类别。加权模型找回 41 个，漏判 3 个。')
    ]
    a = old[11]
    rows = [list(r) for r in a[3][2]]
    labels = t(['Fit or test','Unweighted','Weighted','Omit compute','Grouped split','Excl. speculative'],
               ['模型或检验','未加权','加权','去掉计算量','按家族分折','剔除推测值'])
    for r, label, count in zip(rows, labels, [t('Terms /<br/>coeffs.','变量 /<br/>系数'),'8 / 9','8 / 9','7 / 8','8 / 9','8 / 9']):
        r[0] = label
        r.insert(1, count)
    estimates = [t(['Term', 'Unweighted', 'Weighted', 'No compute', 'Compute, year'],
                   ['模型项', '未加权', '完整加权', '去掉计算量', '只用计算量和年份'])]
    descriptors = t(['Intercept', 'Log size x', 'Log compute c', 'Year u', 'Language L', 'Vision V', 'Industry B', 'Academia A', 'Open weights O'],
                    ['截距', '参数量对数 x', '计算量对数 c', '年份 u', '语言 L', '视觉 V', '企业 B', '学术机构 A', '权重开放 O'])
    for k, name in zip(full, descriptors):
        estimates.append([name] + [number(f[k]) if k in f else '–' for f in (plain, full, omit, short)])
    pages[11] = [a[0],
        p('At the same 0.50 cutoff, weighting finds 18 more frontier models and adds 30 false alarms. Recall rises from 23/44 to 41/44, while precision falls from 23/25 to 41/73. At a fixed budget of 44 reviews, the weighted model finds 35 cases and the unweighted model finds 33. With 73 reviews, the counts are 41 and 42.',
          '阈值同为 0.50 时，加权多找到了 18 个前沿模型，也多报错了 30 个。召回率从 23/44 升至 41/44，精确率从 23/25 降至 41/73。如果只能复核前 44 个，加权与未加权模型分别找回 35 和 33 个。名额增至 73 个时，两者分别找回 41 和 42 个。'),
        tab(a[3],[.235,.13,.105,.145,.155,.13,.10],rows,
            'Table 8a. (A) Held-out performance. Counts give predictors / coefficients including the intercept. The last row has 363 models (42 frontier), the others 401 (44 frontier).',
            '表 8a. （A）折外检验。变量数不含截距，系数个数包含截距。末行有 363 个模型，其中 42 个前沿。其余各行有 401 个，其中 44 个前沿。'),
        tab(a[3],[.22,.18,.18,.19,.23],estimates,
            'Table 8a. (B) Logistic coefficients from separate fits to all 401 records. A dash means the predictor was excluded. The last two checks in A keep all eight predictors.',
            '表 8a. （B）各模型在 401 条记录上分别拟合的系数。短横线表示未纳入该变量。A 部分末两行仍用八个变量。'),
        fig(a[5],151,'Figure 10. Each dot is the exponential of a full weighted slope in panel B. Bars span the middle 95% of 1,000 family bootstrap fits. The vertical line marks unchanged odds.',
            '图 10. 圆点是表中完整加权模型的斜率取自然指数得到的胜算比。按家族重抽样 1,000 次，横线给出第 2.5 至 97.5 百分位，竖线 1 表示胜算不变。'),
        p('Doubling compute raises c by one. At fixed values of the other predictors, the fitted odds therefore multiply by e<super>0.559899</super> ≈ 1.75 (1.60–1.87). Moving the release one year later gives 0.22 (0.19–0.27). The intervals for doubling P and for open weights include 1. Since x and c correlate at 0.892, their separate effects are hard to isolate.',
          '计算量翻倍，c 增加 1。固定其他变量，前沿胜算变为原来的 e<super>0.559899</super> ≈ 1.75 倍（1.60–1.87）。晚一年发布则变为 0.22 倍（0.19–0.27）。参数量翻倍与权重开放的区间都包含 1。x 和 c 的相关系数为 0.892，难以单独辨别两者各自的作用。')
    ]
    a = old[12]
    rows = [list(r) for r in a[3][2]]
    for r,name in zip(rows,t(['Model<br/>(terms / coeffs.)','Full (8 / 9)','Compute, year<br/>(2 / 3)','No compute<br/>(7 / 8)'],['模型<br/>变量 / 系数','完整（8 / 9）','计算量、年份<br/>（2 / 3）','去掉计算量<br/>（7 / 8）'])):
        r[0]=name
    pages[12]=[a[0],
        p('How much does the screen rely on compute? We dropped c alone and refitted the model with seven predictors. Average precision (AP) fell from 0.870 to 0.435.',
          '识别前沿模型有多依赖计算量？我们只去掉 c，保留另外七个变量重新拟合。平均精确率（AP）从 0.870 降至 0.435。'),
        eq('z<sub>7</sub> ≈ ' + linear(omit, '1xuLV')),
        eq(linear(omit, 'BAO')),
        p('Can we screen with compute and year alone? We kept c and u, dropping parameter count x, both domain indicators L and V, both affiliation indicators B and A, and weight access O. Refitting all three coefficients gives',
          '如果只知道训练计算量和发布年份，能否排好复核顺序？我们保留 c 和 u，去掉参数量 x、领域 L 和 V、机构参与 B 和 A、权重开放 O。重新估计截距和两个斜率，得到'),
        eq('z<sub>2</sub> = a<sub>0</sub> + a<sub>1</sub>c + a<sub>2</sub>u ≈ ' + linear(short, '1cu')),
        p('The compute slope rises from 0.559899 to 0.638022 after refitting. For BERT-Large, c = 67.94952 and u = −2. The two-input fit gives z<sub>2</sub> ≈ −0.5833, so p ≈ 0.358, below 0.50. This illustrates the fitted rule. For validation, each release receives a score from a fit that excludes it. The weighted scores need calibration before use as probabilities.',
          '重新拟合后，计算量系数从 0.559899 变为 0.638022。以 BERT-Large 为例，c = 67.94952，u = −2。代入两变量模型得 z<sub>2</sub> ≈ −0.5833，分数约为 0.358，低于 0.50。这是全样本拟合式的用法。下表检验时，每个模型都由未见过它的训练折打分。加权分数未经校准，不能直接当作真实概率。'),
        p('To keep close relatives together, we grouped releases that shared a paper title, URL or base model. We repeated fivefold validation on these 338 families 30 times (seeds 42–71). Separately, we trained on 247 releases through 2022 and tested on the next 154, ten of them frontier.',
          '同一模型的不同版本可能很相似。我们将论文标题、网址或基座模型相同的记录归入同一折，共 338 个近似家族，以种子 42 至 71 重复五折验证 30 次。另用截至 2022 年的 247 条记录训练，再检验此后的 154 条记录，其中 10 条为前沿。'),
        tab(a[3],None,rows,'Table 8. Weighted models. Hits and false positives use 0.50. Grouped AP gives the median and quartiles across 30 splits. The later test covers 2023–26.',
            '表 8. 三种加权模型。命中与误报按 0.50 判定，分组 AP 列出 30 次验证的中位数和上下四分位数。后期检验覆盖 2023 至 2026 年。'),
        p('Compute and year ranked first in every grouped split. Their AP gain over the full model ranged from 0.063 to 0.127 (median 0.094). In the later test they found two more frontier releases at the cost of five more false alarms. Counting misses and false alarms, the two-input rule costs less when one miss costs more than 2.5 false alarms.',
          '两变量模型在 30 次分组检验中均排第一，AP 比完整模型高 0.063 至 0.127，中位差为 0.094。后期检验中，两变量模型多找回两个前沿，也多报错五个。只计漏判和误报成本时，若一次漏判的代价超过一次误报的 2.5 倍，两变量模型的总成本较低。'),
        p('Of 65 otherwise eligible releases with unknown weight access, 42 were frontier. Adding an unknown indicator (nine predictors, ten coefficients) gave AP 0.784 on 466 records but 0.598 on the original 401 with folds held fixed. Adding those 65 to the historical two-input fit raised later AP from 0.950 to 0.957 and false alarms from 10 to 31.',
          '另有 65 条记录仅权重状态未知，其中 42 条为前沿。增设未知状态指示变量后，共九个变量、十个系数。保持原样本分折不变，全部 466 条记录的 AP 为 0.784，原 401 条上为 0.598。若把这 65 条加入两变量模型的历史训练集，后期 AP 从 0.950 升至 0.957，误报却从 10 个增至 31 个。'),
        p('We rank candidates by compute and year and keep the full fit to interpret associations. Compute rank may already inform the catalog label. Assessing capability requires independent tests.',
          '因此，我们用两变量模型安排复核顺序，用完整模型解释各因素的关联。数据库可能已参考发布时的计算量排名来标注前沿，判断实际能力还需要独立测试。')
    ]

    a = old[13]
    rows = [list(r) for r in a[7][2]]
    rows.insert(2, [t('Center (z<sub>P</sub>, z<sub>C</sub>)','中心坐标 (z<sub>P</sub>, z<sub>C</sub>)'),'(−1.27974, −1.36968)','(0.44450, 0.47574)'])
    pages[13]=[a[0],
        p('A compute budget that once supported a frontier model may look modest a decade later. Which releases cluster together on scale alone? We use all 481 releases with positive P and C. Weight access, domain and year enter only after we form the groups.',
          '前沿标签与发布年代有关。先把年份和标签放到一边，只看模型有多大、训练用了多少计算量，会分出哪些组？我们保留 P 和 C 均为正的 481 个模型，分组完成后才比较权重状态、领域和年份。'),
        p('For each feature we subtract the mean log value and divide by its standard deviation. This keeps the wider range of compute from dominating the distances. The two fitted coordinates are',
          '计算量横跨的数量级更多，直接计算距离会让它主导分组。我们对两项指标分别取常用对数，再减去均值、除以标准差。代入这批样本的均值和标准差，得到两个坐标。'),
        eq('z<sub>P</sub> = (log<sub>10</sub>P − 8.77338)/2.33126,     z<sub>C</sub> = (log<sub>10</sub>C − 20.22295)/4.29663'),
        p('In the two-group fit, K-means assigns each point to the nearer center in Table 9. For K = 2 through 6 we kept the best of 30 k-means++ starts (Lloyd algorithm, seed 42). The silhouette [R6] compares mean distance a within the group with the smallest mean distance b to another group.',
          'K 均值算法把每个点分给最近的中心。我们从两组试到六组，每次用 k-means++ 初始化 30 次，采用组内距离平方和最小的结果（Lloyd 算法，种子 42）。记 a 为到同组其他点的平均距离，b 为到其他各组的平均距离中的最小值。轮廓系数 [R6] 为'),
        eq('s = (b − a)/max(a, b)'),
        fig(a[5],145,'Figure 11. (A) Stars mark releases nearest the centers. (B) Mean silhouette peaks at two groups. (C) Dots give median adjusted Rand index (ARI). Bars span the middle half of 30 refits.',
            '图 11. （A）星号是最接近中心的实际模型。（B）两组的平均轮廓系数最高。（C）点为调整兰德指数（ARI）中位数，竖线从第 25 到第 75 百分位，覆盖 30 次重拟合结果中间的一半。'),
        p('We drew 384 releases without replacement 30 times per K, refit both steps and reassigned all 481. ARI measures agreement with the original groups after correcting for chance. Five groups were more stable (median 0.966, quartiles 0.947–0.986) than two (0.965, 0.758–0.991). We chose two for the clearest separation (silhouette 0.558 versus 0.473 for five).',
          '对每个 K，我们每次无放回抽取 384 个模型，重新标准化并聚类，再给全部 481 个模型分组，共重复 30 次。ARI 扣除偶然一致的影响。五组更稳定，中位数为 0.966，四分位区间为 0.947–0.986。两组对应 0.965 和 0.758–0.991。两组的轮廓系数为 0.558，高于五组的 0.473，最适合概括整体规模差异。'),
        tab(a[7], [.415,.295,.29],rows,'Table 9. K = 2, two inputs and four fitted center coordinates. We use the remaining rows to describe the groups. We compute FLOP per parameter for each model before taking the median.',
            '表 9. 两项输入分成两组，共四个中心坐标值。其余各行描述组内特征。每参数计算量先逐个模型计算，再取中位数。')
    ]
    a = old[14]
    pages[14]=[a[0],
        p('Forty of the 124 smaller releases carried a frontier label. Why were so many small releases once at the frontier? The smaller group has a median release year of 2011, eleven years earlier than the larger group. A model near the frontier of its own year can look small beside much later releases.',
          '较小组的 124 个模型中有 40 个曾被标为前沿。二者为何能同时成立？较小组的发布年份中位数是 2011 年，比大组早 11 年。一个在当年位居前沿的模型，与多年后发布的模型一起比较，规模就可能显得很小。'),
        p('Vision is most common in the smaller group, language in the larger one. The two log measures correlate at 0.922. Their first principal component, (z<sub>P</sub> + z<sub>C</sub>)/√2, captures 96.1% of the variation and reproduces all 481 assignments. Dividing the sample into three groups gives 46, 183 and 252 models, with median years 1992, 2018 and 2023. These groups mainly describe scale.',
          '小组以视觉模型最常见，大组以语言模型最常见。两个对数指标的相关系数为 0.922。第一主成分 (z<sub>P</sub> + z<sub>C</sub>)/√2 解释了 96.1% 的变异，只用它聚类也得到完全相同的 481 个归属。若分三组，各组有 46、183、252 个模型，年份中位数为 1992、2018、2023 年，区分它们的主要因素仍是规模。'),
        fig(a[4],175,'Figure 12. (A) Refitting on 2018–26 gives 165 smaller and 192 larger models. (B) Each bar counts changes among the releases shared by the two fits. The first and third bars separate the effect of restricting coverage from that of adding cost.',
            '图 12. （A）只用 2018 至 2026 年数据重新分组，较小组有 165 个，较大组有 192 个。（B）各条形表示两次拟合的共有样本中有多少模型换了组。第一、三条分别检验缩小样本和加入成本的影响。'),
        p('BERT-Large illustrates what changes when we update the comparison group. Of the 357 releases from 2018 onward, 332 originally belonged to the larger group. After refitting, 140 of them, including BERT-Large, moved to the smaller group. All 25 originally smaller models stayed there. The switch rate was 140/357 (39.2%).',
          '以 BERT-Large 为例。2018 年以来的 357 个模型中，332 个原属较大组。只用近年数据重新聚类后，包括 BERT-Large 在内的 140 个模型转入较小组，原有的 25 个小组成员均未换组。换组率为 140/357，即 39.2%。变的是比较对象，模型本身的参数量没有变。'),
        p('Large releases account for nearly all reported costs. Only six smaller models have them, compared with 151 larger ones. Keeping these 157 cases but still using just P and C changed 82 assignments (ARI −0.012). Adding log cost on those same records changed only eight more (ARI 0.805). The resulting groups of 92 and 65 had median costs of $3,861 and $427,179 in 2023 dollars. Cost helped define these groups, so their different medians provide no independent evidence for a low-cost, open-weight class.',
          '有成本记录的模型中，较小组只有 6 个，较大组有 151 个。只保留这 157 个模型、仍用原来两项指标，已有 82 个换组（ARI 为 −0.012）。再加入成本对数，只改变 8 个归属（ARI 为 0.805）。新两组各有 92 和 65 个模型，按 2023 年不变价计，成本中位数为 3,861 和 427,179 美元。成本参与了分组，这一差距无法独立证明存在低成本的开放权重类别。'),
        p('Dataset size also has uneven coverage and units. Of 141 complete records, 74 were language models. Adding log dataset size as a fourth feature changed one of those 74 assignments (ARI 0.946). Separately, dropping speculative compute values changed none of 432 assignments and dropping fine-tunes changed two of 420.',
          '四项信息都齐全的模型有 141 个，但训练集大小的单位并不统一。限定为 74 个语言模型后，加入第四项指标即训练集大小的对数，只有 1 个换组（ARI 为 0.946）。另作两项检验，去掉推测计算量后 432 个模型均未换组，去掉微调模型后 420 个中有 2 个换组。'),
        p('Even large models differ in how many parameters they use. Of 146 members with active counts, 56 activate only a fraction of their parameters per token (median 5.75%). This matters when we compare training compute at a fixed total parameter count.',
          '大组内部的结构也有差别。已记录激活参数量的 146 个模型中，有 56 个每处理一个词元只动用部分参数，激活比例中位数为 5.75%。因此，下一步比较相同总参数量的模型时，还要考虑实际启用的参数量。')
    ]

    a = old[15]
    gap = model(['x','O','xO','u','L','V','B','A'],
                [72.558396,1.282628,.340792,-.264266,.765836,-.768068,.347386,1.183149,-1.075615])
    stderr = [1.045008,.099379,.380023,.089185,.156134,.659197,.767919,.607819,.478871]
    entries = [[t('Const.', '截距') if k == '1' else k, number(v), f'{se:.3f}']
               for (k,v), se in zip(gap.items(),stderr)]
    coefrows = [t(['Term','Estimate','SE'], ['项','估计值','标准误']) * 3]
    coefrows += [entries[i] + entries[i+1] + entries[i+2] for i in range(0,9,3)]
    pages[15]=[a[0],
        p('Do models with open weights use less training compute at the same parameter count? We count downloadable weights even when their use is restricted. For example, 123 models share weights but withhold training code, while 53 release open-source training code but withhold weights. Our last check requires open weights and open-source code on one side and neither on the other.',
          '总参数量相同时，权重开放的模型是否用更少的训练计算量？本节把能获取权重但有使用限制的也计为开放。题给数据中有 123 个模型公开权重却未发布训练代码，另有 53 个开放了训练代码却未公开权重。因此主分析按权重能否获取分组，后文再用权重与代码同时开放的严格标准检验。'),
        p('Of the 401 releases in Section 6.1, 221 have open weights and 180 do not. We intersect the central 90% of each group’s parameter range (20.24 million to 750 billion). This leaves 199 open and 136 non-open models released in 2013–26. Both groups have observations between 21 million and 560 billion parameters. We restrict fitted comparisons to this common range.',
          '第 6.1 节的 401 个模型中，221 个开放权重，180 个未开放。分别取两组参数量中间 90% 的区间，再取交集（约 2,024 万至 7,500 亿）。保留的 335 个模型发布于 2013 至 2026 年，其中 199 个开放、136 个未开放。筛选后两组实际观测范围的交集是 2,100 万至 5,600 亿，下面仅在这一范围内比较。'),
        p('The open group has a higher median parameter count (8.0 versus 1.94 billion) and a later median release year (2023 versus 2021). Using the notation of Section 6.1, we model c = log<sub>2</sub>C with seven inputs and one interaction xO. The eight terms plus an intercept require nine coefficients.',
          '开放组的参数量中位数为 80 亿，未开放组为 19.4 亿，发布年份中位数分别为 2023 和 2021 年。沿用第 6.1 节符号，以 c = log<sub>2</sub>C 为因变量。七个基础变量加上交互项 xO，共八个解释项，连同截距估计九个系数。'),
        eq('c = α + βx + δO + θxO + γ<sub>1</sub>u + γ<sub>2</sub>L + γ<sub>3</sub>V + γ<sub>4</sub>B + γ<sub>5</sub>A + ε'),
        p('Ordinary least squares on 335 releases gives the following fitted value (R<super>2</super> = 0.804).',
          '在 335 个模型上用普通最小二乘法估计，代入系数得到下式（R<super>2</super> = 0.804）。'),
        eq('ĉ ≈ ' + linear(gap, ['1','x','O','xO','u'])),
        eq(linear(gap, 'LVBA')),
        tab(None,[.086,.148,.099]*3,coefrows,
            'Table 10. (A) All nine coefficients for log training compute and their HC3 standard errors (SE). The interaction xO measures the difference in slopes.',
            '表 10. （A）训练计算量对数回归的九个系数及 HC3 标准误（SE）。交互项 xO 的系数衡量两组斜率之差。'),
        p('The coefficient of O is the difference in log compute at 10 billion parameters (x = 0). Setting O to zero or one gives slopes of 1.283 and 1.018. When P doubles, fitted compute rises by factors of 2.43 and 2.03, respectively. The slope difference is −0.264 (HC3 standard error 0.089, 95% interval −0.439 to −0.089, p = 0.003). Whether the lower slope translates into lower compute depends on where we compare the lines.',
          'O 的系数是 100 亿参数处（x = 0）的对数计算量差。令 O 分别为 0 和 1，未开放组与开放组的斜率分别为 1.283 和 1.018。参数量翻倍时，拟合计算量分别变为原来的 2.43 倍和 2.03 倍。斜率之差为 −0.264（HC3 标准误 0.089，95% 区间为 −0.439 至 −0.089，p = 0.003）。开放组增长较慢，但在某个规模上是否用得更少，还要比较两条线在该处的高度。'),
        fig(a[6],186,'Figure 13. (A) Points represent releases. Lines give fitted geometric means at common controls. (B) Open divided by non-open compute. The inner 95% band covers one scale at a time and the outer band covers the curve simultaneously.',
            '图 13. （A）点为实际记录，两条线是在相同控制条件下拟合的几何均值。（B）开放组与未开放组的计算量之比。内侧 95% 区间针对单个规模，外侧置信带同时覆盖整条曲线。')
    ]
    a = old[16]
    pages[16]=[a[0],
        p('At a fixed year, domain, affiliation and parameter count, the terms shared by the two groups cancel. Subtracting the fitted log values and converting back to FLOP gives the ratio of geometric means',
          '在年份、领域、机构参与情况和参数量都相同时，两组拟合式的公共项相消。先用开放组减去未开放组的对数计算量，再还原到原尺度，得到几何均值之比。'),
        eq('R(P) = 2<super>δ + θx</super> ≈ 2<super>0.340792 − 0.264266x</super>,    x = log<sub>2</sub>(P/10<super>10</super>)'),
        p('At 10 billion parameters R ≈ 2<super>0.340792</super> ≈ 1.27. At 100 billion, R ≈ 2<super>0.340792 − 0.264266 × 3.321928</super> ≈ 0.69. To support a saving at either scale, the entire interval would have to fall below 1.',
          '在 100 亿参数处，R ≈ 2<super>0.340792</super> ≈ 1.27。在 1,000 亿处，R ≈ 2<super>0.340792 − 0.264266 × 3.321928</super> ≈ 0.69。要支持某个规模下更省计算量，整个区间都应低于 1。'),
        p('For d = (1, x)<super>T</super> and the HC3 covariance matrix S of the two estimated coefficients δ and θ, the log-ratio standard error is √(d<super>T</super>Sd). We use 1.96 standard errors for a single scale and 2.448 for the approximate simultaneous band, then exponentiate in base two.',
          '令 d = (1, x)<super>T</super>，S 为 δ 和 θ 估计量的 HC3 协方差矩阵。对数比的标准误为 √(d<super>T</super>Sd)。单点区间和近似同时置信带分别取 1.96 和 2.448 倍标准误，再以 2 为底还原。'),
        tab(a[2],None,a[2][2],'Table 10. (B) All three ratios use the same 335 releases and nine coefficients. Nearby counts cover half to twice the listed size and indicate local support only.',
            '表 10. （B）三个比值均来自同一批 335 个模型和同一组九个系数。附近样本数只说明局部数据覆盖，统计范围为所列参数量的一半至两倍。'),
        fig(a[3],193,'Figure 14. Diamonds mark the main fit and circles the alternatives. Horizontal lines show pointwise 95% intervals. The dashed line at 1 marks equal compute. “Outside overlap” means the scale lies beyond the range shared by both groups.',
            '图 14. 菱形为主估计，圆点为替代设定，横线为单点 95% 置信区间。竖虚线 1 表示计算量相同。超出共同范围的规模不作估计。'),
        p('At 100 billion the interval allows anything from 63% less to 28% more compute. All seven estimable alternatives also include 1. Dropping one release at a time gives 0.641–0.729. Clustering errors by 281 families gives 0.37–1.30. Allowing a quadratic year trend moves the ratio to 1.14. Requiring open code as well as weights ends the comparison at 32 billion.',
          '在 1,000 亿参数处，区间允许少用 63% 至多用 28% 的计算量。其余七种可估计的设定也都包含 1。逐条删除得到的比值为 0.641–0.729，按 281 个家族计算聚类标准误得到的区间为 0.37–1.30。加入年份二次项后比值升至 1.14。若同时要求开放代码和权重，共同范围只到 320 亿。'),
        p('At 1 billion the pointwise interval lies above 1. Adjusting for the three chosen scales gives 1.003–5.402. The whole-curve band (0.984–5.505) and the interval after excluding speculative estimates (0.96–4.20) both include 1. Only four open and three non-open language models lie nearby.',
          '在 10 亿参数处，单点区间高于 1。针对三个预设规模作多重比较校正后，区间为 1.003–5.402。整条曲线的同时置信带（0.984–5.505）和去掉推测值的区间（0.96–4.20）都包含 1。附近的语言模型仅有 4 个开放、3 个未开放。')
    ]
    a=old[17]
    rows=[list(r) for r in a[4][2]]
    for r,g in zip(rows,[t('Cells /<br/>coeffs.','单元数 /<br/>系数个数'),'41 / 45','28 / 32','39 / 43','36 / 40','12 / 16']):
        r[2]=g
    pages[17]=[a[0],
        p('Some years offer little direct comparison. All 14 releases from 2026 in the overlap sample have open weights. Keeping year–domain pairs with at least two releases of each type leaves 215 models (127 open and 88 non-open) in 12 strata. With a separate intercept for each stratum, the ratio at 100 billion is 0.71 (0.37–1.34). Allowing a quadratic year trend also weakens the evidence for different slopes (p = 0.141).',
          '有些年份找不到同年对照。共同范围内的 14 个 2026 年模型全部开放权重。仅保留每组至少有两个模型的年份与领域组合，剩 12 层共 215 个模型，127 个开放、88 个未开放。为每层单独估计截距后，千亿参数处的比值为 0.71（0.37–1.34）。另加入年份二次项后，斜率差异的证据也减弱了（p = 0.141）。'),
        p('Architecture changes the comparison further. Of 41 releases known to activate fewer parameters per token than their total count, 39 have open weights. Excluding these 41 moves the 100-billion ratio from 0.69 to 1.30 (0.64–2.66) and the slope difference to −0.125 (p = 0.214). Active counts are missing or inapplicable for another 205 releases, so we cannot assume the remaining models all use dense architectures.',
          '模型结构也会左右结果。已知每个词元只启用部分参数的 41 个模型中，39 个开放权重。去掉这 41 个模型，千亿参数处的比值从 0.69 变为 1.30（0.64–2.66），斜率差变为 −0.125（p = 0.214）。另有 205 个模型缺少激活参数记录或该字段不适用，因而不能认定其余模型都采用稠密架构。'),
        p('We next asked how much compute differs on average among close peers. We matched releases by year, primary domain and doubling bands of P starting at one billion and extending in both directions. We kept only cells with both access types. Subtracting each cell mean from each variable (marked by a prime) removes its intercept. The 143 matched releases estimate four common slopes and 41 cell intercepts.',
          '接下来，我们比较条件接近的模型，估计跨规模的共同差异。以 10 亿参数为基点，向上、向下按两倍分档，再按同年、同领域、同一规模档匹配，只保留两组均有记录的单元。用每个变量减去所在单元的均值（以撇号标记），即可消去单元截距。主匹配有 143 个模型，估计四个共同斜率和 41 个单元截距。'),
        eq('c′ = b<sub>1</sub>O′ + b<sub>2</sub>x′ + b<sub>3</sub>B′ + b<sub>4</sub>A′ + ε′'),
        eq('ĉ′ ≈ 0.160057O′ + 0.827576x′ + 0.922614B′ − 0.516728A′'),
        p('The common ratio is 2<super>0.160057</super> ≈ 1.12 for 86 open and 57 non-open models from 2018–25. It pools several scales, whereas 0.69 refers to 100 billion parameters alone. We cluster CR1 standard errors by cell and use one fewer degree of freedom than the number of cells.',
          '2018 至 2025 年的匹配样本含 86 个开放、57 个未开放模型。跨规模的共同倍数为 2<super>0.160057</super> ≈ 1.12，而 0.69 只针对千亿参数。标准误按单元聚类并作 CR1 修正，自由度为单元数减一。'),
        tab(a[4],[.305,.19,.15,.115,.24],rows,
            'Table 10a. Matched comparisons. Each fit has four common slopes and one intercept per cell. Intervals refer to the pooled open/non-open ratio.',
            '表 10a. 各项匹配检验均估计四个共同斜率和每个单元各自的截距。区间对应开放组与未开放组跨规模的共同倍数。'),
        p('Halving the band width reduces the largest parameter ratio within a cell from 1.98 to 1.38 but loses 59 releases. Requiring both open code and open weights leaves 15 open and 17 non-open models. Dropping one cell at a time moves this stricter estimate between 0.664 and 2.189, compared with 0.942–1.228 for the primary match.',
          '规模档宽减半后，单元内部最大的参数量比从 1.98 降到 1.38，代价是少了 59 个模型。若要求代码与权重同时开放，只剩 15 个开放和 17 个未开放模型。每次去掉一个单元，这项严格比较的比值在 0.664–2.189 间变化，主匹配则为 0.942–1.228。'),
        p('<b>We find no reliable evidence that open weights generally save training compute at equal total size.</b> A fairer comparison would also hold active parameters, training tokens and achieved performance close. Selective disclosure limits what we can infer about the effect of opening weights.',
          '<b>现有证据不足以说明总参数量相同时，开放权重的模型普遍更省训练计算量。</b> 更公平的比较还需让激活参数量、训练词元数和实际表现尽量接近。各团队披露信息的选择也会影响样本，因此难以把差异归因于开放权重本身。')
    ]
