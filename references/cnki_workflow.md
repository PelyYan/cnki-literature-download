# CNKI Workflow Reference

## Stable Browser Pattern

- Use the user's Chrome session when institutional login or manual verification matters.
- Start from CNKI Advanced Search: `https://kns.cnki.net/kns8s/AdvSearch?classid=YSTT4HG0`.
- Search with exact `篇名` plus exact `期刊名称`.
- Stable inputs seen in the 2026-06-11 task:
  - Title input: `css=#gradetxt input[data-tipid="gradetxt-2"]`
  - Journal input: `css=#gradetxt input[data-tipid="gradetxt-3"]`
  - Year placeholders: `起始年`, `结束年`
- Use explicit `css=` prefixes; selector parsing may misread plain CSS as XPath.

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

Journal-name suggestions can cover or intercept the search button. Click a nearby blank area to dismiss the dropdown before clicking `检索`.

### Detail Page Entry

Do not click result-page `下载`; it can download CAJ. Use the result title link to enter the detail page, then click `PDF下载`.

If clicking the title does not open a detail page, read the title link `href`. If a new tab cannot be controlled, navigate the current tab directly to that `href`.

### Download Event Timeouts

The browser automation download event often times out even after a successful PDF download. Always check `%USERPROFILE%\Downloads` for the newest matching PDF before declaring failure.

### CAPTCHA And Security Challenges

If a verification popup is visible, stop and ask the user to complete it. DOM snapshots may show Tencent CAPTCHA remnants even when the user sees no popup; rely on visible state and screenshots.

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
