# CNKI Workflow Reference

## Table Of Contents

- Stable Browser Pattern
- Required Journal Advanced Search Entry
- Search Preflight And Checkbox Gate
- Pilot And Batch Ramp-Up
- First-Paper Success Checklist
- Search Strategy And Fallbacks
- Case-Study Exclusion Gate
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
- Start every journal-paper search at `https://kns.cnki.net/kns8s/AdvSearch?classid=YSTT4HG0`. Do not replace this calibrated route with CNKI home-page discovery, the general-database Advanced Search page, or a direct article URL unless the user explicitly changes the route.
- Preserve a successful interaction pattern. Do not change field order, selector strategy, navigation route, or download method merely because a new batch starts.
- Prefer Advanced Search to `detail.aspx` direct links. Direct detail links are useful for recovery or inspection but are more likely to trigger security verification and should not be the default route.
- Search with exact `篇名` plus exact `期刊名称`.
- Stable inputs seen in the 2026-06-11 task:
  - Title input: `css=#gradetxt input[data-tipid="gradetxt-2"]`
  - Journal input: `css=#gradetxt input[data-tipid="gradetxt-3"]`
  - Year placeholders: `起始年`, `结束年`
- Use explicit `css=` prefixes; selector parsing may misread plain CSS as XPath.

## Required Journal Advanced Search Entry

Open `https://kns.cnki.net/kns8s/AdvSearch?classid=YSTT4HG0` directly and validate the page structure, not only the URL:

- page title is `高级检索-中国知网`,
- the form includes `期刊名称`,
- the form includes `来源类别`,
- the year controls use `出版年度`,
- a visible `检索` button exists.

`/kns8s/AdvSearch` without `classid=YSTT4HG0` is usually the wrong general-database page. If the required URL no longer validates, reload once and inspect for an information popup or stale folded form. If it still fails, stop and report the visible change; do not improvise a different search route during an established task.

## Search Preflight And Checkbox Gate

Run this gate immediately before every `检索` click:

1. Close any visible information/notice popup without changing the established search route.
2. Locate the condition controls by their labels, not by assumed row or textbox number. Set one active condition to `篇名` and another to `期刊名称`.
3. Paste the queue title and journal into their separate inputs. Read back both actual values after autocomplete settles.
4. Inspect both real checkboxes:
   - `网络首发`: prefer the accessible label; known fallback selector is `input[type="checkbox"][name="网络首发"]`.
   - `中英文扩展`: prefer the accessible label; known fallback selector is `input[type="checkbox"][name="onlyChecked"][value="1"]`.
5. If a checkbox is checked, focus it and press `Space` when `uncheck()` or pointer clicks fail. Do not press `Space` blindly; toggle only after reading `checked === true`.
6. Read the final checkbox states and require both to be `false`.
7. Read the selected condition labels, title, journal, and years one last time; only then click `检索`.

After submission, treat the result-page `检索范围` as authoritative. It must echo `篇名：...`; combined queries must also echo `期刊名称：...`. An echo of `第一作者`, `作者`, or `主题` means the query is invalid even if a plausible paper appears. Return to the form, force the field to `篇名`, and resubmit.

## Pilot And Batch Ramp-Up

Use a three-stage run plan only for a new task, a changed CNKI interface, or a repaired browser-control channel:

1. Pilot one paper through search, result verification, detail-page verification, PDF download, transfer-integrity check, file move, queue update, and log update.
2. Run a small calibration set covering different journals, long titles, punctuation, and journal suggestions.
3. Once calibrated, process 10-20 papers per batch. Do not repeat the pilot after ordinary pauses or batch boundaries, and do not change a successful route unless the user corrects it or the page visibly changes.

Treat this as the browser transaction template:

