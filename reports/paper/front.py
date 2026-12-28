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
    ('lead', 'Rapid AI scaling and incomplete reporting complicate university funding and compute planning.'
             ' Analyzing 1,102 notable AI models (1950–2026), we examine how scale and weight access shape impact and compute needs.'
             ' <b>Universities should base purchases on local GPU-hour demand and use global forecasts to stress-test budgets.</b>'),
    ('p', '<b>Reporting gaps affect estimates of growth.</b>'
          ' Fewer than half the models had records for both parameter count and training compute. '
          'Each measure was more often available for models with open weights. '
          'We audited missing values across the catalog and compared four ways of handling gaps. '
          'Since 2010, training compute rose by an estimated 0.626 orders of magnitude per year in the observed data. '
          'The estimate fell to 0.548 when we imputed missing values using weight access and other predictors. '
          'We therefore report how many models inform each annual median.'),
    ('p', '<b>Selection affects citation comparisons.</b> We modeled citations after adding one to each count and taking logarithms. '
          'We kept releases from the same paper together during cross-validation to prevent identical citation counts from appearing in both training and test sets. '
          'After adjusting for scale, year, domain, affiliation and other factors, the geometric mean of citations plus one was 3.11 times as high for open as for non-open weights. '
          'Excluding models selected partly or solely for high citations reduced this ratio to 1.91. '
          'The association does not establish that opening weights raises citations.'),
    ('p', '<b>Release year helps identify frontier models.</b>'
          ' Frontier models had higher median training compute in every year with observations in both groups. '
          'Pooling years reversed the comparison because frontier releases tended to be older. '
          'On releases from later years, weighted logistic regression using only compute and year found two more frontier models than the full model but produced five more false alarms. '
          'Counting only those two errors, the simpler rule saves resources when one miss costs more than 2.5 false alarms.'),
    ('p', '<b>Open weights show no consistent compute saving.</b>'
          ' Clustering by parameter count and compute mainly separated models by scale. '
          'At 100 billion parameters, the adjusted open/non-open compute ratio rose from 0.69 to 1.30 when we excluded models known to activate only some parameters. '
          'Training budgets also depend on how many tokens a model processes. '
          'For nine dense Transformers we estimated tokens by dividing compute by six times the parameter count. '
          'Agreement with disclosures offers limited independent evidence because some compute estimates may derive from those same token counts.'),
    ('p', '<b>Long-term forecasts depend on model choice.</b>'
          ' In rolling tests of seven models, a random walk with drift best predicted annual median parameter counts. '
          'A continuous log-linear trend with a 2012 slope change best predicted training compute. '
          'Using complete years through 2025, we projected 2030 medians of 1.685 trillion parameters and 2.54 × 10<super>27</super> FLOP. '
          'The competing random walk had a similar historical error but projected much lower compute, so both scenarios matter for budgeting. '
          'We reserved the partial 2026 data for a sensitivity check.'),
    ('p', '<b>Fund a one-year pilot.</b>'
          ' Academic participation fell from 51.1% in 2015–19 to 21.3% in 2023–25 among releases with known affiliations. '
          'We recommend shared computing vouchers for teams with limited access, quarterly reviews of GPU-hours by hardware type and standard training records for new grants. '
          'Reviewers should weigh benchmarks and replication alongside citations. '
          'At year-end, compare GPU use and institutional participation with baseline levels before renewing funding.'),
    ('note', '<b>Keywords:</b>   Missing data; Citation impact; Open weights; Frontier models; Forecasting')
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
