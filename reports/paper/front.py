"""Front matter, bibliography and AI use report for the training solution."""
titles=[
 'AI scale, access and influence',
 'Contents',
 'Which models can we compare?',
 '1(a)   Missingness varies with model access',
 'Field coverage across five release periods',
 '1(b)   Outliers and missing measurements',
 '1(c)   Scale distributions and release trends',
 'Institutions, scale and weight access',
 '2(a)   Modeling citation impact',
 '2(b)   Collinearity and variable selection',
 '2(c)   How stable are the citation estimates?',
 '3(a)   Screening for frontier models',
 'What predicts the frontier label?',
 '3(b)   Two groups distinguished by scale',
 '3(c)   Compute at equal parameter counts',
 'Does the apparent compute advantage hold?',
 '4(a)   Choosing a model for annual growth',
 'Forecasts through 2030',
 'How reliable are the prediction bands?',
 '4(b)   Training tokens for dense models',
 'Scale relationships in nine dense models',
 'A one-year pilot for university AI research',
 'Research assessment and shared access',
 'References',
 'Report on use of AI']
summary = [
    ('lead', 'How much computing capacity should a university buy, and which AI projects should it fund? We analyzed 1,102 notable models released between July 1950 and November 2026. '
             'We examined how the catalog’s selection criteria and gaps in reporting affect estimates of scale growth, research impact and training efficiency.'),
    ('p', '<b>Reporting gaps change the estimated growth rate.</b> Of 62 fields, 42 had missing values. '
          'Only 481 models had records for both parameter count and training compute. '
          'The adjusted odds of missing compute data were 70% lower for open than for non-open weights. '
          'From 2010 onward, reported compute rose by an estimated 0.626 orders of magnitude per year. '
          'Chained-equation imputation reduced this slope to 0.535 without weight access as a predictor and 0.548 with it.'),
    ('p', '<b>Selection affects citation comparisons.</b> All 103 releases in 2026 lacked citation counts. '
          'For 316 releases with the required data, we compared a 17-predictor regression with smaller models selected by stepwise regression and Lasso. '
          'In the full model, the adjusted geometric mean of citations plus one was 3.11 times as high for open as for non-open weights. '
          'Excluding the 114 models selected partly or solely for high citations reduced this ratio to 1.91. '
          'The corresponding ratio for frontier versus other models fell from 3.09 to 0.90. These associations do not establish causality.'),
    ('p', '<b>Release year helps identify frontier models.</b>'
          ' Frontier models had higher median compute in all 26 years with both groups present. '
          'Pooling years reversed the comparison because frontier releases tended to be older. '
          'In fivefold validation on 401 models, weighted logistic regression using only compute and year detected all 44 frontier cases with 30 false alarms at a 0.50 cutoff. '
          'The eight-variable model detected 41 with 32 false alarms. '
          'When tested on 154 releases from 2023–26, the simpler model found two more frontier cases but raised five more false alarms.'),
    ('p', '<b>Open weights show no consistent compute saving.</b> K-means divided 481 models mainly by training scale. '
          'At 100 billion parameters, the adjusted open/non-open compute ratio was 0.69 (95% CI 0.37–1.28). '
          'Excluding models known to activate only some parameters raised it to 1.30. '
          'For nine dense Transformers, we divided compute by six times the parameter count and obtained a median of 1.41 trillion training tokens. '
          'The median absolute percentage deviation from eight disclosures was 0.48%, but some compute estimates may derive from those same token counts.'),
    ('p', '<b>Long-term forecasts diverge despite similar errors.</b>'
          ' In rolling tests of seven models, a random walk with drift best predicted parameter counts. '
          'A continuous log-linear trend with a 2012 slope change best predicted training compute. '
          'Using data through 2025, we projected 2030 medians of 1.685 trillion parameters and 2.54 × 10<super>27</super> FLOP. '
          'The 95% prediction interval for training compute spans 1.77 × 10<super>24</super> to 3.64 × 10<super>30</super> FLOP. '
          'The segmented trend projected 6.77 times as much compute as the random walk, yet their mean absolute log errors were 1.059 and 1.086. '
          'When we repeated model selection at each forecast origin, nominal 95% intervals covered the observed median in 33 of 40 parameter forecasts and all 40 compute forecasts.'),
    ('p', '<b>Local demand should guide purchases.</b>'
          ' Among models with known affiliations, academic participation fell from 51.1% in 2015–19 to 21.3% in 2023–25. '
          'We propose a one-year pilot to review GPU-hours by hardware type each quarter, standardize training records, assess capability independently and offer compute vouchers to universities with limited resources. '
          'Base purchases on local GPU-hours and use global forecasts to stress-test the budget.'),
    ('note', '<b>Keywords</b>   Missing data  ·  Citation impact  ·  Open weights  ·  Frontier models  ·  Forecasting')
]
overview=[
 ('p','The supplied Epoch AI snapshot [R1] includes releases selected for performance gains, adoption, citations, historical significance, cost or editorial judgment. Each row is a model. A single publication or model family may generate several rows. We describe this selected population and use related-release groups when testing frontier classification.'),
 ('p','We ask how scale has changed, how much of the variation in academic attention it explains, and whether two models with the same parameter count use similar amounts of compute. These questions require different comparisons. A release with missing citations can still inform a compute trend.'),
 ('h','Three choices determine what we can infer'),
 ('p','<b>Measurement.</b> We retain catalog estimates as recorded values, distinguish missing entries from zeros and use training cost in constant 2023 US dollars. A dataset size may count images, examples or tokens. We avoid pooling such counts across modalities.'),
 ('p','<b>Access and capability.</b> We use weight availability as the main access indicator. Non-open weights include several access arrangements. We keep unknown access distinct, test a narrower weights-and-code definition and treat the frontier flag as a label supplied by the catalog.'),
 ('p','<b>Comparison and time.</b> We interpret adjusted differences as associations within measured groups. Forecasts assume that patterns in past recorded medians remain informative. We fit through 2025 and use partial 2026 as a separate check. Every prediction interval is conditional on continued reporting of comparable models.')]
