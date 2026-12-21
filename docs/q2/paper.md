# 2. Statistical Modeling of AI Model Influence

## 2.1 Multiple linear regression

We use scholarly citations as an observable measure of influence. The primary regression sample contains 316 models with observed parameter counts, training FLOP and citations, including 44 models with unknown weight status. The catalog contains three zero-citation records, two of which enter this regression. To reduce the influence of the highly right-skewed citation distribution (skewness 6.391 among the 624 observed records), we model $Y_i=\log_{10}(\text{citations}_i+1)$ by ordinary least squares (OLS).

$$
Y_i=\beta_0+\beta_1\log_{10}P_i+\beta_2\log_{10}C_i+\beta_3\text{Year}_i+\beta_4O_i+\beta_5U_i+\beta_6F_i+\boldsymbol{\gamma}^\top\mathbf{Org}_i+\boldsymbol{\delta}^\top\mathbf{Domain}_i+\varepsilon_i.
$$

Here $P_i$ is the parameter count, $C_i$ is total training FLOP, $O_i$ indicates open weights, $U_i$ indicates unknown weight status, and $F_i$ indicates a frontier model. Verified non-open weights, academia-only institutions and language models form the categorical reference groups. The separate unknown-weight indicator distinguishes recorded openness from missing disclosure.

The full 17-predictor model has $R^2=0.3655$, adjusted $R^2=0.3293$, and in-sample RMSE 0.8187 on the log scale. The coefficients describe conditional associations. A tenfold increase in compute multiplies the fitted geometric mean of citations plus one by $10^{\beta_2}$. Likewise, a binary indicator shift corresponds to a ratio of $10^{\beta_j}$ relative to its reference category, holding the other covariates fixed.

Training compute is positively associated with citations ($\hat\beta_2=0.1082$, 95% HC3 CI [0.0171, 0.1994], $p=0.020$), corresponding to a factor of 1.28 per tenfold increase. The estimated ratios for open weights, a frontier label, and industry-only affiliation are 3.11 ($p<0.001$), 3.09 ($p=0.002$), and 2.27 ($p=0.019$), respectively. Vision, multimodal and image-generation models also have positive coefficients relative to language models. The parameter coefficient is uncertain given compute and the remaining controls ($p=0.142$). The estimates apply to the observed notable-model sample and are conditional on the model specification.

## 2.2 Diagnostics and variable selection

### Multicollinearity and heteroscedasticity

The variance inflation factors (VIFs) are 8.868 for log compute, 6.202 for log parameters, and 5.068 for publication year. The remaining variables have VIFs at most 2.571. The correlation between log parameters and log compute is 0.922 among the 481 records with both measures and 0.867 in the 316 regression records. This collinearity increases uncertainty in the individual scale coefficients.

The residual-versus-fitted plot and Breusch-Pagan test assess heteroscedasticity (Figure 6). The test statistic is $\text{LM}=32.733$ with 17 degrees of freedom ($p=0.0122$), providing evidence of nonconstant error variance. The normal Q-Q correlation is 0.997, suggesting broadly linear alignment with normal quantiles. The coefficient tests and intervals for the observed-sample regressions use HC3 heteroscedasticity-consistent standard errors.

![OLS residual diagnostics and Q-Q plot](../../figures/fig6_regression_diagnostics.png)

*Figure 6. Residual diagnostics for the full model. (a) Residuals versus fitted values, (b) normal Q-Q plot.*

### Comparison of variable selection methods

We compare bidirectional stepwise selection using conventional OLS p-values (entry 0.05, removal 0.10), greedy AIC and BIC selection, and Lasso with tenfold cross-validation at the minimum-error and one-standard-error penalties (Figure 7). Table 4 reports statistics from OLS refitting the variables selected by each method on the same 316 observations.

| Model specification | Variables | $R^2$ | Adj. $R^2$ | RMSE | AIC | BIC | Max VIF |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Full model | 17 | 0.3655 | 0.3293 | 0.8187 | 806.33 | 873.93 | 8.87 |
| Stepwise / AIC | 9 | 0.3551 | 0.3362 | 0.8253 | 795.45 | 833.01 | 5.11 |
| BIC / Lasso ($\lambda_{1\text{se}}$) | 7 | 0.3366 | 0.3215 | 0.8372 | 800.43 | 830.48 | 1.67 |
| Lasso ($\lambda_{\min}$) | 10 | 0.3543 | 0.3331 | 0.8259 | 797.86 | 839.17 | 2.39 |

*Table 4. In-sample statistics of OLS refits following variable selection.*

Stepwise and AIC select the same nine variables, while BIC and Lasso ($\lambda_{1\text{se}}$) select seven. The seven shared predictors capture weight access (open and unknown), frontier status, industry-only affiliation and three domains (vision, multimodal and image generation). We select the nine-variable model for a compact summary because it has the lowest AIC among the specifications compared and retains both scale measures. The reference groups for the reduced domain and institution indicators now combine the omitted categories. The maximum VIF falls from 8.87 to 5.11, with residual collinearity remaining. The BIC-selected model further reduces VIF by excluding both scale variables.

