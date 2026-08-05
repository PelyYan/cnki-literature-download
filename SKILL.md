---
name: cnki-literature-download
description: CNKI/China National Knowledge Infrastructure workflow for controlled journal searches in the user's Chrome session, detail-page PDF downloads, case-study exclusion, Excel/JSON queue tracking, file moving/renaming, and technical logs. Use when the user asks to search or download CNKI literature, continue a CNKI PDF queue, handle CNKI field/checkbox/CAPTCHA changes, or optimize and audit a CNKI download process.
---

# CNKI Literature Download

## Operating Principles

Use the user's logged-in Chrome session. For journal-paper downloads, start from `https://kns.cnki.net/kns8s/AdvSearch?classid=YSTT4HG0`; do not silently replace a calibrated successful route with another CNKI entry or the general-database Advanced Search page.

Treat the result page and detail page as bibliographic verification surfaces. After the detail page's title, author, journal, year, and `PDF下载` entry are correct, download the file and perform only transfer-integrity checks on disk. Do not open, render, OCR, or semantically inspect the downloaded PDF unless the user separately requests full-text processing.

If a verification challenge is actually visible, stop and ask the user to handle it; do not bypass it. Hidden/offscreen verification remnants are not blockers.

## Core Workflow

1. Isolate the task before touching Chrome.
   - Treat source workbooks and upstream literature-review folders as read-only.
   - Keep the queue, PDFs, technical log, and audit outputs in a dedicated download workspace under the current project.
   - Put temporary scripts, screenshots, and manifests in the project's designated temp/archive folder. Treat `%USERPROFILE%\Downloads` only as a transient landing area and never move or delete unrelated files.
   - Audit the queue and target directory with `scripts/verify_queue.py`. Skip rows already complete with a valid target PDF; do not redownload or append duplicate log entries.
2. Check Chrome control and preserve the calibrated flow.
   - Confirm tabs can be listed and a normal controllable tab can be created or claimed.
   - Start journal searches at `https://kns.cnki.net/kns8s/AdvSearch?classid=YSTT4HG0` and validate `期刊名称`, `来源类别`, `出版年度`, and `检索`.
   - If the URL does not validate, troubleshoot or ask the user before changing routes. After a flow succeeds, keep using it unless the user corrects it or the page visibly changes.
3. Prepare every search with a pre-submit gate.
   - Close informational popups first.
   - Set an active condition to `篇名` and a separate condition to `期刊名称`; do not rely on fixed textbox indexes when the page structure changes.
   - Enter the title and journal separately and read back both values.
   - Force both `网络首发` and `中英文扩展` to unchecked. Inspect their real checkbox state; if ordinary `uncheck`/click is unreliable, focus the checked box and press `Space`, then verify `checked === false`.
   - Never submit until the two condition labels, two input values, two unchecked options, and year range are correct.
4. Verify the submitted search scope.
   - After clicking `检索`, inspect `检索范围` before reading results.
   - Require `篇名：...` and, for combined searches, `期刊名称：...`.
   - Reject and resubmit if the echo says `第一作者`, `作者`, `主题`, or any other field. Do not download from a result produced by the wrong search field.
5. Use a controlled search ladder and record the mode used.
   - Default: exact title + exact journal.
   - Fallback 1: exact title only when the combined query returns no result or journal autocomplete pollutes the input. Require a unique result and stricter journal/author/year checks.
   - Fallback 2: fuzzy title + exact journal only when the title contains extra internal/mixed `-` or `—` beyond a normal `——` subtitle separator, or both exact strategies fail because of punctuation/indexing. All ordinary titles remain exact.
   - Never substitute a related paper. Keep unresolved rows pending/failed with the attempted modes and reason; do not call timeouts, 403s, or page errors “zero results.”
6. Validate the paper and apply the case-study exclusion gate.
   - On the result page, check title, journal, author, and year; require a unique target after controlled punctuation/journal normalization.
   - Enter through the result title link and validate the same metadata on the detail page.
   - Exclude papers whose title, abstract, method description, or contents identify the paper's main design as a single, multiple, longitudinal, exploratory, or grounded-theory case study/analysis.
   - Do not exclude merely because a title says `以……为例` or the paper contains a subsidiary case section. Keep empirical/model papers when the detail page shows data, model/regression, robustness, mechanism, or heterogeneity analysis.