1. Open the validated journal Advanced Search page.
2. Pass the field/input/checkbox preflight gate.
3. Submit and verify the result-page `检索范围` before evaluating results.
4. Verify result metadata and read the title link `href`.
5. Navigate the same controlled tab to the detail-page `href` when new-tab control is unreliable.
6. Verify detail metadata and apply the case-study exclusion gate.
7. Click the detail-page PDF control, commonly `a#pdfDown` or visible `PDF下载`.
8. Ignore browser download-event timeouts and check the filesystem.
9. Require only a stable, non-empty file whose header starts with `%PDF-`; do not open the file.
10. Record the outcome in the current batch manifest and continue. Sync the shared queue/log at the checkpoint or immediately before any interruption.

## First-Paper Success Checklist

- Chrome can list tabs.
- Chrome can create a controlled new tab.
- `https://kns.cnki.net/kns8s/AdvSearch?classid=YSTT4HG0` opens in the controlled tab.
- The final Advanced Search page is journal-specific, not the general database version.
- The page shows `期刊名称`, `来源类别`, and `出版年度`.
- An active condition is set to `篇名` and a separate one to `期刊名称`.
- Clipboard paste leaves the title input equal to the queue title.
- Clipboard paste leaves the journal input equal to the queue journal, or the mismatch is handled by fallback.
- `网络首发` is unchecked.
- `中英文扩展` is unchecked.
- Result-page `检索范围` echoes `篇名`, not `第一作者`/`作者`/`主题`.
- The result page verifies title, journal, and year.
- The detail page verifies title and journal.
- A possible case-study paper has passed the exclusion gate.
- A PDF download control exists on the detail page.
- The downloaded file exists on disk.
- The file is stable and non-empty.
- The file header starts with `%PDF-`.
- The PDF was not opened for routine verification.
- The result is recorded in a batch manifest; shared queue/log state is synced at the checkpoint or before interruption.

## Search Strategy And Fallbacks

Use this escalation ladder and record the selected mode in the queue/log:

1. Open `https://kns.cnki.net/kns8s/AdvSearch?classid=YSTT4HG0` and pass the structural validation.
2. Set separate conditions to `篇名` and `期刊名称`.
3. Paste the exact paper title and exact journal name from the queue.
4. Set the queue/task year range.
5. Pass the input/checkbox preflight, submit, and verify the authoritative `检索范围` echo.
6. If the combined exact query succeeds, continue with result/detail verification.
7. If it returns no result or the journal input is polluted, use exact title only. Require a unique result and exact queue identity after controlled normalization of title punctuation and journal brackets.
8. Use fuzzy title + exact journal only for the punctuation/indexing exception:
   - the title contains an internal or mixed `-`/`—` in addition to the ordinary `——` subtitle separator, or
   - both exact modes fail and there is evidence that punctuation/indexing is the cause.
9. In fuzzy mode, require an exact target after controlled normalization and verify title, journal, author, year, detail metadata, and the PDF entry. If ambiguity remains, do not download.

Do not make all titles fuzzy. A normal title containing only the conventional `——` subtitle separator stays exact.

### Journal Autocomplete Pollution

CNKI may replace a short journal name with a nearby journal suggestion. In the 2026-07 task, `世界经济` was changed to `世界经济研究`; similar pollution can happen when journals have short or overlapping names.

Required guardrail:

1. After entering the journal name, read the actual journal input value.
2. If the value does not equal the queue journal after normalization, do not submit the title-plus-journal query.
3. Switch to exact-title-only fallback.
4. Download only when all fallback checks pass:
   - the result-page title is exactly equal to the queue title after trimming whitespace,
   - the result-page journal matches the queue journal after allowed normalization,
   - the detail-page title matches the queue title,
   - the detail-page journal matches the queue journal after allowed normalization,
   - there is one result or the target item is uniquely clear.

Do not download from title-only fallback when multiple plausible results remain, the journal is missing, the journal is only partially similar, or the detail page conflicts with the queue.

Use exact-title-only fallback when the combined query returns no result or the journal condition prevents a reliable search. The fallback is allowed only if all checks pass:

- The result title is exactly equal to the queue title after trimming whitespace.
- The result journal matches the queue journal after the normalization rules above.
- The detail page title and journal match the queue after the normalization rules above.
- The publication year is consistent with the queue or has a documented CNKI publication-date reason.

