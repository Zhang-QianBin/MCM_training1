# 1. Data Preprocessing and Exploratory Analysis

## 1.1 Data Audit, Missingness Mechanism, and Outlier Identification

The catalog contains 1,102 notable AI models with 62 attributes, including 124 frontier models. Publication dates span July 2, 1950 to November 10, 2026, so the final year is incomplete. All dates are valid and agree with the recorded publication year. There are no exact duplicate rows or duplicate model names. All observed parameter counts (734), training compute values (546) and training costs in 2023 USD (180) are positive. The two weight-openness fields agree. Three observed citation counts are zero, so we use $\log_{10}(1+\text{citations})$. Normalized names identify two near-duplicate pairs, DeepLabV3/DeepLabV3+ and PointNet/PointNet++. These are distinct releases and are retained, as are different models sharing a reference. The audit is recorded in `data/change_log.csv`.

Missing rates for all 62 fields are reported in `outputs/tables/table1a_missing_summary.csv`. The companion `table1a_missing_by_group.csv` reports counts and missingness by publication year, era, institution category and weight openness. Publication year, primary domain and organization type each have less than 2% missingness. Parameter counts, training compute, citation counts and training costs are missing for 33.39%, 50.45%, 43.38% and 83.67% of records, respectively. To assess whether missingness is completely at random (MCAR), define $M_i=1$ when a core indicator is missing. For each indicator, we use Mann–Whitney tests for publication year, Pearson chi-square tests for institution category, known weight openness and frontier status, and the following logistic model:

$$
\text{logit}\big(P(M_i = 1)\big) = \beta_0 + \beta_1 \frac{\text{Year}_i - 2020}{10} + \beta_2 \mathbb{I}(\text{Industry Only}_i) + \beta_3 \mathbb{I}(\text{Open}_i) + \beta_4 \mathbb{I}(\text{Open Unknown}_i) + \beta_5 \mathbb{I}(\text{Frontier}_i).
$$

| Core Indicator | Missing (%) | Median Year (Miss / Obs) | Year MWU $p$ | Org $\chi^2$ $p$ | Openness $\chi^2$ $p$ | Logit OR (Open Weights) | Logit OR (Industry Only) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `parameters` | 33.39 | 2022 / 2021 | $2.23\times 10^{-3}$ | $7.06\times 10^{-4}$ | $5.70\times 10^{-28}$ | $0.122^{***}$ | $1.460^{*}$ |
| `training_compute_flop` | 50.45 | 2022 / 2021 | $7.56\times 10^{-3}$ | $1.28\times 10^{-2}$ | $2.34\times 10^{-12}$ | $0.300^{***}$ | $1.574^{**}$ |
| `citations` | 43.38 | 2024 / 2019 | $8.04\times 10^{-47}$ | $1.07\times 10^{-30}$ | $1.80\times 10^{-5}$ | $0.618^{**}$ | $2.971^{***}$ |

*Table 1. Univariate and multivariate missingness mechanism tests ($^{*}p<0.05$, $^{**}p<0.01$, $^{***}p<0.001$).*

Several associations provide evidence against MCAR for each core indicator. For example, the adjusted odds of missing parameters and compute are 87.8% and 70.0% lower, respectively, for open-weight models than for models with verified non-open weights. Industry-only models have 2.971 times the adjusted odds of missing citations relative to all other institution categories. Missing citation records are more recent in the unadjusted comparison (median year 2024 versus 2019), but the adjusted year effect is not significant ($p=0.418$). The frontier-status test for missing citations is also nonsignificant ($p=0.805$), and the organization test for compute has $p=0.0128$. The observed data cannot distinguish missing at random (MAR) from missing not at random (MNAR). Commercial non-disclosure and citation accumulation time are plausible explanations that require further evidence. Figure 1 shows that missing parameter rates are 9.4% for open weights and 44.8% for verified non-open weights. Missing citation rates rise from 37.1% in 2000–2011 to 65.2% in 2022–2026, which includes the incomplete final year.

Because parameter counts and compute span many orders of magnitude, we screen for unusual values on the log scale. For each of the four indicators, a value is flagged if it lies outside Tukey's $1.5\times\mathrm{IQR}$ fences or its modified Z-score satisfies $\lvert 0.6745(x_i-\widetilde{x})/\mathrm{MAD}\rvert>3.5$. This union rule identifies 41 entries across 31 models (19 low-parameter observations, 19 low-compute observations and 3 zero-citation observations). These flags designate extremes for review. Historical models and modern large-scale systems can legitimately have very different scales, so all records are retained and the flags documented for downstream sensitivity analysis.

