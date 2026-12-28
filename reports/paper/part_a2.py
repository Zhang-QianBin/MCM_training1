# Shared by the English and Chinese editions. Centering year changes only the intercept.
full_model = (
    'Y = β<sub>0</sub> + β<sub>1</sub>x<sub>P</sub> + β<sub>2</sub>x<sub>C</sub> + β<sub>3</sub>u + β<sub>4</sub>O + β<sub>5</sub>U + β<sub>6</sub>F + γ<super>T</super>G + δ<super>T</super>D + ε'
)
full_fit = (
    'Ŷ<sub>17</sub> ≈ 0.734157 − 0.092021x<sub>P</sub> + 0.108247x<sub>C</sub> − 0.010918u + 0.492759O + 1.032168U'
    '<br/>+ 0.490167F + 0.355319G<sub>1</sub> + 0.045112G<sub>2</sub> − 0.512639G<sub>3</sub> + 0.651004D<sub>1</sub> + 0.530424D<sub>2</sub>'
    '<br/>+ 0.712746D<sub>3</sub> + 0.202763D<sub>4</sub> − 0.079612D<sub>5</sub> + 0.175637D<sub>6</sub> + 0.138666D<sub>7</sub> + 0.276794D<sub>8</sub>'
)
aic_fit = (
    'Ŷ<sub>9</sub> ≈ 1.320802 − 0.118247x<sub>P</sub> + 0.091334x<sub>C</sub> + 0.487062O + 1.092642U + 0.547041F'
    '<br/>+ 0.396514G<sub>1</sub> + 0.602530D<sub>1</sub> + 0.561368D<sub>2</sub> + 0.702648D<sub>3</sub>'
)
bic_fit = (
    'Ŷ<sub>7</sub> ≈ 2.100914 + 0.552786O + 0.852595U + 0.607843F'
    '<br/>+ 0.425745G<sub>1</sub> + 0.663665D<sub>1</sub> + 0.566975D<sub>2</sub> + 0.782305D<sub>3</sub>'
)

