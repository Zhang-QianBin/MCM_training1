# 1. Data Preprocessing and Exploratory Analysis

## 1.1 Data Audit, Missingness Mechanism, and Outlier Identification

The raw dataset `notable_ai_models(1950-2026).csv` contains $N = 1{,}102$ landmark AI models across 62 attributes spanning July 2, 1950 to November 10, 2026, including 124 frontier models. A systematic schema audit confirms zero exact duplicate rows, 100% unique `model` primary keys, zero out-of-range publication dates, and strictly positive values for all observed parameter counts ($n = 734$), training compute ($n = 546$), and 2023-USD training costs ($n = 180$). Cross-checking openness indicators verifies exact concordance between `open_model_weights` (`Yes`/`No`/`NaN`) and `is_open_weights` (`True`: 350, `False`: 498, unknown: 254). Three models record exactly `citations = 0`, necessitating a $\log_{10}(\text{citations}+1)$ transformation prior to regression modeling. Normalized name matching identifies two near-duplicate pairs (`DeepLabV3`/`DeepLabV3+` and `PointNet`/`PointNet++`), which are verified as distinct multi-year iterations and retained with audit tags in `change_log.csv`. Similarly, repeated `reference_title` or `link` entries reflect multiple model sizes released in a single paper and are preserved.

Missingness is substantial and highly uneven across variable groups: metadata fields (`publication_year`, `primary_domain`, `organization_type`) are nearly complete ($< 2\%$ missing), whereas core scale and influence indicators exhibit severe missingness—`parameters` (33.39%), `training_compute_flop` (50.45%), `citations` (43.38%), and `training_compute_cost_2023_usd` (83.67%). To test whether missingness is Missing Completely at Random (MCAR), we construct binary missingness indicators $M_i \in \{0,1\}$ for the three core metrics and perform Mann-Whitney $U$ tests against `publication_year`, Pearson $\chi^2$ tests against `org_category`, `is_open_weights`, and `is_frontier_model`, and multivariate logistic regression:

$$\text{logit}\big(P(M_i = 1)\big) = \beta_0 + \beta_1 \frac{\text{Year}_i - 2020}{10} + \beta_2 \mathbb{I}(\text{Industry Only}_i) + \beta_3 \mathbb{I}(\text{Open}_i) + \beta_4 \mathbb{I}(\text{Open Unknown}_i) + \beta_5 \mathbb{I}(\text{Frontier}_i).$$

| Core Indicator | Missing (%) | Median Year (Miss / Obs) | Year MWU $p$ | Org $\chi^2$ $p$ | Openness $\chi^2$ $p$ | Logit OR (Open Weights) | Logit OR (Industry Only) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `parameters` | 33.39 | 2022 / 2021 | $2.23\times 10^{-3}$ | $7.06\times 10^{-4}$ | $5.70\times 10^{-28}$ | $0.122^{***}$ | $1.460^{*}$ |
| `training_compute_flop` | 50.45 | 2022 / 2021 | $7.56\times 10^{-3}$ | $1.28\times 10^{-2}$ | $2.34\times 10^{-12}$ | $0.300^{***}$ | $1.574^{**}$ |
| `citations` | 43.38 | 2024 / 2019 | $8.04\times 10^{-47}$ | $1.07\times 10^{-30}$ | $1.80\times 10^{-5}$ | $0.618^{**}$ | $2.971^{***}$ |

*Table 1: Univariate and multivariate missingness mechanism tests ($^{*}p<0.05$, $^{**}p<0.01$, $^{***}p<0.001$).*

All tests strongly reject MCAR ($p < 0.01$). Open-weight models have **87.8% lower odds** of missing parameter counts ($\text{OR} = 0.122, p < 10^{-15}$) and **70.0% lower odds** of missing training compute ($\text{OR} = 0.300$) than closed-weight models, whereas industry-only releases have nearly **3 times higher odds** of missing citations ($\text{OR} = 2.971$) and recent releases (median year 2024) disproportionately lack citation counts. Thus, missingness follows a structured **MAR/MNAR** mechanism driven by commercial non-disclosure and citation lag (Figure 1).

For outlier detection, because AI scale metrics span 10–25 orders of magnitude, raw-scale thresholds falsely flag modern frontier models. We therefore apply a union rule on the $\log_{10}$ scale: an observation is flagged if it lies outside Tukey's $1.5 \times \text{IQR}$ fences **or** exceeds a Modified Z-score $|M_i| = |0.6745(x_i - \tilde{x})/\text{MAD}| > 3.5$. This identifies 41 entries across 31 models—precisely 19 low-parameter models, 19 low-compute historical models, and 3 zero-citation models. Because upper frontier extremes (e.g., GPT-6 Astra at $9.4\times 10^{26}$ FLOP) reflect genuine exponential scaling and lower extremes represent early AI milestones, all 31 models are **flagged rather than deleted**, preserving full analytical transparency for downstream tasks.

![Missingness mechanism across eras and openness status](../../figures/fig1_missing_mechanism.png)
*Figure 1: Missing rates of core indicators by (a) publication era and (b) weight openness status, demonstrating non-random MAR/MNAR patterns.*

---

## 1.2 Handling Schemes for Core Indicators and Sensitivity Analysis

