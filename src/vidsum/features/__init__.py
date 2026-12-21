"""Trích đặc trưng học sâu.

TODO (ngày 2):
- clip.py, siglip.py : cài FeatureExtractor bằng open_clip (extra `features`).
- factory.py         : Factory tạo extractor theo configs/*.yaml.
- cache.py           : Decorator CachedExtractor lưu đặc trưng vào data/cache/.
"""

from vidsum.features.base import FeatureExtractor, FrameFeaturizer

__all__ = ["FeatureExtractor", "FrameFeaturizer"]
