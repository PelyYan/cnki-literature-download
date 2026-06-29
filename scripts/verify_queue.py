#!/usr/bin/env python
"""Verify a CNKI Excel queue against a target PDF directory."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from openpyxl import load_workbook


PDF_HEADER = b"%PDF-"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--queue", required=True, help="Path to queue workbook")
    parser.add_argument("--target-dir", required=True, help="Directory containing renamed PDFs")
    parser.add_argument("--sheet", default="", help="Worksheet name; default active sheet")
    parser.add_argument("--min-seq", type=int, default=1)
    parser.add_argument("--max-seq", type=int, default=0, help="Default: max sequence in workbook")
    return parser.parse_args()


def has_pdf_header(path: Path) -> bool:
    with path.open("rb") as file:
        return file.read(len(PDF_HEADER)) == PDF_HEADER


def pdf_sequences(target_dir: Path) -> tuple[list[int], list[str], list[str], list[str], list[int]]:
    seqs: list[int] = []
    bad_names: list[str] = []
    bad_headers: list[str] = []
    zero_byte_files: list[str] = []
    sizes: list[int] = []
    for path in sorted(target_dir.glob("*.pdf")):
        try:
            seqs.append(int(path.name.split("_", 1)[0]))
        except Exception:
            bad_names.append(path.name)
        size = path.stat().st_size
        sizes.append(size)
        if size == 0:
            zero_byte_files.append(path.name)
        elif not has_pdf_header(path):
            bad_headers.append(path.name)
    return seqs, bad_names, bad_headers, zero_byte_files, sizes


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
    rows = []
    for row in range(2, ws.max_row + 1):
        rows.append(
            {
                "seq": ws.cell(row, 1).value,
                "status": ws.cell(row, 2).value,
                "title": ws.cell(row, 5).value,
                "note": ws.cell(row, 11).value,
            }
        )

    max_seq = args.max_seq or max(int(r["seq"]) for r in rows if isinstance(r["seq"], int))
    seqs, bad_names, bad_headers, zero_byte_files, sizes = pdf_sequences(target_dir)
    expected = list(range(args.min_seq, max_seq + 1))
    missing = [seq for seq in expected if seq not in seqs]

    summary = {
        "queue": str(queue),
        "target_dir": str(target_dir),
        "pdf_count": len(seqs),
        "pdf_sequences": seqs,
        "missing_pdf_sequences": missing,
        "bad_pdf_names": bad_names,
        "bad_pdf_headers": bad_headers,
        "zero_byte_pdfs": zero_byte_files,
        "pdf_size_min": min(sizes) if sizes else None,
        "pdf_size_max": max(sizes) if sizes else None,
        "status_counts": dict(Counter(r["status"] for r in rows)),
        "pending_rows": [r for r in rows if r["status"] == "待下载"],
        "non_pdf_rows": [r for r in rows if r["status"] != "已下载(PDF)"],
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