disclosure = [
    ('head', 'Tools and scope'),
    ('p', 'We used OpenAI Codex (GPT-6.3 Astra and GPT-6.2 Sol) and Google Antigravity (Gemini 4 Neon) '
          'during this modeling exercise. The following account summarizes how we used these tools.'),
    ('head', 'Interpreting the problem'),
    ('p', 'We asked the tools to translate the problem, identify the outputs required for each question and '
          'organize the work across the team. We used the supplied problem and data dictionary to define the '
          'prediction targets, the time window and the meaning of the catalog fields.'),
    ('head', 'Modeling and computation'),
    ('p', 'AI assistance included proposing model specifications, deriving equations, writing and debugging Python '
          'code and preparing figures. Examples include comparing missing-data treatments, fitting regression and '
          'classification models, computing clustering diagnostics and evaluating forecasts at successive historical dates.'),
    ('head', 'Checking results'),
    ('p', 'We used the tools to compare fitted coefficients with the displayed equations, check the number of '
          'predictors and intercepts, and examine how results changed with sample selection. For example, the '
          'citation regression was rewritten with year measured from 2020 to reduce rounding error when readers '
          'recalculate fitted values. We also checked the forecast tables against the predictions and reviewed the '
          'assumptions behind the token estimates.'),
    ('head', 'Drafting and revision'),
    ('p', 'AI tools assisted with substantial drafting, translation, editing and typesetting. We used Codex to '
          'compare successive drafts with feedback recorded during the training session, reconcile revisions '
          'from different team members, prepare the policy memorandum and align the English and Chinese editions.'),
    ('head', 'Limits of verification'),
    ('p', 'The numerical checks use the supplied catalog and cited reports. They can identify inconsistencies '
          'between calculations and text. They cannot recover undisclosed training costs or verify private '
          'training logs. Some compute estimates may have been derived from the very token counts used for comparison.')
]
sources=[
 'Problem and data',
 (1,'<i>2027 MCM Training Model 2, Problem C. Expansion of Scale, Influence, and Technological Evolution of Global AI Models.</i> Supplied materials include the Epoch AI Notable Machine Learning Models extract, <i>notable_ai_models(1950-2026).csv</i>, and <i>Data_Dictionary.xlsx</i>. The last recorded release is November 10, 2026.',None),
 'Statistical methods',
 (2,'Rubin, D. B. (1987). <i>Multiple Imputation for Nonresponse in Surveys.</i> Wiley.','https://doi.org/10.1002/9780470316696'),
 (3,'MacKinnon, J. G., & White, H. (1985). Some heteroskedasticity-consistent covariance matrix estimators with improved finite sample properties. <i>Journal of Econometrics, 29</i>(3), 305–325.','https://doi.org/10.1016/0304-4076(85)90158-7'),
 (4,'Koenker, R. (1981). A note on studentizing a test for heteroscedasticity. <i>Journal of Econometrics, 17</i>(1), 107–112.','https://doi.org/10.1016/0304-4076(81)90062-2'),
 (5,'Tibshirani, R. (1996). Regression shrinkage and selection via the lasso. <i>Journal of the Royal Statistical Society, Series B, 58</i>(1), 267–288.','https://doi.org/10.1111/j.2517-6161.1996.tb02080.x'),
 (6,'Rousseeuw, P. J. (1987). Silhouettes: A graphical aid to the interpretation and validation of cluster analysis. <i>Journal of Computational and Applied Mathematics, 20</i>, 53–65.','https://doi.org/10.1016/0377-0427(87)90125-7'),
 'Primary reports for the dense model sample',
 (7,'Brown, T. B., et al. (2020). Language models are few-shot learners.','https://arxiv.org/abs/2005.14165'),
 (8,'Rae, J. W., et al. (2021). Scaling language models: Methods, analysis & insights from training Gopher.','https://arxiv.org/abs/2112.11446'),
 (9,'Hoffmann, J., et al. (2022). Training compute-optimal large language models.','https://arxiv.org/abs/2203.15556'),
 (10,'Zhang, S., et al. (2022). OPT: Open pre-trained transformer language models.','https://arxiv.org/abs/2205.01068'),
 (11,'Touvron, H., et al. (2023). LLaMA: Open and efficient foundation language models.','https://arxiv.org/abs/2302.13971'),
 (12,'Touvron, H., et al. (2023). Llama 2: Open foundation and fine-tuned chat models.','https://arxiv.org/abs/2307.09288'),
 (13,'Almazrouei, E., et al. (2023). The Falcon series of open language models.','https://arxiv.org/abs/2311.16867'),
 (14,'Grattafiori, A., et al. (2024). The Llama 3 herd of models.','https://arxiv.org/abs/2407.21783')]
