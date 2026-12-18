# 3(a) Identifying frontier models

## Data and specification

The target is the frontier indicator supplied in the training dataset. Of 1,102 models, 481 report both parameter count and training compute, 466 also have valid year, domain and affiliation fields, and 401 disclose their weight-release status. We use these 401 records (44 frontier) for the main comparison. Task A's imputed predictors incorporate the frontier label and were estimated across the entire dataset. We therefore use only the original scale fields, some of which are estimates, to avoid leakage from imputation.

We fit a regularized logistic model. Let *P* denote the parameter count, *F* total training FLOP, *t* publication year, and *O* an open-weight indicator. The vector *Z* contains indicators for language, vision, industry participation and academic participation. Other domains form the reference category, and joint industry–academic work can activate both affiliation indicators.

$$
\log\frac{p_i}{1-p_i}=\beta_0+\beta_1\log_2(P_i/10^{10})+\beta_2\log_2 F_i+\beta_3(t_i-2020)+\beta_4O_i+\gamma^\top Z_i .
$$

Each training fold standardizes its predictors and minimizes L2-penalized logistic loss with inverse regularization strength 1. Each observation in class *c* receives weight $n/(2n_c)$ based on training-fold counts. We compare the weighted model with unweighted logistic regression and a weighted model omitting compute. All three share the same stratified five folds. We pool held-out scores to measure average precision (AP) and use 0.50 as a common decision threshold. The weighted output is a screening score, not a calibrated probability.

## Screening performance

![Out-of-fold screening results](../../figures/q3/q3a_classification.png)

*Figure B1. Precision–recall curves and the weighted classifier's confusion matrix. Rows denote observed labels. Dots show the operating points at 0.50.*

At the common threshold, weighting raised recall from 52.3% to 93.2% and reduced precision from 92.0% to 56.2%. The weighted model identified 41 of 44 frontier models with 32 false positives (F1 = 0.701, AP = 0.870, ROC AUC = 0.980). Accordingly, we favor weighting when missed cases are costly and follow-up review is available. At an equal retrospective review budget of 73 candidates, the unweighted and weighted rankings recovered 42 and 41 frontier models respectively. Weighting did not consistently improve performance at a fixed workload.

## Associations and limitations

![Conditional odds ratios](../../figures/q3/q3a_odds.png)

*Figure B2. Conditional odds ratios on the original predictor scales. Intervals span the 2.5th to 97.5th percentiles of 1,000 group bootstrap refits.*

Holding other predictors fixed, a doubling of compute multiplied fitted frontier odds by 1.75 (1.60–1.87). The corresponding estimate for doubling parameters was 1.13 (0.99–1.28). At fixed scale, a one-year increase in publication year corresponded to an odds ratio of 0.22 (0.19–0.27). Open weights had an estimated odds ratio of 0.62 (0.24–1.10), with considerable uncertainty. These conditional associations describe the penalized fit. [Epoch AI](https://epoch.ai/data/ai-models) links frontier status to compute rankings at release. Removing compute reduced AP to 0.435, suggesting that the classifier relies heavily on a signal related to the labeling rule. Its performance does not establish independent measures of capability.

Keeping records linked by publication title, URL or declared base model in the same fold yielded AP = 0.859. These 338 groups approximate related releases but may miss undocumented relationships. Training through 2022 and testing on 154 subsequent models recovered 8 of only 10 frontier cases with 5 false positives. The small number of positives limits temporal inference.

Of the 65 otherwise eligible models with unknown weight status, 42 were frontier. Adding a separate unknown indicator and training on the expanded folds reduced AP to 0.598 on the same 401 held-out records with known status. Results depend on disclosure patterns and historical coverage. Our main estimates apply to complete records from the selected notable-model database.
