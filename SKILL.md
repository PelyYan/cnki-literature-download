---
name: cnki-literature-download
description: CNKI/China National Knowledge Infrastructure literature workflow for visually searching papers in Chrome, downloading PDF versions from detail pages, maintaining an Excel/JSON download queue, moving and renaming PDFs, and writing a technical log of successes and failures. Use when the user asks to search/download CNKI literature, work with a CNKI queue spreadsheet, collaborate around CAPTCHA/manual verification, summarize CNKI download pitfalls, or continue a CNKI PDF collection task.
---

# CNKI Literature Download

## Overview

Use this skill for CNKI literature collection tasks that depend on the user's logged-in Chrome session, especially when downloading PDFs and maintaining a local Excel queue.

Prefer the Chrome plugin when the user has already opened CNKI or depends on institutional login, cookies, downloads, or manual CAPTCHA handling. If a visible verification challenge appears, stop and ask the user to handle it; do not bypass it.

## Core Workflow

1. Inspect the local queue and output folders before touching Chrome.
   - Identify the queue workbook, queue JSON, status JSON, target PDF directory, and technical log.
   - Confirm total rows, completed rows, pending rows, and any special rows such as notices with no PDF.
   - Use `scripts/verify_queue.py` for a quick local audit when an Excel queue and PDF folder exist.
2. Work in resumable batches.
   - Process about 10-15 rows at a time, then sync Excel/JSON/status files and append a batch summary.
   - Keep enough status locally to resume after interruption without rechecking every completed row.
3. In Chrome, use CNKI Advanced Search.
   - Use `https://kns.cnki.net/kns8s/AdvSearch?classid=YSTT4HG0` unless the user gives a different entry.
   - Do not start from `detail.aspx` direct links by default; use them only for recovery/inspection after search-based validation because they are more likely to trigger security checks.
   - Search by exact paper title plus exact journal name.
   - If the journal field or suggestion behavior prevents a valid search, use exact title as a fallback only after verifying the result title is exactly equal, the journal fully matches, and the detail page title/journal match the queue.
   - Set the year range from the queue or the task, commonly `2020` to the current queue upper bound.
4. Before every search, force the second condition field to `篇名` and the third to `期刊名称`.
   - Do not trust the visible field label alone. CNKI may display `篇名` while submitting the hidden field as `作者`.
   - After search, verify the result page's `检索范围` shows `篇名：...` and `期刊名称：...`.
   - After selecting a journal suggestion, click a blank area to close the suggestion layer before clicking `检索`.
5. Validate the result before downloading.
   - Confirm there is one expected result when possible.
   - Check title, authors, journal, and publication date/year against the queue.
   - If the result page is stale or folded, click the unfold control such as `a.btn-unfold` to restore the full advanced form.
6. Enter the detail page through the result title, not the generic result-page download button.
   - Prefer reading the result title link `href`.
   - If a new detail tab is unreliable or loses browser control, navigate the current tab directly to the `href`.
7. On the detail page, click `PDF下载`.
   - Never use the result-page generic `下载`; it may produce CAJ.
   - If only `CAJ下载` exists and no `PDF下载` exists, do not download CAJ unless the user explicitly changes the requirement.
8. Verify the actual downloaded file on disk.
   - Do not rely on browser download events. Check `%USERPROFILE%\Downloads` and the target PDF directory for real files.
   - Confirm the candidate is stable, non-empty, and starts with the `%PDF-` file header before moving or marking complete.
   - Use `scripts/move_latest_pdf.py` to move and rename the newest matching PDF.
   - When moving across drives, support copy + verify + unlink instead of assuming rename succeeds.
9. Close the loop locally.
   - Move/rename the PDF into the target directory.
   - Update Excel status and remarks, regenerate JSON, and append the technical log.
   - Use `scripts/update_queue_status.py` for Excel/JSON updates.
   - Do not leave detail tabs open; continue from a clean Advanced Search page or same-tab route.
10. Before final delivery, run a fixed audit.
   - Report queue total, status distribution, target PDF count, missing sequence list, file-header check, zero-byte check, min/max file size, and whether pending rows remain.

## Local Scripts

- `scripts/update_queue_status.py`: update one queue row by sequence number and regenerate JSON from the workbook.
- `scripts/verify_queue.py`: summarize queue statuses, PDF sequence coverage, zero-byte files, PDF headers, and min/max PDF sizes.
- `scripts/move_latest_pdf.py`: wait for the newest matching PDF to stabilize, verify `%PDF-`, and move it to the target directory with cross-drive copy + verify + unlink fallback.

Run scripts with `python` first. If unavailable, use the user's configured Python path.

Prefer a queue-tool structure with a queue workbook, queue JSON, status JSON, technical log, and helper interfaces equivalent to `summary`, `sync-pdfs`, `next`, `move-latest`, and `mark`. If those exact helpers do not exist, reproduce the behavior with the local scripts and explicit file checks.

## Detailed Reference

Read `references/cnki_workflow.md` when:

- running an active CNKI download batch,
- continuing a CNKI task after interruption,
- debugging CNKI page behavior,
- deciding whether to mark a row as no PDF,
- writing or updating the technical report,
- handling Chinese path/PowerShell encoding problems.

## Safety And Quality Rules

- Respect manual verification. If a CAPTCHA or security challenge is visible to the user, stop for manual handling.
- Treat DOM-only verification text as suspicious but not decisive; check screenshot/visible state.
- Do not inspect cookies, passwords, local storage, or private browser internals.
- Do not download CAJ when the task asks for PDFs unless the user explicitly approves.
- Do not mark a row complete from a browser event or expected filename alone; verify the actual PDF file.
- Preserve user changes in workbooks and logs; only update the intended queue rows and append relevant notes.
- Use queue years and sequence numbers for final filenames unless the user specifies another naming convention.
- For PowerShell and inline Python, avoid Chinese source literals for paths/status comparisons when possible; prefer `Path.cwd()`, ASCII prefixes, column numbers, and Unicode escapes.
