"""Kiểm tra HỢP ĐỒNG TOÁN HỌC của mọi SetFunction (xem objectives/base.py).

Mọi hàm mục tiêu mới phải được thêm vào `build_objective` bên dưới.
"""

from __future__ import annotations

from typing import Any

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from tests.conftest import score_vectors, similarity_matrices
from vidsum.objectives import FacilityLocation, Mixture, Modular, SetFunction

TOL = 1e-9
KINDS = ["facility_location", "modular", "mixture"]


@st.composite
def objective_and_sets(
    draw: st.DrawFn, kind: str
) -> tuple[SetFunction[Any], set[int], set[int], int]:
    """Sinh (f, A, B, x) với A ⊆ B ⊆ V và x ∈ V."""
    sim = draw(similarity_matrices())
    n = sim.shape[0]
    f = build_objective(kind, sim, draw(score_vectors(n)), draw(st.floats(0.0, 1.0)))
    b = draw(st.sets(st.integers(0, n - 1)))
    a = {i for i in b if draw(st.booleans())}
    x = draw(st.integers(0, n - 1))
    return f, a, b, x


def build_objective(kind: str, sim: Any, scores: Any, lam: float) -> SetFunction[Any]:
    if kind == "facility_location":
        return FacilityLocation(sim)
    if kind == "modular":
        return Modular(scores)
    if kind == "mixture":
        return Mixture.relevance_coverage(Modular(scores), FacilityLocation(sim), lam)
    raise ValueError(kind)


def state_of(f: SetFunction[Any], subset: set[int]) -> Any:
    state = f.initial_state()
    for i in sorted(subset):
        state = f.add(state, i)
    return state


@pytest.mark.parametrize("kind", KINDS)
@given(data=st.data())
@settings(max_examples=200)
def test_normalized(kind: str, data: st.DataObject) -> None:
    f, *_ = data.draw(objective_and_sets(kind))
    assert f.value(set()) == pytest.approx(0.0, abs=TOL)


@pytest.mark.parametrize("kind", KINDS)
@given(data=st.data())
@settings(max_examples=200)
def test_monotone(kind: str, data: st.DataObject) -> None:
    f, a, b, _ = data.draw(objective_and_sets(kind))
    assert f.value(a) <= f.value(b) + TOL


@pytest.mark.parametrize("kind", KINDS)
@given(data=st.data())
@settings(max_examples=200)
def test_diminishing_returns(kind: str, data: st.DataObject) -> None:
    f, a, b, x = data.draw(objective_and_sets(kind))
    if x in b:
        return
    gain_a = f.value(a | {x}) - f.value(a)
    gain_b = f.value(b | {x}) - f.value(b)
    assert gain_a >= gain_b - TOL


@pytest.mark.parametrize("kind", KINDS)
@given(data=st.data())
@settings(max_examples=200)
def test_incremental_gain_matches_value_difference(kind: str, data: st.DataObject) -> None:
    f, _, b, x = data.draw(objective_and_sets(kind))
    if x in b:
        return
    expected = f.value(b | {x}) - f.value(b)
    assert f.gain(state_of(f, b), x) == pytest.approx(expected, abs=TOL)


def test_facility_location_rejects_negative_similarity() -> None:
    with pytest.raises(ValueError, match=r"\[0, 1\]"):
        FacilityLocation([[1.0, -0.2], [-0.2, 1.0]])  # type: ignore[arg-type]


def test_modular_rejects_negative_scores() -> None:
    with pytest.raises(ValueError, match="không âm"):
        Modular([0.5, -0.1])  # type: ignore[arg-type]
