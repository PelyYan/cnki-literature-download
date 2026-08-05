#!/usr/bin/env python
"""Update a CNKI download queue row and regenerate JSON."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from openpyxl import load_workbook


HEADER_CANDIDATES = {
    "seq": ("队列序号", "序号", "下载序号"),
    "status": ("状态", "下载状态"),
    "note": ("备注", "下载备注", "说明"),
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--queue", required=True, help="Path to the Excel queue workbook")
    parser.add_argument("--seq", required=True, type=int, help="Queue sequence number")
    parser.add_argument("--status", required=True, help="Status text to write")
    parser.add_argument("--note", default="", help="Remark text to write")
    parser.add_argument("--json-out", default="", help="JSON backup path; default next to workbook")
    parser.add_argument("--sheet", default="", help="Worksheet name; default active sheet")
    return parser.parse_args()


def find_column(headers: list[object], candidates: tuple[str, ...], label: str) -> int:
    normalized = [str(value).strip() if value is not None else "" for value in headers]
    for candidate in candidates:
        if candidate in normalized:
            return normalized.index(candidate) + 1
    raise ValueError(f"Missing {label} column; expected one of: {', '.join(candidates)}")


def same_sequence(value: object, expected: int) -> bool:
    try:
        return int(value) == expected
    except (TypeError, ValueError):
        return False


def main() -> int:
    args = parse_args()
    queue = Path(args.queue).expanduser().resolve()
    if not queue.exists():
        raise FileNotFoundError(queue)

    json_out = Path(args.json_out).expanduser().resolve() if args.json_out else queue.with_suffix(".json")

    wb = load_workbook(queue)
    ws = wb[args.sheet] if args.sheet else wb.active
    headers = [ws.cell(1, col).value for col in range(1, ws.max_column + 1)]
    seq_col = find_column(headers, HEADER_CANDIDATES["seq"], "sequence")
    status_col = find_column(headers, HEADER_CANDIDATES["status"], "status")
    note_col = find_column(headers, HEADER_CANDIDATES["note"], "note")

    target_row = None
    for row in range(2, ws.max_row + 1):
        if same_sequence(ws.cell(row, seq_col).value, args.seq):
            target_row = row
            break
    if target_row is None:
        raise ValueError(f"Sequence not found: {args.seq}")

    changed = ws.cell(target_row, status_col).value != args.status or ws.cell(target_row, note_col).value != args.note
    ws.cell(target_row, status_col).value = args.status
    ws.cell(target_row, note_col).value = args.note
    if changed:
        temp_queue = queue.with_name(f".{queue.stem}.tmp{queue.suffix}")
        wb.save(temp_queue)
        wb.close()
        os.replace(temp_queue, queue)
    else:
        wb.close()

    wb2 = load_workbook(queue, data_only=True)
    ws2 = wb2[args.sheet] if args.sheet else wb2.active
    headers2 = [ws2.cell(1, col).value for col in range(1, ws2.max_column + 1)]
    json_headers = [str(value) if value is not None else f"column_{col}" for col, value in enumerate(headers2, 1)]
    rows = [
        {json_headers[col - 1]: ws2.cell(row, col).value for col in range(1, ws2.max_column + 1)}
        for row in range(2, ws2.max_row + 1)
    ]
    wb2.close()
    json_out.parent.mkdir(parents=True, exist_ok=True)
    temp_json = json_out.with_name(f".{json_out.name}.tmp")
    temp_json.write_text(json.dumps(rows, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    os.replace(temp_json, json_out)

    print(
        json.dumps(
            {"updated_seq": args.seq, "changed": changed, "queue": str(queue), "json_out": str(json_out)},
            ensure_ascii=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
