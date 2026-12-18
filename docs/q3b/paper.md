# 3(b) Technical profiles of notable AI models

## Clustering by training scale

Of 1,102 models, 481 had positive reported or estimated values for both total parameters and training FLOP. We used these two variables to maximize coverage without imputing either scale measure. Year, domain, weight access and frontier status were reserved for interpretation. We applied a base-10 logarithm to each scale variable and standardized each column to zero mean and unit variance. For each candidate K from 2 to 6, we retained the lowest within-cluster sum of squared distances across 30 k-means++ initializations.

We chose K by maximizing the mean silhouette score and assessed stability separately. For each K, we drew 30 subsamples of 384 models (approximately 80% of 481) without replacement within each draw. We refitted the standardization and cluster centers on each subsample, then assigned all 481 models to the new centers. The adjusted Rand index (ARI) measures agreement with the full-sample partition at the same K, accounting for chance. An ARI of 1 indicates identical partitions up to label order.

![Model scale, silhouette and stability](../../figures/q3/q3b_scale.png)

*Figure B3. (A) Stars mark the models nearest the two centroids in standardized coordinates. (B) Mean silhouette by K. (C) Points show the median ARI across 30 refits per K. Vertical error bars span the 25th to 75th percentiles, covering the middle 50% of the ARI values. They describe variability across refits and should not be interpreted as confidence intervals for the median. Orange diamonds in B and C mark the selected K.*

The two- and five-cluster solutions had nearly identical median agreement with their respective full-sample partitions (ARI 0.965 and 0.966). The error bars reveal a difference in consistency. For K = 2, the middle half of the ARI values spanned 0.758–0.991, compared with 0.947–0.986 for K = 5. The longer lower segment at K = 2 indicates that some refits agreed substantially less with the full-sample partition than the median suggests.

We retained K = 2 for the broad scale comparison because it gave the highest mean silhouette (0.558 versus 0.538 for K = 3 and 0.473 for K = 5). K = 5 offers a more consistent but less clearly separated subdivision. Given the strong correlation between log parameter count and log training compute (r = 0.922), the two groups summarize a scale gradient. They do not establish distinct architectural types.

| Characteristic | Smaller scale | Larger scale |
| --- | ---: | ---: |
| Number of models | 124 | 357 |
| Median release year | 2011 | 2022 |
| Median parameters | 2.44 million | 7.76 billion |
| Median training FLOP | 3.01 × 10¹⁵ | 3.30 × 10²² |
| Median FLOP per parameter | 6.08 × 10⁸ | 5.61 × 10¹² |
| Most frequent domain | Vision (49) | Language (216) |
| Open weights among known cases | 13/60 | 208/341 |
| Models with cost records | 6/124 | 151/357 |

The larger group contained substantially more language models and had higher training expenditure in computational terms. Forty smaller-scale models carried frontier labels, illustrating that historical frontier status can coexist with small absolute scale. The scarcity of cost observations in this group precludes a reliable low-cost designation.

## Sample composition and additional features

![Recent cohort and changes in membership](../../figures/q3/q3b_sensitivity.png)

*Figure B4. Group numbers follow increasing centroid training compute within each fit. Panel B compares assignments on the same records using the full-period partition as reference, except when adding a feature, in which case both fits use the same subset.*

Restricting the fit to 157 models with training cost records changed 82 group assignments even before cost entered the distance calculation. Adding log training cost in constant 2023 USD to these same records changed only eight assignments (ARI 0.805). The resulting lower- and higher-compute groups contained 92 and 65 models, with median estimated costs of USD 3,861 and USD 427,179, respectively. This contrast is descriptive because cost itself helped define these groups.

Although 141 records contained all four measures, the units of dataset size vary across modalities. An exploratory comparison restricted to 74 language models changed one assignment when log dataset size was added to the three-feature specification (ARI 0.946). Individual units remain unverified even within this domain, so we draw no conclusion about the independent importance of training data size.

Omitting speculative compute estimates left all 432 remaining assignments unchanged. In contrast, refitting on 2018–2026 releases moved 140 of 357 models from the larger to the smaller group, including BERT-Large. The change reflects a shift in the reference population. Reported scale classes should always identify the comparison period and coverage.
