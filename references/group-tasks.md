# 优课课群六大板块 · 实测细节（2026-11-23，课群 11008858）

课群页统一结构：左侧竖排导航 `课群课程 / 智信论坛 / 学习资料 / 在线考试 / 在线作业 / 课群投票`，
对应 URL `/group/<gid>/{courses,topics,documents,exams,homeworks,surveys}`。
React + SSR，类名是 `jsx-<hash>`，**不要写死类名**，用下列结构/文本锚点。

## 页头判定登录态

已登录：页头右侧是自己的昵称；未登录：`登录 注册` 两个链接 + 课群信息卡里 `加入课群` 按钮。

SSO 入口（在 yiban.cn 已登录的 tab 里取）：

```js
[...document.querySelectorAll("a")].map(a=>a.href).filter(h=>/yiban_account\/sso/.test(h))[0]
```

## ① courses（专题课程）

- 卡片：`div.detail[data-course-id]`，内含 `p.na`（标题）、`span.outside`（站外标记）、
  `a.start`（`学习课程`，href=`/group/<gid>/course/<cid>`）。
- 进度开关：`#show_process`（文本「显示进度」）；点后 URL 加 `?show_process=1`，
  每张卡多出 `学习状态：已完成 / 未完成`。
- 翻页：`?show_process=1&page=N`，每页 10 门。
- `a.start` 是 302 到站外新闻页，**点一次就记一次学习**；同 tab 会被顶走。
- 「站外」课没有站内播放器，不要去找视频进度条。

## ② topics（智信论坛）

- 列表：话题标题链 `a[href^="/group/<gid>/topics/"]`，右侧显示 `回应 / 点赞 / 浏览` 计数。
- 详情页结构：标题 + 作者行 → 正文 → `div.manage` 里 `span.dig`（点赞）/ `span.reply`（回复）→ 楼层 `1F/2F…`。
- 回复编辑器：`form.kq_content`，TinyMCE 实例 id `content_1`，隐藏 textarea 同名。
  **必须 `tinymce.get('content_1').setContent(...)`，提交前 `tinymce.triggerSave()`**，否则提交的是空串。
- 验证码：`#code_1` 输入框、图 `#captcha_img_1`（`https://www.yooc.me/captcha/image/<key>/`）、
  隐藏 key `#captcha_key_1`。图可直接 curl 下载，读码后填。`#no_yzm_check[data-yzm="0"]` 表示需要验证码。
- 提交：`#submit_1`（`input[type=submit]`，value=`发布`）。成功后 302 到 `.../topics/<id>-2`，
  `#error_1` 为空；新楼层在最后一页末尾，带自己的昵称与「删除」。
- 点赞：`span.dig`，点后计数 +1，class 追加 `dtop-animation`。

## ③ documents（学习资料 / 学习文库）

- 卡片：`li` → `p.title`（文件名）、`p.cap`（大小/访问数/时间）、`a[href$="/download"]`。
- **没有在线预览**：`/group/<gid>/document/<id>` 返回「页面无法找到」。
- 链接是客户端渲染的，服务端 HTML 里没有 → 列表必须用 eval 读 DOM。
- 下载：`/group/<gid>/document/<id>/download` → 301 到 `/group/<gid>/document/doc_download_file_2/<file>.pdf/<name>.pdf/`
  → 再 302 到 `https://d2.yooc.me/pdf….pdf?attname=…&e=…&token=…`。**必须跟随重定向 + 带 Cookie**。
- 页面上的「N次访问」会随下载增长，可作"确实读过"的旁证。

## ④ exams（在线考试）

- 列表卡：考试名 + `【进行中】/【已结束】`、题目数、总分、时长、`出题类型`（整卷型/逐题型）、
  `提交方式`（整卷提交/逐题提交）、`反复练习 允许N次`、时效区间、`开始考试` 按钮（href=`/group/<gid>/exam/<eid>/detail`）。
- 整卷型：`div.question-board` × N 同页渲染；选项 `ol > li > input`（radio/checkbox，`name=<subjectId>_1`）。
- 交卷后：卡片显示「考试已完成，本次成绩 X」「禁止查卷」「重做试卷（剩余N次）」。
- 详见 `platform-yooc.md` 与脚本 `whole_paper.py` / `auto_answer.py`。

## ⑤ surveys（课群投票 / 调查问卷）

- 列表：`进入投票` → `/group/<gid>/survey/<sid>`；已投过则变成 `查看投票`。
- 题目结构：`li.option` 内 `input[name=<题id>][value=<选项id>]` + `label[for=opt-<选项id>]`。
- 单选/多选混排；每题标题带「（必选）」。提交按钮：`button` 文本 `提交`。
- 提交后页面**转只读**：`li.option input` 数量归零、无按钮，选中项以橙色文字回显。

## ⑥ homeworks（在线作业）

- 列表：`li.released`，标题 + `【进行中】` + `提交人数` + `进入作业`（`/homework/<hid>/detail`）。
- 详情页：左「作业内容」（名称/总分/类型/截止/批改方式/具体要求），右「提交作业」面板。
- 编辑器 TinyMCE id `content`（textarea 同名）。
- 提交按钮 **`input.submit-hw`（class！不是 id，且 innerText 为空）**；点后弹「您是否确认提交作业？」
  → 点叶子 `确定` → 表单 `target="homework-iframe"` 提交到隐藏 iframe。
- 校验：重开详情页，编辑器里仍是自己写的内容 = 已保存（截止前可反复提交，只留最新一份）。
- 字数：`tinymce.get('content').getContent({format:'text'}).replace(/\s+/g,'').length`。

## 侧栏统计（可作整体核对）

课群每页右下「BUFF / N 课程 / N 测评 / N 话题」——课程数 = 已完成课程数，测评数 = 参加过的考试数。
