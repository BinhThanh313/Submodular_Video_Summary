"""Pipeline tóm tắt video cục bộ."""

from pathlib import Path

from vidsum.features import CachedFeaturizer, ExtractorFeaturizer, build_extractor
from vidsum.scoring.clip import ClipRelevance
from vidsum.selectors import SubmodularSelector
from vidsum.settings import PipelineSettings
from vidsum.summary import VideoSummary
from vidsum.video.opencv_sampler import OpenCVFrameSampler


def summarize_video(
    video_path: str,
    *,
    k: int,
    query: str | None,
    settings: PipelineSettings | None = None,
) -> VideoSummary:
    """Chọn tối đa k khung mẫu bằng LazyGreedy, dùng O(N²) bộ nhớ cho N mẫu.

    `settings` được tiêm từ bên gọi (API, worker); để trống thì đọc từ môi trường `VIDSUM_*`.
    """
    settings = settings or PipelineSettings()
    extractor = build_extractor(
        settings.feature_backend, model_name=settings.model_name, pretrained=settings.pretrained
    )
    sampler = OpenCVFrameSampler(fps=settings.sample_fps)
    featurizer = CachedFeaturizer(ExtractorFeaturizer(sampler, extractor), settings.cache_dir)
    video = featurizer.featurize(Path(video_path))
    text = query.strip() if query else None
    selector = (
        SubmodularSelector(lam=settings.query_weight, relevance=ClipRelevance(extractor))
        if text and settings.query_weight > 0
        else SubmodularSelector()
    )
    selection = selector.select(video, k=k, query=text)
    n_frames = len(video.frames)
    duration_s = video.frames[-1].timestamp if video.frames else 0.0
    return VideoSummary(
        selection=selection,
        frames=tuple(video.frames[index] for index in selection.indices),
        n_frames=n_frames,
        duration_s=duration_s,
    )
