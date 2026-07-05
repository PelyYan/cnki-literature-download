# CNKI Workflow Reference

## Table Of Contents

- Stable Browser Pattern
- Journal Advanced Search Entry Discovery
- Pilot And Batch Ramp-Up
- First-Paper Success Checklist
- Search Strategy And Fallbacks
- CNKI Page Pitfalls
- Browser Failure Recovery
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
- Start each Chrome task by naming the session, listing tabs or creating a controlled tab, and proving that the tab can navigate to CNKI.
- Do not claim `chrome://newtab`; create a normal controlled tab through the Chrome plugin.
- Keep browser calls short: navigate, inspect a bounded DOM state, click or paste, then inspect the next state. Do not combine click, screenshot, large DOM extraction, download wait, and filesystem verification in one long call.
- Use screenshots only when visual state matters, especially CAPTCHA or a page that does not match the DOM.
- After the journal Advanced Search entry has been calibrated, `https://kns.cnki.net/kns8s/AdvSearch?classid=YSTT4HG0` can be used as a fast path. If the page is not the journal Advanced Search page, rediscover the entry from the CNKI home page.
- Prefer Advanced Search to `detail.aspx` direct links. Direct detail links are useful for recovery or inspection but are more likely to trigger security verification and should not be the default route.
- Search with exact `篇名` plus exact `期刊名称`.
- Stable inputs seen in the 2026-06-11 task:
  - Title input: `css=#gradetxt input[data-tipid="gradetxt-2"]`
  - Journal input: `css=#gradetxt input[data-tipid="gradetxt-3"]`
  - Year placeholders: `起始年`, `结束年`
- Use explicit `css=` prefixes; selector parsing may misread plain CSS as XPath.

## Journal Advanced Search Entry Discovery

Use this route when starting a task, after Chrome/Codex restart, or whenever direct `classid=YSTT4HG0` navigation does not validate:

1. Open `https://kns.cnki.net`.
2. Confirm it lands on a CNKI page, commonly `https://kns.cnki.net/kns8s/`.
3. From the page, find the `总库` menu and identify the `学术期刊` link. Its stable target is usually `https://kns.cnki.net/res/category/journal`.
4. Navigate to the `学术期刊` target. Do not rely on coordinate clicks if reading `href` is possible.
5. On the journal library page, open or inspect the `检索` menu and find `高级检索`.
6. The journal Advanced Search `href` should resolve to `https://kns.cnki.net/kns8s/AdvSearch?classid=YSTT4HG0` or the same route with extra query parameters.
7. Navigate to the discovered `href`.
8. Validate the page structure, not only the URL:
   - page title is `高级检索-中国知网`,
   - the form includes `期刊名称`,
   - the form includes `来源类别`,
   - the year controls use `出版年度`,
   - a visible search button exists.

`/kns8s/AdvSearch` without `classid=YSTT4HG0` is usually the general-database Advanced Search page. It may show `文献来源` rather than `期刊名称`, so do not use it for journal-specific title-plus-journal searches unless the user explicitly wants a general database search.

## Pilot And Batch Ramp-Up

Use a three-stage run plan:

1. Pilot one paper first. It must complete CNKI search, result verification, detail-page verification, PDF download, file move, `%PDF-` validation, Excel/JSON/status update, and log update.
2. If the pilot succeeds, run a five-paper trial that includes different journals, long titles, punctuation, year variation, and at least one journal name that may trigger suggestions.
3. If the five-paper trial succeeds, continue larger batches. Keep each paper as an independent browser and filesystem transaction; use 10-15 rows only as a progress checkpoint and audit interval.

The successful row-27 pattern from the 2026-07 intergenerational-mobility download should be treated as the pilot template:

1. Open the validated journal Advanced Search page.
2. Force row 2 to `篇名`.
3. Keep row 3 as `期刊名称`.
4. Paste with the browser clipboard rather than relying on direct `fill` for CNKI custom inputs.
5. Read back the title input, journal input, and condition labels before searching.
6. Submit the search and verify title, journal, and year on the result page.
7. Read the result title link `href`.
8. Navigate the same controlled tab to the detail-page `href`.
9. Verify detail-page title and journal.
10. Click the detail-page PDF download control, commonly `a#pdfDown` or visible `PDF下载`.
11. Ignore browser download-event timeouts and verify the actual file in `%USERPROFILE%\Downloads` or the target PDF directory.
12. Require a stable, non-empty file whose header starts with `%PDF-`.
13. Move/rename the file, mark the row, regenerate JSON, and append the log before starting the next paper.

## First-Paper Success Checklist

- Chrome can list tabs.
- Chrome can create a controlled new tab.
- `https://kns.cnki.net` opens in the controlled tab.
- The journal library route `总库` > `学术期刊` can be discovered or navigated.
- The final Advanced Search page is journal-specific, not the general database version.
- The page shows `期刊名称`, `来源类别`, and `出版年度`.
- Row 2 is set to `篇名`.
- Row 3 is set to `期刊名称`.
- Clipboard paste leaves the title input equal to the queue title.
- Clipboard paste leaves the journal input equal to the queue journal, or the mismatch is handled by fallback.
- The result page verifies title, journal, and year.
- The detail page verifies title and journal.
- A PDF download control exists on the detail page.
- The downloaded file exists on disk.
- The file is stable and non-empty.
- The file header starts with `%PDF-`.
- The queue workbook, queue JSON, status JSON, and log are updated before the next paper.

