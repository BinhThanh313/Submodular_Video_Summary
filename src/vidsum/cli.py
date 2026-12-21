"""Điểm vào dòng lệnh: `vidsum <video> -k 20 [--query "..."]`."""

from __future__ import annotations

import argparse

from vidsum import summarize


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="vidsum", description=__doc__)
    parser.add_argument("video")
    parser.add_argument("-k", type=int, default=20)
    parser.add_argument("--query", default=None)
    args = parser.parse_args(argv)
    selection = summarize(args.video, args.k, args.query)
    print(selection)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