pages = [
    [
        ('h', '2(a) Modeling citation impact'),
        ('p', 'Of 624 releases with citation counts [R1], 316 also report P, C and year, including 44 with unknown weight access. Citation counts are right-skewed (skewness 6.391). We add one to retain both zero counts in this sample, then fit ordinary least squares (OLS) to Y = log<sub>10</sub>(citations + 1).'),
        ('eq', full_model),
        ('p', 'Let x<sub>P</sub> = log<sub>10</sub>P, x<sub>C</sub> = log<sub>10</sub>C and u = t − 2020. O, U and F follow Section 4.2. Relative to academia without industry, G<sub>1</sub>–G<sub>3</sub> indicate industry without academia, joint participation, and government or collectives. Relative to language, D<sub>1</sub>–D<sub>8</sub> indicate vision, multimodal, image generation, games, biology, speech, robotics and other domains, in order. The 17 slopes and intercept give'),
        ('eq', full_fit),
        ('table', [0.35, 0.18, 0.30, 0.17], [
            ['Predictor', 'Coefficient', '95% HC3 interval', 'p-value'],
            ['Log parameters (x<sub>P</sub>)', '−0.0920', '[−0.215, 0.031]', '0.1415'],
            ['Log compute (x<sub>C</sub>)', '0.1082', '[0.017, 0.199]', '0.0201'],
            ['Release year (u)', '−0.0109', '[−0.039, 0.017]', '0.4424'],
            ['Open weights (O)', '0.4928', '[0.275, 0.710]', '&lt;0.001'],
            ['Unknown access (U)', '1.0322', '[0.473, 1.592]', '0.0003'],
            ['Frontier label (F)', '0.4902', '[0.178, 0.802]', '0.0022'],
            ['Industry, no academia (G<sub>1</sub>)', '0.3553', '[0.059, 0.652]', '0.0190'],
        ], 'Table 5. Seven of the 17 slopes in the full model (n = 316). The equation gives all 18 estimates.'),
        ('p', 'The model explains 36.55% of the variation in Y (adjusted R<super>2</super> = 0.3293, RMSE = 0.8187). At fixed covariates, ten times the compute multiplies the fitted geometric mean of citations plus one by 10<super>0.1082</super> ≈ 1.28. The ratios for O, F and G<sub>1</sub> are 3.11, 3.09 and 2.27. D<sub>1</sub>–D<sub>3</sub> each have HC3 p &lt; 0.01.'),
        ('fig', 'fig6_regression_diagnostics.png', 163, 'Figure 6. Residuals versus fitted values (A) and normal Q-Q plot (B).'),
        ('p', 'The Q-Q correlation is 0.997, but the studentized Breusch–Pagan test [R4] rejects constant variance (nR<super>2</super> = 32.733, df = 17, p = 0.0122). We use HC3 intervals [R3]. Clustering by the 299 paper titles with a finite-sample correction (CR1) changes the standard error for O from 0.1105 to 0.1118.'),
    ],
    [
        ('h', '2(b) Multicollinearity and variable selection'),
        ('p', 'The correlation between x<sub>P</sub> and x<sub>C</sub> is 0.922 across 481 paired records and 0.867 in our sample of 316. The overlap reduces precision. Variance inflation factors, 1/(1 − R<sub>j</sub><super>2</super>) from regressing each predictor on the rest, reach 8.868 for x<sub>C</sub>, 6.202 for x<sub>P</sub> and 5.068 for u. All others are at most 2.571.'),
        ('p', 'We compare stepwise OLS (enter at p &lt; 0.05, remove at p &gt; 0.10), greedy AIC and BIC selection, and Lasso [R5]. For k coefficients, AIC and BIC add 2k and k ln(n) to −2 times the log likelihood. Lasso penalizes absolute slopes. We test both the minimum-error penalty and the largest penalty within one standard error of that minimum (1SE).'),
        ('fig', 'fig7_lasso_cv_path.png', 170, 'Figure 7. Tenfold mean squared error by paper title (A, ±1 SE) and full-sample coefficient paths on standardized predictors (B).'),
        ('table', [.230,.072,.095,.143,.12,.11,.11,.12], [
            ['Selection', 'Vars', 'R<super>2</super>', 'Adj. R<super>2</super>', 'RMSE', 'AIC', 'BIC', 'Max VIF'],
            ['Full model', '17', '0.3655', '0.3293', '0.8187', '806.33', '873.93', '8.87'],
            ['Stepwise / AIC', '9', '0.3551', '0.3362', '0.8253', '795.45', '833.01', '5.11'],
            ['BIC / Lasso (1SE)', '7', '0.3366', '0.3215', '0.8372', '800.43', '830.48', '1.67'],
            ['Row CV, min.', '10', '0.3543', '0.3331', '0.8259', '797.86', '839.17', '2.39'],
            ['Title CV, min.', '12', '0.3577', '0.3323', '0.8237', '800.18', '849.00', '2.40'],
        ], 'Table 6. In-sample OLS refits on the same 316 records. Counts exclude the intercept.'),
        ('p', 'Row splits put 14 of 15 repeated titles in multiple folds, leaking identical citation counts. We shuffled the 299 titles in order of first appearance (seed 2027), assigned each to one of ten folds and standardized within training folds. The minimum-error fit grew from 10 to 12 predictors (λ = 0.0241). Both splits chose the same seven under 1SE.'),
        ('p', '<b>Stepwise and AIC.</b> Dropping u, G<sub>2</sub>–G<sub>3</sub> and D<sub>4</sub>–D<sub>8</sub> leaves nine predictors. Refitting gives the lowest AIC while keeping both scale measures.'),
        ('eq', aic_fit),
        ('p', '<b>BIC and 1SE Lasso.</b> Both also drop x<sub>P</sub> and x<sub>C</sub>. The OLS refit on the seven indicators gives'),
        ('eq', bic_fit),
        ('p', 'Title-based Lasso at 1SE uses λ = 0.0778. Its minimum-error alternative adds x<sub>C</sub>, G<sub>3</sub>, D<sub>4</sub>, D<sub>6</sub> and D<sub>8</sub>. We retain the full model for interpretation because the compact fits omit year and pool reference categories. Selection is exploratory.'),
    ],
    [
        ('h', '2(c) Stability and limits of citation counts'),
        ('p', 'We refit the full specification on 272 post-2015 records, including seven with unknown weight status. The recent-fit R<super>2</super> is 0.4132 and RMSE is 0.7410. For sensitivity to missingness, we additionally use 20 imputations of the 1,102-model catalog with the three core outcomes and the auxiliary predictors described in Section 1 plus weight status. We fit each complete dataset with HC3 and pool coefficients using Rubin’s rules [R2].'),
        ('eq', 'V = W + 1.05B,    ν = 19[1 + W/(1.05B)]<super>2</super>'),
        ('p', 'Here V is the pooled variance, W the average within-imputation variance, B between-imputation variance and ν the approximate t degrees of freedom. The assumption that observed predictors adequately explain missingness remains unverified.'),
        ('table', [0.27, 0.24, 0.24, 0.25], [
            ['Predictor', 'Full (n=316)', 'Post-2015 (n=272)', 'MI (n=1,102)'],
            ['Log parameters', '−0.0920 (0.1415)', '−0.0054 (0.9330)', '−0.0858 (0.1214)'],
            ['Log compute', '0.1082 (0.0201)', '0.2244 (&lt;0.001)', '0.0927 (0.0094)'],
            ['Release year', '−0.0109 (0.4424)', '−0.2305 (&lt;0.001)', '−0.0067 (0.3918)'],
            ['Open weights', '0.4928 (&lt;0.001)', '0.6060 (&lt;0.001)', '0.3944 (&lt;0.001)'],
            ['Frontier label', '0.4902 (0.0022)', '0.1395 (0.4199)', '0.5307 (&lt;0.001)'],
            ['Industry only', '0.3553 (0.0190)', '0.3894 (0.0153)', '0.1895 (0.0498)'],
        ], 'Table 7. Coefficients (p-values). Observed estimates use HC3 and MI estimates use approximate pooled t tests (seed 2027).'),
        ('fig', 'fig8_coefficient_stability.png', 154, 'Figure 8. Full and post-2015 coefficient estimates with 95% HC3 intervals.'),
        ('p', 'The compute coefficient rises from 0.1082 to 0.2244. The conditional geometric mean ratio for open versus non-open weights rises from 3.11 to 4.04 (recent 95% CI 2.53–6.44), while the recent frontier and parameter estimates are uncertain. The negative recent year coefficient is consistent with shorter citation exposure. These overlapping samples provide descriptive comparisons.'),
        ('p', 'Pooled results retain positive associations for compute and open weights. The industry-only pooled p-value is seed-sensitive (0.0498, 0.0697 and 0.0526 across three 20-imputation runs). Causal interpretation remains limited. Citation counts are missing for 43.4% of records and reflect field and exposure differences. Complementary measures include time- and field-normalized citations, model reuse and downloads, capability and efficiency benchmarks, deployment activity, and societal or policy applications.'),
    ],
]
