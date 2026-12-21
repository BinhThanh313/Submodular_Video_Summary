"""Trích đặc trưng học sâu (CLIP, SigLIP), ghép lấy mẫu theo batch và cache trên đĩa."""

from vidsum.features.base import FeatureExtractor, FrameFeaturizer
from vidsum.features.cache import DEFAULT_CACHE_DIR, CachedFeaturizer
from vidsum.features.clip import ClipExtractor
from vidsum.features.factory import SUPPORTED_EXTRACTORS, build_extractor
from vidsum.features.featurizer import DEFAULT_BATCH_SIZE, ExtractorFeaturizer
from vidsum.features.siglip import SiglipExtractor

__all__ = [
    "DEFAULT_BATCH_SIZE",
    "DEFAULT_CACHE_DIR",
    "SUPPORTED_EXTRACTORS",
    "CachedFeaturizer",
    "ClipExtractor",
    "ExtractorFeaturizer",
    "FeatureExtractor",
    "FrameFeaturizer",
    "SiglipExtractor",
    "build_extractor",
]
