#!/usr/bin/env python
"""Move the newest matching PDF from Downloads into a CNKI target directory."""

from __future__ import annotations

import argparse
import json
import re
import shutil
from pathlib import Path


INVALID_CHARS = r'<>:"/\\|?*'


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--downloads", default=str(Path.home() / "Downloads"), help="Downloads directory")
    parser.add_argument("--target-dir", required=True, help="Destination PDF directory")
    parser.add_argument("--seq", required=True, type=int)
    parser.add_argument("--journal", required=True)
    parser.add_argument("--year", required=True)
    parser.add_argument("--title", required=True)
    parser.add_argument("--must-contain", action="append", default=[], help="Substring that source PDF must contain")
    parser.add_argument("--dest-name", default="", help="Explicit destination filename")
    parser.add_argument("--overwrite", action="store_true")
    return parser.parse_args()


def sanitize_filename_part(text: str) -> str:
    text = text.replace("：", "_")
    text = "".join("_" if ch in INVALID_CHARS else ch for ch in text)
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub(r"_+", "_", text)
    return text.strip(" ._")


def main() -> int:
    args = parse_args()
    downloads = Path(args.downloads).expanduser().resolve()
    target_dir = Path(args.target_dir).expanduser().resolve()
    if not downloads.exists():
        raise FileNotFoundError(downloads)
    target_dir.mkdir(parents=True, exist_ok=True)

    candidates = sorted(downloads.glob("*.pdf"), key=lambda p: p.stat().st_mtime, reverse=True)
    for needle in args.must_contain:
        candidates = [p for p in candidates if needle in p.name]
    if not candidates:
        raise FileNotFoundError("No matching PDF found in Downloads")

    source = candidates[0]
    dest_name = args.dest_name or (
        f"{args.seq:02d}_{sanitize_filename_part(args.journal)}_{args.year}_{sanitize_filename_part(args.title)}.pdf"
    )
    if not dest_name.lower().endswith(".pdf"):
        dest_name += ".pdf"
    dest = target_dir / dest_name
    if dest.exists() and not args.overwrite:
        raise FileExistsError(dest)

    shutil.move(str(source), str(dest))
    print(json.dumps({"source": str(source), "dest": str(dest), "bytes": dest.stat().st_size}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
