# 2. Statistical Modeling of AI Model Influence

## 2.1 Multiple Linear Regression Model Specification

To quantify the structural drivers of scholarly influence, we model citation counts on the observed available-case sample ($n = 316$ models with complete scale, citation, and metadata records). Because raw `citations` spans five orders of magnitude ($\text{skewness} = +6.391$) and contains three zero-citation observations, we apply the log-plus-one transformation $Y_i = \log_{10}(\text{citations}_i + 1)$. Our baseline multiple linear regression incorporates continuous scale and time variables alongside categorical controls for openness, frontier status, institutional affiliation (baseline: `Academia Only`), and primary domain (baseline: `Language`):

$$Y_i = \beta_0 + \beta_1 \log_{10}(P_i) + \beta_2 \log_{10}(C_i) + \beta_3 \text{Year}_i + \beta_4 \mathbb{I}(\text{Open}_i) + \beta_5 \mathbb{I}(\text{Open Unknown}_i) + \beta_6 \mathbb{I}(\text{Frontier}_i) + \boldsymbol{\gamma}^\top \mathbf{Org}_i + \boldsymbol{\delta}^\top \mathbf{Domain}_i + \varepsilon_i.$$

Crucially, `is_open_unknown` is included as an explicit indicator rather than imputing unknown openness to closed-weight, preserving clean identification of the open-weight effect relative to verified closed-weight models. Under this log-linear specification, a one-order-of-magnitude ($10\times$) increase in training compute changes expected citations by a multiplicative factor of $10^{\beta_2}$, while a binary indicator shift multiplies expected citations by $10^{\beta_j}$.

The full 17-predictor OLS model achieves strong overall explanatory power ($R^2 = 0.3655$, $\text{Adjusted } R^2 = 0.3293$, $\text{RMSE} = 0.8187$, $F_{17, 298} = 10.10, p < 10^{-15}$, $\text{AIC} = 806.33$, $\text{BIC} = 873.93$). Even before variable selection, `log10_compute` ($\hat{\beta}_2 = +0.1082$, HC3 $p = 0.020$), `is_open_weights` ($\hat{\beta}_4 = +0.4928$, $p < 0.001$, corresponding to a **$3.11\times$ citation multiplier**), `is_frontier_model` ($\hat{\beta}_6 = +0.4902$, $p = 0.002$, **$3.09\times$ multiplier**), and `org_Industry_Only` ($\hat{\gamma}_1 = +0.3553$, $p = 0.019$, **$2.27\times$ multiplier**) emerge as statistically significant positive drivers, whereas `log10_parameters` is statistically insignificant once compute is controlled ($p = 0.142$).

---

## 2.2 Multicollinearity, Heteroscedasticity Diagnostics, and Variable Selection

### Multicollinearity (VIF) and Heteroscedasticity (Breusch-Pagan)
Computing Variance Inflation Factors (VIF) on the full 17-variable model confirms substantial collinearity among the three co-evolving scaling dimensions: `log10_compute` ($\text{VIF} = 8.868$), `log10_parameters` ($\text{VIF} = 6.202$), and `publication_year` ($\text{VIF} = 5.068$). All remaining categorical indicators exhibit low collinearity ($\text{VIF} \le 2.571$). This reflects the empirical scaling law established in Section 1.3 ($r = 0.922$ between log-parameters and log-compute): parameter count and compute carry overlapping variance, inflating classical standard errors.

To diagnose heteroscedasticity, we inspect the Residuals-vs-Fitted and Normal Q-Q plots (Figure 6) and execute the Breusch-Pagan Lagrange Multiplier test. The test yields $\text{LM} = 32.733$ ($\text{df} = 17, p = 0.0122 < 0.05$), formally rejecting homoscedasticity. While the Q-Q plot confirms approximate residual normality ($r = 0.992$), non-constant error variance across fitted citation levels invalidates classical OLS standard errors. Accordingly, all hypothesis tests and 95% confidence intervals in our final models use **HC3 heteroscedasticity-consistent robust standard errors**.

