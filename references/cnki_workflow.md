# CNKI Workflow Reference

## Table Of Contents

- Stable Browser Pattern
- Search Strategy And Fallbacks
- CNKI Page Pitfalls
- Download Verification
- Cross-Drive Move Rules
- Batch Queue Sync
- Recommended Queue Tool Contract
- Queue And File Rules
- Encoding And Local Automation
- Known Status Values
- Technical Log Checklist
- Final Delivery Audit

## Stable Browser Pattern

- Use the user's Chrome session when institutional login or manual verification matters.
- Start from CNKI Advanced Search: `https://kns.cnki.net/kns8s/AdvSearch?classid=YSTT4HG0`.
- Prefer Advanced Search to `detail.aspx` direct links. Direct detail links are useful for recovery or inspection but are more likely to trigger security verification and should not be the default route.
- Search with exact `篇名` plus exact `期刊名称`.
- Stable inputs seen in the 2026-06-11 task:
  - Title input: `css=#gradetxt input[data-tipid="gradetxt-2"]`
  - Journal input: `css=#gradetxt input[data-tipid="gradetxt-3"]`
  - Year placeholders: `起始年`, `结束年`
- Use explicit `css=` prefixes; selector parsing may misread plain CSS as XPath.

## Search Strategy And Fallbacks

Use precise search first:

1. Open Advanced Search from `https://kns.cnki.net/kns8s/AdvSearch?classid=YSTT4HG0`.
2. Set row 2 to `篇名` and row 3 to `期刊名称`.
3. Fill exact paper title and exact journal name from the queue.
4. Set the queue/task year range.
5. Submit and verify `检索范围` contains both `篇名：...` and `期刊名称：...`.

Use exact-title fallback only when the journal condition prevents a reliable search, such as a broken journal suggestion, intercepted search button, or CNKI refusing the journal field. The fallback is allowed only if all checks pass:

- The result title is exactly equal to the queue title after trimming whitespace.
- The result journal fully matches the queue journal.
- The detail page title and journal match the queue.
- The publication year is consistent with the queue or has a documented CNKI publication-date reason.

Do not download from a title-only fallback when multiple plausible results remain, the journal is missing, or the detail page conflicts with the queue.

## CNKI Page Pitfalls

### Field Mismatch

CNKI may default the second condition to `作者`. More subtly, the UI may appear to show `篇名` while the submitted query still says `作者：论文题目`.

Required guardrail:

1. Open the second-row field dropdown and select `篇名` before searching.
2. Keep the third row as `期刊名称`.
3. After search, inspect `检索范围`.
4. If it shows `作者：...`, expand the full form and resubmit after forcing `篇名`.

### Folded Or Cached Result Pages

Returning to `AdvSearch` may restore a previous results page with the advanced form folded. Click the unfold control, often `a.btn-unfold`, then overwrite the title, journal, and years. Ignore stale content below the form until after resubmitting.

### Suggestion Dropdowns

Journal-name suggestions can cover or intercept the search button. After selecting a suggestion, click a nearby blank area to dismiss the dropdown before clicking `检索`.

### Detail Page Entry

Do not click result-page `下载`; it can download CAJ. Use the result title link to enter the detail page, then click `PDF下载`.

If clicking the title does not open a detail page, read the title link `href`. If a new tab cannot be controlled, navigate the current tab directly to that `href`.

### Download Event Timeouts

The browser automation download event often times out even after a successful PDF download. Never rely on that event as the source of truth. Always check `%USERPROFILE%\Downloads` and the target PDF directory for actual files before declaring success or failure.

### CAPTCHA And Security Challenges

If a verification popup is visible, stop and ask the user to complete it. DOM snapshots may show Tencent CAPTCHA remnants even when the user sees no popup; rely on visible state and screenshots.

## Download Verification

After clicking `PDF下载`, verify the file from the filesystem:

1. Poll `%USERPROFILE%\Downloads` for new or recently modified PDFs and temporary download files.
2. Also check the target PDF directory in case a helper already moved the file.
3. Identify the candidate by timestamp, title/author substring when available, and expected queue sequence.
4. Wait until the file is stable: size is unchanged across at least two checks and no browser temporary suffix remains.
5. Reject zero-byte files.
6. Read the first five bytes and require `%PDF-`.
7. Only after those checks, move/rename the file and mark the queue row complete.

If the file exists but fails size or header validation, keep the row pending or failed with a precise remark. Do not overwrite a good existing target PDF unless the user explicitly asks.

## Cross-Drive Move Rules

