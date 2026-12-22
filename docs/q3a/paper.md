# 3(a) Identifying frontier models

## Data and specification

We predict the supplied frontier label. Of 1,102 models (124 frontier), 481 had both parameter count and training compute recorded (94 frontier). Requiring year, domain and affiliation left 466 records (86 frontier). Requiring known weight status left 401 models from 2005–2026, including 44 frontier cases. We used the original scale fields, which include estimates. The team’s imputed columns used the target label and the entire sample, so including them could leak information across folds.

We fit a regularized logistic model with screening score $p_i$ for model $i$. Let *P* denote the parameter count, *C* total training FLOP, *t* publication year, and *O* an open-weight indicator. The vector *Z* contains indicators for language, vision, industry participation and academic participation. Other domains form the reference category, and joint industry–academic work can activate both affiliation indicators.

$$
\ln\frac{p_i}{1-p_i}=\beta_0+\beta_1\log_2(P_i/10^{10})+\beta_2\log_2 C_i+\beta_3(t_i-2020)+\beta_4O_i+\gamma^\top Z_i .
$$

Base-2 logarithms express parameter and compute changes in doublings. The logit uses the natural logarithm. Each training fold standardizes its predictors and minimizes L2-penalized logistic loss with inverse regularization strength 1. Each observation in class *c* receives weight $n/(2n_c)$ based on training-fold counts. We compare the weighted model with unweighted logistic regression and a weighted model omitting compute. All three share the same stratified five folds. We pool held-out scores to measure average precision (AP) and use 0.50 as a common decision threshold. We use the weighted score only for screening because class weighting changes the effective class proportions.

## Screening performance

![Out-of-fold screening results](../../figures/q3/q3a_classification.png)

**Figure B1. Screening 401 models using out-of-fold scores.** (A) Each curve traces precision (the share of flagged models that are frontier) against recall (the share of frontier cases found) as the threshold varies. Dots mark 0.50. The gray dashed line marks prevalence (44/401). Higher AP indicates better ranking. (B) Rows give recorded classes and columns give the full weighted model’s predictions at 0.50. Each cell gives a count and its percentage of the row total. Teal cells are correct classifications. The off-diagonal cells show 32 false alarms and three misses.

At 0.50, weighting raised recall from 52.3% to 93.2% and reduced precision from 92.0% to 56.2%. The full weighted model identified 41 of 44 frontier cases (F1 = 0.701, AP = 0.870, ROC AUC = 0.980) but flagged 73 models compared with 25 for the unweighted model. With a fixed review budget, the ranking advantage varied. Among the top 44 scores, the weighted and unweighted models recovered 35 and 33 cases, respectively. Among the top 73, they recovered 41 and 42.

## Associations and limitations

![Conditional odds ratios](../../figures/q3/q3a_odds.png)

**Figure B2. Adjusted odds of a frontier label.** Dots show odds ratios (ORs) from the full weighted model fitted to all 401 records. Each row changes one predictor as labeled, holding the others fixed. The log axis places decreases left of the dashed line at 1 and increases to its right. Horizontal lines span the 2.5th to 97.5th percentiles of 1,000 refits resampling related model groups with replacement. An interval spanning 1 leaves the direction uncertain.

Doubling compute multiplied fitted frontier odds $p/(1-p)$ by 1.75 (1.60–1.87). A 75% increase in odds does not imply a 75 percentage point gain in probability. The corresponding estimate for doubling parameters was 1.13 (0.99–1.28). At fixed scale, a one-year increase in publication year corresponded to an odds ratio of 0.22 (0.19–0.27). Open weights had an estimated odds ratio of 0.62 (0.24–1.10), with considerable uncertainty. The log scale predictors were strongly correlated ($r=0.892$), so the conditional slopes should be distinguished from marginal trends.

[Epoch AI](https://epoch.ai/data/ai-models) describes frontier status in terms of compute rank at release. We retained the supplied labels because the problem does not specify the historical labeling rule. Removing compute reduced AP to 0.435, suggesting that the classifier relies heavily on a signal related to the labeling rule. This limits its use for assessing capability independently of compute.

## How much does the label depend on compute and year?

We compared three weighted models using the same 401 cases and identical folds within each run. Models sharing a publication title, URL or declared base model stayed together in 338 groups, also used for the bootstrap in B2. Across 30 grouped five-fold splits, the two-variable model ranked first in every run. The quartiles describe sensitivity to the splits, which reuse the same observations.

| Predictors | Grouped AP, median [Q1, Q3] | 2023–2026 AP | Hits / false alarms at 0.50 in 2023–2026 |
| --- | ---: | ---: | ---: |
| All eight | 0.858 [0.839, 0.867] | 0.803 | 8 / 5 |
| Compute and year | 0.951 [0.944, 0.956] | 0.950 | 10 / 10 |
| All except compute | 0.423 [0.417, 0.429] | 0.606 | 6 / 2 |

Training through 2022 left 154 later records with only ten positives. Compute and year recovered two additional cases at the cost of five extra false alarms relative to the full model. We favor the two-variable model for ranking candidates against this label and retain the eight-variable model for conditional associations. The temporal split was examined previously, so this exploratory comparison requires independent validation. Testing capability would require a separate performance benchmark.

Of the 65 otherwise eligible models with unknown weight status, 42 were frontier. In the full model, adding a separate unknown indicator and training on the expanded folds reduced AP to 0.598 on the same 401 held-out records with known status. Results depend on disclosure patterns and historical coverage. Our main estimates apply to complete records from the selected notable-model database.
