# International identification attempt V3 — decision checkpoint
29 December 2026. No manuscript update. Purpose: determine whether a closer cross-product and cross-country comparison strengthens the causal case, or whether the paper should remain a quantitatively rigorous descriptive study.

## New primary observations and provenance
Manually transcribed published USDA Foreign Agricultural Service (GAIN) Russian apple and grape import matrices, based on Global Trade Atlas, MY 2008/09–2015/16. Sources and table numbers in inputs/sources.csv, numeric entries in inputs/russian_fruit_trade_matrices.csv. Apple MY starts July, grape June (2011 report commodity tables); label each by starting year, so these are analogous but not identical annual periods. No invented data; blank denotes not separately extracted/listed, not a zero. Apple figures already available for MY2012–15 in V3 working-paper archive are checked against the overlapping entries. This is a distinct Russia-reported source from the Moldova NBS export panel, but not original customs microdata. World totals and unlisted buckets transcribed as published; do not recalculate from selected partners. User should check table transcriptions against originals before publication.

New balanced restricted panel: Moldova, China and Chile, apples and grapes, eight marketing years, 48 positive observations; 36 observations in six broadly pre-restriction marketing years. Countries chosen because both products are separately reported in each historical and later table, and no direct restriction on fresh apples identified for them in the 2014 ban source (not certified unaffected). Serbia/Azerbaijan incomplete for these products and not used as controls. Grapes are a closer perishable comparator than bakery/beverages; July 2014 fruit ban reports list apples/pears/stone fruit but not grapes (RAPSI and German Economic Team lists). Conflicting secondary account includes grapes; grapes not in Decree 736 appendix list reviewed, but precise legal exemption and actual applicable regimes not fully verified; new EU quotas and substitution may affect grapes. Do not assert clean untreated status.

Policy sources:
- USDA FAS 2014/11/4 https://fas.usda.gov/data/gain/2014/11/russia-fresh-deciduous-fruit-annual — broad August 2014 sanctions affecting multiple apple suppliers; ruble and demand shocks.
- July category list https://editor1.rapsinews.ru/news/20140718/271751399.html and https://get-moldau.de/download/policybriefings/2014/PB_11_2014_en.pdf
- conflicting account https://agenceurope.eu/en/bulletin/article/11125/25/russia-bans-import-of-fruit-from-moldova
- Decree 736 appendix https://issa.ru/netcat_files/429/332/h_b9d42e21d57e6d60984c6c4c7d6483e4 (full legal status still needs verification).

## Comparative design
On Russia-reported imports, estimate Moldova × apple × marketing-year interactions, with exporter-product, exporter-year, product-year fixed effects. Base 2013; each pairwise fixed effect controls one class of confounding (permanent bilateral product differences, exporter-year common factors, product-year common Russian demand). This cannot control exporter-product-year-specific supply/demand/policy or spillovers. It is relative to the apple/grape mix; not a total absolute apple export effect.

The log estimator is a simple interpretable triple difference: log apple/grape ratio for Moldova minus the equal-weight mean of the same log ratios for China and Chile, relative to MY2013/14. Show each donor separately. Fit fixed-effect PPML to tonnes (rescaled to thousands for numerical stability; estimates identical to unscaled objective), no pseudo-counts. Code uses full-rank design and Newton iteration verified by score tolerance; 41 coefficients, seven residual degrees of freedom for only 48 observations; not a credible basis for asymptotic significance claims. No p-values or confidence intervals. All three-way interactions and pre-period changes reported. Constant and linear relative-ratio predictions trained on 2008–11 and tested on 2012–13; refit 2008–13 and predict 2014–15. This is a retrospective diagnostic, not a preregistered design.

## New findings
| Comparison | MY2014/15 change in relative ratio | MY2015/16 change vs base |
|---|---:|---:|
| China | -88.5% | -65.3% |
| Chile | -94.3% | -77.1% |
| Equal-weight log fixed effects | -91.9% | -71.8% |
| PPML pairwise FE | -92.3% | -72.6% |

Moldovan direct apple imports: 165,157 -> 21,201 tonnes (-87.2%); grapes: 23,504 -> 30,093 tonnes (+28.0%). The comparative log estimate is a ratio-of-ratios, NOT the percent causal decrease in apple shipments. Both donor-specific onset breaks exceed every earlier same-horizon change in log ratio. Equal-weight 2014/15 log difference -2.517 vs largest absolute one-year pre-change .420. The pre deviations are not zero: 2008–12 log FE coefficients relative to 2013 range -0.366 to +0.170. Two pre holdout annual prediction errors for the equal-weight specification range +0.105 to +0.398 depending on model/year; the 2014 observed relative gap is 2.393–2.662 log points below the post-2013 forecast. This supports an exceptional relative break, but neither historical prediction nor selected controls proves a parallel counterfactual.

## New bounding exercise: Belarus was already expanding
Reported Belarus share of Russian apple imports: 3.28% in MY2012/13; 13.76% in 2013/14; 40.20% in 2014/15; 29.93% in 2015/16.
For 2008–11, Belarus is absent from the named apple partners. Conditional on the published unlisted bucket being complete, its market share lies from zero to that bucket divided by world total. The upper limits are 10.44%, 9.75%, 12.57%, 8.32%. Therefore the 13.76% 2013/14 share exceeds even the maximum historical upper limit; cannot assume Belarus's market expansion began with Moldova's July restriction. The bound relates to Russia-reported attributed supplier share, not Moldova-origin re-exports. The subsequent 40.20% share remains exceptional; concurrent Russian sanctions on other apple suppliers provide an alternative explanation for its increase. Not a shipment-tracing study.

## Decision
PASS: closer comparator diagnostic, independent Russian-side evidence, robust large timing break across donor and functional form, pre-placebo magnitudes and historical holdouts. 
FAIL TO CERTIFY CAUSAL: only one destination, three exporter clusters, six imperfect pre observations and two post years, incompatible marketing-year start months, possible endogenous targeting, general-equilibrium changes in supplier access, grape substitution and other crop or country-specific shocks, and phased reopening. Complete monthly multi-destination HS6 data still not acquired. The conditional parallel-trends assumption is not established. The results do not estimate end-market demand or the extent of re-exports. 
Recommend a research paper focused on *measurement of regional diversification and its persistence*, with strong comparative timing evidence and mechanism caveats. Retain the international DDD as supporting evidence, not as the centerpiece of a causal claim. If a faculty advisor wants causal effects, collect multi-exporter, multi-destination monthly data and exact legal coverage as in V2 acquisition plan; otherwise proceed with descriptive empirical strategy.
 
## Research evaluation comparison
Yale's 2025 prize announcement describes Laun Prize winner Maya Aidlin-Perlman's predictive logistic regressions for program access, and recommends later causal evaluation. Yale also awarded the 2018 Applebaum Award to Santiago Botto Tornielli's work on measuring divergence from optimal currency area requirements. This demonstrates recognized examples of measuring/predicting economic outcomes rather than requiring an identified causal effect in every undergraduate project. The short university summaries do not establish that either thesis tried and failed causal identification, and there is no claim this Moldova study is equivalent in quality.
https://economics.yale.edu/news/250523/celebrating-2025-undergraduate-senior-prize-winners-and-nominees
https://economics.yale.edu/news/180517/botto-torniellis-essay-top-applebaum-award

## Run
python analyze.py (pandas and numpy). Outputs retain underlying reported data and model results. The code asserts complete observed core data, matches archived apple observations, checks rank, validates first-order PPML convergence, and independently checks log FE against explicit DDD. No network or unreported-value imputation in estimators.