Moving from `%USERPROFILE%\Downloads` to an `E:\...` target, NAS path, or another volume may fail if the helper assumes same-volume rename semantics.

Use this order:

1. Try the normal move helper.
2. If rename/move fails across devices, copy the source to the final path.
3. Verify destination size equals source size and destination header starts with `%PDF-`.
4. Optionally compare a hash for large or suspicious files.
5. Delete/unlink the source only after the destination passes verification.

Treat copy + verify + unlink as a successful move and record it in the log.

## Batch Queue Sync

Process downloads in batches by default:

- Use batches of about 10-15 papers.
- At the start of each batch, run a queue summary and choose the next pending rows.
- After each successful row, keep a local note with sequence, title, source file, target file, and status.
- At the end of each batch, sync Excel, regenerate queue JSON, update status JSON, append the technical log, and run a PDF coverage summary.
- Sync immediately before any long pause, manual CAPTCHA handoff, browser restart, or final response.

This keeps the task resumable without spending time rewriting the workbook after every browser action.

## Recommended Queue Tool Contract

Prefer a small queue tool layer with these artifacts:

- `queue.xlsx`: authoritative human-readable queue.
- `queue.json`: machine-readable copy regenerated from the workbook.
- `status.json`: resumable runtime state, including attempted rows, last batch, missing PDFs, and file validation results.
- `log.md`: append-only technical log with successes, failures, recovery decisions, and final audit.

Prefer helper interfaces with these behaviors:

- `summary`: print queue total, status counts, target PDF count, missing sequence list, zero-byte files, header failures, and min/max PDF size.
- `sync-pdfs`: reconcile target PDF files against queue sequence numbers and update status JSON.
- `next`: return the next pending rows for a requested batch size.
- `move-latest`: locate the latest stable PDF, validate `%PDF-`, move with cross-drive fallback, and return source/destination metadata.
- `mark`: update one row's status/remark and regenerate JSON or mark it dirty for the next batch sync.

If the exact helper names do not exist, reproduce these checks with the existing scripts and small local commands.

## Queue And File Rules

- Final filename should use queue sequence, journal, queue year, and queue title.
- Use queue year even when CNKI's publication date year differs.
- Normalize Windows-invalid filename characters. In the prior task, Chinese/full-width colon in titles was replaced with `_`; full-width question marks and Chinese quotes were kept.
- After each successful PDF:
  - move/rename PDF,
  - mark Excel status `已下载(PDF)`,
  - write a short remark,
  - regenerate JSON,
  - append the technical log,
  - close or leave no detail tab.
- Before marking a success, require a real target PDF with non-zero size and `%PDF-` header.
- If no PDF exists:
  - verify via search and/or detail page,
  - mark Excel status `未下载(无PDF)`,
  - explain why in remarks and the log.

## Encoding And Local Automation

- PowerShell can corrupt Chinese source literals in inline Python. Prefer:
  - `Path.cwd()` and enumerating files,
  - ASCII prefixes such as queue filename starting with `2020` or target folder starting with `CNKI_2020`,
  - Excel column numbers instead of Chinese column names,
  - Unicode escapes for statuses and remarks.
- Reading UTF-8 Chinese markdown in PowerShell should use `Get-Content -Encoding UTF8`; mojibake in terminal output does not imply file corruption.

## Known Status Values

- `待下载`
- `已下载(PDF)`
- `未下载(无PDF)`

Common remark for success:

`详情页PDF下载成功；已移动到CNKI_2020以后服务贸易文献目录；下载后已关闭详情页`

Common remark for same-tab success:

`详情页PDF下载成功；已移动到CNKI_2020以后服务贸易文献目录；同标签打开详情页下载，不保留详情页标签`

Common remark for no PDF:

`精确检索无结果；旧Article链接404；用detail.aspx编号入口可打开详情页，但条目为征文启事/非研究论文，详情页仅有CAJ下载无PDF下载；未下载CAJ`

## Technical Log Checklist

Keep the log factual and append-only unless correcting stale summary text.

Include:

- final queue/PDF audit,
- stable workflow,
- failures and recovery,
- one record per completed row,
- special rows with no PDF,
- verification results.

## Final Delivery Audit

Before the final response, run and report a fixed audit:

- Queue total.
- Status distribution.
- Target PDF count.
- Missing sequence/title list.
- File-header result for target PDFs.
- Zero-byte file count/list.
- Minimum and maximum PDF file size.
- Whether pending rows remain.

If pending rows remain, state whether they are expected no-PDF rows, blocked by verification/CAPTCHA, or still unattempted.
