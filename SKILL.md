---
name: cnki-literature-download
description: Search and download CNKI journal PDFs in the user's Chrome session, maintain a resumable queue, and review or improve the download workflow.
---

# CNKI Literature Download

Optimize for one task and one queue downloaded sequentially in the user's logged-in Chrome. Reuse a stable browser workflow; catch occasional damaged PDFs in the end-of-run check and redownload those papers. Concurrent download tasks and exhaustive transfer-integrity checks are outside this workflow.

## Working loop

1. Use a dedicated download workspace; keep source workbooks and unrelated literature folders read-only. On resume, read the queue and short batch record, reconcile filenames, and skip completed rows with existing targets. Run the lightweight `verify_queue.py` summary once if reconciliation is needed, not before every batch or paper.
2. For a new or changed browser flow, calibrate one paper using the journal Advanced Search route `https://kns.cnki.net/kns8s/AdvSearch?classid=YSTT4HG0`. For known published papers, set exact `篇名` and `期刊名称`, task years, and uncheck `网络首发` / `中英文扩展`. Confirm the submitted field and one successful detail-page PDF download. Topic discovery and online-first searches use task-appropriate choices.
3. Once calibrated, reuse the form and selectors. Enter the next paper, submit, and use one bounded result read for the target and search scope. Do not repeatedly inspect unchanged controls, take screenshots, or reread the same metadata. Inspect changed/autocompleted values or anomalous results when needed.
4. Match the paper's title, journal and year, using authors to resolve ambiguity. Open its detail page and find `PDF下载`; use the detail title to confirm the selected record, and read missing/conflicting metadata only as needed. Do not repeat the entire result-page metadata check. Apply case-study exclusion only if the user requested it.
5. Download from the detail page, not the result-page generic download (which may return CAJ). With only one download in flight, identify its exact source from the browser download path or the unique new file in Downloads. Never choose an unrelated file merely because it is newest.
6. Call `move_latest_pdf.py --source ...` to wait for a stable non-empty PDF, check its basic header, and move/rename it. Do not duplicate these checks in separate tool calls. This is a basic landing check, not a guarantee of PDF integrity. Existing targets are refused by default; use `--overwrite` only for a known repair target. No full-file hash comparison is required.
7. Append a short task-local record: sequence, status, target path, and an exception note only when needed. Continue to the next paper. Every 10–20 outcomes, persist the records to the queue in one `update_queue_status.py --updates ...` call and write one batch summary. Flush before a long pause, CAPTCHA handoff, restart, or final response. Do not maintain duplicate per-paper narrative logs.
8. At download completion or a requested review/summary, run `verify_queue.py --check-readable` once. It lists missing, duplicate and basically unreadable PDFs without rendering or OCR. Redownload identified missing/damaged papers once, update their rows, and recheck the repaired sequence range. List remaining failures for later follow-up; do not stall other papers. A later reading failure can be repaired the same way.

## Exceptions

- If exact title + journal gives no result or autocomplete changes the journal, try exact title only and require a unique title/journal/year match. Use fuzzy search only for an evidenced punctuation/indexing mismatch; never substitute a related paper. See the reference for normalization.
- Close ordinary notice popups and continue. Hidden CAPTCHA DOM remnants alone are not a blocker; inspect visibility only when the page is blocked or a click fails. A visible security challenge requires the user's completion; save progress first.
- Do not restart calibration at ordinary batch boundaries. After a real UI/control-channel change, check the affected steps. Persist progress before restarting applications, and follow the available browser tool's restart permissions.

## Helpers

Load workspace dependencies before PDF/Excel script use and invoke the returned Python; do not install packages or substitute system Python.

- `scripts/move_latest_pdf.py`: explicit source; queue-based naming; stable-file wait; ordinary move or cross-drive copy + basic check + unlink. Its legacy name does not mean “pick latest”. Keep `--dest-name` a filename inside the target directory.
- `scripts/update_queue_status.py`: accepts existing single-row `--seq/--status/--note` calls or a batch `--updates` JSON array; saves Excel once and regenerates its JSON copy. Replaying the same batch does not duplicate rows.
- `scripts/verify_queue.py`: lightweight queue/file summary for recovery; add `--check-readable` only at completion/review. Requires bundled `pypdf` for the latter. Basic page-structure parsing does not prove that all text/images are intact or that the PDF is the right paper. If the dependency is unavailable, report readability as unperformed; do not claim a clean audit.

Use `references/cnki_workflow.md` for search exceptions, script examples, filenames and recovery details. Keep the normal loop here; do not load the full reference for every paper. Routine checks never render, OCR, or analyze PDF contents. User-requested full-text work is a separate task.
