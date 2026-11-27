"""Measure rank-attribution sampling against an exact four-feature reference."""

import base64
import csv
import hashlib
import json
import math
import platform
import struct
import sys
import time
import zlib
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM = ROOT / (ROOT / "analysis/upstream-path.txt").read_text().strip()
sys.path.insert(0, str(UPSTREAM))
from sharp import ShaRP  # noqa: E402
from sharp.qoi import RankQoI  # noqa: E402

FEATURES = ["AI", "Systems", "Theory", "Interdisciplinary"]
WEIGHTS = np.array([5, 12, 3, 7])
MULTIPLIERS = np.array([71.4, 12.6, 21.1, 13.8])


def score(x):
    return np.clip(
        (np.asarray(x, dtype=float) * MULTIPLIERS) ** WEIGHTS + 1, 1, np.inf
    ).prod(axis=1) ** (1 / 27)


def pack_indices(draws):
    flat = [int(i) for draw in draws for i in draw]
    return base64.b64encode(
        zlib.compress(struct.pack(f"<{len(flat)}H", *flat))
    ).decode()


class Counter:
    def __init__(self):
        self.rows = 0
        self.batches = 0

    def __call__(self, x):
        self.rows += len(x)
        self.batches += 1
        return score(x)


class RecordedRandom:
    def __init__(self, seed):
        self.rng = np.random.RandomState(seed)
        self.draws = []

    def choice(self, *args, **kwargs):
        indices = self.rng.choice(*args, **kwargs)
        self.draws.append(indices.tolist())
        return indices


def native(x, background, universe, sample_size, seed, cache=False):
    counter = Counter()
    qoi = RankQoI(target_function=counter, X=universe.copy(), cache=cache)
    estimator = ShaRP(
        qoi=qoi,
        sample_size=sample_size,
        replace=False,
        random_state=seed,
        n_jobs=1,
        cache=cache,
    )
    estimator.fit(background)
    qoi.rank(x[None, :])  # Isolate setup from the attribution call.
    setup_rows, setup_batches = counter.rows, counter.batches
    counter.rows = counter.batches = 0
    recorder = RecordedRandom(seed)
    estimator._rng = recorder
    start = time.perf_counter()
    phi = np.asarray(estimator.individual(x, X=background), dtype=float)
    elapsed = time.perf_counter() - start
    result = {
        "phi": phi.tolist(),
        "seconds": elapsed,
        "scorer_rows": counter.rows,
        "scorer_batches": counter.batches,
        "setup_rows": setup_rows,
        "setup_batches": setup_batches,
        "draws": pack_indices(recorder.draws),
    }
    return result


def rank_table(x, background, sorted_scores):
    values = []
    for mask in range(16):
        rows = np.repeat(x[None, :], len(background), axis=0)
        for j in range(4):
            if mask & (1 << j):
                rows[:, j] = background[:, j]
        values.append(
            len(sorted_scores)
            - np.searchsorted(sorted_scores, score(rows), side="left")
        )
    return np.asarray(values, dtype=int)


def shapley(values):
    phi = np.zeros(4)
    for j in range(4):
        for mask in range(16):
            if not mask & (1 << j):
                phi[j] += (values[mask | (1 << j)] - values[mask]) / (
                    4 * math.comb(3, mask.bit_count())
                )
    return phi


def shared(x, background, sorted_scores, k, seed):
    start = time.perf_counter()
    indices = np.random.RandomState(seed).choice(len(background), k, replace=False)
    table = rank_table(x, background[indices], sorted_scores)
    values = table.mean(axis=1)
    phi = shapley(values)
    return {
        "phi": phi.tolist(),
        "seconds": time.perf_counter() - start,
        "scorer_rows": 16 * k,
        "scorer_batches": 16,
        "setup_rows": 0,
        "setup_batches": 0,
        "draws": pack_indices([indices]),
        "coalition_values": values.tolist(),
    }


