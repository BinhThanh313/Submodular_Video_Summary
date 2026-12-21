"""Hợp đồng kiểu dữ liệu dùng chung giữa US-01 (video) và US-02 (features)."""

from __future__ import annotations

import numpy as np

from vidsum.domain import Frame, SampledFrame
from vidsum.errors import VideoDecodeError, VidsumError


def test_sampled_frame_pairs_metadata_with_rgb_image() -> None:
    image = np.zeros((4, 6, 3), dtype=np.uint8)

    sampled = SampledFrame(frame=Frame(index=0, timestamp=0.0), image=image)

    assert sampled.image.shape == (4, 6, 3)
    assert sampled.frame.index == 0


def test_video_decode_error_is_domain_error() -> None:
    assert issubclass(VideoDecodeError, VidsumError)
