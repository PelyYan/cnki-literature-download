# CNKI Literature Download Skill

这是一个面向中国知网（CNKI）中文期刊 PDF 下载任务的 Codex skill。它使用用户已经登录的 Chrome 会话，完成受控检索、结果页与详情页核对、PDF 下载、Excel/JSON 队列维护、文件重命名以及技术日志记录。

它不是绕过知网验证的爬虫。可见验证码、登录确认和权限验证必须由用户处理；skill 不读取 Cookie、密码或其他私密浏览器数据。

## v0.4.0 更新（2026-08-05）

本版来自一次 446 篇产业链文献队列、首批 116 条实际处理流程的复盘，重点修正知网页面变化并提升批量效率。

- 固定从期刊高级检索页开始：`https://kns.cnki.net/kns8s/AdvSearch?classid=YSTT4HG0`。
- 每次检索前强制确认 `篇名` 与 `期刊名称` 分别输入。
- 强制取消 `网络首发` 和 `中英文扩展`；普通取消操作失效时，在确认已勾选后使用键盘 `Space` 切换，并读取真实 checkbox 状态复核。
- 检索后以结果页 `检索范围` 为准；若回显为 `第一作者`、`作者` 或 `主题`，必须重置为 `篇名` 后重新检索。
- 建立检索降级顺序：精确题名＋精确期刊 → 精确题名 → 特殊破折号/索引问题下的题名模糊＋精确期刊。
- 增加案例研究排除门槛，同时明确题目写有“以……为例”不等于案例研究。
- 结果页和详情页书目信息、PDF 入口正确后，不再打开或渲染下载后的 PDF；仅检查文件稳定、非空及 `%PDF-` 文件头。
- 区分可见验证码和隐藏/离屏验证组件；隐藏组件或后台验证标签本身不构成人工阻塞。
- 稳定流程按每批 10—20 篇执行，异常论文单独隔离，Excel/JSON/日志顺序写入并防止重复记录。
- 审计逻辑改为状态感知：`排除(案例研究)` 和 `未下载(无PDF)` 不再被误报为缺失 PDF。
- 辅助脚本支持常见中文队列表头、幂等更新、四位序号、可选 CN ID 和 Windows PowerShell 安全 JSON 输出。

## 前置条件

- 已启用 Codex skill 机制和 Chrome 控制能力。
- 用户本人已在 Chrome 中登录 CNKI 或处于有效机构网络。
- Python 可用，并已安装 `openpyxl`。
- 已准备下载队列、PDF 目标目录和技术日志目录。

建议队列至少包含：

- `队列序号`或`序号`
- `状态`
- `题目`
- `期刊`
- `作者`
- `年份`
- `备注`
- 可选的 `CN ID`、`PDF路径`、`文件大小`和`文件校验`

## 安装

将仓库克隆到 Codex skills 目录：

```powershell
git clone https://github.com/PelyYan/cnki-literature-download.git `
  "$env:USERPROFILE\.codex\skills\cnki-literature-download"
```

在任务中调用：

```text
使用 $cnki-literature-download 继续这个知网 PDF 下载队列。
队列：E:\...\下载队列.xlsx
PDF：E:\...\01_PDF
日志：E:\...\下载技术日志.md
```

## 核心流程

1. 将源工作簿和上游文献调研目录设为只读，在项目下建立独立下载工作区。
2. 检查队列状态和已有 PDF，跳过状态与文件均完整的论文。
3. 打开期刊高级检索页，关闭普通信息弹窗。
4. 设置 `篇名`、`期刊名称`，分别输入题目和期刊；确认两个扩展选项均未勾选。
5. 点击 `检索` 后先核对 `检索范围`，再核对结果题名、作者、期刊和年份。
6. 从结果题名进入详情页，复核书目信息并执行案例研究排除判断。
7. 仅点击详情页 `PDF下载`，不使用结果页通用下载，不自动下载 CAJ。
8. 检查落盘文件稳定、非空并以 `%PDF-` 开头；无需打开 PDF 再次核对。
9. 移动和重命名 PDF，更新队列、JSON、批次清单和技术日志。
10. 每批 10—20 篇进行状态感知审计；暂停、验证码交接或浏览器重启前立即同步状态。

完整细节见 [`SKILL.md`](SKILL.md) 和 [`references/cnki_workflow.md`](references/cnki_workflow.md)。

## 检索规则

默认使用精确题名＋精确期刊。仅在以下情况下逐级降级：

1. 组合检索无结果或期刊联想污染：使用精确题名检索，并严格核对期刊、作者、年份和详情页。
2. 题目除普通 `——` 副标题分隔符外还含内部或混合 `-`、`—`，或者精确检索因标点/索引失败：使用题名模糊＋期刊精确。

普通题目不能统一改为模糊检索。任何降级模式都不得用相近论文代替目标论文。

## 案例研究排除

当任务要求排除案例研究时，以下设计应排除并记录证据：

- 单案例、多案例、纵向案例、探索性案例；
- 以访谈、扎根理论等为核心的案例研究或案例分析。

不能仅因题目出现“以……为例”而排除。若详情页目录显示数据与变量、计量或结构模型、回归、稳健性、机制或异质性检验，应按实证/模型论文继续处理。

## 辅助脚本

审计队列和 PDF：

```powershell
python scripts/verify_queue.py `
  --queue "path\to\queue.xlsx" `
  --target-dir "path\to\pdf-folder"
```

移动并重命名最新匹配 PDF：

```powershell
python scripts/move_latest_pdf.py `
  --target-dir "path\to\pdf-folder" `
  --seq 7 `
  --seq-width 4 `
  --cnid "CN0035" `
  --journal "经济管理" `
  --year 2026 `
  --title "技术溢出中的双重网络效应——基于创新网络-生产网络的统一分析框架" `
  --must-contain "技术溢出"
```

更新队列并生成同名 JSON：

```powershell
python scripts/update_queue_status.py `
  --queue "path\to\queue.xlsx" `
  --seq 7 `
  --status "已下载(PDF)" `
  --note "结果页与详情页核对通过；PDF落盘校验通过"
```

## 推荐状态

- `待下载`
- `已下载(PDF)`
- `未下载(无PDF)`
- `排除(案例研究)`
- `下载失败(待重试)`

网络错误、403、超时、页面异常和可见验证码不能记录为“零结果”。

## 文件结构

```text
cnki-literature-download/
├─ SKILL.md
├─ README.md
├─ LICENSE
├─ agents/
│  └─ openai.yaml
├─ scripts/
│  ├─ move_latest_pdf.py
│  ├─ update_queue_status.py
│  └─ verify_queue.py
└─ references/
   └─ cnki_workflow.md
```

## 安全边界

- 不绕过验证码或安全验证。
- 不读取密码、Cookie、local storage 等私密浏览器数据。
- 不在用户要求 PDF 时自动下载 CAJ。
- 不修改源调研工作簿，不将下载产物写入无关目录。
- 不移动或删除下载目录中的无关文件。
- 不因浏览器下载事件超时而直接判定失败，以实际落盘文件为准。
