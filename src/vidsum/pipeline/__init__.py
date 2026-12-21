"""Pipeline tóm tắt video cục bộ."""

from pathlib import Path

from vidsum.domain import Selection
from vidsum.features import CachedFeaturizer, ExtractorFeaturizer, build_extractor
from vidsum.scoring.clip import ClipRelevance
from vidsum.selectors import SubmodularSelector
from vidsum.video.opencv_sampler import OpenCVFrameSampler

_SAMPLE_FPS = 1.0
_QUERY_WEIGHT = 0.3
_CACHE_DIR = Path("data/cache/features")


def summarize_video(video_path: str, *, k: int, query: str | None) -> Selection:
    """Chọn tối đa k khung mẫu bằng LazyGreedy, dùng O(N²) bộ nhớ cho N mẫu."""
    # Trọng số OpenAI dùng QuickGELU, khác GELU của cấu hình ViT-B-32 mặc định.
    extractor = build_extractor("clip", model_name="ViT-B-32-quickgelu", pretrained="openai")
    sampler = OpenCVFrameSampler(fps=_SAMPLE_FPS)
    featurizer = CachedFeaturizer(ExtractorFeaturizer(sampler, extractor), _CACHE_DIR)
    video = featurizer.featurize(Path(video_path))
    text = query.strip() if query else None
    selector = (
        SubmodularSelector(lam=_QUERY_WEIGHT, relevance=ClipRelevance(extractor))
        if text
        else SubmodularSelector()
    )
    return selector.select(video, k=k, query=text)
