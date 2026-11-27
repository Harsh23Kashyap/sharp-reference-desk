"""Export small browser data and a factual results note from the saved run."""

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
r = json.loads((ROOT / "results/study.json").read_text())
u = {row["id"]: row for row in r["universe"]}
web = {
    "features": r["features"],
    "summaries": r["summaries"],
    "differences": r["paired_error_differences"],
    "semantics": r["semantics"],
    "cases": [],
    "protocol_sha256": r["protocol_sha256"],
}
for c in r["cases"]:
    case = {
        **u[c["id"]],
        "exact": c["exact"],
        "values": c["coalition_values"],
        "references": c["references"],
        "runs": {},
    }
    for method in ["native", "shared"]:
        case["runs"][method] = {}
        for budget in [512, 1024, 2048]:
            runs = sorted(
                [
                    v
                    for v in r["runs"]
                    if v["id"] == c["id"]
                    and v["method"] == method
                    and v["budget"] == budget
                ],
                key=lambda v: v["seed"],
            )
            case["runs"][method][str(budget)] = [
                {
                    "phi": v["phi"],
                    "l2": v["l2"],
                    "seconds": v["seconds"],
                    "gap": v["efficiency_residual"],
                }
                for v in runs
            ]
    web["cases"].append(case)
(ROOT / "website/data.json").write_text(json.dumps(web, separators=(",", ":")) + "\n")
with (ROOT / "results/summary.csv").open("w") as f:
    w = csv.DictWriter(f, fieldnames=list(r["summaries"][0]))
    w.writeheader()
    w.writerows(r["summaries"])
main = {v["method"]: v for v in r["summaries"] if v["budget"] == 1024}
d = r["paired_error_differences"][1]
cache = r["cache_diagnostic"]
findings = f"""# Ranking explanations: what changed when the background changed

The primary comparison is inconclusive. Reusing a shared background and a table of coalition values reduced average attribution error from {main["native"]["l2"]:.3f} to {main["shared"]["l2"]:.3f} rank units at 1,024 requested hybrid rows. The paired difference was {d["mean"]:+.3f}, with a two-axis empirical 95% interval [{d["lower"]:+.3f}, {d["upper"]:+.3f}] that includes zero.

The application demonstrates a second, distinct finding: an exact explanation's largest absolute feature changed for 18 of 48 departments when the reference was the upper half of the score distribution, and for 16 of 48 when it was the lower half. Those are different explanatory questions under the same fixed ranking universe. They are not errors, a causal result, or a fairness certification.

## Executed evidence

- Author-released historical CSRankings data: 189 departments, four normalized publication-count features, published example scorer; 2013–2023 snapshot, not current institutional merit.
- 48 focal departments selected at evenly spaced positions in that scorer's ranking, before evaluation. All 16 coalitions were evaluated against all 188 other departments for each focal case.
- Actual ShaRP individual API at the pinned upstream revision. All 48 full-background native explanations matched our independently enumerated oracle within 1e-10.
- 5,760 saved sampled explanations: 48 cases × 20 seeds × three requested-row budgets × two methods. No training, label selection, paid API, or user study.
- Independent validator recomputed all 144,384 exact hybrid rank cells from licensed feature inputs with zero integer-rank differences; used permutation averaging for Shapley values, then checked every sampled output from saved background draws, every summary and bootstrap endpoint, and 24 default-cache comparisons.
- Attribution-evaluation stage: {r["elapsed_seconds"]:.2f}s CPU on the recorded Mac environment. This stage includes exact checks and cache diagnostics. Aggregation, bootstrap and independent validation ran separately; this is not a throughput benchmark.

## All frozen budgets

| Requested hybrid rows | Native mean L2 | Shared mean L2 | Shared minus native | Empirical 95% interval |
|---|---:|---:|---:|---|
"""
for budget, diff in zip([512, 1024, 2048], r["paired_error_differences"]):
    s = {v["method"]: v for v in r["summaries"] if v["budget"] == budget}
    findings += f"| {budget:,} | {s['native']['l2']:.3f} | {s['shared']['l2']:.3f} | {diff['mean']:+.3f} | [{diff['lower']:+.3f}, {diff['upper']:+.3f}] |\n"
findings += f"""
The 2,048-row secondary comparison is favorable within this study; it does not replace the prespecified 1,024-row primary result. Shared background sizes were 32/64/128, compared with native per-marginal sizes 8/16/32. More distinct reference rows and common-draw/coalition reuse change together. This experiment does not isolate their effects or establish a general improvement.

At the primary budget, leading-feature agreement with the exact oracle was {main["native"]["top1"]:.1%} for native and {main["shared"]["top1"]:.1%} for shared, pooled over 960 case–seed outputs per method. Top-two Jaccard was {main["native"]["top2_jaccard"]:.3f} and {main["shared"]["top2_jaccard"]:.3f}. At 512 rows, the shared estimator's full-reference reconstruction gap was worse (9.486 versus 5.163), despite a slightly lower mean L2 point estimate. Internal efficiency for a sampled shared table is distinct from accuracy against the full-reference endpoint.

## Cost and semantic boundaries

The primary comparison disables score memoization to measure requested hybrid rows. The released default enables a Manager-backed cache; in 24 prespecified diagnostic calls it evaluated a mean {sum(v["scorer_rows"] for v in cache) / len(cache):.2f} scorer rows instead of 1,024 requests, with numerically identical attributions. Native cache-off, native cache-on and the vectorized table implementation have different overheads. No default-runtime or model-call speedup is claimed.

The released cached rank path counts existing scores greater than or equal to a hybrid score. The alternate insertion path uses 1 plus strictly greater scores. The dataset has eight repeated-score entries beyond distinct scores; a synthetic tied-score witness gives ranks 3 versus 2, and an above-all witness gives 0 versus 1. These distinctions are preserved, tested and exposed, rather than silently repaired. The paper's insertion algorithm and the preserved released API are not claimed to be identical in every boundary case.

## Interpretation and next work

The useful extension is an inspectable reference-population audit: the reader can change the comparison group, see the exact attribution and feature order, then inspect repeated sampled outputs separately. It replays measured artifacts; it does not run inference in the browser or certify explanations.

A stronger next experiment would hold both the unique hybrid-query budget and reference-row coverage fixed, compare shared versus independent draws under the same memoization policy, and test additional released ranking scorers and datasets. A user study would be needed to show whether the report improves human judgments. The observed seed ranges are descriptive, not calibrated confidence bands.

The frozen protocol and source/reading ledger precede evaluation. Codex assisted with implementation, validation and presentation. No outreach email was sent as part of this study.
"""
(ROOT / "FINDINGS.md").write_text(findings)
