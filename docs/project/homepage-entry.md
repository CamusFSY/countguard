# Project page and sharing materials

[Download the standalone project page](countguard-site.zip?raw=1) · [Landscape sharing cover](social-preview.png?raw=1) · [Editable cover](social-preview.svg) · [Project mark](assets/countguard-mark.svg)

## English

**[CountGuard — disclosure control for aggregate SQL](https://github.com/CamusFSY/countguard)**

A total can reveal a count withheld by an earlier query. CountGuard checks each new SQL count against the dataset’s release history, including answers returned to other analysts and AI agents.

[Would you release this total? Try the case](https://github.com/CamusFSY/countguard/blob/main/docs/project/scenarios.md#s3-routine-task) · [12-second demo](https://github.com/CamusFSY/countguard/blob/main/docs/project/README.md) · [Paper](https://github.com/CamusFSY/countguard/blob/main/paper/icde/main.pdf) · [Code](https://github.com/CamusFSY/countguard)

## 中文

**[CountGuard · 聚合 SQL 查询的披露控制](https://github.com/CamusFSY/countguard)**

数据库隐藏了一个小计，下一张表的合计却可能把它暴露出来。CountGuard 会对照同一数据集此前已发布的结果，判断这次能否向研究者或 AI 智能体返回精确计数。

[女性患病合计，能公开吗？点开做这道题](https://github.com/CamusFSY/countguard/blob/main/docs/project/scenarios.zh-CN.md#s3-routine-task) · [12 秒实机演示](https://github.com/CamusFSY/countguard/blob/main/docs/project/README.md) · [论文](https://github.com/CamusFSY/countguard/blob/main/paper/icde/main.pdf) · [代码](https://github.com/CamusFSY/countguard)

## 中文分享图

两张图取自同一次合成数据演示。第一张停在第一次查询，放大了工作台里隐藏的小计。第二张揭晓合计请求的两种答复。

<a href="social-preview.zh-CN.png?raw=1"><img src="social-preview.zh-CN.png" width="300" alt="第一次查询。公布合计，会暴露隐藏的小计吗？"></a>
<a href="social-answer.zh-CN.png?raw=1"><img src="social-answer.zh-CN.png" width="300" alt="第二次查询。男性合计 45 可以公开，女性合计可能暴露已隐藏的小计，因此被拦截。"></a>

[第一张 PNG](social-preview.zh-CN.png?raw=1) · [第二张 PNG](social-answer.zh-CN.png?raw=1) · [第一张可编辑 SVG](social-preview.zh-CN.svg) · [第二张可编辑 SVG](social-answer.zh-CN.svg)

## Host the project page

Extract the archive into a directory on a static website, such as `/projects/countguard/`. It includes the page, original recording, paper, public response JSON and images. A visitor can select **45** or **Blocked** in the captured matrix to inspect the corresponding reply. The same rows are accessible with the keyboard beneath the image. The page runs on a static host.

Link to `#release-history` to compare the two public replies or `#system-overview` for the gateway, its shared ledger, and the two roles. The withheld total is at `#blocked-reply`, the console views at `#workbench`, and the research figures at `#evaluation`. The query selector works with a keyboard and with JavaScript disabled. The figures link to the [executed notebook](../../examples/results.ipynb) and the relevant pages of the paper. The [mobile thumbnail](assets/matrix-detail.png) and [desktop matrix](assets/matrix-desktop.png) are crops of the [recorded workbench](../readme/console-record.json).

The five-scenario section at `#five-scenarios` links to the English player in `tour.html` and the Chinese one in `tour.zh-CN.html`. Both work offline after extraction. They open on the total in S3. Each answer opens a comparison of the recorded results. The source screenshot is one control away. The first follow-up opens the audit of the same request in S5. The share control copies the permanent public GitHub question. Links such as `tour.zh-CN.html#s2-2` open a particular step of the explanation.

Use `video/mp4` for the recording and `application/pdf` for the paper. Once the public address is known, set the page’s canonical URL and `og:url`, and point `og:image` to the hosted `social-preview.png`.

To rebuild the archive from the current paper, recording and [page source](index.html), run `python3 docs/project/package_site.py` at the repository root.
