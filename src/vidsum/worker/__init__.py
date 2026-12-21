"""Hàng đợi job và tác vụ nền xử lý video (US-13).

Cố ý không import `vidsum.worker.main` ở đây: module đó nạp pipeline (cv2), mà API chỉ cần
`vidsum.worker.queue` và không được kéo theo thư viện xử lý video.
"""

from vidsum.worker.queue import SUMMARIZE_JOB_NAME, ArqJobQueue, JobQueue

__all__ = ["SUMMARIZE_JOB_NAME", "ArqJobQueue", "JobQueue"]
