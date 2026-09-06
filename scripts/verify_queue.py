#!/usr/bin/env python
"""Verify a CNKI Excel queue against a target PDF directory."""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from pathlib import Path

from openpyxl import load_workbook


PDF_HEADER = b"%PDF-"
HEADER_CANDIDATES = {
    "seq": ("队列序号", "序号", "下载序号"),
    "status": ("状态", "下载状态"),
    "title": ("题目", "论文题目", "篇名"),
    "note": ("备注", "下载备注", "说明"),
    "pdf_path": ("PDF路径", "PDF文件路径", "目标路径"),
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--queue", required=True, help="Path to queue workbook")
    parser.add_argument("--target-dir", required=True, help="Directory containing renamed PDFs")
    parser.add_argument("--sheet", default="", help="Worksheet name; default active sheet")
    parser.add_argument("--min-seq", type=int, default=1)
    parser.add_argument("--max-seq", type=int, default=0, help="Default: max sequence in workbook")
    parser.add_argument("--check-readable", action="store_true", help="End-of-run basic PDF parsing; no rendering/OCR and no guarantee of complete integrity")
    return parser.parse_args()


def has_pdf_header(path: Path) -> bool:
    with path.open("rb") as file:
        return file.read(len(PDF_HEADER)) == PDF_HEADER


def find_column(headers: list[object], candidates: tuple[str, ...], required: bool = True) -> int | None:
    normalized = [str(value).strip() if value is not None else "" for value in headers]
    for candidate in candidates:
        if candidate in normalized:
            return normalized.index(candidate) + 1
    if required:
        raise ValueError(f"Missing queue column; expected one of: {', '.join(candidates)}")
    return None


def as_sequence(value: object) -> int | None:
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def pdf_sequences(target_dir: Path) -> tuple[dict[int, list[str]], list[str], list[str], list[str], list[int]]:
    seq_files: dict[int, list[str]] = {}
    bad_names: list[str] = []
    bad_headers: list[str] = []
    zero_byte_files: list[str] = []
    sizes: list[int] = []
    for path in sorted(target_dir.glob("*.pdf")):
        match = re.match(r"^(\d+)_", path.name)
        if match:
            seq_files.setdefault(int(match.group(1)), []).append(path.name)
        else:
            bad_names.append(path.name)
        size = path.stat().st_size
        sizes.append(size)
        if size == 0:
            zero_byte_files.append(path.name)
        elif not has_pdf_header(path):
            bad_headers.append(path.name)
    return seq_files, bad_names, bad_headers, zero_byte_files, sizes


def check_readability(paths: list[Path]) -> tuple[list[dict[str, str]], int]:
    """Read page structure only; this does not validate all content streams/images."""
    from pypdf import PdfReader

    failures = []
    checked = 0
    for path in paths:
        checked += 1
        try:
            with path.open("rb") as stream:
                reader = PdfReader(stream)
                if reader.is_encrypted and not reader.decrypt(""):
                    raise ValueError("Password required")
                if len(reader.pages) < 1:
                    raise ValueError("No readable pages")
        except Exception as exc:
            failures.append({"file": path.name, "reason": f"{type(exc).__name__}: {exc}"})
    return failures, checked


def main() -> int:
    args = parse_args()
    queue = Path(args.queue).expanduser().resolve()
    target_dir = Path(args.target_dir).expanduser().resolve()
    if not queue.exists():
        raise FileNotFoundError(queue)
    if not target_dir.exists():
        raise FileNotFoundError(target_dir)

    wb = load_workbook(queue, data_only=True)
    ws = wb[args.sheet] if args.sheet else wb.active
    headers = [ws.cell(1, col).value for col in range(1, ws.max_column + 1)]
    seq_col = find_column(headers, HEADER_CANDIDATES["seq"])
    status_col = find_column(headers, HEADER_CANDIDATES["status"])
    title_col = find_column(headers, HEADER_CANDIDATES["title"])
    note_col = find_column(headers, HEADER_CANDIDATES["note"], required=False)
    pdf_path_col = find_column(headers, HEADER_CANDIDATES["pdf_path"], required=False)
    rows = []
    for row in range(2, ws.max_row + 1):
        seq = as_sequence(ws.cell(row, seq_col).value)
        if seq is None or seq < args.min_seq or (args.max_seq and seq > args.max_seq):
            continue
        rows.append(
            {
                "seq": seq,
                "status": str(ws.cell(row, status_col).value or "").strip(),
                "title": ws.cell(row, title_col).value,
                "note": ws.cell(row, note_col).value if note_col else None,
                "pdf_path": ws.cell(row, pdf_path_col).value if pdf_path_col else None,
            }
        )
    wb.close()

    seq_files, bad_names, bad_headers, zero_byte_files, sizes = pdf_sequences(target_dir)
    scoped_seq_files = {
        seq: names
        for seq, names in seq_files.items()
        if seq >= args.min_seq and (not args.max_seq or seq <= args.max_seq)
    }
    actual_sequences = set(scoped_seq_files)
    downloaded_sequences = {row["seq"] for row in rows if row["status"].startswith("已下载")}
    missing_downloaded = sorted(downloaded_sequences - actual_sequences)
    unexpected = sorted(actual_sequences - downloaded_sequences)
    duplicates = {str(seq): names for seq, names in scoped_seq_files.items() if len(names) > 1}
    missing_recorded_paths = [
        {"seq": row["seq"], "path": row["pdf_path"]}
        for row in rows
        if row["status"].startswith("已下载") and row["pdf_path"] and not Path(str(row["pdf_path"])).exists()
    ]

    readable_failures, readable_count = [], 0
    if args.check_readable:
        paths = [target_dir / name for names in scoped_seq_files.values() for name in names]
        readable_failures, readable_count = check_readability(paths)
    invalid_names = set(bad_headers + zero_byte_files + [item["file"] for item in readable_failures])
    repair_sequences = sorted(set(missing_downloaded) | {
        seq for seq, names in scoped_seq_files.items() if any(name in invalid_names for name in names)
    })

    summary = {
        "readability_checked": args.check_readable,
        "readability_checked_count": readable_count,
        "unreadable_pdfs": readable_failures,
        "repair_pdf_sequences": repair_sequences,
        "readability_limit": "Basic page structure only; not full content integrity or bibliographic verification",
        "queue": str(queue),
        "target_dir": str(target_dir),
        "queue_rows_in_scope": len(rows),
        "pdf_count": sum(len(names) for names in scoped_seq_files.values()),
        "pdf_sequences": sorted(actual_sequences),
        "missing_downloaded_pdf_sequences": missing_downloaded,
        "missing_pdf_sequences": missing_downloaded,
        "unexpected_pdf_sequences": unexpected,
        "duplicate_pdf_sequences": duplicates,
        "missing_recorded_pdf_paths": missing_recorded_paths,
        "bad_pdf_names": bad_names,
        "bad_pdf_headers": bad_headers,
        "zero_byte_pdfs": zero_byte_files,
        "pdf_size_min": min(sizes) if sizes else None,
        "pdf_size_max": max(sizes) if sizes else None,
        "status_counts": dict(Counter(r["status"] for r in rows)),
        "pending_rows": [r for r in rows if r["status"] in {"", "待下载"}],
        "no_pdf_rows": [r for r in rows if r["status"].startswith("未下载(无PDF)")],
        "excluded_rows": [r for r in rows if r["status"].startswith("排除")],
        "retryable_rows": [r for r in rows if "待重试" in r["status"] or r["status"].startswith("下载失败")],
        "non_pdf_rows": [r for r in rows if r["status"] != "已下载(PDF)"],
    }
    # Keep stdout ASCII-safe for Windows PowerShell pipelines; JSON consumers restore Unicode.
    print(json.dumps(summary, ensure_ascii=True, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
