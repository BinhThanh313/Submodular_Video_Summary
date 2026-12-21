from __future__ import annotations

import itertools
import math

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from tests.conftest import score_vectors, similarity_matrices
from vidsum.objectives import FacilityLocation, Mixture, Modular, SetFunction
from vidsum.optimizers import Greedy, LazyGreedy

GUARANTEE = 1.0 - 1.0 / math.e


def brute_force_opt(f: SetFunction[object], k: int) -> float:
    return max(f.value(c) for c in itertools.combinations(range(f.n), min(k, f.n)))


@st.composite
def problems(draw: st.DrawFn) -> tuple[SetFunction[object], int]:
    sim = draw(similarity_matrices(max_n=8))
    n = sim.shape[0]
    lam = draw(st.floats(0.0, 1.0))
    f = Mixture.relevance_coverage(Modular(draw(score_vectors(n))), FacilityLocation(sim), lam)
    return f, draw(st.integers(0, n))


@given(problems())
@settings(max_examples=150, deadline=None)
def test_greedy_meets_approximation_guarantee(problem: tuple[SetFunction[object], int]) -> None:
    f, k = problem
    result = Greedy().maximize(f, k)
    assert result.value >= GUARANTEE * brute_force_opt(f, k) - 1e-9


@given(problems())
@settings(max_examples=150, deadline=None)
def test_lazy_greedy_matches_greedy(problem: tuple[SetFunction[object], int]) -> None:
    f, k = problem
    greedy, lazy = Greedy().maximize(f, k), LazyGreedy().maximize(f, k)
    # Có thể chọn khác nhau khi hòa, nhưng giá trị phải bằng nhau.
    assert lazy.value == pytest.approx(greedy.value, abs=1e-9)
    assert len(lazy.selected) == len(greedy.selected) == min(k, f.n)


@given(problems())
@settings(max_examples=100, deadline=None)
def test_result_value_equals_objective_value(problem: tuple[SetFunction[object], int]) -> None:
    f, k = problem
    result = LazyGreedy().maximize(f, k)
    assert result.value == pytest.approx(f.value(result.selected), abs=1e-9)


def test_lazy_greedy_saves_evaluations_on_larger_problem() -> None:
    import numpy as np

    rng = np.random.default_rng(0)
    feats = rng.normal(size=(300, 16))
    from vidsum.similarity import cosine_similarity_01

    f = FacilityLocation(cosine_similarity_01(feats))
    greedy, lazy = Greedy().maximize(f, 20), LazyGreedy().maximize(f, 20)
    assert lazy.value == pytest.approx(greedy.value, abs=1e-9)
    assert lazy.evaluations < greedy.evaluations


def test_negative_k_rejected() -> None:
    with pytest.raises(ValueError, match="k"):
        Greedy().maximize(Modular([1.0]), -1)  # type: ignore[arg-type]
