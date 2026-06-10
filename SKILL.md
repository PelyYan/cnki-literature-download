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
   - Identify the queue workbook, target PDF directory, JSON backup, and technical log.
   - Confirm completed rows, pending rows, and any special rows such as notices with no PDF.
   - Use `scripts/verify_queue.py` for a quick local audit when an Excel queue and PDF folder exist.
2. In Chrome, use CNKI Advanced Search.
   - Use `https://kns.cnki.net/kns8s/AdvSearch?classid=YSTT4HG0` unless the user gives a different entry.
   - Search by exact paper title plus exact journal name.
   - Set the year range from the queue or the task, commonly `2020` to the current queue upper bound.
3. Before every search, force the second condition field to `篇名` and the third to `期刊名称`.
   - Do not trust the visible field label alone. CNKI may display `篇名` while submitting the hidden field as `作者`.
   - After search, verify the result page's `检索范围` shows `篇名：...` and `期刊名称：...`.
4. Validate the result before downloading.
   - Confirm there is one expected result when possible.
   - Check title, authors, journal, and publication date/year against the queue.
   - If the result page is stale or folded, click the unfold control such as `a.btn-unfold` to restore the full advanced form.
5. Enter the detail page through the result title, not the generic result-page download button.
   - Prefer reading the result title link `href`.
   - If a new detail tab is unreliable or loses browser control, navigate the current tab directly to the `href`.
6. On the detail page, click `PDF下载`.
   - Never use the result-page generic `下载`; it may produce CAJ.
   - If only `CAJ下载` exists and no `PDF下载` exists, do not download CAJ unless the user explicitly changes the requirement.
7. Verify the actual downloaded file in `%USERPROFILE%\Downloads`.
   - Browser download events often time out even when the PDF is already on disk.
   - Use the newest PDF, title/author substring, size, and timestamp to confirm.
   - Use `scripts/move_latest_pdf.py` to move and rename the newest matching PDF.
8. Close the loop locally.
   - Move/rename the PDF into the target directory.
   - Update Excel status and remarks, regenerate JSON, and append the technical log.
   - Use `scripts/update_queue_status.py` for Excel/JSON updates.
   - Do not leave detail tabs open; continue from a clean Advanced Search page or same-tab route.

## Local Scripts

- `scripts/update_queue_status.py`: update one queue row by sequence number and regenerate JSON from the workbook.
- `scripts/verify_queue.py`: summarize queue statuses and PDF sequence coverage.
- `scripts/move_latest_pdf.py`: move the newest matching PDF from Downloads to the target directory with a normalized filename.

Run scripts with `python` first. If unavailable, use the user's configured Python path.

## Detailed Reference

Read `references/cnki_workflow.md` when:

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
- Preserve user changes in workbooks and logs; only update the intended queue rows and append relevant notes.
- Use queue years and sequence numbers for final filenames unless the user specifies another naming convention.
- For PowerShell and inline Python, avoid Chinese source literals for paths/status comparisons when possible; prefer `Path.cwd()`, ASCII prefixes, column numbers, and Unicode escapes.
