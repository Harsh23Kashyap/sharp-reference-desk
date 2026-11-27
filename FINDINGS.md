# Ranking explanations: what changed when the background changed

The primary comparison is inconclusive. Reusing a shared background and a table of coalition values reduced average attribution error from 3.669 to 3.075 rank units at 1,024 requested hybrid rows. The paired difference was -0.594, with a two-axis empirical 95% interval [-1.296, +0.146] that includes zero.

The application demonstrates a second, distinct finding: an exact explanation's largest absolute feature changed for 18 of 48 departments when the reference was the upper half of the score distribution, and for 16 of 48 when it was the lower half. Those are different explanatory questions under the same fixed ranking universe. They are not errors, a causal result, or a fairness certification.

## Executed evidence

- Author-released historical CSRankings data: 189 departments, four normalized publication-count features, published example scorer; 2013–2023 snapshot, not current institutional merit.
- 48 focal departments selected at evenly spaced positions in that scorer's ranking, before evaluation. All 16 coalitions were evaluated against all 188 other departments for each focal case.
- Actual ShaRP individual API at the pinned upstream revision. All 48 full-background native explanations matched our independently enumerated oracle within 1e-10.
- 5,760 saved sampled explanations: 48 cases × 20 seeds × three requested-row budgets × two methods. No training, label selection, paid API, or user study.
- Independent validator recomputed all 144,384 exact hybrid rank cells from licensed feature inputs with zero integer-rank differences; used permutation averaging for Shapley values, then checked every sampled output from saved background draws, every summary and bootstrap endpoint, and 24 default-cache comparisons.
- Attribution-evaluation stage: 25.24s CPU on the recorded Mac environment. This stage includes exact checks and cache diagnostics. Aggregation, bootstrap and independent validation ran separately; this is not a throughput benchmark.

## All frozen budgets

| Requested hybrid rows | Native mean L2 | Shared mean L2 | Shared minus native | Empirical 95% interval |
| --------------------- | -------------: | -------------: | ------------------: | ---------------------- |
| 512                   |          6.069 |          5.720 |              -0.349 | [-1.775, +1.014]       |
| 1,024                 |          3.669 |          3.075 |              -0.594 | [-1.296, +0.146]       |
| 2,048                 |          2.463 |          0.954 |              -1.509 | [-1.840, -1.170]       |

The 2,048-row secondary comparison is favorable within this study; it does not replace the prespecified 1,024-row primary result. Shared background sizes were 32/64/128, compared with native per-marginal sizes 8/16/32. More distinct reference rows and common-draw/coalition reuse change together. This experiment does not isolate their effects or establish a general improvement.

At the primary budget, leading-feature agreement with the exact oracle was 86.9% for native and 92.3% for shared, pooled over 960 case–seed outputs per method. Top-two Jaccard was 0.877 and 0.938. At 512 rows, the shared estimator's full-reference reconstruction gap was worse (9.486 versus 5.163), despite a slightly lower mean L2 point estimate. Internal efficiency for a sampled shared table is distinct from accuracy against the full-reference endpoint.

## Cost and semantic boundaries

The primary comparison disables score memoization to measure requested hybrid rows. The released default enables a Manager-backed cache; in 24 prespecified diagnostic calls it evaluated a mean 549.25 scorer rows instead of 1,024 requests, with numerically identical attributions. Native cache-off, native cache-on and the vectorized table implementation have different overheads. No default-runtime or model-call speedup is claimed.

The released cached rank path counts existing scores greater than or equal to a hybrid score. The alternate insertion path uses 1 plus strictly greater scores. The dataset has eight repeated-score entries beyond distinct scores; a synthetic tied-score witness gives ranks 3 versus 2, and an above-all witness gives 0 versus 1. These distinctions are preserved, tested and exposed, rather than silently repaired. The paper's insertion algorithm and the preserved released API are not claimed to be identical in every boundary case.

## Interpretation and next work

The useful extension is an inspectable reference-population audit: the reader can change the comparison group, see the exact attribution and feature order, then inspect repeated sampled outputs separately. It replays measured artifacts; it does not run inference in the browser or certify explanations.

A stronger next experiment would hold both the unique hybrid-query budget and reference-row coverage fixed, compare shared versus independent draws under the same memoization policy, and test additional released ranking scorers and datasets. A user study would be needed to show whether the report improves human judgments. The observed seed ranges are descriptive, not calibrated confidence bands.

The frozen protocol and source/reading ledger precede evaluation. Codex assisted with implementation, validation and presentation. No outreach email was sent as part of this study.
