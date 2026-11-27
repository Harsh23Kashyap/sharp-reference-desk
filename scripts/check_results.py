"""Recompute saved explanations without importing the study or ShaRP."""

import base64
import bisect
import csv
import hashlib
import itertools
import json
import math
import struct
import zlib
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def unpack(value):
    raw = zlib.decompress(base64.b64decode(value))
    return list(struct.unpack(f"<{len(raw) // 2}H", raw))


def permuted_shapley(values):
    out = [0.0] * 4
    for order in itertools.permutations(range(4)):
        mask = 0
        for j in order:
            nxt = mask | (1 << j)
            out[j] += (values[nxt] - values[mask]) / 24
            mask = nxt
    return out


def order(values):
    return sorted(range(4), key=lambda j: (-round(abs(values[j]), 9), j))


def check():
    result = json.loads((ROOT / "results/study.json").read_text())
    protocol_hash = hashlib.sha256((ROOT / "PROTOCOL.md").read_bytes()).hexdigest()
    assert result["protocol_sha256"] == protocol_hash
    raw = list(csv.DictReader((ROOT / "data/csrankings_raw.csv").open()))
    assert (
        hashlib.md5((ROOT / "data/csrankings_raw.csv").read_bytes()).hexdigest()
        == "30396f4608afdd6f568e94d584e53308"
    )
    columns = ["Count AI", "Count Systems", "Count Theory", "Count Interdisciplinary"]
    maxima = [max(float(r[c]) for r in raw) for c in columns]
    x = [[float(r[c]) / maximum for c, maximum in zip(columns, maxima)] for r in raw]

    def score(row):
        return math.prod(
            max((v * multiplier) ** weight + 1, 1)
            for v, multiplier, weight in zip(
                row, [71.4, 12.6, 21.1, 13.8], [5, 12, 3, 7]
            )
        ) ** (1 / 27)

    scores = [score(row) for row in x]
    sorted_scores = sorted(scores)
    assert [u["institution"] for u in result["universe"]] == [
        r["Institution"] for r in raw
    ]
    for i, u in enumerate(result["universe"]):
        assert np.isclose(u["score"], scores[i], rtol=1e-12)
        assert u["rank"] == sum(s >= scores[i] for s in scores)
        assert u["features"] == [float(raw[i][c]) for c in columns]
    sorted_ids = sorted(range(189), key=lambda i: (-scores[i], i))
    assert result["focal_ids"] == [sorted_ids[round(i * 188 / 47)] for i in range(48)]
    tables, exacts, efficiencies = {}, {}, {}
    maximum_rank_discrepancy = 0
    for c in result["cases"]:
        idx = c["id"]
        assert c["background_ids"] == [i for i in range(189) if i != idx]
        table = []
        for mask in range(16):
            ranks = []
            for bi in c["background_ids"]:
                hybrid = [x[bi][j] if mask & (1 << j) else x[idx][j] for j in range(4)]
                ranks.append(189 - bisect.bisect_left(sorted_scores, score(hybrid)))
            table.append(ranks)
        # Float arithmetic can move exact equalities at the 1e-14 score scale.
        # Compare every integer rank, not only final attribution vectors.
        discrep = np.abs(np.asarray(table) - np.asarray(c["coalition_ranks"]))
        maximum_rank_discrepancy = max(maximum_rank_discrepancy, int(discrep.max()))
        assert not discrep.any(), (idx, np.argwhere(discrep)[:5].tolist())
        values = [sum(r) / len(r) for r in table]
        exact = permuted_shapley(values)
        assert np.allclose(exact, c["exact"], atol=1e-10, rtol=0)
        assert np.allclose(exact, c["native_exact"]["phi"], atol=1e-10, rtol=0)
        target = values[-1] - values[0]
        assert abs(sum(exact) - target) < 1e-10
        for ref in ["upper", "lower"]:
            expected_ids = [
                i
                for i in c["background_ids"]
                if (i in set(sorted_ids[:95])) == (ref == "upper")
            ]
            assert c["references"][ref]["ids"] == expected_ids
            positions = [c["background_ids"].index(i) for i in expected_ids]
            ref_values = [
                sum(row[p] for p in positions) / len(positions) for row in table
            ]
            assert np.allclose(
                c["references"][ref]["coalition_values"], ref_values, atol=1e-10, rtol=0
            )
            assert np.allclose(
                c["references"][ref]["phi"],
                permuted_shapley(ref_values),
                atol=1e-10,
                rtol=0,
            )
        tables[idx], exacts[idx], efficiencies[idx] = table, exact, target
    seen = set()
    for r in result["runs"]:
        key = (r["id"], r["method"], r["budget"], r["seed"])
        assert key not in seen
        seen.add(key)
        table = tables[r["id"]]
        samples = unpack(r["draws"])
        n = r["sample_size"]
        if r["method"] == "native":
            assert n * 64 == r["budget"] and len(samples) == n * 32
            phi = [0.0] * 4
            offset = 0
            for j in range(4):
                others = [k for k in range(4) if k != j]
                for size in range(4):
                    for coalition in itertools.combinations(others, size):
                        draw = samples[offset : offset + n]
                        offset += n
                        assert (
                            len(set(draw)) == n and min(draw) >= 0 and max(draw) < 188
                        )
                        mask = sum(1 << k for k in coalition)
                        delta = (
                            sum(
                                table[mask | (1 << j)][i] - table[mask][i] for i in draw
                            )
                            / n
                        )
                        phi[j] += delta / (4 * math.comb(3, size))
            assert r["scorer_rows"] == r["budget"]
        else:
            assert (
                r["method"] == "shared" and n * 16 == r["budget"] and len(samples) == n
            )
            assert len(set(samples)) == n and min(samples) >= 0 and max(samples) < 188
            values = [sum(row[i] for i in samples) / n for row in table]
            phi = permuted_shapley(values)
            assert np.allclose(values, r["coalition_values"], atol=1e-10, rtol=0)
            assert abs(sum(phi) - values[-1] + values[0]) < 1e-10
        assert np.allclose(phi, r["phi"], atol=1e-10, rtol=0), key
        oracle = exacts[r["id"]]
        l2 = math.sqrt(sum((a - b) ** 2 for a, b in zip(phi, oracle)))
        a, b = set(order(phi)[:2]), set(order(oracle)[:2])
        assert abs(r["l2"] - l2) < 1e-10
        assert r["top1"] == int(order(phi)[0] == order(oracle)[0])
        assert r["top2_jaccard"] == len(a & b) / len(a | b)
        assert (
            abs(r["efficiency_residual"] - abs(sum(phi) - efficiencies[r["id"]]))
            < 1e-10
        )
        assert r["seconds"] > 0
    assert len(seen) == 48 * 20 * 3 * 2
    for r in result["cache_diagnostic"]:
        counterpart = next(
            v
            for v in result["runs"]
            if v["id"] == r["id"]
            and v["seed"] == r["seed"]
            and v["budget"] == 1024
            and v["method"] == "native"
        )
        assert r["draws"] == counterpart["draws"]
        assert np.allclose(r["phi"], counterpart["phi"], atol=1e-10, rtol=0)
        assert 0 < r["scorer_rows"] <= counterpart["scorer_rows"]
    for summary in result["summaries"]:
        rows = [
            r
            for r in result["runs"]
            if r["budget"] == summary["budget"] and r["method"] == summary["method"]
        ]
        assert summary["n"] == len(rows) == 960
        for metric in [
            "l2",
            "top1",
            "top2_jaccard",
            "efficiency_residual",
            "seconds",
            "scorer_rows",
        ]:
            assert (
                abs(summary[metric] - sum(r[metric] for r in rows) / len(rows)) < 1e-10
            )
    for diff in result["paired_error_differences"]:
        matrix = np.array(
            [
                [
                    next(
                        r["l2"]
                        for r in result["runs"]
                        if r["id"] == idx
                        and r["method"] == "shared"
                        and r["budget"] == diff["budget"]
                        and r["seed"] == seed
                    )
                    - next(
                        r["l2"]
                        for r in result["runs"]
                        if r["id"] == idx
                        and r["method"] == "native"
                        and r["budget"] == diff["budget"]
                        and r["seed"] == seed
                    )
                    for seed in range(20)
                ]
                for idx in result["focal_ids"]
            ]
        )
        assert abs(diff["mean"] - matrix.mean()) < 1e-10
        rng = np.random.RandomState(20261128)
        values = [
            matrix[
                np.ix_(
                    rng.choice(48, 48, replace=True), rng.choice(20, 20, replace=True)
                )
            ].mean()
            for _ in range(4000)
        ]
        assert abs(diff["lower"] - np.quantile(values, 0.025)) < 1e-10
        assert abs(diff["upper"] - np.quantile(values, 0.975)) < 1e-10
    for ref in ["upper", "lower"]:
        assert result["semantics"]["reference_top1_changes"][ref] == sum(
            order(c["exact"])[0] != order(c["references"][ref]["phi"])[0]
            for c in result["cases"]
        )
    report = {
        "status": "pass",
        "cases": 48,
        "sampled_outputs": len(seen),
        "cache_comparisons": len(result["cache_diagnostic"]),
        "independent_rank_cells": 48 * 16 * 188,
        "maximum_rank_cell_difference": maximum_rank_discrepancy,
        "checks": [
            "input hash and feature schema",
            "all historical institution IDs/scores/ranks",
            "every exact hybrid rank",
            "permutation-average Shapley identity",
            "every sampled attribution from saved draw indices",
            "native exact/library parity",
            "reference population membership and values",
            "all saved metrics and bootstrap endpoints",
            "cache parity",
        ],
        "study_sha256": hashlib.sha256(
            (ROOT / "results/study.json").read_bytes()
        ).hexdigest(),
    }
    (ROOT / "analysis/validation.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    check()
