# CNKI Literature Download Skill

这是一个用于协作完成中国知网（CNKI）文献检索、PDF 下载、Excel/JSON 队列维护和技术日志记录的 Codex skill。

它的目标不是“全自动爬取知网”，而是在人已登录、可见、可中断、可人工处理验证的流程中，帮助减少重复操作、降低误下载概率，并把下载状态可靠地同步回本地队列。

## 本次主要更新（v0.3.0，2026-07-05）

本版基于一次 30 篇代际流动性中文论文 PDF 下载任务的复盘，重点提升首篇成功率、CNKI 入口稳定性、期刊匹配鲁棒性和 Chrome 故障恢复能力。

- 新增 CNKI 期刊高级检索入口校准：从 `https://kns.cnki.net` 起步，经 `总库` → `学术期刊` → `检索` → `高级检索` 发现入口；校验页面必须包含 `期刊名称`、`来源类别`、`出版年度`，避免误入总库高级检索。
- 保留 `https://kns.cnki.net/kns8s/AdvSearch?classid=YSTT4HG0` 作为校准成功后的快速入口，但不再把固定 URL 当成唯一入口。
- 新增三阶段下载节奏：先试 1 篇完整跑通，再小试 5 篇覆盖不同期刊和特殊标题，最后才进入大批量；大批量仍按每篇独立落状态执行。
- 固化首篇试跑模板：强制第二行 `篇名`、第三行 `期刊名称`，用剪贴板粘贴，读取输入框和行标签，核验结果页与详情页，再从详情页下载 PDF。
- 新增“期刊联想污染”规则：例如《世界经济》被联想到《世界经济研究》时，不提交错误期刊条件，改用精确题名 fallback，并要求结果页和详情页题名/期刊都匹配。
- 新增《经济学（季刊）》宽松匹配：`经济学（季刊）`、`经济学(季刊)`、`经济学季刊` 视为等价，但题名仍必须完全一致。
- 明确短浏览器调用原则：不把点击、截图、大 DOM 读取、下载等待和文件检查塞进一个长调用；每篇下载后立即更新 Excel/JSON/status/log。
- 补充 Chrome 与 Codex 重启判断：页面或扩展卡住优先重启 Chrome；控制运行时无法列标签、最小 JS 探测失败或 `Transport closed` 时重启 Codex。
- 强化验证码判断：DOM 里有 `安全验证` 文案不代表真的有验证码，必须检查视口位置、可见性和截图。
- 继续保留 PDF 落盘校验：不依赖浏览器下载事件，必须验证真实文件稳定、非 0、文件头为 `%PDF-` 后再移动和标记完成。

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

2. 在 Chrome 中校准知网期刊高级检索入口。

   推荐从 `https://kns.cnki.net` 起步，按页面路径进入：

   ```text
   总库 → 学术期刊 → 检索 → 高级检索
   ```

   自动化时优先读取页面 `href` 后导航。校准成功后，快速入口通常是：

   ```text
   https://kns.cnki.net/kns8s/AdvSearch?classid=YSTT4HG0
   ```

   但必须确认页面是期刊高级检索，包含“期刊名称 / 来源类别 / 出版年度”。

3. 先试跑 1 篇，再小试 5 篇，最后再扩大范围。

   首篇必须完整跑通 Chrome 连接、知网检索、结果页核验、详情页核验、PDF 下载、文件移动、PDF 头校验和队列状态更新。

4. 对每篇文献按“篇名 + 期刊名称”精确检索。

   每次检索前都要确认第二行字段是“篇名”，第三行字段是“期刊名称”。知网页面有时看起来是“篇名”，但提交后仍按“作者”检索，所以检索后还要检查结果页的“检索范围”。

   填入期刊后必须读取输入框实际值。如果 CNKI 把期刊名联想到另一个期刊，不要提交错误条件；改用精确题名检索，并在结果页和详情页双重核验期刊。

5. 进入详情页后点击 `PDF下载`。

   不要在结果页直接点泛化的“下载”，否则可能得到 CAJ 文件。

6. 下载后检查真实落盘文件。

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

7. 更新 Excel 队列并重新生成 JSON。

   ```powershell
   python scripts/update_queue_status.py `
     --queue "path\to\queue.xlsx" `
     --seq 24 `
     --status "已下载(PDF)" `
     --note "详情页PDF下载成功；已移动到目标目录；下载后已关闭详情页" `
     --json-out "path\to\download_queue.json"
   ```

8. 每篇完成后立刻落状态，每 10-15 篇做一次 checkpoint summary。

   记录成功、失败、人工验证、无 PDF、误匹配纠正、跨盘移动等信息，便于中断后续跑。

9. 最终交付前运行固定审计。

   核查队列总数、状态分布、PDF 数量、缺失序号、坏文件头、0 字节文件、最小/最大文件大小，以及是否仍有 pending。

## 常见风险

- 旧 CNKI Article 链接可能 404。
- `detail.aspx` 直链更容易触发安全验证，不适合作为默认入口。
- 结果页“下载”可能拿到 CAJ，不应替代详情页 `PDF下载`。
- 期刊候选框可能遮挡或截获“检索”按钮。
- 期刊候选框可能把短刊名自动替换成相近刊名，例如把《世界经济》替换成《世界经济研究》。
- 《经济学（季刊）》可能出现中英文括号或无括号写法差异，应做期刊名规范化，但不能放宽论文题名匹配。
- 高级检索字段可能隐藏地变成“作者”，必须检查结果页检索范围。
- 浏览器下载事件可能超时，实际 PDF 已经落盘。
- 只有 CAJ、没有 PDF 的条目应标记为 `未下载(无PDF)`，不要自动下载 CAJ。
- 从 `Downloads` 跨盘移动到 `E:\...`、NAS 或其他卷时，普通 rename 可能失败，需要复制后验证。
- DOM 里出现隐藏的 `安全验证` 文案不一定是可见验证码，必须结合元素位置、可见性和截图判断。
- 长浏览器调用超时后，Chrome 扩展或 Codex 控制链路可能卡住；恢复前先做最小连接测试，再继续队列。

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