To evaluate how missing-data handling affects distributional structure and scaling trends, we compare four schemes on the $\log_{10}$ scale for `parameters`, `training_compute_flop`, and `citations`:
- **Scheme A (Available-Case Analysis)**: Retains observed records without global row deletion, allowing each downstream model to filter strictly on required columns (preventing 83.7% cost missingness from discarding valid scale records).
- **Scheme B (Stratified Median Imputation)**: Fills missing values by the median within `Era × Primary Domain` strata (falling back to era, then global median).
- **Scheme C (MICE Multiple Imputation, $m=5$)**: Chained-equation Bayesian linear imputation (`max_iter=15`, `seed=2027`) conditioned on `publication_year`, `domain_grouped`, `org_category`, `is_frontier_model`, `has_industry`, `has_academia`, and `log10_training_dataset_size`, using deterministic Cholesky decomposition for posterior draws, physical lower bounds ($\log_{10} \ge 0$), and Rubin mean pooling.
- **Scheme D (Scaling-Law Auxiliary Imputation)**: Exploits the tight empirical log-linear relation between parameters and compute ($r = 0.9216$) to estimate one when only the other is observed.

| Scheme | $N_{\text{compute}}$ | $\log_{10}(\text{Compute})$ Mean (SD) | $\log_{10}(\text{Params})$ Mean (SD) | Post-2010 Compute Growth (OOM/yr) | $r(\log_{10} P, \log_{10} C)$ |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **A: Available Case (Observed)** | **546** | **20.177 (4.354)** | **8.671 (2.300)** | **0.6257** | **0.9216** |
| B: Stratified Median (Era × Domain) | 1,102 | 20.269 (4.196) | 8.654 (2.275) | 0.5920 | 0.9064 |
| C: MICE Multiple Imputation ($m=5$) | 1,102 | 20.034 (4.198) | 8.644 (2.247) | 0.5348 | 0.9313 |
| D: Scaling-Law Auxiliary | 799 | 20.033 (4.184) | 8.664 (2.305) | 0.5996 | 0.9498 |

*Table 2: Sensitivity analysis across four missing-data handling schemes.*

Table 2 reveals a critical methodological insight: under Scheme A, post-2010 training compute grows at **0.6257 orders of magnitude per year** ($\approx 4.22\times$/yr), closely matching Epoch AI's benchmark ($0.63$ OOM/yr). In contrast, aggressive full-table imputation (Schemes B and C) compresses variance ($\text{SD}$ drops from $4.354$ to $4.198$) and attenuates the post-2010 growth slope down to $0.5348$ OOM/yr because undisclosed recent closed-weight models are pulled toward historical conditional means. Consequently, **we adopt Scheme A (Available-Case Analysis) as our primary modeling standard** and export Scheme C (`*_imputed_mice`) alongside source flags in `models_clean.csv` strictly for robustness checks.

---

## 1.3 Descriptive Statistics, Logarithmic Scaling, and Exploratory Visualizations

Table 3 summarizes the core numerical indicators on both raw and $\log_{10}$ scales. On raw scales, `parameters`, `training_compute_flop`, `training_compute_cost_2023_usd`, and `citations` exhibit extreme right-skewness ($\text{skewness} \in [5.01, 14.47]$), with means exceeding medians by **1 to 3 orders of magnitude** (e.g., mean compute $5.63\times 10^{24}$ FLOP vs. median $1.76\times 10^{21}$ FLOP). Applying $\log_{10}$ transformation reduces skewness to near-symmetric ranges ($[-1.24, -0.03]$), stabilizes multiplicative variance, and linearizes exponential hardware/scaling laws—making logarithmic representation mathematically essential.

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

*Table 3: Descriptive statistics comparing raw and logarithmic scales for core continuous indicators.*

Four additional exploratory visualizations uncover the structural evolution of global AI:
- **Exponential Scale Expansion (Figure 2)**: Notable model releases surged after 2012, while training compute expanded linearly on the $\log_{10}$ scale at $+0.63$ OOM/yr since 2010, culminating in GPT-6 Astra ($9.4\times 10^{26}$ FLOP).
- **Domain Concentration and Industrialization (Figure 3)**: Language (475, 43.1%) and Vision (228, 20.7%) dominate the catalog. Concurrently, institutional leadership shifted dramatically from academia to industry: academic participation (`has_academia`) fell from **74.3%** in 2000–2011 to **20.7%** in 2022–2026, while industry participation (`has_industry`) rose from **28.6%** to **91.2%**.
- **Tight Parameter–Compute Scaling Law (Figure 4)**: Across $n = 481$ jointly observed models, $\log_{10}(\text{Compute})$ scales tightly with $\log_{10}(\text{Parameters})$ ($r = 0.922$), with frontier models clustered along the upper compute envelope—previewing the strong multicollinearity addressed in Section 2.
- **Open- vs. Closed-Weight Divergence (Figure 5)**: Among models with known openness ($n = 848$), open-weight models exhibit significantly higher citation distributions than closed-weight models ($p < 0.001$), even though closed-weight models reach higher upper-tail compute levels.

![Annual model count and compute scaling trend](../../figures/fig2_time_trends.png)
*Figure 2: (a) Annual count of notable AI models (1990–2026) and (b) exponential growth of $\log_{10}$ training compute with post-2010 linear fit.*

![Domain distribution and institutional shift](../../figures/fig3_domain_org_distribution.png)
*Figure 3: (a) Top-8 primary domain distribution and (b) shift in institutional shares from academia toward industry across eras.*

![Log-log scaling between parameters and compute](../../figures/fig4_params_vs_compute_loglog.png)
*Figure 4: Log-log scatter plot of parameter counts against training compute ($n = 481, r = 0.922$), highlighting frontier models.*

![Open vs closed weights comparison](../../figures/fig5_open_vs_closed_comparison.png)
*Figure 5: Multi-dimensional comparison of open-weight versus closed-weight models across parameter scale, training compute, and citation impact.*