Do not download from a title-only fallback when multiple plausible results remain, the journal is missing, or the detail page conflicts with the queue.

### Controlled Normalization

- Trim surrounding whitespace and normalize full-width/half-width parentheses and colon variants for comparison.
- Treat `经济学（季刊）`, `经济学(季刊)`, and `经济学季刊` as equivalent journal displays.
- Allow a punctuation-only title difference only when every substantive character, author, journal, year, and detail record agree.
- Do not delete words, reorder phrases, or accept partial journal similarity.

## Case-Study Exclusion Gate

Apply this gate before clicking `PDF下载` when the user excludes case research.

Exclude when the main research design is explicitly identified as `案例研究`, `案例分析`, `单案例`, `多案例`, `纵向案例`, `探索性案例`, or a comparable interview/grounded-theory case design. Use the detail-page title, abstract, method description, and contents; record `排除(案例研究)` and the evidence.

Do not exclude from title wording alone when it merely says `以……为例`. Keep a paper when the detail page shows that the main design is quantitative/model based, such as data and variables, econometric/structural model, regression, robustness, mechanism, or heterogeneity analysis. A paper may contain a subsidiary case section without being a case-study paper.

## CNKI Page Pitfalls

### Field Mismatch

CNKI may default or silently revert the title condition to `第一作者`, `作者`, or `主题`. The visible form label and the submitted field can disagree.

Required guardrail:

1. Locate the condition by label/control rather than assuming a row number.
2. Select `篇名`; keep a separate `期刊名称` condition.
3. Read the labels before submission.
4. After search, inspect `检索范围`.
5. If it shows `第一作者：...`, `作者：...`, `主题：...`, or anything other than `篇名：...`, do not use the results. Expand the form if needed, force `篇名`, and resubmit.

### Folded Or Cached Result Pages

Returning to `AdvSearch` may restore a previous results page with the advanced form folded. Click the unfold control, often `a.btn-unfold`, then overwrite the title, journal, and years. Ignore stale content below the form until after resubmitting.

### Information Popups

CNKI may show an ordinary information/notice popup over the search form. Close the popup, then re-read the form state. Do not navigate to a different search entry or change a previously successful workflow merely because the popup appeared.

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

Background tabs titled like a puzzle verification page also do not prove that the user is blocked. If the main detail page is usable and the verification UI is hidden/offscreen, retry the `PDF下载` click once and inspect the filesystem. If the challenge becomes visible, stop for the user.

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
3. open `https://kns.cnki.net/kns8s/AdvSearch?classid=YSTT4HG0`,
4. validate `期刊名称`, `来源类别`, and `出版年度`,
5. process one paper or resume the next pending row only after these checks pass.

## Download Verification

After the detail metadata and `PDF下载` entry are correct, click once and verify only transfer integrity from the filesystem:

1. Poll `%USERPROFILE%\Downloads` for new or recently modified PDFs and temporary download files.
2. Also check the target PDF directory in case a helper already moved the file.
3. Identify the candidate by timestamp, title/author substring when available, and expected queue sequence.
4. Wait until the file is stable: size is unchanged across at least two checks and no browser temporary suffix remains.
5. Reject zero-byte files.
6. Read the first five bytes and require `%PDF-`.
7. Only after those checks, move/rename the file and mark the queue row complete.

Do not open the PDF in Chrome, a PDF reader, renderer, OCR tool, or parser to reconfirm bibliographic identity. The result/detail-page checks already establish identity; the filesystem checks establish successful transfer. If the file fails size/header validation, keep the row pending or failed with a precise remark. Do not overwrite a good existing target PDF unless the user explicitly asks.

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

Process 10-20 papers per batch after calibration:

