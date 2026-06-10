# CNKI Literature Download Skill

这是一个用于协作完成中国知网（CNKI）文献检索、PDF 下载、Excel 队列维护和技术日志记录的 Codex skill。

它来自一次真实的中文 A2 及以上期刊“服务贸易”文献下载任务：通过用户已登录的 Chrome/知网页面逐篇检索，遇到验证码由用户手动处理，下载完成后同步更新 Excel、JSON 和 Markdown 技术记录。

## 一、前置条件

使用这个 skill 前，建议准备好：

1. Codex 本地环境
   - 已安装并启用 Codex skill 机制。
   - 已启用可控制用户 Chrome 会话的 Chrome 插件/能力。
   - 本 skill 放在本机 Codex skills 目录中，例如：

     ```text
     C:\Users\<你的用户名>\.codex\skills\cnki-literature-download
     ```

2. 知网访问条件
   - 用户本人已在 Chrome 中打开并登录可访问 CNKI 的账号或机构网络。
   - 若搜索或下载过程中出现安全验证、拼图验证、登录确认等，需要用户手动完成。
   - 本 skill 不绕过验证码、不读取账号 Cookie、不处理密码。

3. 本地文件条件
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
   - 可选：一个 JSON 备份文件和一个 Markdown 技术日志。

4. Python 环境
   - 能运行 `python`。
   - 需要 `openpyxl` 读写 Excel。
   - skill 自带脚本包括：
     - `scripts/verify_queue.py`
     - `scripts/update_queue_status.py`
     - `scripts/move_latest_pdf.py`

## 二、怎么用

可以在 Codex 中这样调用：

```text
用 $cnki-literature-download 继续这个知网文献下载队列：
队列表是 E:\...\2020年以后_服务贸易文献下载队列.xlsx
PDF 保存到 E:\...\CNKI_2020以后服务贸易文献
技术日志写到 E:\...\CNKI_下载协作踩坑与成功经验.md
我会在 Chrome 里手动处理验证码。
```

典型流程是：

1. 先核验本地队列和 PDF 目录

   ```powershell
   python scripts/verify_queue.py --queue "path\to\queue.xlsx" --target-dir "path\to\pdf-folder"
   ```

2. 在 Chrome 中打开知网高级检索页

   ```text
   https://kns.cnki.net/kns8s/AdvSearch?classid=YSTT4HG0
   ```

3. 对每篇文献按“篇名 + 期刊名称”精确检索

   注意：每次检索前都要确认第二行字段是“篇名”，第三行字段是“期刊名称”。知网有时界面看起来是“篇名”，但提交后仍按“作者”检索，所以检索后还要检查结果页的“检索范围”。

4. 进入详情页后点击“PDF下载”

   不要在结果页直接点泛化的“下载”，否则可能得到 CAJ 文件。

5. 下载后检查 `Downloads` 目录

   浏览器下载事件可能超时，但 PDF 实际已经落盘。确认文件存在后再移动重命名：

   ```powershell
   python scripts/move_latest_pdf.py `
     --target-dir "path\to\pdf-folder" `
     --seq 24 `
     --journal "统计研究" `
     --year 2025 `
     --title "全球数字服务贸易依赖网络的动态演变与动力机制研究" `
     --must-contain "全球数字服务贸易依赖网络"
   ```

6. 更新 Excel 队列并重新生成 JSON

   ```powershell
   python scripts/update_queue_status.py `
     --queue "path\to\queue.xlsx" `
     --seq 24 `
     --status "已下载(PDF)" `
     --note "详情页PDF下载成功；已移动到目标目录；下载后已关闭详情页" `
     --json-out "path\to\download_queue.json"
   ```

7. 把成功经验和失败经验同步写入 Markdown 日志

   常见要记录的点包括：

   - 旧 CNKI Article 链接 404。
   - 结果页下载会拿到 CAJ。
   - 期刊候选框会挡住检索按钮。
   - 下载事件超时但 PDF 已落盘。
   - 高级检索字段可能隐藏地变成“作者”。
   - 只有 CAJ、没有 PDF 的条目应标记为 `未下载(无PDF)`。

## 三、说明与欢迎反馈

这个 skill 目前只是一个非常初步的版本，主要沉淀了一次具体任务中的经验，并不保证适配所有 CNKI 页面变化、所有机构账号状态或所有文献类型。

它的目标不是“全自动爬取知网”，而是帮助人在合规、可见、可中断的协作流程里减少重复操作和记录遗漏。验证码、登录、权限确认等仍然需要用户自己处理。

如果你在使用中发现更稳的检索方式、更多失败场景、不同队列表结构、PDF/CAJ 判断问题，或者希望扩展到批量摘要整理、参考文献提取、下载后自动生成综述表，欢迎提建议。我会根据后续实际使用情况不定期修改和完善。