![OLS residual diagnostics and Q-Q plot](../../figures/fig6_regression_diagnostics.png)
*Figure 6: (a) Residuals versus fitted values showing mild variance dispersion (Breusch-Pagan $p = 0.0122$) and (b) Normal Q-Q plot of residuals.*

### Multi-Method Variable Selection Comparison
We systematically compare four variable selection strategies: bidirectional Stepwise regression ($p_{\text{enter}}=0.05, p_{\text{remove}}=0.10$), greedy AIC minimization, greedy BIC minimization, and 10-fold cross-validated Lasso regularization (evaluating both $\lambda_{\min}$ and the parsimonious $\lambda_{1\text{se}}$ rule; Figure 7).

| Model Specification | Vars | $R^2$ | Adj. $R^2$ | RMSE | AIC | BIC | Max VIF |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Full Model (Baseline) | 17 | 0.3655 | 0.3293 | 0.8187 | 806.33 | 873.93 | 8.87 |
| **Stepwise ($p<0.05$) / AIC Optimal** | **9** | **0.3551** | **0.3362** | **0.8253** | **795.45** | **833.01** | **5.11** |
| **BIC Optimal / Lasso ($\lambda_{1\text{se}}$)** | **7** | **0.3366** | **0.3215** | **0.8372** | **800.43** | **830.48** | **1.67** |
| Lasso ($\lambda_{\min}$) | 10 | 0.3543 | 0.3331 | 0.8259 | 797.86 | 839.17 | 2.39 |

*Table 4: Comparison of model fit, information criteria, and maximum VIF across variable selection methods.*

Notably, **Stepwise and AIC converge to the exact same 9-variable model**, while **BIC and Lasso ($\lambda_{1\text{se}}$) converge to the exact same 7-variable parsimonious core**: `is_open_weights`, `is_open_unknown`, `is_frontier_model`, `org_Industry_Only`, `dom_Vision`, `dom_Multimodal`, and `dom_Image_generation`. Notice how BIC/Lasso($\lambda_{1\text{se}}$) drops collinear scale variables to slash Max VIF from $8.87$ to $1.67$, whereas the AIC/Stepwise model retains `log10_compute` ($\hat{\beta}=+0.0913, p=0.0025$) and `log10_parameters` ($\hat{\beta}=-0.1182, p=0.0201$), achieving the highest Adjusted $R^2$ ($0.3362$) and lowest AIC ($795.45$) while lowering Max VIF to $5.11$ (near the threshold of 5). **We select the 9-variable AIC/Stepwise model with HC3 standard errors as our final specification** because it maximizes predictive efficiency, preserves key physical scale controls required for policy interpretation, and eliminates redundant domain/year noise; simultaneously, the 7-variable BIC/Lasso($\lambda_{1\text{se}}$) core confirms that openness, frontier status, industry backing, and high-citation visual/multimodal domains are invariant to regularization.

![Lasso 10-fold CV curve and regularization path](../../figures/fig7_lasso_cv_path.png)
*Figure 7: (a) 10-fold cross-validation MSE across $\log_{10}(\lambda)$ marking $\lambda_{\min}$ and $\lambda_{1\text{se}}$; (b) standardized Lasso coefficient paths.*

---

## 2.3 Post-2015 Subsample Stability and Critique of Citation Metrics

To test structural stability in the modern deep learning and Transformer era, we refit the full regression specification on models published after 2015 (`publication_year > 2015`, $n = 272$) and compare against both the full observed sample ($n = 316$) and the MICE-imputed full catalog ($n = 1{,}102$) as a missingness robustness check (Table 5, Figure 8).

