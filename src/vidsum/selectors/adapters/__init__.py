"""Adapter: bọc công cụ bên ngoài (PySceneDetect, FFmpeg, PyMovieprint) thành FrameSelector.

Mỗi adapter phải trả về đúng min(k, N) khung để so sánh công bằng với các phương pháp khác.
"""

from vidsum.selectors.adapters.ffmpeg import FFmpegSelector
from vidsum.selectors.adapters.pymovieprint import PyMoviePrintSelector
from vidsum.selectors.adapters.pyscenedetect import PySceneDetectSelector

__all__ = ["FFmpegSelector", "PyMoviePrintSelector", "PySceneDetectSelector"]