## Search Strategy And Fallbacks

Use precise search first:

1. Open a validated journal Advanced Search page. Prefer a discovered entry; use `https://kns.cnki.net/kns8s/AdvSearch?classid=YSTT4HG0` only after it validates as journal-specific.
2. Set row 2 to `篇名` and row 3 to `期刊名称`.
3. Paste the exact paper title and exact journal name from the queue.
4. Set the queue/task year range.
5. Read back the actual input values and condition labels.
6. Submit and verify `检索范围` contains both `篇名：...` and `期刊名称：...`.

### Journal Autocomplete Pollution

CNKI may replace a short journal name with a nearby journal suggestion. In the 2026-07 task, `世界经济` was changed to `世界经济研究`; similar pollution can happen when journals have short or overlapping names.

Required guardrail:

1. After entering the journal name, read the actual journal input value.
2. If the value does not equal the queue journal after normalization, do not submit the title-plus-journal query.
3. Switch to exact-title fallback.
4. Download only when all fallback checks pass:
   - the result-page title is exactly equal to the queue title after trimming whitespace,
   - the result-page journal matches the queue journal after allowed normalization,
   - the detail-page title matches the queue title,
   - the detail-page journal matches the queue journal after allowed normalization,
   - there is one result or the target item is uniquely clear.

Do not download from title-only fallback when multiple plausible results remain, the journal is missing, the journal is only partially similar, or the detail page conflicts with the queue.

### Journal Name Normalization

Normalize journal names before comparison:

- trim whitespace and remove internal spaces,
- normalize full-width and half-width punctuation where possible,
- treat Chinese and English parentheses as equivalent,
- compare simplified forms without parentheses only for known bracket variants.

Special allowed equivalence:

- `经济学（季刊）`
- `经济学(季刊)`
- `经济学季刊`

These forms are equivalent for journal matching. This is a journal-match relaxation only; the paper title must still match exactly before downloading.

Use exact-title fallback only when the journal condition prevents a reliable search, such as a broken journal suggestion, intercepted search button, or CNKI refusing the journal field. The fallback is allowed only if all checks pass:

- The result title is exactly equal to the queue title after trimming whitespace.
- The result journal matches the queue journal after the normalization rules above.
- The detail page title and journal match the queue after the normalization rules above.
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

If the suggestion changes the journal to a different journal, treat it as autocomplete pollution and use exact-title fallback instead of submitting a wrong journal condition.

### Detail Page Entry

Do not click result-page `下载`; it can download CAJ. Use the result title link to enter the detail page, then click `PDF下载`.

If clicking the title does not open a detail page, read the title link `href`. If a new tab cannot be controlled, navigate the current tab directly to that `href`.

### Download Event Timeouts

The browser automation download event often times out even after a successful PDF download. Never rely on that event as the source of truth. Always check `%USERPROFILE%\Downloads` and the target PDF directory for actual files before declaring success or failure.

### CAPTCHA And Security Challenges

If a verification popup is visible, stop and ask the user to complete it. DOM snapshots may show Tencent CAPTCHA remnants even when the user sees no popup.

Do not treat DOM text such as `安全验证` or `拖动下方拼图完成验证` as sufficient. Check whether the element is actually visible:

- its rectangle is inside or near the viewport,
- it has non-zero width and height,
- `display` is not `none`,
- `visibility` is not `hidden`,
- opacity is not zero,
- a screenshot confirms the user-visible page is blocked.

Hidden CAPTCHA remnants often appear far offscreen, such as negative `y` coordinates. Those do not require user action.

## Browser Failure Recovery

Restart Chrome when the page or extension appears stuck but the Codex browser-control runtime still works:

- CNKI tab stops responding,
- page rendering is frozen,
- extension communication becomes inconsistent,
- downloads or navigation appear stuck while simple JavaScript and tab listing still work.

Restart Codex when the browser-control runtime itself is broken:

- even minimal JavaScript probes fail,
- `Transport closed` or equivalent transport failure appears,
- listing open Chrome tabs times out repeatedly,
- creating a controlled new tab fails before reaching CNKI.

If Chrome is open but Codex cannot list tabs, suspect the control channel rather than the CNKI page. Do not keep clicking the webpage.

After any restart, run a minimal recovery probe before resuming the queue:

1. list Chrome tabs,
2. create a controlled new tab,
3. open `https://kns.cnki.net`,
4. discover or navigate to the journal Advanced Search entry,
5. validate `期刊名称`, `来源类别`, and `出版年度`,
6. process one paper or resume the next pending row only after these checks pass.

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

Process downloads as independent per-paper transactions, with batch checkpoints:

- Use the pilot and five-paper trial before large runs.
- At the start of each checkpoint batch, run a queue summary and choose the next pending rows.
- After each successful or failed row, mark the row status immediately and keep a local note with sequence, title, source file, target file, and status.
- Every 10-15 rows, run a checkpoint audit: sync Excel, regenerate queue JSON, update status JSON, append the technical log, and run a PDF coverage summary.
- Sync immediately before any long pause, manual CAPTCHA handoff, browser restart, or final response.

This keeps the task resumable even when a long browser call times out. Do not put 10-15 papers inside one browser call.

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