- At batch start, run a status-aware summary and choose only pending, eligible rows without valid target PDFs.
- Keep every browser search/detail/download sequential and independently verified. Isolate fuzzy searches, fallbacks, case checks, no-result rows, and hidden verification events so one exception does not stop the rest.
- After every outcome, append a small task-local batch manifest record with sequence, title, search mode, result/detail checks, source file, target file, and status.
- Move/rename independent files efficiently after they are unambiguously associated with queue rows. Parallelize only independent filesystem work, never browser identity checks or writes to a shared workbook/JSON/log.
- At the 10-20 row checkpoint, update Excel, regenerate queue/status JSON, append the technical log, and run coverage checks sequentially.
- Sync immediately before any long pause, manual CAPTCHA handoff, browser restart, or final response.

Before search and before writing, check sequence, queue status, target path, and existing log entry. A rerun must not redownload a valid PDF or append duplicate records. Do not put an entire 10-20 paper batch inside one long browser call.

## Recommended Queue Tool Contract

Prefer a small queue tool layer with these artifacts:

- `queue.xlsx`: authoritative human-readable queue.
- `queue.json`: machine-readable copy regenerated from the workbook.
- `status.json`: resumable runtime state, including attempted rows, last batch, missing PDFs, and file validation results.
- `log.md`: append-only technical log with successes, failures, recovery decisions, and final audit.

Prefer helper interfaces with these behaviors:

- `summary`: print queue total, status counts, target PDF count, missing PDFs only for rows marked downloaded, unexpected/duplicate PDFs, excluded/no-PDF/pending rows, zero-byte files, header failures, and min/max PDF size.
- `sync-pdfs`: reconcile target PDF files against queue sequence numbers and update status JSON.
- `next`: return the next pending rows for a requested batch size.
- `move-latest`: locate the latest stable PDF, validate `%PDF-`, move with cross-drive fallback, and return source/destination metadata.
- `mark`: update one row's status/remark and regenerate JSON or mark it dirty for the next batch sync.

If the exact helper names do not exist, reproduce these checks with the existing scripts and small local commands.

## Queue And File Rules

- Final filename should use queue sequence, journal, queue year, and queue title.
- Use queue year even when CNKI's publication date year differs.
- Normalize Windows-invalid filename characters. In the prior task, Chinese/full-width colon in titles was replaced with `_`; full-width question marks and Chinese quotes were kept.
- Keep source workbooks and literature-review folders read-only. Store queue/PDF/log/audit artifacts under one dedicated download workspace and temporary artifacts under the project's designated temp/archive folder.
- Treat `%USERPROFILE%\Downloads` as transient. Identify the task file by time/name/manifest and never delete or move unrelated downloads.
- After each successful PDF:
  - move/rename PDF,
  - mark Excel status `已下载(PDF)`,
  - write a short remark,
  - add/update the batch manifest,
  - regenerate JSON and append the technical log at the checkpoint or before interruption,
  - close or leave no detail tab.
- Before marking a success, require a real target PDF with non-zero size and `%PDF-` header.
- Before processing, skip a row whose valid target PDF and completed status already agree. Do not duplicate its log entry.
- If no PDF exists:
  - verify via search and/or detail page,
  - mark Excel status `未下载(无PDF)`,
  - explain why in remarks and the log.
- If excluded as case research, mark `排除(案例研究)` and record the detail-page evidence; do not classify it as a missing PDF.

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
- `排除(案例研究)`
- `下载失败(待重试)` or the task's equivalent retryable status

Common remark for success:

`结果页与详情页题名/作者/期刊/年份一致；详情页PDF下载成功；文件稳定、非空且以%PDF-开头；已移入目标目录；未打开PDF复核`

Common remark for same-tab success:

`结果页与详情页核对通过；同标签打开详情页并下载PDF；文件落盘校验通过；不保留详情页标签`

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
- Rows marked `已下载(PDF)` whose PDF is missing.
- PDFs whose sequence belongs to a non-downloaded/excluded row.
- Duplicate PDF sequences or filenames.
- File-header result for target PDFs.
- Zero-byte file count/list.
- Minimum and maximum PDF file size.
- Counts/lists for pending, no-PDF, excluded-case, and retryable-failure rows.

Do not report an excluded-case or confirmed no-PDF row as a missing download. If pending rows remain, state whether they are blocked by visible verification, retryable failures, or still unattempted.
