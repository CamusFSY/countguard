# Project page and sharing materials

[Download the standalone project page](countguard-site.zip?raw=1) · [Landscape sharing cover](reader-share.png?raw=1) · [Editable cover](../readme/frontispiece.html) · [Project mark](assets/countguard-mark.svg)

## English

**[CountGuard — disclosure control for aggregate SQL](https://github.com/CamusFSY/countguard)**

An agent asks how many men have colitis, then asks again with one man left out. The difference could reveal his diagnosis. CountGuard checks each SQL count against earlier answers, even across sessions.

[Would you release this total? Try the case](https://github.com/CamusFSY/countguard/blob/main/docs/project/scenarios.md#s3-routine-task) · [12-second demo](https://github.com/CamusFSY/countguard/blob/main/docs/project/README.md) · [Paper](https://github.com/CamusFSY/countguard/blob/main/paper/icde/main.pdf) · [Code](https://github.com/CamusFSY/countguard)

## 中文

**[CountGuard · 聚合 SQL 查询的披露控制](https://github.com/CamusFSY/countguard)**

一组人中有 48 例结肠炎。排除一人再查，如果答案变成 47，就能推断出他的诊断。CountGuard 在返回 SQL 计数前会核对同一数据集上已经公开的答复，哪怕两次查询来自不同会话。

[女性患病合计，能公开吗？点开做这道题](https://github.com/CamusFSY/countguard/blob/main/docs/project/scenarios.zh-CN.md#s3-routine-task) · [12 秒实机演示](https://github.com/CamusFSY/countguard/blob/main/docs/project/README.md) · [论文](https://github.com/CamusFSY/countguard/blob/main/paper/icde/main.pdf) · [代码](https://github.com/CamusFSY/countguard)

For a reviewer, link directly to the [paper and its source records](https://github.com/CamusFSY/countguard/tree/main/paper#check-a-result). For someone who wants to try the project, use the [local workbench guide](https://github.com/CamusFSY/countguard/tree/main/demo#start-the-workbench).

## 中文分享图

两张图取自同一次合成数据演示。第一张停在第一次查询，放大了工作台里隐藏的小计。第二张揭晓合计请求的两种答复。

<a href="social-preview.zh-CN.png?raw=1"><img src="social-preview.zh-CN.png" width="300" alt="第一次查询。公布合计，会暴露隐藏的小计吗？"></a>
<a href="social-answer.zh-CN.png?raw=1"><img src="social-answer.zh-CN.png" width="300" alt="第二次查询。男性合计 45 可以公开，女性合计可能暴露已隐藏的小计，因此被拦截。"></a>

[第一张 PNG](social-preview.zh-CN.png?raw=1) · [第二张 PNG](social-answer.zh-CN.png?raw=1) · [第一张可编辑 SVG](social-preview.zh-CN.svg) · [第二张可编辑 SVG](social-answer.zh-CN.svg)

## Host the project page

Extract [the offline edition](countguard-site.zip?raw=1) into one directory and open `index.html`, or put that directory on your personal website at a path such as `/projects/countguard/`. Pages and media use relative paths. A visitor downloads video on demand.

| Link from a personal site to… | What the visitor can do |
| --- | --- |
| `index.html` | Switch between the trusted checker and the agent in the paper’s opening example, then compare two replays of 2,135 queries. |
| `index.html#separate` or `index.html#shared` | Start with one setting. `index.html#replay` shows both columns and the CSV. |
| `tour.html#s3` or `tour.zh-CN.html#s3` | Play the same five cases in English or Chinese. |
| `watch.html#s3` or `watch.html#s5` | Begin at the routine request or its audit in the original 3:52 film. Select Play to start. |
| `evidence.html#release-history`, `#accuracy` or `#cost` | Read the result, see its denominator, and open the included CSV or the exact paper page. |

Link to `#release-history` to compare the two public replies or `#system-overview` for the gateway, its shared ledger, and the two roles. The withheld total is at `#blocked-reply`, the console views at `#workbench`, and the research figures at `#evaluation`. The query selector works with a keyboard and with JavaScript disabled. The evidence reader links to the [executed notebook on GitHub](../../examples/results.ipynb). Both recordings, the PDF, the source CSVs, the public replies and the visual assets are included in the archive. The [mobile thumbnail](assets/matrix-detail.png) and [desktop matrix](assets/matrix-desktop.png) are crops of the [recorded workbench](../readme/console-record.json).

The five-scenario section at `#five-scenarios` links to the English player in `tour.html` and the Chinese one in `tour.zh-CN.html`. Both work offline after extraction. They open on the total in S3. Each answer opens a comparison of the recorded results. The source screenshot is one control away. The first follow-up opens the audit of the same request in S5. The share control copies the permanent public GitHub question. Links such as `tour.zh-CN.html#s2-2` open a particular step of the explanation.

Use `video/mp4` for the recording and `application/pdf` for the paper. Once the public address is known, set the page’s canonical URL and `og:url`, and point `og:image` to the hosted `reader-share.png`.

To rebuild the archive from the current paper, recording and [page source](index.html), run `python3 docs/project/package_site.py` at the repository root.
