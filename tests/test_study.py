import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from study import native, rank_table, score, shapley
from check_results import permuted_shapley


def test_coalition_and_permutation_definitions_agree():
    values = np.array([int(mask.bit_count() == 2) * 11 + mask**2 for mask in range(16)])
    assert np.allclose(shapley(values), permuted_shapley(values))
    assert np.isclose(sum(shapley(values)), values[-1] - values[0])


def test_released_native_exact_matches_full_replacement_game():
    x = np.array(
        [
            [0.1, 0.4, 0.3, 0.7],
            [0.2, 0.7, 0.1, 0.9],
            [0.9, 0.1, 0.8, 0.3],
            [0.6, 0.5, 0.4, 0.2],
        ]
    )
    background = x[1:]
    oracle = shapley(rank_table(x[0], background, np.sort(score(x))).mean(axis=1))
    actual = native(x[0], background, x, None, 0)
    assert np.allclose(actual["phi"], oracle, atol=1e-10)


def test_rank_paths_keep_their_different_tie_and_boundary_semantics():
    from sharp.qoi import RankQoI

    q = RankQoI(
        target_function=lambda a: np.asarray(a, float)[:, 0],
        X=np.array([[1.0, 0, 0, 0], [1.0, 0, 0, 0], [2.0, 0, 0, 0]]),
        cache=False,
    )
    probe = np.array([[1.0, 0, 0, 0], [3.0, 0, 0, 0]])
    assert q.rank(probe).tolist() == [3, 0]
    assert q.rank(probe, X_base=q.X).tolist() == [2, 1]
