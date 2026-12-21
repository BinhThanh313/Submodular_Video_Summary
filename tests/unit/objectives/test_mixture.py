from __future__ import annotations

import numpy as np
import pytest

from vidsum.objectives import FacilityLocation, Mixture, Modular

SIM = np.array([[1.0, 0.2, 0.0], [0.2, 1.0, 0.5], [0.0, 0.5, 1.0]])
SCORES = np.array([0.1, 0.9, 0.4])


def test_gain_breakdown_sums_to_total_gain() -> None:
    f = Mixture.relevance_coverage(Modular(SCORES), FacilityLocation(SIM), lam=0.3)
    state = f.add(f.initial_state(), 0)

    breakdown = f.gain_breakdown(state, 2)

    assert set(breakdown) == {"relevance", "coverage"}
    assert sum(breakdown.values()) == pytest.approx(f.gain(state, 2))
    assert breakdown["relevance"] == pytest.approx(0.3 * 0.4)


def test_rejects_empty_terms() -> None:
    with pytest.raises(ValueError, match="ít nhất một"):
        Mixture([])


def test_rejects_terms_with_different_ground_sets() -> None:
    with pytest.raises(ValueError, match="kích thước"):
        Mixture([("a", 1.0, Modular(SCORES)), ("b", 1.0, Modular(np.ones(5)))])


def test_rejects_negative_weight() -> None:
    with pytest.raises(ValueError, match="không âm"):
        Mixture([("a", -0.1, Modular(SCORES))])


@pytest.mark.parametrize("lam", [-0.01, 1.01])
def test_relevance_coverage_rejects_lambda_outside_unit_interval(lam: float) -> None:
    with pytest.raises(ValueError, match="lambda"):
        Mixture.relevance_coverage(Modular(SCORES), FacilityLocation(SIM), lam)
