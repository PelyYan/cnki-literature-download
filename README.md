# CNKI Literature Download Skill

这是一个用于协作完成中国知网（CNKI）文献检索、PDF 下载、Excel/JSON 队列维护和技术日志记录的 Codex skill。

它的目标不是“全自动爬取知网”，而是在人已登录、可见、可中断、可人工处理验证的流程中，帮助减少重复操作、降低误下载概率，并把下载状态可靠地同步回本地队列。

## 本次主要更新（v0.2.0，2026-06-29）

本版基于一次 195 篇中文论文 PDF 下载任务的完整复盘，重点提升稳定性、续跑能力和最终交付核查质量。

- 默认从 CNKI 高级检索页进入详情页，不再默认使用 `detail.aspx` 直链；直链更容易触发安全验证，只作为恢复或检查手段。
- 固化“篇名 + 期刊名称”精确检索流程；当期刊字段或联想框干扰检索时，可用精确篇名兜底，但必须核对结果标题完全一致、期刊匹配、详情页信息一致。
- 明确不依赖浏览器下载事件。点击 `PDF下载` 后，以 `%USERPROFILE%\Downloads` 和目标 PDF 目录中的真实文件为准。
- 下载后必须验证文件稳定、大小非 0、文件头为 `%PDF-`，再移动、重命名并更新队列。
- `scripts/move_latest_pdf.py` 新增稳定性等待、PDF 文件头校验和跨盘 `copy + verify + unlink` 移动兜底。
- `scripts/verify_queue.py` 新增坏 PDF 头、0 字节文件、最小/最大文件大小等终交付审计字段。
- 推荐 10-15 篇一批执行下载、同步和 summary，便于中断后续跑。
- 明确禁止用结果页泛化“下载”按钮替代详情页 `PDF下载`，避免误下 CAJ。
- 在 `references/cnki_workflow.md` 中补充可复现的检索兜底、文件验证、跨盘移动、批次同步和最终审计流程。

## 前置条件

使用前建议准备：

1. Codex 本地环境
   - 已启用 Codex skill 机制。
   - 已启用可控制用户 Chrome 会话的 Chrome 插件/能力。
   - 本 skill 放在本机 Codex skills 目录中，例如：

     ```text
     C:\Users\<你的用户名>\.codex\skills\cnki-literature-download
     ```

2. 知网访问条件
   - 用户本人已在 Chrome 中登录可访问 CNKI 的账号或机构网络。
   - 如果搜索或下载过程中出现安全验证、拼图验证、登录确认等，需要用户手动完成。
   - 本 skill 不绕过验证码、不读取账号 Cookie、不处理密码。

3. 本地队列和输出目录
   - 一个待下载文献队列 Excel，建议至少包含：
     - `序号`
     - `状态`
     - `期刊`
     - `论文题目`
     - `作者`
     - `年份`
     - `CNKI链接`
     - `备注`
   - 一个用于保存 PDF 的目标目录。
   - 推荐同时维护 JSON 队列备份、运行状态 JSON 和 Markdown 技术日志。

4. Python 环境
   - 能运行 `python`。
   - 需要 `openpyxl` 读写 Excel。
   - skill 自带脚本：
     - `scripts/verify_queue.py`
     - `scripts/update_queue_status.py`
     - `scripts/move_latest_pdf.py`

## 典型用法

可以在 Codex 中这样调用：

```text
用 $cnki-literature-download 继续这个知网文献下载队列：
队列表是 E:\...\文献下载队列.xlsx
PDF 保存到 E:\...\pdf
技术日志写到 E:\...\CNKI_下载技术日志.md
我会在 Chrome 里手动处理验证码。
```

推荐流程：

1. 先核验本地队列和 PDF 目录。

   ```powershell
   python scripts/verify_queue.py --queue "path\to\queue.xlsx" --target-dir "path\to\pdf-folder"
   ```

2. 在 Chrome 中打开知网高级检索页。

   ```text
   https://kns.cnki.net/kns8s/AdvSearch?classid=YSTT4HG0
   ```

3. 对每篇文献按“篇名 + 期刊名称”精确检索。

   每次检索前都要确认第二行字段是“篇名”，第三行字段是“期刊名称”。知网页面有时看起来是“篇名”，但提交后仍按“作者”检索，所以检索后还要检查结果页的“检索范围”。

4. 进入详情页后点击 `PDF下载`。

   不要在结果页直接点泛化的“下载”，否则可能得到 CAJ 文件。

5. 下载后检查真实落盘文件。

   浏览器下载事件可能超时，但 PDF 实际已经落盘。以本地文件为准：

   ```powershell
   python scripts/move_latest_pdf.py `
     --target-dir "path\to\pdf-folder" `
     --seq 24 `
     --journal "统计研究" `
     --year 2025 `
     --title "全球数字服务贸易依赖网络的动态演变与动力机制研究" `
     --must-contain "全球数字服务贸易依赖网络"
   ```

   该脚本会等待 PDF 稳定、验证 `%PDF-` 文件头，并在跨盘移动时使用复制、验证、删除源文件的兜底策略。

6. 更新 Excel 队列并重新生成 JSON。

   ```powershell
   python scripts/update_queue_status.py `
     --queue "path\to\queue.xlsx" `
     --seq 24 `
     --status "已下载(PDF)" `
     --note "详情页PDF下载成功；已移动到目标目录；下载后已关闭详情页" `
     --json-out "path\to\download_queue.json"
   ```

7. 每 10-15 篇做一次批次同步和 summary。

   记录成功、失败、人工验证、无 PDF、误匹配纠正、跨盘移动等信息，便于中断后续跑。

8. 最终交付前运行固定审计。

   核查队列总数、状态分布、PDF 数量、缺失序号、坏文件头、0 字节文件、最小/最大文件大小，以及是否仍有 pending。

## 常见风险

- 旧 CNKI Article 链接可能 404。
- `detail.aspx` 直链更容易触发安全验证，不适合作为默认入口。
- 结果页“下载”可能拿到 CAJ，不应替代详情页 `PDF下载`。
- 期刊候选框可能遮挡或截获“检索”按钮。
- 高级检索字段可能隐藏地变成“作者”，必须检查结果页检索范围。
- 浏览器下载事件可能超时，实际 PDF 已经落盘。
- 只有 CAJ、没有 PDF 的条目应标记为 `未下载(无PDF)`，不要自动下载 CAJ。
- 从 `Downloads` 跨盘移动到 `E:\...`、NAS 或其他卷时，普通 rename 可能失败，需要复制后验证。

## 文件结构

```text
cnki-literature-download/
  SKILL.md
  README.md
  scripts/
    move_latest_pdf.py
    update_queue_status.py
    verify_queue.py
  references/
    cnki_workflow.md
```

核心执行说明在 `SKILL.md`，更细的复现流程和踩坑记录在 `references/cnki_workflow.md`。

## 说明

这个 skill 来自真实 CNKI 下载任务的复盘，不保证适配所有 CNKI 页面变化、机构账号状态或文献类型。验证码、登录、权限确认等仍然需要用户自己处理。

欢迎根据新的失败场景、队列表结构、PDF/CAJ 判断问题或批量下载任务继续补充。
