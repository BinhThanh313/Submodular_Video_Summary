from __future__ import annotations

from pathlib import Path

import pytest

from vidsum.storage.blob import LocalBlobStore


def test_local_blob_roundtrip(tmp_path: Path) -> None:
    store = LocalBlobStore(tmp_path / "blobs")
    uri = store.put_bytes("videos/abc/frame_0001.jpg", b"\xff\xd8data")
    assert uri.startswith("file://")
    assert store.get_bytes("videos/abc/frame_0001.jpg") == b"\xff\xd8data"

    dest = tmp_path / "out" / "f.jpg"
    store.download_file("videos/abc/frame_0001.jpg", dest)
    assert dest.read_bytes() == b"\xff\xd8data"


@pytest.mark.parametrize("bad_key", ["", "/etc/passwd", "../escape.txt", "a/../../b"])
def test_local_blob_rejects_path_traversal(tmp_path: Path, bad_key: str) -> None:
    store = LocalBlobStore(tmp_path)
    with pytest.raises(ValueError, match="key"):
        store.put_bytes(bad_key, b"x")
