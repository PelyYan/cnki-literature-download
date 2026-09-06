# CNKI workflow reference

## Default and accepted tradeoff

One task, one queue, one download in flight. Prioritize continuous downloading over exhaustive per-file validation. Same-size copy corruption and another process creating the destination between existence check and copy are accepted limitations of this sequential workflow, not requirements to add hashes, locks or concurrency machinery. Detect the problems that basic final parsing can find and redownload them; later reading may reveal others. Hash equality would verify copying, not that the downloaded PDF itself is complete.

## Calibration and stable use

For known published journal papers, open `https://kns.cnki.net/kns8s/AdvSearch?classid=YSTT4HG0`. Initially confirm journal-specific fields (`期刊名称`, `来源类别`, `出版年度`), exact `篇名` and `期刊名称`, task years, and unchecked `网络首发` / `中英文扩展`. Confirm the result `检索范围` echoes the intended fields. These choices do not constrain topic discovery, online-first or cross-language requests.

Known selectors are hints to validate once, not guaranteed current APIs:

- title: `css=#gradetxt input[data-tipid="gradetxt-2"]`
- journal: `css=#gradetxt input[data-tipid="gradetxt-3"]`
- year placeholders: `起始年`, `结束年`
- folded-form control: `a.btn-unfold`
- detail PDF control: `a#pdfDown` or visible `PDF下载`

After one successful paper, keep the successful route and selector pattern. Reuse the same form when possible. Read the next results and search-scope echo together in a bounded extraction. Do not repeat full input/checkbox readbacks, fresh route discovery, screenshots or a separate calibration set for an ordinary batch. Inspect changed values when autocomplete is involved. Recheck affected controls after page changes, reset state or unexpected results. Never use results whose scope shows `第一作者`, `作者` or `主题` when title search was intended; reset the field and resubmit.

Use result metadata to identify the paper and its title link to enter the detail page. Confirm the detail title and PDF entry; only retrieve journal/year/author again if missing, ambiguous or conflicting. If new-tab control fails, use that observed title-link href in the controlled tab. Avoid constructing detail URLs or using the generic result-page download, which may return CAJ.

## Search exceptions

1. Start with exact title + exact journal and task years.
2. If there is no result, or a journal suggestion changes the input (for example `世界经济` to `世界经济研究`), try exact title only. Require a uniquely identified target with matching title, journal and year; consult authors/detail metadata to resolve uncertainty.
3. Use fuzzy title + journal only when punctuation/indexing plausibly explains exact-search failure. A normal `——` subtitle separator is not a reason to make every title fuzzy.
4. Trim whitespace; normalize full-/half-width parentheses and colons. `经济学（季刊）`, `经济学(季刊)` and `经济学季刊` can be equivalent. Do not remove substantive words or accept a partly similar journal. A punctuation-only title mismatch requires agreement on substantive title characters, author, journal and year.
5. Record no result, ambiguity or no PDF briefly and continue. Do not turn a failed query into a claim that CNKI has no PDF, or download a related paper instead.

Dismiss ordinary notice/suggestion popups without changing the route. A browser download-event timeout is not proof of failure: inspect the attributed download once before retrying. Hidden/offscreen CAPTCHA remnants alone require no user action. If a suspected challenge blocks interaction, check actual visibility or a screenshot; retry a PDF click at most once if the challenge is hidden and the page remains usable. Save progress and ask the user to complete a visible challenge.

## Requested case-study exclusion

Only apply when requested. Use detail title/abstract/method information to exclude an explicitly primary case-study design (`案例研究`, `案例分析`, `单案例`, `多案例`, `纵向案例`, or comparable interview/grounded-theory case design). A title containing `以……为例` or a subsidiary case section alone is insufficient; keep quantitatively/model-based papers when they satisfy the task. Record a short evidence note with `排除(案例研究)`.

## Files and moves

Keep source workbooks read-only and use a dedicated task queue and PDF directory. Name PDFs with queue sequence, journal, queue year and title; retain the queue year if CNKI displays a different publication date. The mover normalizes Windows-invalid characters. Downloads is transient; touch only the source attributed to the current paper by browser record or the unique newly created file. Multiple plausible candidates are an exception to resolve, not a reason to inspect every normal download repeatedly.

