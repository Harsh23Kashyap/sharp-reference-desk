# Ranking explanations: sampling and reference populations

Status: frozen before attribution evaluation. This is a bounded engineering study of the released ShaRP implementation, not a reproduction of its full paper or its user study.

## Sources and inputs

- ShaRP paper arXiv:2401.16744v5 (30 pages, all text and appendices read) and released code DataResponsibly/ShaRP at `6543226b7c4952aab61a15a977964344cabbf929`.
- Related interpretation: Explanation Multiplicity in SHAP, arXiv:2601.12654v3 (39 pages, all text and appendices read). Its experiments are not reproduced here.
- Author-released CSRankings snapshot, DOI 10.5281/zenodo.11234896, `csrankings_raw.csv`, MD5 `30396f4608afdd6f568e94d584e53308`, 189 departments, historical 2013–2023 data, CC BY 4.0. No ACS download, training or personal attributes.
- Four publication-count features in source order: AI, Systems, Theory, Interdisciplinary. Divide each by its maximum over the fixed 189-row universe. Preserve the published example scorer: `prod(clip((x * [71.4,12.6,21.1,13.8]) ** [5,12,3,7] + 1, 1, inf)) ** (1/27)`.

## Estimand and semantic boundary

The ranking universe is always all 189 departments. The reference population excludes the focal department, following the paper's background convention. Use the released cached RankQoI rule `N - searchsorted(sorted_scores, score, side='left')`, including its tie and out-of-range semantics. This counts existing scores greater than or equal to a hybrid score, can return zero for an above-all hybrid, and differs from the alternate `1 + # strictly greater` insertion path. Preserve that distinction and save witnesses; do not silently change the baseline. It is not a causal intervention, current institutional ranking, measure of institutional merit, or fairness certificate.

A coalition mask denotes features replaced jointly from one background row. Its value is mean rank of the resulting hybrids. Attribution is the weighted difference `v(S ∪ {i}) - v(S)` over every coalition excluding i. A positive value supports the focal department's better position relative to that background. The sum should equal mean background rank minus focal rank for exact, internally consistent coalition values.

## Frozen focal cases and methods

Select 48 focal departments at rounded evenly spaced indices from 0 through 188 of the released scorer's descending ranking (stable source-order tie break). This is broad coverage of one historical universe, not a random population sample or a held-out prediction benchmark. No method or budget is selected on the resulting metrics.

1. Exact oracle: enumerate all 16 replacement coalitions against every eligible background row; compute all four Shapley values. Compare every focal oracle to the actual released ShaRP `individual` API with `sample_size=None`, `replace=False`, `n_jobs=1`, explicit fixed-universe RankQoI and excluded-focal reference rows.
2. Native sampled ShaRP: the actual released API, all feature coalitions, independent background draw per feature/coalition, sample sizes 8, 16, 32 without replacement. Twenty frozen random states 0–19 for each focal case.
3. Shared-background coalition table: one uniformly sampled background set is reused for all 16 coalition values. Sample sizes 32, 64, 128 without replacement; same 20 seed labels. This is a modest implementation experiment with common draws and coalition reuse, not a new Shapley method. It also allocates more distinct background rows at an equal requested-hybrid-row budget, so shared draws and allocation are not isolated.
4. Equal requested-row comparisons: native 8/16/32 requests 64m = 512/1024/2048 hybrid rows; shared 32/64/128 requests 16K = 512/1024/2048. Primary contrast is 1024. Setup/universe scores are counted separately. Primary native uses `cache=False` to expose requested-row work. The default `cache=True` memoizes repeated hybrid scores, so equal requested rows are not equal unique model calls or default runtime. A prespecified cost diagnostic reruns 8 evenly spaced focal cases, seeds 0,1,2, at native m=16 with cache=True; check numerical equality and count actual scorer rows, setup, wall time. Do not claim a general speedup from cache-off timings.
5. Reference sensitivity: exact explanations for the same 48 focal cases under all other departments, upper-half scorer departments, and lower-half scorer departments, excluding the focal row in each. The universe stays fixed. These are different explanatory questions, not errors relative to a single true attribution vector. No reference is chosen to flatter an institution.

## Metrics and uncertainty

Primary: mean Euclidean attribution error in rank units against the exact same-reference oracle at budget 1024. Report shared minus native paired error and a two-axis empirical bootstrap interval: independently resample 48 cases and 20 seed indices with replacement, average the selected matrix, 4000 replicates, seed 20261128. This describes variability over these cases/runs, not a confidence statement about universities or future deployments. Report all three budgets regardless of sign.

Secondary: largest-absolute-feature agreement with the oracle, top-two absolute-feature Jaccard similarity, absolute reconstruction gap to the exact full-reference efficiency target, wall time, requested and actual scorer rows. For deterministic near-tie handling, round absolute magnitudes to 9 decimal places, then use lower-feature-index tie break, with tie counts disclosed. Also show per-case repeated-seed feature ranges and top-feature frequencies; those are empirical ranges, not certified confidence bands.

Reference sensitivity: per-case exact top-feature changes, signed attribution changes and pairwise L2 distances between reference questions. Keep separate from Monte Carlo sampling error.

## Integrity, limits and publication

Save all per-case exact coalition rank tables, sampled background indices, real native/shared attributions, timings, scorer counts, environment versions, hashes and reference IDs. Independently recompute rank values from licensed input features, Shapley weights via permutation averaging, all saved sampled outputs from their draws, and all summary metrics. Test tie/out-of-range semantics, full-background equality and efficiency before reporting a result.

No label tuning, model training, paid services, synthetic outcomes, user study, causal/fairness claim or outreach sending. Negative findings remain visible. The website replays measured artifacts and offers a reference-population audit; browser controls do not run new ShaRP inference. Public artifacts must carry the historical-data and attribution boundaries.

Pre-evaluation clarification: the saved field `efficiency_residual` measures absolute reconstruction gap versus the full-reference target. A shared sampled table is exactly efficient for its own sampled-reference endpoint, which can differ from that full-reference target. This is not a claim that sampling with shared backgrounds eliminates estimation error. Near ties use rounding to 9 decimal places as specified above.