![Missing rates across eras and weight access](../../figures/fig1_missing_mechanism.png)

*Figure 1. Missing rates of core indicators by (a) publication era and (b) weight openness status, showing differences in observed missing rates.*

---

## 1.2 Handling Schemes for Core Indicators and Sensitivity Analysis

We compare four missing-data treatments on the same logarithmic scales. Each preserves existing observations. All logarithms use base 10.

- **A — Available-case analysis.** Retain records with observations for the variables required by each analysis.
- **B — Stratified median imputation.** Fill missing values using medians within era and grouped-domain strata (eight leading domains and an Other category), falling back to the era and then the overall median.
- **C — Multiple imputation by chained equations.** Generate five stochastic completed datasets (15 iterations, seed 2027) using the other target indicators, year, grouped domain, institution category, frontier status, industry and academia indicators, and log training dataset size. This descriptive imputation omits weight status. Section 2.3 adds it for regression inference. Posterior draws use Cholesky decomposition, with nonnegative lower bounds on the log scales. The cellwise mean of the five datasets is used only for the descriptive comparison in Table 2.
- **D — Scaling-law auxiliary imputation.** Fit separate log-linear regressions in both directions between jointly observed parameters and compute ($r=0.9216$). Use the appropriate regression where only one is missing. Citations are unaffected.

| Scheme | Compute $N$ | Mean (SD), log compute | Mean (SD), log parameters | Citations $N$ | Mean, log(citations + 1) | Compute slope (OOM/yr) | $r(\log_{10} P,\log_{10} C)$ |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A: Available case | 546 | 20.177 (4.354) | 8.671 (2.300) | 624 | 3.072 | 0.6257 | 0.9216 |
| B: Stratified median | 1,102 | 20.269 (4.196) | 8.654 (2.275) | 1,102 | 3.073 | 0.5920 | 0.9064 |
| C: Chained equations | 1,102 | 20.034 (4.198) | 8.644 (2.247) | 1,102 | 3.063 | 0.5348 | 0.9313 |
| D: Scaling-law auxiliary | 799 | 20.033 (4.184) | 8.664 (2.305) | 624 | 3.072 | 0.5996 | 0.9498 |

*Table 2. Descriptive sensitivity to missing-data treatment. OOM denotes orders of magnitude (base 10).*

The fitted model-level compute trend for releases from 2010 onward is 0.6257 OOM/year (approximately 4.22-fold per year, 484 observed records), consistent with the 0.63 benchmark in the problem statement. With cellwise mean imputation it falls to 0.5348 OOM/year (976 records), and the compute standard deviation declines from 4.354 to 4.198. Changes in sample composition and the imputation model can both contribute to this difference. The citation log mean changes little despite large increases in nominal sample size, and auxiliary scaling imputation strengthens parameter–compute correlation partly by construction. We use available cases as the main analytical standard to avoid imposing these artificial relationships, while recognizing that selective disclosure may bias the observed sample. `data/models_clean.csv` preserves original values and source flags, and its five-imputation cellwise averages are provided for descriptive sensitivity checks only.

---

## 1.3 Descriptive Statistics, Logarithmic Scaling, and Exploratory Visualizations

Table 3 summarizes the continuous indicators. Parameter counts, compute, training cost and citations are strongly right-skewed, with raw means approximately 7.90–3,204 times their medians. For example, mean compute is $5.63\times10^{24}$ FLOP, compared with a median of $1.76\times10^{21}$ FLOP. Raw skewness ranges from 5.01 to 14.47. On the log scale it ranges from $-1.24$ to $-0.03$, and multiplicative changes become additive differences. Citation counts use $\log_{10}(1+x)$ to retain zero values. Publication year remains on its calendar scale, while domain, institution and openness are categorical variables.