In the nine-variable model, the estimated log-compute coefficient is 0.0913 (HC3 $p=0.0025$), the log-parameter coefficient is $-0.1182$ ($p=0.0201$), and the open-weight coefficient is 0.4871, corresponding to a geometric mean ratio of 3.07. The omission of release year changes the conditioning set. We therefore use the full 17-predictor model for our primary interpretation and the temporal comparison in Section 2.3. The selected-model p-values are exploratory because HC3 addresses heteroscedasticity without accounting for selection uncertainty. In-sample fit and AIC do not establish the predictive accuracy of the OLS refits on new records.

![Lasso 10-fold CV curve and regularization path](../../figures/fig7_lasso_cv_path.png)

*Figure 7. (a) Cross-validation MSE along the Lasso penalty path, (b) standardized coefficient paths.*

## 2.3 Post-2015 stability and limitations of citations

We refit the full specification on the 272 records released after 2015, including seven with unknown weight status. As a missingness sensitivity analysis, we also use 20 multiply imputed versions of the full catalog ($n=1{,}102$), retaining the three target variables and auxiliary variables specified in Section 1 and incorporating weight status, including unknown status. We fit the same regression separately in each completed dataset using HC3 covariance estimates and pool coefficients and their variances using Rubin's rules. If $\bar U$ is the average within-imputation variance and $B$ is the between-imputation variance of a coefficient estimate, its total variance is $\bar U+(1+1/20)B$. The approximate two-sided t tests use $\nu=19[1+\bar U/(1.05B)]^2$ degrees of freedom. This sensitivity analysis assumes that the included predictors capture the relevant missingness patterns. Selective non-disclosure related to unobserved model scale and the mixed units of training dataset size could violate the modeling assumptions.

| Core predictor | Full sample ($n=316$), coefficient (HC3 $p$) | Post-2015 ($n=272$), coefficient (HC3 $p$) | MI ($n=1{,}102$), pooled coefficient (approx. pooled $p$) |
| :--- | :---: | :---: | :---: |
| `log10_parameters` | $-0.0920$ (0.1415) | $-0.0054$ (0.9330) | $-0.0858$ (0.1214) |
| `log10_compute` | $+0.1082$ (0.0201) | $+0.2244$ ($<0.001$) | $+0.0927$ (0.0094) |
| `publication_year` | $-0.0109$ (0.4424) | $-0.2305$ ($<0.001$) | $-0.0067$ (0.3918) |
| `is_open_weights` | $+0.4928$ ($<0.001$) | $+0.6060$ ($<0.001$) | $+0.3944$ ($<0.001$) |
| `is_frontier_model` | $+0.4902$ (0.0022) | $+0.1395$ (0.4199) | $+0.5307$ ($<0.001$) |
| `org_Industry_Only` | $+0.3553$ (0.0190) | $+0.3894$ (0.0153) | $+0.1895$ (0.0498) |

*Table 5. Core coefficient estimates from the observed full and post-2015 samples, and pooled estimates from multiple imputation.*

![Coefficient stability forest plot](../../figures/fig8_coefficient_stability.png)

*Figure 8. Core coefficient estimates and 95% HC3 intervals from the full and post-2015 observed samples.*

The recent-sample model has $R^2=0.4132$, adjusted $R^2=0.3740$, and in-sample RMSE 0.7410. Three differences are apparent in the descriptive comparisons.

- Holding other variables fixed, the geometric mean of citations plus one for open-weight models relative to verified non-open models is 3.11 in the full sample (95% CI [1.88, 5.13]) and 4.04 in the recent sample (95% CI [2.53, 6.44]).
- The compute coefficient increases from 0.1082 to 0.2244 (recent 95% CI [0.1192, 0.3297]), while the parameter coefficient is near zero in the recent sample and the frontier coefficient falls from 0.4902 to 0.1395. The uncertainty in the latter two coefficients is substantial.
- The recent-sample year coefficient is $-0.2305$ (95% CI [-0.3232, -0.1377]), corresponding to a fitted geometric mean ratio of 0.588 for citations plus one per later release year. Shorter exposure to citation accumulation is a plausible explanation, along with changes in model cohorts and reporting practices.

In the pooled analysis, the compute and open-weight coefficients remain positive, while the estimate for year is close to zero. The industry-only result is sensitive to imputation draws. Its approximate p-value is 0.0498 with seed 2027 and 0.0697 and 0.0526 in two further runs of 20 imputations each (seeds 2028 and 2029). We therefore avoid a firm significance claim for this coefficient.

The two observed samples overlap. Differences between their coefficients and significance levels are descriptive and would require a separate interaction test to establish a structural change. These regressions estimate conditional associations, and unmeasured factors and selective disclosure limit causal interpretation.

### Can citations alone measure model influence?

Citations capture scholarly attention and are affected by the time available for accumulation, field-specific citation practices, and data coverage. Citation counts are missing in 43.4% of the catalog. The adjusted odds of citation missingness for industry-only models are 2.97 times those of other models combined, including unknown institutional affiliations (Section 1.1). Commercial deployment without conventional publications is one possible explanation. The catalog's selection criteria further limit generalization.

We recommend supplementing citations with age- and field-normalized citation measures, downstream model reuse and downloads, standardized capability and efficiency benchmarks, developer or commercial adoption indicators, and societal or policy applications. These complementary measures capture different aspects of model influence.
