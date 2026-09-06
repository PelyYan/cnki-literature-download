#!/usr/bin/env python
"""Move an explicitly identified PDF into a CNKI target directory."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import time
import tempfile
from pathlib import Path


INVALID_CHARS = r'<>:"/\\|?*'
PDF_HEADER = b"%PDF-"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, help="Exact source PDF attributed to this verified download; never infer from newest timestamp")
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


def wait_for_stable_pdf(source: Path, needles: list[str], timeout: float, interval: float) -> Path:
    if source.suffix.lower() != ".pdf" or any(needle not in source.name for needle in needles):
        raise ValueError("Explicit source must be a PDF and match every --must-contain filter")
    deadline = time.monotonic() + max(timeout, 0.0)
    last_state = None
    while True:
        if source.is_file():
            stat = source.stat()
            state = (stat.st_size, stat.st_mtime_ns)
            if state == last_state and stat.st_size > 0:
                return source
            last_state = state
        else:
            last_state = None
        if time.monotonic() >= deadline:
            raise TimeoutError(f"Explicit source PDF did not become stable: {source}")
        time.sleep(max(interval, 0.1))


def destination_path(target_dir: Path, name: str) -> Path:
    if not name or any(ch in INVALID_CHARS for ch in name) or name in {".", ".."}:
        raise ValueError("Destination name must be a filename without paths or Windows-invalid characters")
    if not name.lower().endswith(".pdf"):
        name += ".pdf"
    dest = (target_dir / name).resolve()
    if dest.parent != target_dir:
        raise ValueError("Destination must remain directly inside target directory")
    return dest


def same_volume(source: Path, dest: Path) -> bool:
    return os.path.normcase(source.drive) == os.path.normcase(dest.drive)


def move_verified(source: Path, dest: Path, overwrite: bool) -> dict[str, object]:
    if source.resolve() == dest.resolve() or (dest.exists() and source.samefile(dest)):
        raise ValueError("Source and destination must differ")
    source_size = source.stat().st_size
    if source_size <= 0:
        raise ValueError(f"Source PDF is empty: {source}")
    if not has_pdf_header(source):
        raise ValueError(f"Source file is not a PDF: {source}")

    if overwrite:
        # Repairs keep the old target until a basic checked copy is ready.
        fd, temp_name = tempfile.mkstemp(prefix=".cnki-", suffix=".tmp", dir=dest.parent)
        staged = Path(temp_name)
        os.close(fd)
        try:
            shutil.copy2(source, staged)
            if staged.stat().st_size != source_size or not has_pdf_header(staged):
                raise IOError(f"Copied PDF failed verification: {dest}")
            os.replace(staged, dest)
        finally:
            staged.unlink(missing_ok=True)
        try:
            source.unlink()
        except OSError as exc:
            raise OSError(
                f"Destination replaced and verified, but source removal failed; "
                f"both copies remain: source={source}, destination={dest}"
            ) from exc
        return {"method": "copy-verify-replace-unlink", "bytes": source_size}

    if dest.exists():
        raise FileExistsError(dest)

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

    return {"method": method, "bytes": source_size}


def main() -> int:
    args = parse_args()
    source = Path(args.source).expanduser().resolve()
    target_dir = Path(args.target_dir).expanduser().resolve()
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
    dest = destination_path(target_dir, dest_name)
    if source == dest:
        raise ValueError("Source and destination must differ")
    source = wait_for_stable_pdf(source, args.must_contain, args.wait, args.interval)
    target_dir.mkdir(parents=True, exist_ok=True)
    result = move_verified(source, dest, args.overwrite)
    # Keep stdout ASCII-safe for Windows PowerShell pipelines; paths remain Unicode after JSON parsing.
    print(json.dumps({"source": str(source), "dest": str(dest), **result}, ensure_ascii=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