| Variable | Scale | $N$ | Mean | Median | Q25 | Q75 | P90 | Skewness |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `publication_year` | raw | 1,102 | 2017.6 | 2021.0 | 2016.0 | 2024.0 | 2025.0 | $-3.103$ |
| `parameters` | raw | 734 | $1.14\times 10^{11}$ | $6.29\times 10^{8}$ | $3.40\times 10^{7}$ | $2.93\times 10^{10}$ | $3.14\times 10^{11}$ | $+5.009$ |
| `parameters` | $\log_{10}$ | 734 | 8.671 | 8.799 | 7.532 | 10.466 | 11.497 | $-0.731$ |
| `training_compute_flop` | raw | 546 | $5.63\times 10^{24}$ | $1.76\times 10^{21}$ | $7.41\times 10^{17}$ | $3.34\times 10^{23}$ | $4.31\times 10^{24}$ | $+14.468$ |
| `training_compute_flop` | $\log_{10}$ | 546 | 20.177 | 21.244 | 17.870 | 23.523 | 24.635 | $-1.236$ |
| `training_compute_cost_2023_usd` | raw | 180 | $7.61\times 10^{6}$ | $4.22\times 10^{4}$ | $2.43\times 10^{3}$ | $3.33\times 10^{5}$ | $6.77\times 10^{6}$ | $+7.749$ |
| `training_compute_cost_2023_usd` | $\log_{10}$ | 180 | 4.495 | 4.624 | 3.386 | 5.522 | 6.831 | $-0.027$ |
| `citations` | raw | 624 | 8,518.9 | 1,078.0 | 243.8 | 7,999.0 | 21,945.5 | $+6.391$ |
| `citations` | $\log_{10}(x+1)$ | 624 | 3.072 | 3.033 | 2.389 | 3.903 | 4.341 | $-0.303$ |

*Table 3. Descriptive statistics comparing raw and logarithmic scales for core continuous indicators.*

Language (475, 43.1%) and vision (228, 20.7%) are the largest primary domains, followed by multimodal (87, 7.9%), image generation (49, 4.4%), games (47, 4.3%), biology (45, 4.1%), speech (37, 3.4%) and robotics (28, 2.5%). The remaining domains have 106 records, including three unknown. Institution categories comprise 645 industry-only (58.5%), 254 academia-only (23.0%), 174 industry–academia collaborations (15.8%), 9 government/collective (0.8%) and 20 unknown (1.8%). Weight openness is recorded as open for 350 models (31.8%), non-open for 498 (45.2%) and unknown for 254 (23.0%). These percentages use the full catalog denominator. Detailed counts appear in `table1c_categorical_stats.csv`.

- **Figure 2.** The number of cataloged releases increases after 2012. Training compute grows approximately exponentially during 2010–2026, with a roughly linear log-scale trend of 0.626 OOM/year and an observed maximum of $9.4\times10^{26}$ FLOP (GPT-6 Astra). The incomplete 2026 counts cannot be directly compared with full-year counts.
- **Figure 3.** Language and vision dominate the catalog. Academic participation falls from 52/70 (74.3%) in 2000–2011 to 108/523 (20.7%) in 2022–2026, while industry participation rises from 20/70 (28.6%) to 477/523 (91.2%). This uses all records in each era, including the partial 2026 year. Participation overlaps for industry–academia collaborations.
- **Figure 4.** Among 481 records jointly reporting parameters and compute, log-scale correlation is 0.922 and frontier models tend to occupy the high-compute region. This motivates the multicollinearity assessment in Section 2.
- **Figure 5.** Of 848 models with known weight status, 592 report parameters (317 open and 275 non-open), 449 report compute (236/213) and 438 report citations (212/226). Respective open/non-open medians are $7.00\times10^9$/$7.74\times10^8$ parameters, $1.97\times10^{22}$/$5.50\times10^{21}$ FLOP and 911/536 citations. Citation distributions differ in a two-sided Mann–Whitney test ($p=2.26\times10^{-5}$), although non-open models have a higher 95th percentile of compute. These comparisons are unadjusted within selectively disclosed samples. Differences in year, institution, domain and reporting can explain part of the associations and preclude a causal interpretation of weight openness.

![Annual model count and compute scaling trend](../../figures/fig2_time_trends.png)

*Figure 2. (a) Annual count of notable AI models (1990–2026) and (b) training compute on a logarithmic scale with a linear fit from 2010.*

![Domain distribution and institutional shift](../../figures/fig3_domain_org_distribution.png)

*Figure 3. (a) Top-8 primary domain distribution and (b) shift in institutional shares from academia toward industry across eras.*

![Log-log scaling between parameters and compute](../../figures/fig4_params_vs_compute_loglog.png)

*Figure 4. Log-log scatter plot of parameter counts against training compute ($n = 481, r = 0.922$), highlighting frontier models.*

![Open versus non-open weights comparison](../../figures/fig5_open_vs_closed_comparison.png)

*Figure 5. Multi-dimensional comparison of open-weight versus non-open-weight models across parameter scale, training compute, and citation impact.*
