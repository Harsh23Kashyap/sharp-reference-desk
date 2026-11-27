"""Check that browser artifacts replay the measured outputs."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
r = json.loads((ROOT / "results/study.json").read_text())
w = json.loads((ROOT / "website/data.json").read_text())
assert w["protocol_sha256"] == r["protocol_sha256"]
assert (
    w["summaries"] == r["summaries"]
    and w["differences"] == r["paired_error_differences"]
)
assert w["semantics"] == r["semantics"]
for c, original in zip(w["cases"], r["cases"], strict=True):
    assert c["id"] == original["id"] and c["exact"] == original["exact"]
    assert (
        c["values"] == original["coalition_values"]
        and c["references"] == original["references"]
    )
    source = next(v for v in r["universe"] if v["id"] == c["id"])
    for key in source:
        assert c[key] == source[key]
    for method in ["native", "shared"]:
        for budget in [512, 1024, 2048]:
            rows = sorted(
                [
                    v
                    for v in r["runs"]
                    if v["id"] == c["id"]
                    and v["method"] == method
                    and v["budget"] == budget
                ],
                key=lambda v: v["seed"],
            )
            assert len(rows) == 20
            for displayed, actual in zip(
                c["runs"][method][str(budget)], rows, strict=True
            ):
                assert displayed == {
                    "phi": actual["phi"],
                    "l2": actual["l2"],
                    "seconds": actual["seconds"],
                    "gap": actual["efficiency_residual"],
                }
print("Browser data agrees with all48 exact and5760 measured sampled explanations")
