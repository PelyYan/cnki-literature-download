#!/usr/bin/env python
"""Update a CNKI download queue row and regenerate JSON."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from openpyxl import load_workbook


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--queue", required=True, help="Path to the Excel queue workbook")
    parser.add_argument("--seq", required=True, type=int, help="Queue sequence number")
    parser.add_argument("--status", required=True, help="Status text to write")
    parser.add_argument("--note", default="", help="Remark text to write")
    parser.add_argument("--json-out", default="", help="JSON backup path; default next to workbook")
    parser.add_argument("--sheet", default="", help="Worksheet name; default active sheet")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    queue = Path(args.queue).expanduser().resolve()
    if not queue.exists():
        raise FileNotFoundError(queue)

    json_out = Path(args.json_out).expanduser().resolve() if args.json_out else queue.with_name(
        "download_queue_2020_service_trade.json"
    )

    wb = load_workbook(queue)
    ws = wb[args.sheet] if args.sheet else wb.active

    target_row = None
    for row in range(2, ws.max_row + 1):
        if ws.cell(row, 1).value == args.seq:
            target_row = row
            break
    if target_row is None:
        raise ValueError(f"Sequence not found: {args.seq}")

    ws.cell(target_row, 2).value = args.status
    ws.cell(target_row, 11).value = args.note
    wb.save(queue)

    wb2 = load_workbook(queue, data_only=True)
    ws2 = wb2[args.sheet] if args.sheet else wb2.active
    headers = [ws2.cell(1, col).value for col in range(1, ws2.max_column + 1)]
    rows = [
        {headers[col - 1]: ws2.cell(row, col).value for col in range(1, ws2.max_column + 1)}
        for row in range(2, ws2.max_row + 1)
    ]
    json_out.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")

    print(json.dumps({"updated_seq": args.seq, "queue": str(queue), "json_out": str(json_out)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
