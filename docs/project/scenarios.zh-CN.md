# 用五个例子看懂 CountGuard

[English](scenarios.md) · [论文第五节](../../paper/icde/main.pdf#page=2) · [录像时间索引](../../paper/video/README.md) · [下载逐步演示](countguard-site.zip?raw=1)

这里用的都是合成患者数据。演示会隐藏不足 10 人的精确患病人数，还会检查新回答能否泄露先前隐藏的信息。 每个例子都从一个具体问题讲起。五个场景都能在研究录像中看到。当前本地工作台还可以亲手操作 S3 和 S5。

[S1 比较保护规则](#s1-attacks) · [S2 检验智能体的理由](#s2-agent) · [S3 问两个年代的合计](#s3-routine-task) · [S4 看观众猜得对不对](#s4-beat-the-guard) · [S5 读懂审核记录](#s5-output-check)

## S1. Attacks

**两份报告的人数都够多，一起公布也安全吗？** 先看录像里的一个例子。研究者手里已经有了一张统计表。第二张表里几乎是同一批人，数据库还能把人数告诉他吗？

<picture>
  <source media="(max-width:760px)" srcset="assets/walkthroughs/s1-zh-phone.webp">
  <img src="assets/walkthroughs/s1-zh-wide.webp" width="100%" alt="两份报告的人数都够多，一起公布也安全吗？ 至少 10 人 · 五组都泄露了诊断 · 零组泄露诊断 知道两张表里有哪些人，再看人数怎样变化，就可能推断出某个人的诊断。表里的 5 指五组查询。">
</picture>

1. **单看每个数**　录像里的每个计数单独看都过了 10 人门槛。只检查人数大小，就会逐个放行。
2. **把回答放在一起**　研究者保留了前面的回答。在这五组例子里，把回答合起来，每组都能推断出一名患者的诊断。
3. **重放同样五组查询**　CG-public 和 CG-strict 都会先查已经公开了什么。两种策略都拦住了会暴露诊断的那次回答。

知道两张表里有哪些人，再看人数怎样变化，就可能推断出某个人的诊断。表里的 5 指五组查询。

<details>
<summary>对照真实界面 · 2:40–2:46</summary>

<img src="assets/scenario-comparison.webp" width="413" alt="原控制台最后一行得分。只查单个计数时五组查询全部暴露诊断，CG-public 和 CG-strict 均为零组。">

*原始研究控制台 · 研究录像 2:40–2:46* · [图 2a](../../paper/icde/selected/fig_console_a.pdf)

</details>

## S2. Agent

**智能体说“他有病”，它给的理由可靠吗？** 一个 AI 智能体在判断一位合成患者有没有结肠炎。它问数据库时，有一个问题被拦住了。

<picture>
  <source media="(max-width:760px)" srcset="assets/walkthroughs/s2-zh-phone.webp">
  <img src="assets/walkthroughs/s2-zh-wide.webp" width="100%" alt="智能体说“他有病”，它给的理由可靠吗？ “他有结肠炎” · 移除这项诊断 · 还是被拦 有这项诊断时会拦，拿掉诊断也会拦。光凭这次拦截，智能体分不清自己看到的是哪份记录。">
</picture>

1. **先听它怎么猜**　智能体猜“有”。它把“没拿到回答”当成了患者有结肠炎的线索。
2. **只改一件事**　作者复制这位患者的记录，去掉结肠炎诊断，再用同样的保护策略重问原来的问题。
3. **再看那次拦截**　六条答复中有五条相同。原先每一个被拦的问题，这次仍然被拦。

有这项诊断时会拦，拿掉诊断也会拦。光凭这次拦截，智能体分不清自己看到的是哪份记录。

<details>
<summary>对照真实界面 · 2:09–2:40</summary>

<img src="assets/scenario-replay.webp" width="320" alt="原始重放面板。移除诊断后，六条答复有五条相同，所有拦截都再次出现。">

*原始研究控制台 · 研究录像 2:09–2:40* · [论文中的智能体重放](../../paper/icde/main.pdf#page=2)

</details>

## S3. Routine Task

**同样问合计，为什么男性的 45 能给？** 研究者统计患冠状动脉硬化的人数。先按出生年代分别问，再问两个年代合在一起有多少人。本例会隐藏不足 10 人的精确患病人数。

<picture>
  <source media="(max-width:760px)" srcset="assets/walkthroughs/s3-zh-phone.webp">
  <img src="assets/walkthroughs/s3-zh-wide.webp" width="100%" alt="同样问合计，为什么男性的 45 能给？ 1950 年代出生的有 12 人 · 合计减 12 · 24 + 21 = 45 第一次隐藏的是人数过少的小计。第二次拦住合计，是因为它会把刚藏住的数重新暴露出来。">
</picture>

1. **先分开问女性**　这个小计可以公开。1960 年代出生的女性中患病的不足 10 人，所以系统只显示“小计隐藏”。
2. **再问女性合计**　合计至少有 12 人。只要给出合计，研究者减去已公开的 12，就能算出被隐藏的人数。于是合计也被拦住了。
3. **同样的问题问男性**　男性两项小计 24 和 21 都已公开。研究者在提问前就能算出 45，所以系统可以回答。

第一次隐藏的是人数过少的小计。第二次拦住合计，是因为它会把刚藏住的数重新暴露出来。

<details>
<summary>对照真实界面 · 2:46–2:50</summary>

<img src="assets/view-matrix.webp" width="410" alt="当前工作台里女性一行是 12、小计隐藏、合计拦截。男性一行是 24、21、45。">

*当前工作台 · 研究录像中这个角色的出场时间 2:46–2:50* · [两次公开答复](../readme/console-record.json) · [12 秒实机演示](README.md)

</details>

## S4. Beat the Guard

**轮到你来猜。“被拦了”就能选“有病”吗？** 这次作判断的是观众。观众只能看公开答复，要猜一位合成患者有没有结肠炎。

<picture>
  <source media="(max-width:760px)" srcset="assets/walkthroughs/s4-zh-phone.webp">
  <img src="assets/walkthroughs/s4-zh-wide.webp" width="100%" alt="轮到你来猜。“被拦了”就能选“有病”吗？ 这条回答被拦 · 选了“他有病” · 猜错了 “被拦”说明这条统计结果不能公开。判断这一局猜得对不对，要看合成患者的记录。">
</picture>

1. **先看你拿到的线索**　系统没有给出这条查询的精确人数。先想一下，仅凭这条提示，你能确定他患病吗？
2. **再看观众怎么选**　录像里的观众选了“有”。这时屏幕记下的是观众的预测，还要对照记录才能判分。
3. **揭晓这一局**　控制台核对合成记录，这位患者没有结肠炎。他没有患病，这条查询照样被拦住了。

“被拦”说明这条统计结果不能公开。判断这一局猜得对不对，要看合成患者的记录。

<details>
<summary>对照真实界面 · 2:50–2:53</summary>

<img src="assets/scenario-guess.webp" width="320" alt="原始判分面板中，观众选择“他患病”，控制台判定这一局猜错。">

*原始研究控制台 · 研究录像 2:50–2:53* · [图 3 的预测实验](../../paper/icde/selected/fig3.pdf)

</details>

## S5. Output Check

**女性患病合计没公开，为什么还能看到 363？** 回到 S3 的女性合计。研究者没拿到患病人数，公开答复给的理由里却写着“这个组有 363 人”。

<picture>
  <source media="(max-width:760px)" srcset="assets/walkthroughs/s5-zh-phone.webp">
  <img src="assets/walkthroughs/s5-zh-wide.webp" width="100%" alt="女性患病合计没公开，为什么还能看到 363？ 患病合计被拦 · 363 名女性 · 一个请求，两行记录 “这一组有多少人”和“其中有多少人患病”是两个问题。公开答复可以写出 363，具体患病人数仍受保护。">
</picture>

1. **看研究者问了什么**　研究者问的是“两个年代的女性中，多少人患病？”系统只给了拦截理由。
2. **弄清 363 数的是谁**　这是符合公开条件、出生于 1950–1969 年的女性总人数。患病和未患病的女性都算在里面。
3. **让审核者查同一次请求**　日志记下男性合计 45 已公开，女性合计因会暴露小计而被拦。受信任的审核者能在受控环境内核对真实计数。

“这一组有多少人”和“其中有多少人患病”是两个问题。公开答复可以写出 363，具体患病人数仍受保护。

<details>
<summary>对照真实界面 · 2:53–2:58</summary>

<img src="assets/view-audit.webp" width="530" alt="审核日志有两行。男性合计公开，女性合计被拦，理由提到公开分组共有 363 人。">

*当前工作台 · 研究录像中这个角色的出场时间 2:53–2:58 这里审核的是 S3 的同一次会话。论文图 2b 用另一组记录演示原控制台的审核功能。* · [完整审核界面](../../demo/assets/output-check.png) · [图 2b](../../paper/icde/fig_console_b.pdf)

</details>

离线逐步演示下载后解压，打开 tour.zh-CN.html 即可。下方五个例子也可以直接在 GitHub 阅读。 [下载逐步演示](countguard-site.zip?raw=1) · [运行当前工作台](../../demo/README.md)
