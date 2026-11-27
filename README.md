# yiban-exam（易班 · 优课课群任务与在线考试）

[![license: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)](#安装与前置准备)
[![Node](https://img.shields.io/badge/Node-22%2B-339933?logo=node.js&logoColor=white)](#安装与前置准备)

> 易班优课（`yooc.me`）**课群六大板块 + 在线考试**全流程自动化 **Agent Skill**：专题课程刷完成、智信论坛回复+点赞、学习文库批量下载、在线考核按资料逐题找条款作答与全量复验、调查问卷投票、在线作业提交。全程复用你**已登录的浏览器**，凡不可逆操作（如交卷）绝不越权代点。

遵循 Agent Skills 规范，供 [WorkBuddy](https://www.workbuddy.cn)、Claude Code、Cursor、Antigravity 等支持 Skill 的 AI Agent 加载使用（不是独立开箱即用的桌面程序）。

> **说明**：仓库原名 `yiban-exam` 最初只覆盖在线考试；现已扩展为易班优课课群六大板块的总入口，原有考试全套脚本完整保留。

---

## 六大板块与完成判据

| # | 板块 | 页面入口 | 判定「已完成」的证据 |
|---|---|---|---|
| ① | **专题课程** | `/group/<gid>/courses` | 点「显示进度」后每门显示 `学习状态：已完成` |
| ② | **智信论坛** | `/group/<gid>/topics` | 话题页出现自己的楼层 + 点赞数 `+1` |
| ③ | **学习文库** | `/group/<gid>/documents` | 资料文件落盘到本地（**直接下载，不搞停留阅读**） |
| ④ | **在线考核** | `/group/<gid>/exams` | 逐题按资料勾选并全量复验，**不代交卷**（交卷后分数达标） |
| ⑤ | **调查问卷** | `/group/<gid>/surveys` | 列表入口由「进入投票」变「查看投票」，详情页橙色回显 |
| ⑥ | **在线作业** | `/group/<gid>/homeworks` | 刷新详情页后编辑框仍保留自己提交的内容 |

---

## 三条硬边界

1. **绝不代交卷**：交卷 / 提交试卷不可逆，脚本只负责勾选选项与全量复验，完成后明确告知「已全部作答、未交卷」，由你人工确认后点提交。论坛回复、问卷投票、在线作业仅在用户点名要求时才提交。
2. **不编造、不硬猜答案**：每道题须在资料中指出条款依据（行号 + 原句）；查不到的题标注 `推断` 并单独列出，绝不静默蒙混。
3. **按选项原文匹配，不按字母或下标**：平台会打乱选项顺序，整卷型甚至打乱题序；脚本一律按题干与选项文本定位匹配。

---

## 安装与前置准备

### 前提条件

- **Python 3.9+**（处理 PDF 资料时需安装 `pypdf`：`pip install pypdf`）
- **Node.js 22+**（供前置 `web-access` 的 CDP Proxy 使用）
- **Chrome / Edge 浏览器**：提前在浏览器中登录 [易班网 `www.yiban.cn`](https://www.yiban.cn/)，并在地址栏打开 `chrome://inspect/#remote-debugging`（Edge 为 `edge://inspect/#remote-debugging`），勾选 **Allow remote debugging for this browser instance**。

### 1. 安装前置 Skill（必需）：`web-access`

本 Skill 不接触账号密码，复用你已登录浏览器的调试端口（优课通过易班网的 SSO 票据免密登录）。先安装 [`web-access`](https://github.com/eze-is/web-access) 并确认环境可用：

```bash
node "$HOME/.workbuddy/skills/web-access/scripts/check-deps.mjs"
# 确认看到 browser: ok 与 proxy: ready
# 注：Windows 上 proxy 子进程可能随单次 shell 退出被回收，Agent 运行时需后台常驻保活
```

### 2. 安装本 Skill

```bash
# WorkBuddy 目录示例（其他 Agent 请替换为对应的 skills 目录，如 ~/.claude/skills/yiban 或 ~/.gemini/config/skills/yiban）
git clone https://github.com/SamBUFF/yiban-exam.git \
  "$HOME/.workbuddy/skills/yiban"
```

---

## 使用方法（复制话术给 Agent）

提前在浏览器登录易班网后，把优课课群链接（或邀请链接）连同下面话术发给 Agent 即可：

```text
用易班（yiban）skill 完成这个优课课群的任务：
<粘贴优课课群链接，如 https://www.yooc.me/group/xxxx/...>

按顺序做完：专题课程、智信论坛回复+点赞、学习文库下载、在线考核、调查问卷、在线作业。
注意：在线考核只依据学习资料作答并全量复验，不要帮我交卷；做完给我每项完成证据和《考试答案清单.md》。
```

### 常用玩法切换

无需每次做全套，直接按需点名（Agent 只做你指定的项，不擅自扩面）：

| 场景 | 话术示例 |
|---|---|
| **只做在线考试（配本地资料）** | 「帮我做这个优课在线考核 `<考试链接>`，参考我本地的 `学生手册.docx` / `资料.pdf`，逐题标出处、只勾选不交卷」 |
| **只刷课程 + 下载文库** | 「只把这个课群的专题课程刷到已完成，并把学习文库里的资料全部下载到本地」 |
| **只做论坛 / 问卷 / 作业** | 「帮我完成这个课群的智信论坛回复+点赞、课群投票和在线作业（正式提交前先给我看草稿）」 |
| **只核查当前完成情况** | 「帮我检查这个课群六大板块目前哪些已完成、哪些还漏着，先不要执行写操作」 |

---

## 工作流与脚本命令参考

> 日常使用时由 Agent 自动调用；如需手动调试或单独跑考试脚本，可参考以下链路：

```text
登录(SSO免密) → 进课群 → ①课程 ②论坛 ③文库 ④考试 ⑤问卷 ⑥作业 → 逐项取证 → 报告
考试链路：资料(docx/pdf/课程文章) → 依据文本 → 拉全卷 → 逐题找条款 → 注入勾选 → 另发一次 eval 复验 → 人工交卷
```

```bash
SK="$HOME/.workbuddy/skills/yiban"

# 1. 查看浏览器标签页，获取目标 tab ID (<TID>)
curl -s http://localhost:3456/targets

# 2. 学习文库：直接批量下载（带 Cookie 跟 301，不搞停留阅读）
python "$SK/scripts/doc_download.py" --tid <TID> --gid <gid> --out 文库资料

# 3. 抓课群「站外课程」正文（可一并作为考试依据）
python "$SK/scripts/fetch_articles.py" --tid <TID> --gid <gid> --out 课程正文.txt

# 4. 资料转每段一行的依据文本（PDF 需先 pip install pypdf）
python "$SK/scripts/pdf_to_text.py" 依据.txt 文库资料/*.pdf
# 或 docx：python "$SK/scripts/docx_to_text.py" 学生手册.docx 依据.txt

# 5. 拉取全卷（整卷型用 whole_paper.py；逐题型用 fetch_paper.py）
python "$SK/scripts/whole_paper.py" --tid <TID> --dump --json paper.json

# 6. 注入作答（永不自动提交）
python "$SK/scripts/whole_paper.py" --tid <TID> --answers answers.json

# 7. 另发一次 eval 全量复验（React 异步渲染必须分两次读取）
python "$SK/scripts/whole_paper.py" --tid <TID> --verify --answers answers.json
```

最终产出 `考试答案清单.md`：包含题号、题目摘要、所选答案与**资料条款出处**。

---

## 目录结构

```text
yiban-exam/
├── SKILL.md                    # Agent Skill 主指令与六大板块操作规范
├── workbuddy.json              # Skill 显示元信息
├── references/
│   ├── group-tasks.md          # 六大板块逐项结构、选择器与已知陷阱
│   ├── platform-yooc.md        # 优课 API、DOM 结构与鉴权说明
│   ├── answer-matching.md      # 选项文本匹配算法（防包含关系误匹配等）
│   └── document-evidence.md    # docx / pdf 文本提取与条款检索策略
└── scripts/
    ├── doc_download.py         # 学习文库批量下载（读 Cookie + 跟 301 + 按标题命名）
    ├── fetch_articles.py       # 抓取课群「站外课程」文章正文
    ├── whole_paper.py          # 整卷型考试：--dump / --answers / --verify
    ├── auto_answer.py          # 逐题型考试：作答 / 复验 / 抓卷 / 单题改选
    ├── exam_lib.py             # CDP 原语 + 优课 DOM 封装
    ├── inject.js               # 逐题型注入页面的 window.__Y
    ├── fetch_paper.py          # 从 performance 提取试卷 API 并拉取全卷
    ├── docx_to_text.py         # docx → 每段一行
    ├── pdf_to_text.py          # pdf → 每段一行（多文件 ### FILE: 分隔）
    └── grep_evidence.py        # 多关键词 AND 检索 + 行号区间
```

---

## 常见踩坑

| 现象 | 原因与处理 |
|---|---|
| 课群页能打开但按钮是「加入课群」 | 优课未登录。从已登录的 `yiban.cn` 取 `yiban_account/sso` 跳转即可，不要在 login 页输密码 |
| 课程列表看不到「已完成」 | 没点 `#show_process`（「显示进度」），点击后 URL 应含 `show_process=1` |
| 文库页 `urllib` 拉到空列表 | 列表为客户端渲染，必须通过浏览器 navigate + eval 读取 DOM |
| 浏览器内 `fetch` 下载失败 / 不落盘 | Chrome 会静默丢弃；改用带 Cookie 的 curl/urllib 并加 `-L` 跟随 301 到 `d2.yooc.me` |
| 论坛提交后内容为空 | 只调用了 TinyMCE `setContent` 没调用 `triggerSave()`；同时需通过图片验证码 `#code_1` |
| 作业提交按钮找不到 | 按钮是 `input.submit-hw`（class 而非 id，且 `innerText` 为空），不能按按钮文字查找 |
| 问卷提交后看不到结果页 | 页面变只读态即已提交成功，列表入口会变为「查看投票」 |
| `/eval` 返回空 body，Python 报 JSON 解析错误 | 目标 tab 已被关闭；`/info?target=` 返回 `{}` 即确诊，重新查 `/targets` |
| 整卷型 `answers` 报 `MISS` | 选项匹配要求归一化后**精确相等**，不吃子串，需写完整选项原文 |
| 点完选项立刻读 `checked` 仍是旧值 | React 异步渲染，复验必须另发一次 `--verify`（独立 eval） |
| 试卷接口里返回的 `answer` 字段 | 属于占位 / 干扰字段，绝不能直接抄用 |
| 遇到数美（`fengkongcloud`）滑块 / 点选验证 | 纯 JS `el.click()` 无法通过 `event.isTrusted` 校验，需人工完成验证 |

---

## 免责声明

本项目仅供**个人学习效率辅助与技术研究**用途，作答结果须由使用者自行复核后再决定是否交卷。使用前请确认符合所在学校的纪律要求与平台服务条款；自动化操作可能被平台判定为异常行为，由此产生的后果由使用者自行承担。

[MIT](LICENSE) © 2026 SamBUFF
