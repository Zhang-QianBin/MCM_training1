# 3(c) Do open-weight models require less training compute at a given scale?

Weight access and source-code access differ in this dataset. For example, 123 models have open weights but unreleased training code. We use weight access as an observable proxy for openness and test a stricter definition that also requires open training code.

Of 1,102 models, 481 had both total parameters $P$ and training compute $F$ (FLOP) recorded. Requiring known weight access, release year, primary domain and organization type left 401 models. Coverage differed by group (221 of 350 open-weight models versus 180 of 498 non-open models). To limit extrapolation, we retained the intersection of the two groups’ central 90% parameter ranges. This left 199 open and 136 non-open models. We plotted fitted comparisons only where their retained parameter ranges overlapped, from 21 million to 560 billion.

## Estimating the gap

The median open-weight model was larger (8.0 versus 1.94 billion parameters) and more recent (2023 versus 2021). We adjusted for these differences using ordinary least squares. With $O=1$ for open weights and $x=\log_2(P/10^{10})$, we fitted

$$
\log_2 F=\alpha+\beta x+\delta O+\theta xO+\gamma^\top Z+\varepsilon .
$$

The controls $Z$ included year relative to 2020, language and vision indicators, and industry and academic participation. The adjusted geometric-mean compute ratio was $R(P)=2^{\delta+\theta x}$. We used the joint HC3 heteroskedasticity-robust covariance of the two coefficients to construct intervals on the log scale before back-transformation.

![Adjusted compute curves and their ratio](../../figures/q3/q3c_compute_gap.png)

**Figure B5.** Panel A shows individual observations and fitted geometric means evaluated at common covariate means. In panel B, the inner shading gives pointwise 95% confidence intervals. The outer shading gives an approximate simultaneous 95% band derived from the two-coefficient Wald region. The dashed line marks equal compute.

The fitted elasticities were 1.018 for open weights and 1.283 for non-open weights ($\hat\theta=-0.264$, 95% CI $[-0.439,-0.089]$, $p=0.003$). Doubling parameters corresponded to a 2.03-fold and a 2.43-fold increase in compute, respectively. The flatter open-weight slope did not establish a compute advantage at large scales.

| Parameters | Open / non-open compute | Pointwise 95% CI |
| --- | ---: | ---: |
| 1 billion | 2.33 | 1.17–4.64 |
| 10 billion | 1.27 | 0.76–2.12 |
| 100 billion | 0.69 | 0.37–1.28 |

## Sensitivity and interpretation

![Sensitivity of equal-scale ratios](../../figures/q3/q3c_robustness.png)

**Figure B6.** Diamonds denote the primary estimates and circles denote alternative specifications. Horizontal bars give pointwise 95% HC3 confidence intervals for each ratio. Under the joint weights-and-code definition, common support ended at 32 billion parameters, so we omit the 100-billion comparison.

At 100 billion parameters, restricting comparisons to 12 year-by-domain strata with at least two models per group yielded 0.71 (95% CI 0.37–1.34). Deleting individual observations from the primary sample yielded ratios from 0.64 to 0.73. Yet allowing a quadratic year trend raised the estimate to 1.14. At 1 billion, excluding records marked speculative also weakened the evidence of higher open-weight compute (2.01, 95% CI 0.96–4.20).

Architecture may help explain this sensitivity. Of 41 models reporting fewer active than total parameters, 39 had open weights. Excluding these 41 raised the 100-billion ratio to 1.30 (95% CI 0.64–2.66). Active counts were missing for 205 other models, precluding a clean comparison of dense architectures. Training token counts may also differ at equal parameter counts.

**We find no robust evidence of a general training-compute advantage for open weights.** Selective disclosure and differences in training design limit causal interpretation. Equal parameter counts do not establish equal model performance.