def feature_order(phi):
    # The protocol's 1e-9 tie rule is explicit, including rounded near ties.
    return sorted(range(4), key=lambda j: (-round(abs(phi[j]), 9), j))


def metrics(phi, oracle, efficiency_target):
    left, right = feature_order(phi), feature_order(oracle)
    a, b = set(left[:2]), set(right[:2])
    return {
        "l2": float(np.linalg.norm(np.asarray(phi) - oracle)),
        "top1": int(left[0] == right[0]),
        "top2_jaccard": len(a & b) / len(a | b),
        "efficiency_residual": abs(sum(phi) - efficiency_target),
    }


def bootstrap_difference(matrix):
    rng = np.random.RandomState(20261128)
    boot = [
        matrix[
            np.ix_(rng.choice(48, 48, replace=True), rng.choice(20, 20, replace=True))
        ].mean()
        for _ in range(4000)
    ]
    return {
        "mean": float(matrix.mean()),
        "lower": float(np.quantile(boot, 0.025)),
        "upper": float(np.quantile(boot, 0.975)),
        "replicates": 4000,
        "unit": "two-axis empirical resampling of fixed cases and seeds",
    }


def main():
    frozen = json.loads((ROOT / "analysis/reading-and-freeze.json").read_text())
    assert (
        hashlib.sha256((ROOT / "PROTOCOL.md").read_bytes()).hexdigest()
        == frozen["protocol_sha256"]
    )
    data_file = ROOT / "data/csrankings_raw.csv"
    assert (
        hashlib.md5(data_file.read_bytes()).hexdigest()
        == "30396f4608afdd6f568e94d584e53308"
    )
    raw = list(csv.DictReader(data_file.open()))
    counts = np.array([[float(row["Count " + f]) for f in FEATURES] for row in raw])
    assert (
        counts.shape == (189, 4) and np.isfinite(counts).all() and (counts >= 0).all()
    )
    x = counts / counts.max(axis=0)
    scores = score(x)
    ordering = np.argsort(-scores, kind="stable")
    selected = ordering[np.rint(np.linspace(0, 188, 48)).astype(int)]
    sorted_scores = np.sort(scores)
    ranks = len(x) - np.searchsorted(sorted_scores, scores, side="left")
    upper = set(ordering[:95].tolist())
    output = {
        "protocol_sha256": frozen["protocol_sha256"],
        "upstream_revision": "6543226b7c4952aab61a15a977964344cabbf929",
        "historical_period": "2013–2023",
        "features": FEATURES,
        "feature_maxima": counts.max(axis=0).tolist(),
        "universe": [
            {
                "id": i,
                "institution": row["Institution"],
                "features": counts[i].tolist(),
                "score": float(scores[i]),
                "rank": int(ranks[i]),
            }
            for i, row in enumerate(raw)
        ],
        "focal_ids": selected.tolist(),
        "seeds": list(range(20)),
        "cases": [],
        "runs": [],
        "cache_diagnostic": [],
        "environment": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "system": platform.platform(),
            "device": "CPU",
            "n_jobs": 1,
        },
        "started_at_unix": time.time(),
    }
    all_start = time.perf_counter()
    for ci, idx in enumerate(selected):
        bg_ids = [i for i in range(189) if i != idx]
        background = x[bg_ids]
        table = rank_table(x[idx], background, sorted_scores)
        values = table.mean(axis=1)
        exact = shapley(values)
        check = native(x[idx], background, x, None, 0)
        assert np.allclose(check["phi"], exact, atol=1e-10), (idx, check["phi"], exact)
        case = {
            "id": int(idx),
            "background_ids": bg_ids,
            "coalition_ranks": table.tolist(),
            "exact": exact.tolist(),
            "coalition_values": values.tolist(),
            "native_exact": check,
            "efficiency_target": float(values[15] - values[0]),
            "references": {},
        }
        for key, ids in [
            ("upper", [i for i in bg_ids if i in upper]),
            ("lower", [i for i in bg_ids if i not in upper]),
        ]:
            ref_table = rank_table(x[idx], x[ids], sorted_scores)
            ref_values = ref_table.mean(axis=1)
            case["references"][key] = {
                "ids": ids,
                "phi": shapley(ref_values).tolist(),
                "coalition_values": ref_values.tolist(),
            }
        output["cases"].append(case)
        for m, k in [(8, 32), (16, 64), (32, 128)]:
            for seed in range(20):
                for method, result in [
                    ("native", native(x[idx], background, x, m, seed)),
                    ("shared", shared(x[idx], background, sorted_scores, k, seed)),
                ]:
                    output["runs"].append(
                        {
                            "id": int(idx),
                            "method": method,
                            "seed": seed,
                            "sample_size": m if method == "native" else k,
                            "budget": 64 * m,
                            **result,
                            **metrics(result["phi"], exact, case["efficiency_target"]),
                        }
                    )
        if ci in np.rint(np.linspace(0, 47, 8)).astype(int):
            for seed in range(3):
                result = native(x[idx], background, x, 16, seed, cache=True)
                uncached = next(
                    r
                    for r in output["runs"]
                    if r["id"] == idx
                    and r["method"] == "native"
                    and r["seed"] == seed
                    and r["budget"] == 1024
                )
                assert np.allclose(result["phi"], uncached["phi"], atol=1e-10)
                output["cache_diagnostic"].append(
                    {"id": int(idx), "seed": seed, **result}
                )
        print(
            f"case {ci + 1}/48 native parity and 120 sampled outputs saved", flush=True
        )
    output["elapsed_seconds"] = time.perf_counter() - all_start
    output["summaries"] = []
    for budget in [512, 1024, 2048]:
        for method in ["native", "shared"]:
            rs = [
                r
                for r in output["runs"]
                if r["budget"] == budget and r["method"] == method
            ]
            output["summaries"].append(
                {
                    "budget": budget,
                    "method": method,
                    "n": len(rs),
                    **{
                        k: float(np.mean([r[k] for r in rs]))
                        for k in [
                            "l2",
                            "top1",
                            "top2_jaccard",
                            "efficiency_residual",
                            "seconds",
                            "scorer_rows",
                        ]
                    },
                }
            )
    differences = []
    for budget in [512, 1024, 2048]:
        matrix = np.empty((48, 20))
        for ci, idx in enumerate(selected):
            for seed in range(20):
                rows = {
                    r["method"]: r
                    for r in output["runs"]
                    if r["id"] == idx and r["seed"] == seed and r["budget"] == budget
                }
                matrix[ci, seed] = rows["shared"]["l2"] - rows["native"]["l2"]
        differences.append({"budget": budget, **bootstrap_difference(matrix)})
    output["paired_error_differences"] = differences
    output["semantics"] = {
        "existing_score_ties": int(len(scores) - len(set(scores.tolist()))),
        "above_all_cached_rank": 0,
        "above_all_insertion_rank": 1,
        "reference_top1_changes": {
            ref: sum(
                feature_order(c["exact"])[0]
                != feature_order(c["references"][ref]["phi"])[0]
                for c in output["cases"]
            )
            for ref in ["upper", "lower"]
        },
        "exact_absolute_feature_ties": sum(
            abs(
                sorted(abs(v) for v in c["exact"])[-1]
                - sorted(abs(v) for v in c["exact"])[-2]
            )
            <= 1e-9
            for c in output["cases"]
        ),
    }
    output["completed_at_unix"] = time.time()
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "results/study.json").write_text(
        json.dumps(output, separators=(",", ":")) + "\n"
    )
    print(
        json.dumps(
            {
                "elapsed": output["elapsed_seconds"],
                "summary": output["summaries"],
                "paired": differences,
                "semantics": output["semantics"],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
