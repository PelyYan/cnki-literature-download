#!/usr/bin/env python
"""Move the newest matching PDF from Downloads into a CNKI target directory."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import time
from pathlib import Path


INVALID_CHARS = r'<>:"/\\|?*'
PDF_HEADER = b"%PDF-"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--downloads", default=str(Path.home() / "Downloads"), help="Downloads directory")
    parser.add_argument("--target-dir", required=True, help="Destination PDF directory")
    parser.add_argument("--seq", required=True, type=int)
    parser.add_argument("--seq-width", type=int, default=4, help="Zero-padding width for the queue sequence")
    parser.add_argument("--cnid", default="", help="Optional CNKI queue identifier included after the sequence")
    parser.add_argument("--journal", required=True)
    parser.add_argument("--year", required=True)
    parser.add_argument("--title", required=True)
    parser.add_argument("--must-contain", action="append", default=[], help="Substring that source PDF must contain")
    parser.add_argument("--dest-name", default="", help="Explicit destination filename")
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--wait", type=float, default=20.0, help="Seconds to wait for a stable source PDF")
    parser.add_argument("--interval", type=float, default=1.0, help="Seconds between stability checks")
    return parser.parse_args()


def sanitize_filename_part(text: str) -> str:
    text = text.replace("：", "_")
    text = "".join("_" if ch in INVALID_CHARS else ch for ch in text)
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub(r"_+", "_", text)
    return text.strip(" ._")


def has_pdf_header(path: Path) -> bool:
    with path.open("rb") as file:
        return file.read(len(PDF_HEADER)) == PDF_HEADER


def matching_candidates(downloads: Path, needles: list[str]) -> list[Path]:
    candidates = sorted(downloads.glob("*.pdf"), key=lambda p: p.stat().st_mtime, reverse=True)
    for needle in needles:
        candidates = [p for p in candidates if needle in p.name]
    return candidates


def wait_for_stable_pdf(downloads: Path, needles: list[str], timeout: float, interval: float) -> Path:
    deadline = time.monotonic() + max(timeout, 0.0)
    last_candidate: Path | None = None
    last_size: int | None = None
    stable_checks = 0

    while True:
        candidates = matching_candidates(downloads, needles)
        if candidates:
            candidate = candidates[0]
            size = candidate.stat().st_size
            if candidate == last_candidate and size == last_size and size > 0:
                stable_checks += 1
            else:
                last_candidate = candidate
                last_size = size
                stable_checks = 1

            if stable_checks >= 2:
                if not has_pdf_header(candidate):
                    raise ValueError(f"Newest matching file is not a PDF: {candidate}")
                return candidate

        if time.monotonic() >= deadline:
            if candidates:
                raise TimeoutError(f"Matching PDF did not become stable: {candidates[0]}")
            raise FileNotFoundError("No matching PDF found in Downloads")

        time.sleep(max(interval, 0.1))


def same_volume(source: Path, dest: Path) -> bool:
    return os.path.normcase(source.drive) == os.path.normcase(dest.drive)


def move_verified(source: Path, dest: Path, overwrite: bool) -> dict[str, object]:
    source_size = source.stat().st_size
    if source_size <= 0:
        raise ValueError(f"Source PDF is empty: {source}")
    if not has_pdf_header(source):
        raise ValueError(f"Source file is not a PDF: {source}")

    if dest.exists():
        if not overwrite:
            raise FileExistsError(dest)
        dest.unlink()

    if same_volume(source, dest):
        shutil.move(str(source), str(dest))
        method = "move"
    else:
        shutil.copy2(source, dest)
        if dest.stat().st_size != source_size or not has_pdf_header(dest):
            dest.unlink(missing_ok=True)
            raise IOError(f"Copied PDF failed verification: {dest}")
        source.unlink()
        method = "copy-verify-unlink"

    if dest.stat().st_size != source_size or not has_pdf_header(dest):
        raise IOError(f"Destination PDF failed verification: {dest}")
    return {"method": method, "bytes": dest.stat().st_size}


def main() -> int:
    args = parse_args()
    downloads = Path(args.downloads).expanduser().resolve()
    target_dir = Path(args.target_dir).expanduser().resolve()
    if not downloads.exists():
        raise FileNotFoundError(downloads)
    target_dir.mkdir(parents=True, exist_ok=True)

    source = wait_for_stable_pdf(downloads, args.must_contain, args.wait, args.interval)
    if args.seq_width < 1:
        raise ValueError("--seq-width must be positive")
    seq_part = f"{args.seq:0{args.seq_width}d}"
    if args.cnid:
        default_parts = [
            seq_part,
            sanitize_filename_part(args.cnid),
            sanitize_filename_part(str(args.year)),
            sanitize_filename_part(args.journal),
            sanitize_filename_part(args.title),
        ]
    else:
        default_parts = [
            seq_part,
            sanitize_filename_part(args.journal),
            sanitize_filename_part(str(args.year)),
            sanitize_filename_part(args.title),
        ]
    dest_name = args.dest_name or "_".join(default_parts) + ".pdf"
    if not dest_name.lower().endswith(".pdf"):
        dest_name += ".pdf"
    dest = target_dir / dest_name
    result = move_verified(source, dest, args.overwrite)
    # Keep stdout ASCII-safe for Windows PowerShell pipelines; paths remain Unicode after JSON parsing.
    print(json.dumps({"source": str(source), "dest": str(dest), **result}, ensure_ascii=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
