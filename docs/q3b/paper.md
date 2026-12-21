# 3(b) Technical profiles of notable AI models

## Clustering by training scale

Clustering requires neither a frontier label nor known weight status. We therefore returned to all 481 models from 1950–2026 with positive recorded total parameters and training FLOP, including estimates. We used these two variables to maximize coverage without imputing either scale measure. Year, domain, weight access and frontier status were reserved for interpretation. We applied a base-10 logarithm to each scale variable and standardized each column to zero mean and unit variance. For each candidate K from 2 to 6, we retained the lowest within-cluster sum of squared distances across 30 k-means++ initializations.

We chose K by maximizing the mean silhouette score and assessed stability separately. For each K, we drew 30 subsamples of 384 models (approximately 80% of 481) without replacement within each draw. We refitted the standardization and cluster centers on each subsample, then assigned all 481 models to the new centers. The adjusted Rand index (ARI) measures agreement with the full-sample partition at the same K, accounting for chance. An ARI of 1 indicates identical partitions up to label order.

![Model scale, silhouette and stability](../../figures/q3/q3b_scale.png)

**Figure B3. Scale, separation and stability.** (A) Each marker represents one model. Both coordinates are base-10 logarithms. Blue triangles and green circles mark the smaller and larger groups. Stars identify the observations nearest the centroids in standardized space. (B) Each point is the mean silhouette score for one K. Higher values indicate better separation relative to within-group distances. (C) Points are median adjusted Rand indices across 30 subsamples per K. Vertical bars run from the 25th to the 75th percentile, showing the middle half of the refits. These interquartile ranges describe variability across refits. They are not confidence intervals for the median. Orange diamonds in B and C mark the K selected in B.

Median agreement was similar for K = 2 and K = 5 (ARI 0.965 and 0.966). For K = 2, the middle half of the ARI values spanned 0.758–0.991, compared with 0.947–0.986 for K = 5. The longer lower segment at K = 2 indicates that some refits agreed substantially less with the full-sample partition than the median suggests.

We retained K = 2 for the broad scale comparison because it gave the highest mean silhouette (0.558 versus 0.538 for K = 3 and 0.473 for K = 5). K = 5 offers a more consistent but less clearly separated subdivision. The two log measures were highly correlated ($r=0.922$). Their first principal component, the normalized sum of the standardized measures, captured 96.1% of variance. Fitting two clusters on that component alone reproduced all 481 assignments (ARI = 1). The partition therefore summarizes scale. It cannot establish architectural classes.

| Characteristic | Smaller scale | Larger scale |
| --- | ---: | ---: |
| Number of models | 124 | 357 |
| Median release year | 2011 | 2022 |
| Median parameters | 2.435 million | 7.762 billion |
| Median training FLOP | 3.01 × 10¹⁵ | 3.30 × 10²² |
| Median FLOP per parameter | 6.08 × 10⁸ | 5.61 × 10¹² |
| Most frequent domain | Vision (49) | Language (216) |
| Frontier labels | 40/124 | 54/357 |
| Open weights among known cases | 13/60 | 208/341 |
| Models with cost records | 6/124 | 151/357 |

The smaller group was older and most often involved vision tasks. The larger group was dominated by language models and had much higher median compute per parameter, calculated from individual ratios. Absolute scale and historical frontier status differ. The two groups contain 94 frontier labels combined, of which only 44 enter the complete-case classifier in 3(a). With only six cost records in the smaller group, a low-cost designation would be premature.

### Technical differences within the larger group

Active parameter counts were recorded for only 1 of 124 smaller models and 146 of 357 larger models. Among the latter 146, 90 reported equal active and total counts. The other 56 reported fewer active parameters, with a median active share of 5.75%. These models had a later median release year (2025 versus 2023). Activation therefore varies within the larger group, but uneven coverage precludes estimating its prevalence across groups. A blank entry may mean either missing or inapplicable.

## Sample composition and additional features

![Recent cohort and changes in membership](../../figures/q3/q3b_sensitivity.png)

**Figure B4. How often does a model switch groups?** (A) Repeating the two-group fit for 2018–2026 gives 165 smaller models (triangles) and 192 larger models (circles) on the same log scales as B3A. The diamond highlights BERT-Large. (B) Bar length is the percentage changing groups. Blue highlights the cost-subset and recent-period refits. Labels give changes divided by the number compared. Except for the two feature additions, each row compares a subset refit with the full-period assignments of those same models. Feature additions compare two fits on identical subsets. Groups are ordered by centroid compute in every fit.

Restricting the fit to 157 models with training cost records changed 82 group assignments even before cost entered the distance calculation. Adding log training cost in constant 2023 USD to these same records changed only eight assignments (ARI 0.805). The resulting lower- and higher-compute groups contained 92 and 65 models, with median estimated costs of USD 3,861 and USD 427,179, respectively. This contrast is descriptive because cost itself helped define these groups.

Although 141 records contained all four measures, the units of dataset size vary across modalities. An exploratory comparison restricted to 74 language models changed one assignment when log dataset size was added to the three-feature specification (ARI 0.946). Individual units remain unverified even within this domain, so we draw no conclusion about the independent importance of training data size.

Excluding speculative compute estimates changed 0 of 432 assignments, and excluding fine-tunes changed 2 of 420. The 357 recent releases in Figure B4A differ from the 357 models in the larger full-period group. Only 332 belonged to both. Of these 332, 140 (including BERT-Large) moved to the smaller group and 192 stayed in the larger group. All 25 models initially in the smaller group stayed there. This shift reflects a change in the comparison population, even though each model’s scale stayed fixed.
