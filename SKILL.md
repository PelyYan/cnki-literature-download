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
2. Run a Chrome health check before using CNKI.
   - Confirm Chrome tabs can be listed and a controllable new tab can be created.
   - Do not claim `chrome://newtab`; create a normal controlled tab with the Chrome plugin.
   - If basic tab listing or a minimal JavaScript probe fails, troubleshoot the browser control channel before touching the queue.
3. Calibrate the CNKI journal Advanced Search entry.
   - Do not treat `https://kns.cnki.net/kns8s/AdvSearch?classid=YSTT4HG0` as the only valid entry.
   - Discover the journal path from `https://kns.cnki.net`: open `总库`, choose `学术期刊`, then open `检索` > `高级检索`.
   - In automation, prefer reading the visible page `href` values and navigating to them over coordinate clicks. The stable journal library link is usually `https://kns.cnki.net/res/category/journal`.
   - Verify the final Advanced Search page is the journal version: title `高级检索-中国知网`, fields include `期刊名称`, `来源类别`, `出版年度`, and a search button.
   - After this calibration succeeds, direct navigation to `https://kns.cnki.net/kns8s/AdvSearch?classid=YSTT4HG0` is acceptable as a fast path; if validation fails, rediscover the entry from the CNKI home page.
4. Use a three-stage run plan.
   - Stage 1: run exactly one pilot paper through search, detail page, PDF download, file move, `%PDF-` header validation, queue status update, and log update.
   - Stage 2: after the pilot succeeds, run about five papers that cover different journals, years, long titles, and special punctuation.
   - Stage 3: only after the five-paper trial succeeds, continue larger batches. Keep each paper as its own browser/file/status unit; use 10-15 rows only as a reporting checkpoint, not as one long browser call.
5. Before every search, force the second condition field to `篇名` and the third to `期刊名称`.
   - Use clipboard paste plus browser/CUA key actions for CNKI custom inputs when `fill` is unstable.
   - Read back the input values and condition labels before submitting.
   - Do not trust the visible field label alone. CNKI may display `篇名` while submitting the hidden field as `作者`.
   - After search, verify the result page's `检索范围` shows `篇名：...` and `期刊名称：...`.
6. Search by exact paper title plus exact journal name first.
   - After entering the journal, read the actual input value. If CNKI autocomplete changes the journal to a different journal, do not submit that polluted query.
   - Use exact-title fallback only after verifying the result title is exactly equal, the journal matches after the allowed normalization rules, and the detail page title/journal match the queue.
   - Treat `经济学（季刊）`, `经济学(季刊)`, and `经济学季刊` as equivalent journal spellings after normalization, while still requiring exact title identity.
   - Set the year range from the queue or the task, commonly from the queue lower bound to the current queue upper bound.
7. Validate the result before downloading.
   - Confirm there is one expected result when possible, or that the target result is uniquely identifiable.
   - Check title, authors, journal, and publication date/year against the queue.
   - If the result page is stale or folded, click the unfold control such as `a.btn-unfold` to restore the full advanced form.
8. Enter the detail page through the result title, not the generic result-page download button.
   - Prefer reading the result title link `href`.
   - If a new detail tab is unreliable or loses browser control, navigate the current tab directly to the `href`.
9. On the detail page, click `PDF下载`.
   - Never use the result-page generic `下载`; it may produce CAJ.
   - If only `CAJ下载` exists and no `PDF下载` exists, do not download CAJ unless the user explicitly changes the requirement.
10. Verify the actual downloaded file on disk.
   - Do not rely on browser download events. Check `%USERPROFILE%\Downloads` and the target PDF directory for real files.
   - Confirm the candidate is stable, non-empty, and starts with the `%PDF-` file header before moving or marking complete.
   - Use `scripts/move_latest_pdf.py` to move and rename the newest matching PDF.
   - When moving across drives, support copy + verify + unlink instead of assuming rename succeeds.
11. Close the loop after every paper.
   - Move/rename the PDF into the target directory.
   - Update Excel status and remarks, regenerate JSON, and append the technical log immediately after each paper.
   - Use `scripts/update_queue_status.py` for Excel/JSON updates.
   - Do not leave detail tabs open; continue from a clean Advanced Search page or same-tab route.
12. Before final delivery, run a fixed audit.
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
- calibrating the CNKI journal Advanced Search entry,
- running the first-paper pilot or five-paper trial,
- deciding whether to mark a row as no PDF,
- writing or updating the technical report,
- handling Chinese path/PowerShell encoding problems.

## Safety And Quality Rules

- Respect manual verification. If a CAPTCHA or security challenge is visible to the user, stop for manual handling.
- Treat DOM-only verification text as suspicious but not decisive; check viewport position, computed visibility, and screenshot/visible state.
- Do not inspect cookies, passwords, local storage, or private browser internals.
- Do not download CAJ when the task asks for PDFs unless the user explicitly approves.
- Do not mark a row complete from a browser event or expected filename alone; verify the actual PDF file.
- Keep browser calls short. Do not combine clicking, screenshots, large DOM reads, download waits, and file checks in one long call.
- Restart Chrome when page or extension state is stuck; restart Codex when the browser-control runtime itself cannot list tabs or run minimal JavaScript.
- Preserve user changes in workbooks and logs; only update the intended queue rows and append relevant notes.
- Use queue years and sequence numbers for final filenames unless the user specifies another naming convention.
- For PowerShell and inline Python, avoid Chinese source literals for paths/status comparisons when possible; prefer `Path.cwd()`, ASCII prefixes, column numbers, and Unicode escapes.