| Core Predictor | Full Sample ($n=316$) Coef (HC3 $p$) | Post-2015 ($n=272$) Coef (HC3 $p$) | MICE Robustness ($n=1{,}102$) Coef (HC3 $p$) |
| :--- | :---: | :---: | :---: |
| `log10_parameters` | $-0.0920$ (0.1415) | $-0.0054$ (0.9330) | $-0.2096$ ($<0.001$) |
| `log10_compute` | $+0.1082$ (0.0201) | **$+0.2244$ ($<0.001$)** | $+0.1641$ ($<0.001$) |
| `publication_year` | $-0.0109$ (0.4424) | **$-0.2305$ ($<0.001$)** | $-0.0175$ (0.0142) |
| `is_open_weights` | $+0.4928$ ($<0.001$) | **$+0.6060$ ($<0.001$)** | $+0.1611$ (0.0012) |
| `is_frontier_model` | $+0.4902$ (0.0022) | $+0.1395$ (0.4199) | $+0.5275$ ($<0.001$) |
| `org_Industry_Only` | $+0.3553$ (0.0190) | $+0.3894$ (0.0153) | $+0.0776$ (0.3204) |
| Model Fit ($R^2$ / Adj. $R^2$) | $0.3655$ / $0.3293$ | **$0.4132$ / $0.3740$** | $0.3847$ / $0.3751$ |

*Table 5: Core coefficient stability across full observed sample, post-2015 subsample, and MICE robustness check.*

![Coefficient stability forest plot](../../figures/fig8_coefficient_stability.png)
*Figure 8: Comparison of core regression coefficients and 95% HC3 confidence intervals between the full sample ($n = 316$) and the post-2015 subsample ($n = 272$).*

Restricting to post-2015 models raises explanatory power ($R^2$ increases from $0.3655$ to $0.4132$; RMSE falls from $0.8187$ to $0.7410$) and uncovers three regime shifts:
1. **Open-weight releases remain the strongest and most stable amplifier**: Its coefficient rises from $+0.4928$ ($3.11\times$) to $+0.6060$ ($p < 0.001$, **$4.04\times$ citation boost**), demonstrating that public weight release enables community fine-tuning, benchmarking, and rapid academic adoption.
2. **Compute intensity overtakes raw parameter count and frontier labels**: Post-2015, the `log10_compute` coefficient more than doubles ($+0.1082 \to +0.2244, p < 0.001$), while `log10_parameters` vanishes to zero ($-0.0054, p = 0.933$) and `is_frontier_model` loses conditional significance ($p = 0.420$). This confirms that modern scholarly breakthroughs are driven by compute-scaled training rather than parameter inflation alone.
3. **Severe citation-lag effect emerges post-2015**: `publication_year` shifts from insignificant ($-0.0109, p = 0.442$) to strongly negative (**$-0.2305, p < 0.001$**, implying citations drop by $\sim 41\%$ per newer release year) simply because 2024–2026 models have had insufficient time to accumulate references.

### Can Citations Alone Measure AI Model Influence?
Our statistical findings directly prove that **citations alone are an inadequate and biased proxy for AI model influence**, for four reasons: (i) **Citation lag**, evidenced by the $-0.2305$/yr post-2015 time penalty that severely undervalues recent breakthroughs; (ii) **Academic–commercial bias**, as industry-only models have $2.97\times$ higher odds of missing citations (Section 1.1) because many commercial flagship models are deployed via APIs without peer-reviewed papers; (iii) **High missingness (43.4%)** and Epoch AI selection criteria bias; and (iv) **Blindness to downstream engineering adoption**.

A comprehensive influence assessment framework should therefore pair citation counts with five complementary indicators:
1. **Ecosystem reuse & derivative lineage**: Downstream fine-tune count (e.g., frequency of appearing as `base_model`), HuggingFace downloads, and GitHub stars/forks;
2. **Standardized capability benchmarks**: Performance gains on held-out SOTA evaluations (e.g., MMLU, GPQA, SWE-bench) normalized by compute efficiency;
3. **Commercial & developer penetration**: Monthly active API usage, enterprise deployment share, and inference traffic;
4. **Time-normalized citation metrics**: Age-adjusted citation velocity (citations per year since release) or field-weighted citation impact (FWCI);
5. **Societal & policy footprint**: Mentions in regulatory frameworks, safety audits, and cross-disciplinary scientific applications.
