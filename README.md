# 易班 · 优课课群任务与考试

> 易班优课（yooc.me）**课群**任务的端到端 Skill：专题课程刷完成、智信论坛回复+点赞、学习文库下载、在线考核按资料作答、课群投票提交、在线作业提交。全程复用你**已登录的浏览器**，凡不可逆操作（交卷 / 提交）先问一句。

这是一个 **Agent Skill**（`SKILL.md` + Python 驱动脚本），供支持 skill 机制的 AI Agent（如 [WorkBuddy](https://www.workbuddy.cn)）加载后按流程操作浏览器，不是开箱即用的独立程序。

> 前身是 [yiban-exam](https://github.com/SamBUFF/yiban-exam)（只覆盖在线考试）。现在扩成课群六大板块的总入口，考试那一套脚本原样保留。

---

## 六件套与完成判据

| # | 板块 | 入口 | 判定"完成"的证据 |
|---|---|---|---|
| ① | 专题课程 | `/group/<gid>/courses` | 点「显示进度」后每门 `学习状态：已完成` |
| ② | 智信论坛 | `/group/<gid>/topics` | 出现自己的楼层 + 点赞数 +1 |
| ③ | 学习文库 | `/group/<gid>/documents` | 文件落盘（**直接下载，不做停留阅读**） |
| ④ | 在线考核 | `/group/<gid>/exams` | 出分页分数 ≥ 目标分 |
| ⑤ | 调查问卷 | `/group/<gid>/surveys` | 入口「进入投票」→「查看投票」，详情页橙色回显 |
| ⑥ | 在线作业 | `/group/<gid>/homeworks` | 刷新编辑框仍是自己提交的内容 |

---

## 三条硬边界

1. **不代交卷。** 交卷 / 提交试卷不可逆，脚本只把选项选上，做完明确告诉你「已全部作答、未交卷」。
   论坛回复、问卷投票、作业提交这类**用户点名要提交**的才提交。
2. **不猜答案。** 每题必须能在依据里指出条款（行号 + 原句）。查不到就标 `推断`，单独列出，绝不静默。
3. **按文本匹配选项，不按字母也不按下标。** 平台会打乱选项顺序，整卷型连题目顺序也打乱。

---

## 工作流

```
登录(SSO) → 进课群 → ①课程 ②论坛 ③文库 ④考试 ⑤问卷 ⑥作业 → 逐项取证 → 报告
```

考试链路：`资料(docx/pdf/课程文章) → 每段一行的依据文本 → 一次拿全卷 → 逐题定答案(带出处) → 注入勾选 → 另发一次 eval 复验 → 用户自己交卷`

| 步骤 | 命令 |
|---|---|
| 登录优课 | 从已登录的 yiban.cn 取 `yiban_account/sso?access_token=…`，navigate 过去（免密） |
| 文库下载 | `python scripts/doc_download.py --tid <TID> --gid <gid> --out 文库资料` |
| 抓课程文章 | `python scripts/fetch_articles.py --tid <TID> --gid <gid> --out 课程正文.txt` |
| 资料转文本 | `pdf_to_text.py 依据.txt *.pdf` / `docx_to_text.py 学生手册.docx 依据.txt` |
| 拉全卷 | 整卷型 `whole_paper.py --tid <TID> --dump --json paper.json`；逐题型 `fetch_paper.py <TID> paper.json` |
| 注入作答 | `whole_paper.py --tid <TID> --answers answers.json` / `auto_answer.py --tid <TID> --answers answers.json` |
| 全量复验 | 加 `--verify`（另发一次 eval 回读，React 异步渲染必须分两次读） |

产出物是一份 `考试答案清单.md`：题号 / 题目摘要 / 所选答案 / **资料出处**。

---

## 安装

```bash
git clone https://github.com/SamBUFF/yiban-exam.git "$HOME/.workbuddy/skills/yiban"
```

### 依赖

| 依赖 | 说明 |
|---|---|
| **Python 3.9+** | 脚本只用标准库 + `pypdf`（PDF 场景）|
| `pypdf` | `pip install pypdf`，处理 PDF 资料时需要 |
| **web-access** Skill | 提供 CDP proxy，复用你已登录的浏览器 |

```bash
node "$HOME/.workbuddy/skills/web-access/scripts/check-deps.mjs"; echo KEEPER
# Windows 上 proxy 会随 shell 回收 → 用后台 shell 跑上面这条，并保活
SK="$HOME/.workbuddy/skills/yiban"
```

---

## 快速开始

```bash
# 1. 看标签页，拿到自己的 tab id
curl -s http://localhost:3456/targets

# 2. 文库：直接下（不要停留阅读）
python "$SK/scripts/doc_download.py" --tid <TID> --gid <gid> --out 文库资料

# 3. 考试：先判卷型，再拉全卷
python "$SK/scripts/whole_paper.py" --tid <TID> --dump --json paper.json

# 4. 依据文本 + 逐题找条款
python "$SK/scripts/pdf_to_text.py" 依据.txt 文库资料/*.pdf

# 5. 注入作答（永不提交）
python "$SK/scripts/whole_paper.py" --tid <TID> --answers answers.json

# 6. 另发一次 eval 复验
python "$SK/scripts/whole_paper.py" --tid <TID> --verify --answers answers.json
```

---

## 目录结构

```
SKILL.md
references/
  group-tasks.md        # 六大板块逐项结构、选择器与坑
  platform-yooc.md      # 优课 API 与 DOM 结构、鉴权方式
  answer-matching.md    # 匹配算法：包含关系误匹配等
  document-evidence.md  # docx/pdf 取文本与检索策略
scripts/
  doc_download.py       # 学习文库批量下载（读 Cookie + 跟 301 + 按标题命名）
  fetch_articles.py     # 抓课群「站外课程」文章正文
  whole_paper.py        # 整卷型考试：--dump / --answers / --verify
  auto_answer.py        # 逐题型考试：作答 / 复验 / 抓卷 / 单题改选
  exam_lib.py           # CDP 原语 + 优课 DOM 封装
  inject.js             # 逐题型注入页面的 window.__Y
  fetch_paper.py        # 从 performance 抠试卷 API 并拉全卷
  docx_to_text.py       # docx → 每段一行
  pdf_to_text.py        # pdf  → 每段一行（多文件 ### FILE: 分隔）
  grep_evidence.py      # 多关键词 AND 检索 + 行号区间
```

---

## 几个踩过的坑

| 现象 | 原因 |
|---|---|
| 课群页正常但按钮是「加入课群」 | 没登录。走 `yiban_account/sso`，别去 login 页要密码 |
| 课程列表看不到「已完成」 | 没点 `#show_process`（「显示进度」），点完 URL 应带 `show_process=1` |
| 文库页 `urllib` 拉到空列表 | 列表是**客户端渲染**，必须 navigate + eval 读 DOM |
| 下载链接 fetch 失败 / 不落盘 | Chrome 静默丢弃；用带 Cookie 的 curl/urllib，`-L` 跟 301 到 `d2.yooc.me` |
| 论坛提交后是空内容 | 只 `setContent` 没 `triggerSave()`；还要过图片验证码 `#code_1` |
| 作业提交按钮找不到 | 是 `input.submit-hw`（**class 不是 id**，`innerText` 为空），按文字找必失败 |
| 问卷提交后看不到结果 | 只读态就是提交成功；列表入口会变「查看投票」 |
| `/eval` 返回空 body，Python 报 `Expecting value: line 1 column 1` | tab 已被关闭。`/info?target=` 返回 `{}` 即确诊 |
| 整卷型 answers 报 `MISS` | 选项匹配是**精确相等**，不吃子串，要写完整选项原文 |
| 点完选项立刻读 `checked` 还是旧值 | React 异步渲染，复验必须另发一次 eval |
| 试卷接口返回的 `answer` 字段 | 是占位 / 干扰值，绝不能抄 |
| 数美（fengkongcloud）滑块 / 点选 | 纯 JS `el.click()` 过不了（校验 `event.isTrusted`），只能人工过 |

---

## 免责声明

本项目仅供**个人学习效率**用途，作答结果需由使用者自行确认后再交卷。使用前请确认符合所在学校的纪律与平台服务条款；自动化操作可能被平台判定为异常行为，由此产生的后果由使用者自行承担。

## License

[MIT](LICENSE) © 2026 SamBUFF
