from __future__ import annotations

import numpy as np
from hypothesis import strategies as st
from hypothesis.extra.numpy import arrays

from vidsum.domain import FloatArray


@st.composite
def similarity_matrices(draw: st.DrawFn, max_n: int = 7) -> FloatArray:
    """Ma trận tương đồng đối xứng trong [0, 1], đường chéo = 1 (như cosine đã cắt)."""
    n = draw(st.integers(min_value=1, max_value=max_n))
    raw = draw(arrays(np.float64, (n, n), elements=st.floats(0.0, 1.0)))
    sim = (raw + raw.T) / 2.0
    np.fill_diagonal(sim, 1.0)
    return sim


@st.composite
def score_vectors(draw: st.DrawFn, n: int) -> FloatArray:
    return draw(arrays(np.float64, (n,), elements=st.floats(0.0, 1.0)))
