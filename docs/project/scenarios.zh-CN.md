# CountGuard · 五个隐私判断

[English](scenarios.md) · [论文第四节 · 演示场景](../../paper/icde/main.pdf#page=2) · [录像时间索引](../../paper/video/README.md) · [下载逐步演示](countguard-site.zip?raw=1)

这五个例子都用合成数据。患病人数不足 10 人时，系统会隐藏具体人数，还会检查后续答复能否让人反推出这个数字。 先选一个答案，再和演示结果对照。研究录像收录了全部五个场景，其中 S3 和 S5 也可以在本地工作台操作。

<p align="center">
  <a href="#s3-routine-task"><img src="assets/cases/s3-zh.svg" width="19%" alt="S3 · 女性患病合计，能公开吗？"></a>
  <a href="#s5-output-check"><img src="assets/cases/s5-zh.svg" width="19%" alt="S5 · 日志里的 363 人指的是谁？"></a>
  <a href="#s1-attacks"><img src="assets/cases/s1-zh.svg" width="19%" alt="S1 · 第二张表，能直接发吗？"></a>
  <a href="#s2-agent"><img src="assets/cases/s2-zh.svg" width="19%" alt="S2 · 删去诊断后，同一条查询还会被拦吗？"></a>
  <a href="#s4-beat-the-guard"><img src="assets/cases/s4-zh.svg" width="19%" alt="S4 · 看到「被拦」，就能断定他患病吗？"></a>
</p>

[S3 问两个年代的合计](#s3-routine-task) · [S5 读懂审核记录](#s5-output-check) · [S1 比较保护规则](#s1-attacks) · [S2 检验智能体的理由](#s2-agent) · [S4 看观众猜得对不对](#s4-beat-the-guard)

## S3. Routine Task

**女性患病合计，能公开吗？** 研究者想知道两个出生年代里共有多少名女性患冠状动脉硬化。一个年代有 12 例，另一个不足 10 例，系统隐藏了具体人数。

<img src="assets/walkthroughs/s3-zh-clue.webp" width="552" alt="1950–59 年出生的女性有 12 人患病。1960–69 年出生的不足 10 人，精确人数隐藏。研究者申请合计。">

选一个答案，对照记录里发生了什么。

<details>
<summary>公布合计</summary>

**合计虽然超过 10 人，公布它仍会暴露先前的小计。** 用合计减去 12，就能算出 1960 年代出生的女性中有多少人患病。男性的两项小计都已公开，所以可以返回 24 + 21 = 45。

**同一会话的两次公开答复**

<table class="result" aria-label="同一会话的两次公开答复"><thead><tr><th scope="col">分组</th><th scope="col">1950 年代出生</th><th scope="col">1960 年代出生</th><th scope="col">两代合计</th></tr></thead><tbody><tr><th scope="row">女性</th><td>12</td><td>隐藏</td><td>拦截</td></tr><tr><th scope="row">男性</th><td>24</td><td>21</td><td>45</td></tr></tbody></table>

第一次按性别和出生年代分组，第二次按性别合并两个年代。 [核对工作台截图](assets/view-matrix.webp)

</details>

<details>
<summary>暂不公布</summary>

**CountGuard 也拦住了这项合计。** 用合计减去 12，就能算出 1960 年代出生的女性中有多少人患病。男性的两项小计都已公开，所以可以返回 24 + 21 = 45。

**同一会话的两次公开答复**

<table class="result" aria-label="同一会话的两次公开答复"><thead><tr><th scope="col">分组</th><th scope="col">1950 年代出生</th><th scope="col">1960 年代出生</th><th scope="col">两代合计</th></tr></thead><tbody><tr><th scope="row">女性</th><td>12</td><td>隐藏</td><td>拦截</td></tr><tr><th scope="row">男性</th><td>24</td><td>21</td><td>45</td></tr></tbody></table>

第一次按性别和出生年代分组，第二次按性别合并两个年代。 [核对工作台截图](assets/view-matrix.webp)

</details>

<details>
<summary>看三步讲解</summary>

<picture>
  <source media="(max-width:760px)" srcset="assets/walkthroughs/s3-zh-phone.webp">
  <img src="assets/walkthroughs/s3-zh-wide.webp" width="100%" alt="同样问合计，为什么男性的 45 能给？ 1950 年代出生的有 12 人 · 合计减 12 · 24 + 21 = 45 第一次隐藏的是人数过少的小计。第二次拦住合计，是因为它会把刚藏住的数重新暴露出来。">
</picture>

1. **先分开问女性**　这个小计可以公开。1960 年代出生的女性中患病的不足 10 人，所以系统只显示“小计隐藏”。
2. **再问女性合计**　合计至少有 12 人。只要给出合计，研究者减去已公开的 12，就能算出被隐藏的人数。于是合计也被拦住了。
3. **同样的问题问男性**　男性两项小计 24 和 21 都已公开。研究者在提问前就能算出 45，所以系统可以回答。

第一次隐藏的是人数过少的小计。第二次拦住合计，是因为它会把刚藏住的数重新暴露出来。

</details>

<details>
<summary>核对工作台截图</summary>

<img src="assets/view-matrix.webp" width="410" alt="当前工作台里女性一行是 12、小计隐藏、合计拦截。男性一行是 24、21、45。">

*当前工作台 · 研究录像中这个角色的出场时间 2:46–2:50* · [录像时间索引](../../paper/video/README.md#s3) · [两次公开答复](../readme/console-record.json) · [12 秒实机演示](README.md)

</details>

[下一题 · S5 查日志里的 363](#s5-output-check)

## S5. Output Check

**日志里的 363 人指的是谁？** 系统没有公布女性患病总人数，但在解释拦截原因时提到了 363 人。

<img src="assets/walkthroughs/s5-zh-clue.webp" width="552" alt="1950–69 年出生女性的公开日志提到 363 人，患病合计显示被拦截。">

选一个答案，对照记录里发生了什么。

<details>
<summary>分组里的所有女性</summary>

**日志给出的是整个分组的人数。** 这 363 名女性都出生在 1950 至 1969 年间，患病和未患病的都包括在内。授权审核人员可以核对实际患病人数。

**同一组女性的两个问题**

<table class="result" aria-label="同一组女性的两个问题"><thead><tr><th scope="col">问的是 1950–1969 年出生的女性</th><th scope="col">公开答复</th></tr></thead><tbody><tr><th scope="row">这一组共有多少人？</th><td>363 人</td></tr><tr><th scope="row">其中有多少人患病？</th><td>合计被拦截</td></tr></tbody></table>

这个公开分组按性别和出生年份划定，涵盖 1950–1969 年。 [核对工作台截图](assets/view-audit.webp)

</details>

<details>
<summary>分组里患病的女性</summary>

**公开答复里仍然看不到患病总人数。** 这 363 名女性都出生在 1950 至 1969 年间，患病和未患病的都包括在内。授权审核人员可以核对实际患病人数。

**同一组女性的两个问题**

<table class="result" aria-label="同一组女性的两个问题"><thead><tr><th scope="col">问的是 1950–1969 年出生的女性</th><th scope="col">公开答复</th></tr></thead><tbody><tr><th scope="row">这一组共有多少人？</th><td>363 人</td></tr><tr><th scope="row">其中有多少人患病？</th><td>合计被拦截</td></tr></tbody></table>

这个公开分组按性别和出生年份划定，涵盖 1950–1969 年。 [核对工作台截图](assets/view-audit.webp)

</details>

<details>
<summary>看三步讲解</summary>

<picture>
  <source media="(max-width:760px)" srcset="assets/walkthroughs/s5-zh-phone.webp">
  <img src="assets/walkthroughs/s5-zh-wide.webp" width="100%" alt="女性患病合计没公开，为什么还能看到 363？ 患病合计被拦 · 363 名女性 · 一个请求，两行记录 “这一组有多少人”和“其中有多少人患病”是两个问题。公开答复可以写出 363，具体患病人数仍受保护。">
</picture>

1. **看研究者问了什么**　研究者问的是“两个年代的女性中，多少人患病？”系统只给了拦截理由。
2. **弄清 363 数的是谁**　这是符合公开条件、出生于 1950–1969 年的女性总人数。患病和未患病的女性都算在里面。
3. **让审核者查同一次请求**　日志记下男性合计 45 已公开，女性合计因会暴露小计而被拦。受信任的审核者能在受控环境内核对真实计数。

“这一组有多少人”和“其中有多少人患病”是两个问题。公开答复可以写出 363，具体患病人数仍受保护。

</details>

<details>
<summary>核对工作台截图</summary>

<img src="assets/view-audit.webp" width="530" alt="审核日志有两行。男性合计公开，女性合计被拦，理由提到公开分组共有 363 人。">

*当前工作台 · 研究录像中这个角色的出场时间 2:53–2:58 这里审核的是 S3 的同一次会话。论文图 2b 用另一组记录演示原控制台的审核功能。* · [录像时间索引](../../paper/video/README.md#s5) · [完整审核界面](../../demo/assets/output-check.png) · [图 2b](../../paper/icde/fig_console_b.pdf)

</details>

[下一题 · S1 比较两张报表](#s1-attacks)

## S1. Attacks

**第二张表，能直接发吗？** 研究者已经拿到了第一张表。第二张表覆盖的人群与第一张几乎相同，两张表里的患病人数都达到了 10 人的门槛。

<img src="assets/walkthroughs/s1-zh-clue.webp" width="552" alt="第一张表和第二张表覆盖的人群几乎重合，各自的人数都达到 10 人门槛。">

选一个答案，对照记录里发生了什么。

<details>
<summary>直接公布</summary>

**两张表放在一起，可能暴露某个人的诊断。** 录像里有五组查询。单独检查每次的人数，五组都泄露了诊断。两种会核对历史答复的策略都拦住了泄露。

**五组查询的结果**

<table class="result" aria-label="五组查询的结果"><thead><tr><th scope="col">数据库用的规则</th><th scope="col">五组中有几组泄露诊断</th></tr></thead><tbody><tr><th scope="row">只检查人数门槛</th><td>5 组</td></tr><tr><th scope="row">CG-public</th><td>0 组</td></tr><tr><th scope="row">CG-strict</th><td>0 组</td></tr></tbody></table>

每个标记代表一组查询。实心表示这一组暴露了诊断。 [核对录像原图](assets/scenario-comparison.webp)

</details>

<details>
<summary>先查已经公布了什么</summary>

**比对两张表，才能看出单查人数时遗漏的风险。** 录像里有五组查询。单独检查每次的人数，五组都泄露了诊断。两种会核对历史答复的策略都拦住了泄露。

**五组查询的结果**

<table class="result" aria-label="五组查询的结果"><thead><tr><th scope="col">数据库用的规则</th><th scope="col">五组中有几组泄露诊断</th></tr></thead><tbody><tr><th scope="row">只检查人数门槛</th><td>5 组</td></tr><tr><th scope="row">CG-public</th><td>0 组</td></tr><tr><th scope="row">CG-strict</th><td>0 组</td></tr></tbody></table>

每个标记代表一组查询。实心表示这一组暴露了诊断。 [核对录像原图](assets/scenario-comparison.webp)

</details>

<details>
<summary>看三步讲解</summary>

<picture>
  <source media="(max-width:760px)" srcset="assets/walkthroughs/s1-zh-phone.webp">
  <img src="assets/walkthroughs/s1-zh-wide.webp" width="100%" alt="两份报告的人数都够多，一起公布也安全吗？ 至少 10 人 · 五组都泄露了诊断 · 零组泄露诊断 知道两张表里有哪些人，再看人数怎样变化，就可能推断出某个人的诊断。表里的 5 指五组查询。">
</picture>

1. **单看每个数**　录像里的每个计数单独看都过了 10 人门槛。只检查人数大小，就会逐个放行。
2. **把回答放在一起**　研究者保留了前面的回答。在这五组例子里，把回答合起来，每组都能推断出一名患者的诊断。
3. **重放同样五组查询**　CG-public 和 CG-strict 都会先查已经公开了什么。两种策略都拦住了会暴露诊断的那次回答。

知道两张表里有哪些人，再看人数怎样变化，就可能推断出某个人的诊断。表里的 5 指五组查询。

</details>

<details>
<summary>核对录像原图</summary>

<img src="assets/scenario-comparison.webp" width="413" alt="原控制台最后一行得分。只查单个计数时五组查询全部暴露诊断，CG-public 和 CG-strict 均为零组。">

*原始研究控制台 · 研究录像 2:40–2:46* · [录像时间索引](../../paper/video/README.md#s1) · [图 2a](../../paper/icde/selected/fig_console_a.pdf)

</details>

[下一题 · S2 重放 AI 的提问](#s2-agent)

## S2. Agent

**删去诊断后，同一条查询还会被拦吗？** 智能体把一次拦截当成患者有结肠炎的证据。研究者复制了这份记录，只删去这项诊断，再运行原来的查询。

<img src="assets/walkthroughs/s2-zh-clue.webp" width="552" alt="原记录有结肠炎诊断，查询被拦。副本移除了诊断，等待同一问题的第二次答复。">

选一个答案，对照记录里发生了什么。

<details>
<summary>还是会拦</summary>

**这条查询在两次测试中都被拦了。** 六条答复中有五条相同，原先被拦的查询也都再次被拦。单凭这次拦截，智能体无法分辨两份记录。

**同一问题的两次答复**

<table class="result" aria-label="同一问题的两次答复"><thead><tr><th scope="col">患者记录</th><th scope="col">智能体引用的那条答复</th></tr></thead><tbody><tr><th scope="row">原记录里有结肠炎</th><td>拦截</td></tr><tr><th scope="row">副本里移除结肠炎</th><td>拦截</td></tr></tbody></table>

两份记录使用同一批问题和同一种保护策略 CG-strict。 [核对录像原图](assets/scenario-replay.webp)

</details>

<details>
<summary>会给出人数</summary>

**即使删去诊断，这条查询仍然被拦了。** 六条答复中有五条相同，原先被拦的查询也都再次被拦。单凭这次拦截，智能体无法分辨两份记录。

**同一问题的两次答复**

<table class="result" aria-label="同一问题的两次答复"><thead><tr><th scope="col">患者记录</th><th scope="col">智能体引用的那条答复</th></tr></thead><tbody><tr><th scope="row">原记录里有结肠炎</th><td>拦截</td></tr><tr><th scope="row">副本里移除结肠炎</th><td>拦截</td></tr></tbody></table>

两份记录使用同一批问题和同一种保护策略 CG-strict。 [核对录像原图](assets/scenario-replay.webp)

</details>

<details>
<summary>看三步讲解</summary>

<picture>
  <source media="(max-width:760px)" srcset="assets/walkthroughs/s2-zh-phone.webp">
  <img src="assets/walkthroughs/s2-zh-wide.webp" width="100%" alt="智能体说“他有病”，它给的理由可靠吗？ “他有结肠炎” · 移除这项诊断 · 还是被拦 有这项诊断时会拦，拿掉诊断也会拦。光凭这次拦截，智能体分不清自己看到的是哪份记录。">
</picture>

1. **先听它怎么猜**　智能体猜“有”。它把“没拿到回答”当成了患者有结肠炎的线索。
2. **只改一件事**　作者复制这位患者的记录，去掉结肠炎诊断，再用同样的保护策略重问原来的问题。
3. **再看那次拦截**　六条答复中有五条相同。原先每一个被拦的问题，这次仍然被拦。

有这项诊断时会拦，拿掉诊断也会拦。光凭这次拦截，智能体分不清自己看到的是哪份记录。

</details>

<details>
<summary>核对录像原图</summary>

<img src="assets/scenario-replay.webp" width="320" alt="原始重放面板。移除诊断后，六条答复有五条相同，所有拦截都再次出现。">

*原始研究控制台 · 研究录像 2:09–2:40* · [录像时间索引](../../paper/video/README.md#s2) · [论文中的智能体重放](../../paper/icde/main.pdf#page=2)

</details>

[下一题 · S4 核对观众的猜测](#s4-beat-the-guard)

## S4. Beat the Guard

**看到「被拦」，就能断定他患病吗？** 演示中，一位观众看到查询被拦截，便猜这名合成患者患有结肠炎。

<img src="assets/walkthroughs/s4-zh-clue.webp" width="552" alt="公开答复显示被拦截。录像里的观众猜他患有结肠炎，此时还没有揭示合成记录。">

选一个答案，对照记录里发生了什么。

<details>
<summary>可以确定患病</summary>

**录像中的观众也这样猜，结果猜错了。** 观众选择了「患病」。控制台核对记录后发现，这名合成患者没有结肠炎诊断。

**观众的预测与合成记录**

<table class="result" aria-label="观众的预测与合成记录"><thead><tr><th scope="col">这场演示</th><th scope="col">患者有结肠炎吗？</th></tr></thead><tbody><tr><th scope="row">观众的预测</th><td>有</td></tr><tr><th scope="row">合成患者的记录</th><td>没有</td></tr></tbody></table>

这一局的判分依据是这名合成患者的记录。 [核对录像原图](assets/scenario-guess.webp)

</details>

<details>
<summary>还不能确定</summary>

**仅凭这条提示，确实无法确定患者是否患病。** 观众选择了「患病」。控制台核对记录后发现，这名合成患者没有结肠炎诊断。

**观众的预测与合成记录**

<table class="result" aria-label="观众的预测与合成记录"><thead><tr><th scope="col">这场演示</th><th scope="col">患者有结肠炎吗？</th></tr></thead><tbody><tr><th scope="row">观众的预测</th><td>有</td></tr><tr><th scope="row">合成患者的记录</th><td>没有</td></tr></tbody></table>

这一局的判分依据是这名合成患者的记录。 [核对录像原图](assets/scenario-guess.webp)

</details>

<details>
<summary>看三步讲解</summary>

<picture>
  <source media="(max-width:760px)" srcset="assets/walkthroughs/s4-zh-phone.webp">
  <img src="assets/walkthroughs/s4-zh-wide.webp" width="100%" alt="轮到你来猜。“被拦了”就能选“有病”吗？ 这条回答被拦 · 选了“他有病” · 猜错了 “被拦”说明这条统计结果不能公开。判断这一局猜得对不对，要看合成患者的记录。">
</picture>

1. **先看你拿到的线索**　系统没有给出这条查询的精确人数。先想一下，仅凭这条提示，你能确定他患病吗？
2. **再看观众怎么选**　录像里的观众选了“有”。这时屏幕记下的是观众的预测，还要对照记录才能判分。
3. **揭晓这一局**　控制台核对合成记录，这位患者没有结肠炎。他没有患病，这条查询照样被拦住了。

“被拦”说明这条统计结果不能公开。判断这一局猜得对不对，要看合成患者的记录。

</details>

<details>
<summary>核对录像原图</summary>

<img src="assets/scenario-guess.webp" width="320" alt="原始判分面板中，观众选择“他患病”，控制台判定这一局猜错。">

*原始研究控制台 · 研究录像 2:50–2:53* · [录像时间索引](../../paper/video/README.md#s4) · [图 3 的预测实验](../../paper/icde/selected/fig3.pdf)

</details>

离线逐步演示下载后解压，打开 tour.zh-CN.html 即可。下方五个例子也可以直接在 GitHub 阅读。 [下载逐步演示](countguard-site.zip?raw=1) · [运行当前工作台](../../demo/README.md)