7. Download only the verified PDF.
   - Click the detail-page `PDF下载`; never use the result-page generic `下载` and never download CAJ unless the user explicitly changes the requirement.
   - Once detail metadata and the PDF entry are correct, do not open or inspect the downloaded PDF. Wait only for the file to land, stabilize, be non-empty, and start with `%PDF-`.
   - Move/rename with `scripts/move_latest_pdf.py`. Across drives, use copy + size/header verification + unlink.
8. Handle interruptions without inventing blockers.
   - Close ordinary information popups and continue the same flow.
   - Treat CAPTCHA text/background tabs as evidence only after checking viewport position, size, computed visibility, and visible page state.
   - If verification is visible, pause for the user. If it is hidden/offscreen and the detail page remains usable, retry the PDF click once, then check the filesystem.
9. Batch for speed without losing traceability.
   - For a new task or changed CNKI UI, run one pilot and a small calibration set. Do not repeat pilots after the successful flow is established.
   - Process 10-20 papers per batch. Keep each search/detail/download sequential and independently verified; isolate exceptions instead of stopping the rest of the batch.
   - Record each outcome in a small batch manifest immediately. Move independent downloaded files efficiently, then update the shared Excel/JSON/log sequentially at the checkpoint. Sync immediately before a pause, CAPTCHA handoff, restart, or final response.
   - Never write the same workbook, JSON, or log concurrently. Check sequence/status/path before writing so reruns are idempotent.
10. Run a status-aware final audit.
   - Report queue total and status distribution, downloaded PDF count, PDFs missing only from rows marked downloaded, unexpected PDFs for non-downloaded rows, excluded/no-PDF/pending rows, duplicate sequences, zero-byte/header failures, and min/max file size.

## Local Scripts

- `scripts/update_queue_status.py`: locate common Chinese queue headers, update one sequence idempotently, and regenerate a generic sibling JSON file unless `--json-out` is supplied.
- `scripts/verify_queue.py`: run a status-aware queue/PDF audit so excluded or no-PDF rows are not falsely reported as missing downloads.
- `scripts/move_latest_pdf.py`: wait for a matching PDF to stabilize, verify transfer integrity without opening it, and move it with cross-drive copy + verify + unlink fallback. Use `--cnid` and `--seq-width` when the naming convention includes them.

Run scripts with `python` first. If unavailable, use the user's configured Python path.

Prefer a queue-tool structure with a queue workbook, queue JSON, status JSON, technical log, and helper interfaces equivalent to `summary`, `sync-pdfs`, `next`, `move-latest`, and `mark`. If those exact helpers do not exist, reproduce the behavior with the local scripts and explicit file checks.

## Detailed Reference

Read `references/cnki_workflow.md` when:

- running an active CNKI download batch,
- continuing a CNKI task after interruption,
- debugging fields, checkbox state, popups, CAPTCHA visibility, or search fallbacks,
- applying the case-study exclusion rule,
- designing isolated task folders or batch manifests,
- writing or updating the technical report,
- handling Chinese path/PowerShell encoding problems.

## Safety And Quality Rules

- Respect manual verification. If a CAPTCHA or security challenge is visible to the user, stop for manual handling.
- Treat DOM-only verification text as suspicious but not decisive; check viewport position, computed visibility, and screenshot/visible state.
- Do not inspect cookies, passwords, local storage, or private browser internals.
- Do not download CAJ when the task asks for PDFs unless the user explicitly approves.
- Do not mark a row complete from a browser event or expected filename alone; verify only that the actual file is stable, non-empty, and starts with `%PDF-`. Do not open the PDF for routine download verification.
- Keep browser calls short. Do not combine clicking, screenshots, large DOM reads, download waits, and file checks in one long call.
- If the page or extension state is stuck, first persist the queue and technical-log state, confirm that no download or status update is in flight, then restart Chrome and re-check the login and session before continuing. If the browser-control runtime itself cannot list tabs or run minimal JavaScript, report the failure and ask the user to restart Codex; do not claim to restart the current Codex process.
- Preserve user changes in workbooks and logs; only update intended rows. Avoid duplicate log entries when a completed row is retried.
- Never write download artifacts into source-review or unrelated project folders. Resolve and verify the intended task paths before moving or deleting files.
- Use queue years and sequence numbers for final filenames unless the user specifies another naming convention.
- Read UTF-8 Chinese Markdown with an explicit UTF-8 encoding. Avoid brittle inline source literals when a script can accept resolved paths and header names.
