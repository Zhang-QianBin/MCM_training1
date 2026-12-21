# 3(c) Do open-weight models require less training compute at a given scale?

Weight access and source-code access differ in this dataset. For example, 123 models have open weights but unreleased training code. We use weight access as a proxy for openness. The stricter analysis compares models that release both weights and open-source training code with models that release neither. Neither definition establishes that the training data are open.

Of 1,102 models, 481 had both total parameters $P$ and training compute $C$ (FLOP) recorded. Requiring known weight access, release year, primary domain and organization type yielded the same 401 models as in 3(a). Coverage differed by group (221 of 350 open-weight models versus 180 of 498 non-open models). To limit extrapolation, we retained the intersection of the two groups’ central 90% parameter ranges. This retained 199 open-weight and 136 non-open models from 2013–2026. We plotted fitted comparisons only where their retained parameter ranges overlapped, from 21 million to 560 billion.

## Estimating the gap

The median open-weight model was larger (8.0 versus 1.94 billion parameters) and more recent (2023 versus 2021). We adjusted for these differences using ordinary least squares. With $O=1$ for open weights and $x=\log_2(P/10^{10})$, we fitted

$$
\log_2 C=\alpha+\beta x+\delta O+\theta xO+\gamma^\top Z+\varepsilon .
$$

Both scale variables use base-2 logs so the slopes describe a doubling. The controls $Z$ included year relative to 2020, language and vision indicators, and industry and academic participation. The adjusted ratio of geometric mean training compute (open divided by non-open) was $R(P)=2^{\delta+\theta x}$. We used the joint HC3 heteroskedasticity-robust covariance of the two coefficients to construct intervals on the log scale before back-transformation.

![Adjusted compute curves and their ratio](../../figures/q3/q3c_compute_gap.png)

**Figure B5. Training compute at equal parameter counts.** (A) Green circles and blue triangles are individual open-weight and non-open models. Solid and dashed lines show their fitted geometric means at common covariate means. The horizontal axis is logarithmic in billions of parameters. The vertical axis gives log-base-10 FLOP. (B) The curve divides the open-weight fit by the non-open fit. Dots mark 1, 10 and 100 billion parameters. Values below the dashed line at 1 favor open weights. The inner shading gives pointwise 95% HC3 intervals at fixed scales. The wider band gives approximate simultaneous 95% coverage for the curve using the joint Wald region for $(\delta,\theta)$. Neither band predicts individual models.

The fitted elasticities were 1.018 for open weights and 1.283 for non-open weights ($\hat\theta=-0.264$, 95% CI $[-0.439,-0.089]$, $p=0.003$). Doubling parameters corresponded to a 2.03-fold and a 2.43-fold increase in compute, respectively. The interaction tests whether the slopes differ. To assess a saving at a particular scale, we instead check whether the interval for $R(P)$ lies entirely below 1.

| Parameters | Open / non-open compute | Pointwise 95% CI |
| --- | ---: | ---: |
| 1 billion | 2.33 | 1.17–4.64 |
| 10 billion | 1.27 | 0.76–2.12 |
| 100 billion | 0.69 | 0.37–1.28 |

## Sensitivity and interpretation

![Sensitivity of equal-scale ratios](../../figures/q3/q3c_robustness.png)

**Figure B6. Sensitivity of the open-to-non-open compute ratio.** Each column fixes parameter count and each row changes the sample or regression specification. Diamonds mark the primary estimates and circles the alternatives. Horizontal lines join the lower and upper bounds of pointwise 95% HC3 confidence intervals on a logarithmic axis. Intervals wholly left of the vertical dashed line at 1 indicate lower fitted compute for open weights. Intervals wholly right indicate higher compute. Crossing 1 leaves the direction unresolved. “Outside overlap” marks a comparison beyond both groups’ shared range, which ended at 32 billion parameters under the weights-and-code definition.

At 100 billion parameters, all eight estimable intervals included 1. The primary ratio of 0.69 was compatible with both a 63% reduction and a 28% increase. All 14 models from 2026 in the trimmed sample had open weights. Restricting comparisons to 12 year-by-domain strata with at least two models per group and fitting separate stratum intercepts yielded 0.71 (95% CI 0.37–1.34). Deleting individual observations from the primary sample yielded ratios from 0.64 to 0.73. Yet allowing a quadratic year trend raised the estimate to 1.14. At 1 billion, excluding speculative compute estimates weakened the evidence of higher open-weight compute (2.01, 95% CI 0.96–4.20). The language-only estimate at this scale relied on sparse local data. Just four open and three non-open models fell between 0.5 and 2 billion parameters.

Sparse architectures can use only a fraction of total parameters per token, so equal total counts can mask different computational demands. Of 41 models reporting fewer active than total parameters, 39 had open weights. Excluding these 41 raised the 100-billion ratio to 1.30 (95% CI 0.64–2.66). The interaction also weakened ($\hat\theta=-0.125$, $p=0.214$). Active counts were unavailable or inapplicable for 205 other models, precluding a clean comparison of dense architectures. Training token counts may also differ at equal parameter counts.

### Comparisons within year, domain and size bands

To reduce dependence on comparisons across dissimilar models, we grouped records by year, primary domain and doubling intervals of parameter count anchored at one billion. Only 143 of 335 models occupied the 41 cells containing both weight statuses. With cell intercepts, controls for log parameters and institutional participation, and standard errors clustered by cell, the pooled ratio was 1.12 (approximate 95% CI 0.51–2.44). Narrower bands yielded 1.29 (0.56–2.97) on 84 models. These are common ratios across matched cells, distinct from the scale-specific ratios in B5. The stricter weights-and-code comparison retained only 32 records across 12 cells, too few for a precise estimate.

**We find no robust evidence of a general training-compute advantage for open weights.** Selective disclosure and differences in training design limit causal interpretation. Equal parameter counts do not establish equal model performance.