`move_latest_pdf.py` requires an explicit source. It waits for unchanged size/mtime across two samples, requires nonzero size and `%PDF-`, and refuses a pre-existing target by default. Same-volume moves use the ordinary move operation. Cross-drive copies compare destination size/header before removing the source; they do not compare full content hashes. Repair with `--overwrite` stages a basic-checked copy before replacing the known bad target, without full-file hashes. Do not independently repeat the script's checks. File stability/header alone cannot prove complete transfer or full readability.

After loading workspace dependencies, use its returned Python executable for these examples (`PYTHON` below denotes that executable, not a command to install):

```text
PYTHON scripts/move_latest_pdf.py --source SOURCE.pdf --target-dir PDF_DIR --seq 1 --journal JOURNAL --year 2024 --title TITLE
PYTHON scripts/update_queue_status.py --queue QUEUE.xlsx --updates BATCH.json
PYTHON scripts/verify_queue.py --queue QUEUE.xlsx --target-dir PDF_DIR --check-readable
```

## Short records and checkpoints

The task queue workbook and regenerated sibling JSON suffice; do not create a second state framework. Keep a short task-local batch record as outcomes occur so a crash does not lose the batch. Include sequence/status/target path and exception note if any. At 10–20 outcomes, feed the relevant status records to the updater, then write a count summary plus exceptions. No per-paper narrative proof is needed. Example `BATCH.json`:

```json
[
  {"seq": 1, "status": "已下载(PDF)", "note": ""},
  {"seq": 2, "status": "下载失败(待重试)", "note": "未出现下载文件"}
]
```

The updater reads the workbook once for modifications, saves once, and regenerates JSON once per batch. Its original `--seq 1 --status ... --note ...` form remains available for a single repair. Replaying an applied batch is idempotent. Do not run simultaneous writers. Preserve the task-local record until its queue update succeeds; replay it after interruption. If a file landed before its record was saved, reconcile its queue-sequence filename with the corresponding row before another download. Flush before a long pause, user CAPTCHA handoff, application restart or final answer.

Resume from the queue plus unapplied batch records. Skip completed entries with existing target files; do not parse all previous PDFs at every batch start. A one-time lightweight verifier summary helps reconcile uncertain resumed state. `未下载(无PDF)` and `排除(案例研究)` are intentional outcomes, not missing downloads. Use `待下载`, `已下载(PDF)`, `未下载(无PDF)`, `排除(案例研究)`, `下载失败(待重试)` or the task's existing equivalent statuses. A compact success note can be empty or `PDF已落盘`; completion means downloaded, not exhaustively validated.

## End-of-run review and repair

Run `verify_queue.py --check-readable` once at completion or a requested review/summary. It reports queue/status counts, missing downloaded sequences, unexpected/duplicate sequences, bad names, empty/header failures, and `unreadable_pdfs` from basic `pypdf` page-structure reading. `repair_pdf_sequences` combines missing downloaded files and detected malformed files. An encrypted file requiring a password is listed as unreadable, not asserted to be corrupt. Parsing does not render, OCR, inspect bibliographic identity or validate every text/image stream; a passing result is only a basic check. Without `--check-readable`, no PDF parser runs and `readability_checked` is false. Missing parser dependency is an unperformed check, not success.

Use the exception list to mark repair-needed rows and redownload missing/damaged papers once; `--overwrite` is for the corresponding known bad target only. Re-run the verifier over the repaired sequence range (`--min-seq` / `--max-seq`) and update successful repairs to `已下载(PDF)`. Investigate duplicate or unexpected files instead of blindly overwriting or deleting them. Keep unresolved failures listed with the reason; do not loop indefinitely or block unrelated papers. There is no automatic redownload engine.

Report downloaded count, exceptions, basic-review result (or unperformed reason), and remaining work. Keep technical evidence in the batch summary, not repeated in every row. A PDF later found damaged during actual reading can be added to the repair list.

## Recovery and encoding

When a page is stuck, first distinguish a page failure from a broken browser-control channel with one small probe. Do not keep clicking if tab listing/control itself fails. Save progress before any restart, obey the available tool's restart permissions, then validate the affected route/control steps once and resume. Ordinary pauses do not require a new pilot.

Use the workspace-dependency Python for PDF/Excel helpers. Read/write Chinese files as UTF-8; PowerShell reads use `Get-Content -Encoding UTF8`. Pass paths as arguments rather than embedding Chinese paths into piped Python source. Keep one-off helpers in the project's designated local temporary directory.
