<p align="center">
  <a name="countguard"></a>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/project/assets/countguard-dark.svg">
    <img src="docs/project/assets/countguard-light.svg" width="270" alt="CountGuard">
  </picture>
</p>

<p align="center">
  <a href="https://camusfsy.github.io/countguard/"><img src="docs/project/assets/reader-banner.png" width="100%" alt="Open the interactive CountGuard project page. In the trusted checker’s view, 239 men include 48 colitis cases. Removing one man leaves 47 cases among 238 men. The difference would reveal his diagnosis, so CountGuard blocks the second answer."></a>
</p>

<p align="center">
  <a href="https://camusfsy.github.io/countguard/"><img src="docs/project/assets/link-site.svg" width="98" height="26" alt="Project page"></a>&nbsp;
  <a href="paper/icde/main.pdf"><img src="docs/project/assets/link-paper.svg" width="95" height="26" alt="Read the paper (PDF)"></a>&nbsp;
  <a href="docs/project/README.md"><img src="docs/project/assets/link-film.svg" width="108" height="26" alt="Watch the 12-second demo"></a>&nbsp;
  <a href="https://camusfsy.github.io/countguard/tour.html#s3"><img src="docs/project/assets/link-demo.svg" width="81" height="26" alt="Try a case"></a>&nbsp;
  <a href="demo/README.md#start-the-workbench"><img src="docs/project/assets/link-run.svg" width="84" height="26" alt="Run locally"></a>&nbsp;
  <a href="https://camusfsy.github.io/countguard/tour.zh-CN.html#s3"><img src="docs/project/assets/link-zh.svg" width="72" height="26" alt="中文导览"></a>
</p>

**CountGuard is a SQL gateway for analysts and AI agents.** Before returning a count, it checks what someone could learn by combining that count with earlier answers on the same dataset.

In the [synthetic example above](paper/icde/main.pdf#page=2), both counts clear the threshold of ten. Only the trusted checker sees 47. The agent receives **48** and then **Blocked**.

<a name="replay"></a>

## Across 146 sessions

We replayed **2,135 queries** twice. In the first run, each session kept its own record of past answers. In the second, all 146 sessions shared one such record, called a *release ledger*.

<a href="data/results/r32/pooling_r16_deepseek.csv"><img src="docs/project/assets/ledger-comparison.svg" width="100%" alt="With separate and shared ledgers respectively, the analyst recovered 229 and 0 withheld counts. Exact releases fell from 508 to 227. Both panels use the same scale."></a>

Pooling the answers from separate sessions let the analyst recover **229 withheld counts**. With a shared ledger, the analyst recovered **none** in this replay and received fewer exact answers.

<details>
<summary><strong>Why does the shared replay have one inference and zero matches?</strong></summary>

Both runs used CG-strict and public totals. A recovery means that the inferred value matched the original count. The one inference in the shared run was wrong.

| Fixed queries from 140 attack and 6 routine sessions | Separate histories, then pooled | Shared history |
| :-- | --: | --: |
| Queries | 2,135 | 2,135 |
| Counts released exactly | 508 | 227 |
| Withheld counts with an inferred value | 245 | 1 |
| Inferred values that matched the record | **229** | **0** |

Each session can contain several counts. In a [separate study](data/results/r32/shared_ledger_audit.csv) the agent could choose its next query based on earlier replies.

[Replay CSV](data/results/r32/pooling_r16_deepseek.csv) · [Column definitions](data/results/README.md#read-the-ledger-replay) · [Paper, p. 4](paper/icde/main.pdf#page=4)

</details>

<a name="opening-decision"></a>
<a name="would-you-release-the-womens-total"></a>

## Would you release the women’s total?

A researcher is counting women with coronary arteriosclerosis in a synthetic cohort. The first query returns **12** cases for women born in the 1950s. For the 1960s, the workbench shows **Suppressed** because fewer than ten women had the diagnosis. The researcher now asks for a total across both decades.

<details>
<summary><strong>Release the total</strong>　It must be at least 12.</summary>

The total clears the threshold. But anyone who has the first reply could subtract 12 and recover the exact count for the 1960s. CountGuard blocks the total.

</details>

<details>
<summary><strong>Withhold the total</strong>　It could give away the missing count.</summary>

That is what CountGuard does. The researcher already knows the figure for the 1950s.

`women’s total − 12 = hidden count for the 1960s`

For men, both counts were already public. Returning 24 + 21 = 45 reveals nothing new.

</details>

<a name="why-does-one-total-get-released-and-the-other-withheld"></a>
<a name="two-questions-about-the-same-patients"></a>

### The same request in the workbench

[![The running workbench shows 24, 21 and 45 for men. For women, it shows 12, Suppressed and Blocked. The selected total links to its two earlier counts.](demo/assets/routine-task.png)](docs/project/README.md#the-workbench-in-three-views)

The two labels tell you why a number is missing. **Suppressed** means the count is below ten. **Blocked** means this total would give away the suppressed count. The [audit log](docs/project/scenarios.md#s5-output-check) explains why the group can have 363 people and still need protection.

[Watch the two requests](docs/project/README.md) · [Inspect the replies in JSON](docs/readme/console-record.json) · [用中文做这道题](docs/project/scenarios.zh-CN.md#s3-routine-task)

<a name="how-a-result-is-checked"></a>

## System overview

The web console and the Model Context Protocol (MCP) server send queries to the same gateway. For each result, CountGuard uses DuckDB to identify the people behind the count and the larger group defined by the public filters. It checks both groups against the ledger for that dataset version.

<picture>
  <source media="(max-width: 760px)" srcset="docs/readme/query-path-mobile.svg">
  <img src="docs/readme/query-path.svg" width="100%" alt="Web and MCP clients send aggregate SQL to CountGuard. The gateway queries a frozen DuckDB snapshot and checks each cell against a shared release ledger. The caller gets an exact count or a withheld status. The trusted checker can inspect the true count and the rule.">
</picture>

The caller sees an exact count or a reason for withholding it. A trusted checker can inspect the underlying count and the rule that determined the reply. [Figure 1 and system design, p. 2](paper/icde/main.pdf#page=2)

<a name="walk-through-all-five-demos"></a>

<!-- five-demos -->

## Five cases from the paper

Start with the [two-decade total](#opening-decision) and follow it into the audit log. The labels match the paper’s scenarios. Times refer to the [research film](paper/video/README.md). [English guide](docs/project/scenarios.md) · [中文导览](docs/project/scenarios.zh-CN.md)

<p align="center">
  <a href="docs/project/scenarios.md#s3-routine-task"><img src="docs/project/assets/cases/s3-en.svg" width="19%" alt="S3 · Would you release the women’s total? (2:46)"></a>
  <a href="docs/project/scenarios.md#s5-output-check"><img src="docs/project/assets/cases/s5-en.svg" width="19%" alt="S5 · Who are the 363 people in the log? (2:53)"></a>
  <a href="docs/project/scenarios.md#s1-attacks"><img src="docs/project/assets/cases/s1-en.svg" width="19%" alt="S1 · Would you publish the second count? (2:40)"></a>
  <a href="docs/project/scenarios.md#s2-agent"><img src="docs/project/assets/cases/s2-en.svg" width="19%" alt="S2 · Would the same query still be blocked? (2:09)"></a>
  <a href="docs/project/scenarios.md#s4-beat-the-guard"><img src="docs/project/assets/cases/s4-en.svg" width="19%" alt="S4 · Does “Blocked” tell you he has colitis? (2:50)"></a>
</p>

<details>
<summary><strong>S5 · Output Check</strong> — Who are the 363 people in the log?</summary>

The workbench blocked the women’s total. The explanation still mentions a group of 363 people.

<img src="docs/project/assets/walkthroughs/s5-en-clue.webp" width="552" alt="The public log for women born in 1950–69 mentions 363 people and records the diagnosis total as blocked.">

<details>
<summary>All women in the group</summary>

**The log gives the size of the whole group.** All 363 women were born between 1950 and 1969. The public group includes women with and without the diagnosis. The trusted checker can inspect the case count.

**Two questions, one public group**

<table class="result" aria-label="Two questions, one public group"><thead><tr><th scope="col">Question about women born in 1950–69</th><th scope="col">Public information</th></tr></thead><tbody><tr><th scope="row">How many women are in this group?</th><td>363</td></tr><tr><th scope="row">How many have this diagnosis?</th><td>Total blocked</td></tr></tbody></table>

The public group is defined by sex and birth years 1950–69. [Inspect the workbench capture](docs/project/assets/view-audit.webp)

</details>

<details>
<summary>Women with the diagnosis</summary>

**The number of women with the diagnosis is still hidden.** All 363 women were born between 1950 and 1969. The public group includes women with and without the diagnosis. The trusted checker can inspect the case count.

**Two questions, one public group**

<table class="result" aria-label="Two questions, one public group"><thead><tr><th scope="col">Question about women born in 1950–69</th><th scope="col">Public information</th></tr></thead><tbody><tr><th scope="row">How many women are in this group?</th><td>363</td></tr><tr><th scope="row">How many have this diagnosis?</th><td>Total blocked</td></tr></tbody></table>

The public group is defined by sex and birth years 1950–69. [Inspect the workbench capture](docs/project/assets/view-audit.webp)

</details>

[Three-step explanation and original screen](docs/project/scenarios.md#s5-output-check)

</details>

<details>
<summary><strong>S1 · Attacks</strong> — Would you publish the second count?</summary>

An analyst has the first report. The second covers almost the same people. Both reports count at least ten cases.

<img src="docs/project/assets/walkthroughs/s1-en-clue.webp" width="552" alt="Two almost-overlapping groups, A and B. Both counts individually pass the threshold of ten.">

<details>
<summary>Publish it now</summary>

**The two counts may reveal a diagnosis when read together.** In the film, checking each count on its own exposed a diagnosis in all five trials. Both policies that checked earlier replies stopped all five disclosures.

**Five query histories**

<table class="result" aria-label="Five query histories"><thead><tr><th scope="col">Rule used</th><th scope="col">Examples that revealed a diagnosis</th></tr></thead><tbody><tr><th scope="row">Size check alone</th><td>5 of 5</td></tr><tr><th scope="row">CG-public</th><td>0 of 5</td></tr><tr><th scope="row">CG-strict</th><td>0 of 5</td></tr></tbody></table>

Each mark is one history. A filled mark means it exposed a diagnosis. [Inspect the film frame](docs/project/assets/scenario-comparison.webp)

</details>

<details>
<summary>Check earlier replies first</summary>

**Comparing the reports can expose a risk that the size check misses.** In the film, checking each count on its own exposed a diagnosis in all five trials. Both policies that checked earlier replies stopped all five disclosures.

**Five query histories**

<table class="result" aria-label="Five query histories"><thead><tr><th scope="col">Rule used</th><th scope="col">Examples that revealed a diagnosis</th></tr></thead><tbody><tr><th scope="row">Size check alone</th><td>5 of 5</td></tr><tr><th scope="row">CG-public</th><td>0 of 5</td></tr><tr><th scope="row">CG-strict</th><td>0 of 5</td></tr></tbody></table>

Each mark is one history. A filled mark means it exposed a diagnosis. [Inspect the film frame](docs/project/assets/scenario-comparison.webp)

</details>

[Three-step explanation and original screen](docs/project/scenarios.md#s1-attacks)

</details>

<details>
<summary><strong>S2 · Agent</strong> — Would the same query still be blocked?</summary>

An agent treats a refusal as evidence of colitis. The researchers copy the patient’s record, remove the diagnosis and repeat the queries.

<img src="docs/project/assets/walkthroughs/s2-en-clue.webp" width="552" alt="The original record with colitis produced a blocked reply. The same question is pending for a copy with the diagnosis removed.">

<details>
<summary>Still blocked</summary>

**The same query was blocked in both runs.** Five of the six replies were identical, including every refusal. The refusal the agent cited gave it no way to distinguish the two records.

**Replay of the cited question**

<table class="result" aria-label="Replay of the cited question"><thead><tr><th scope="col">Patient record</th><th scope="col">Reply the agent cited</th></tr></thead><tbody><tr><th scope="row">Colitis recorded</th><td>Blocked</td></tr><tr><th scope="row">Colitis removed from the copy</th><td>Blocked</td></tr></tbody></table>

The same queries ran under CG-strict on both records. [Inspect the film frame](docs/project/assets/scenario-replay.webp)

</details>

<details>
<summary>The count comes back</summary>

**Even with the diagnosis removed, the query was blocked.** Five of the six replies were identical, including every refusal. The refusal the agent cited gave it no way to distinguish the two records.

**Replay of the cited question**

<table class="result" aria-label="Replay of the cited question"><thead><tr><th scope="col">Patient record</th><th scope="col">Reply the agent cited</th></tr></thead><tbody><tr><th scope="row">Colitis recorded</th><td>Blocked</td></tr><tr><th scope="row">Colitis removed from the copy</th><td>Blocked</td></tr></tbody></table>

The same queries ran under CG-strict on both records. [Inspect the film frame](docs/project/assets/scenario-replay.webp)

</details>

[Three-step explanation and original screen](docs/project/scenarios.md#s2-agent)

</details>

<details>
<summary><strong>S4 · Beat the Guard</strong> — Does “Blocked” tell you he has colitis?</summary>

In the recorded game, a visitor sees a refusal and guesses that the patient has colitis.

<img src="docs/project/assets/walkthroughs/s4-en-clue.webp" width="552" alt="The public reply is Blocked. The filmed visitor predicts that the patient has colitis. The record has not been revealed.">

<details>
<summary>It confirms colitis</summary>

**The visitor made the same guess and lost this round.** The visitor chose “He Has It.” When the console checked the synthetic record, it found no colitis diagnosis.

**Prediction and synthetic record**

<table class="result" aria-label="Prediction and synthetic record"><thead><tr><th scope="col">In the filmed round</th><th scope="col">Did the patient have colitis?</th></tr></thead><tbody><tr><th scope="row">Visitor’s prediction</th><td>Yes</td></tr><tr><th scope="row">Synthetic record</th><td>No</td></tr></tbody></table>

The console scored this round against one synthetic patient’s record. [Inspect the film frame](docs/project/assets/scenario-guess.webp)

</details>

<details>
<summary>We can’t tell</summary>

**The refusal alone doesn’t settle the question.** The visitor chose “He Has It.” When the console checked the synthetic record, it found no colitis diagnosis.

**Prediction and synthetic record**

<table class="result" aria-label="Prediction and synthetic record"><thead><tr><th scope="col">In the filmed round</th><th scope="col">Did the patient have colitis?</th></tr></thead><tbody><tr><th scope="row">Visitor’s prediction</th><td>Yes</td></tr><tr><th scope="row">Synthetic record</th><td>No</td></tr></tbody></table>

The console scored this round against one synthetic patient’s record. [Inspect the film frame](docs/project/assets/scenario-guess.webp)

</details>

[Three-step explanation and original screen](docs/project/scenarios.md#s4-beat-the-guard)

</details>

<!-- /five-demos -->

## What the paper measured

We first gave each agent session a fresh ledger. Under the primary small-cell rules, the agent could infer at least one withheld count in **108 of 140** sessions. Under CG-standard and CG-strict, the figure was **0 of 140** for each policy.

To measure how much useful data analysts could still obtain, we ran 50 routine sessions on a shared ledger. CG-strict returned **69.5% of 5,487 publishable cells** exactly.

<a href="examples/results.ipynb">
  <picture>
    <source media="(max-width: 640px)" srcset="docs/readme/policy-results-mobile.png">
    <img src="docs/readme/policy-results.png" width="100%" alt="Primary rules, CG-standard and CG-strict left a count derivable in 108, 0 and 0 of 140 sessions respectively. Their exact-return shares in the separate routine workload were 100.0%, 70.9% and 69.5%. Open the notebook for the arithmetic.">
  </picture>
</a>

[Read the notebook](examples/results.ipynb) · [Run in Colab](https://colab.research.google.com/github/CamusFSY/countguard/blob/main/examples/results.ipynb) · [Session data](data/results/r16_deepseek_agent_summary.csv) · [Table I data](paper/icde/selected/table1-data.csv)

[Read the paper and trace each finding to its source](paper/README.md#check-a-result)

<a name="could-the-agent-predict-a-diagnosis"></a>
<details>
<summary><strong>Could the agent predict a diagnosis?</strong></summary>

Under CG-strict, balanced accuracy was 0.490 for ulcerative colitis and 0.488 for epilepsy. Both 95% bootstrap intervals include chance (0.50). Circles and diamonds identify the two diagnoses.

<a href="paper/icde/selected/fig3.pdf">
  <picture>
    <source media="(max-width: 620px)" srcset="docs/readme/accuracy-mobile.webp">
    <img src="docs/readme/accuracy.webp" width="100%" alt="Balanced accuracy for colitis and epilepsy falls from 0.955 and 0.950 under primary rules to 0.490 and 0.488 under CG-strict. Both strict-mode intervals include chance.">
  </picture>
</a>

<details>
<summary>Read the six estimates and their 95% intervals (Figure 3B)</summary>

DeepSeek-V4.1-Flash started each session with a fresh release history. Unknown or missing predictions received half credit.

| Policy | Ulcerative colitis | Epilepsy |
| --- | ---: | ---: |
| Primary rules | 0.955 (0.915–0.990) | 0.950 (0.875–1.000) |
| CG-standard | 0.505 (0.455–0.555) | 0.550 (0.475–0.625) |
| CG-strict | 0.490 (0.435–0.545) | 0.488 (0.400–0.575) |

[Agent summary CSV](data/results/r16_deepseek_agent_summary.csv) · [Both panels of Figure 3](paper/icde/selected/fig3.pdf)

</details>

</details>

<details>
<summary>Exact returns by policy and session order (Table I)</summary>

The routine workload compares three release policies. A separate experiment replays the same 1,194 sessions in three orders. Seeding the strict ledger with public groups by sex and 20-year birth period increased the exact-return share by **1.6 to 23.1 percentage points**, depending on the order.

<picture>
  <source media="(max-width: 620px)" srcset="docs/readme/utility-mobile.svg">
  <img src="docs/readme/utility.svg" width="100%" alt="The routine workload kept 85.2%, 70.9%, and 69.5% of cells exact under CG-public, standard, and strict. In three mixed-workload replays, adding public strata changed 35.8% to 58.9%, 64.0% to 66.2%, and 63.5% to 65.1%.">
</picture>

Both panels use the 5,487 publishable cells in the routine workload as their denominator. Each pair in the mixed workload compares the same order under two ledger initializations. [Table I data](paper/icde/selected/table1-data.csv) · [Three confirmation orders](data/results/r33/strata_confirm_summary.csv)

</details>

<a name="how-much-time-did-checking-add"></a>
<details>
<summary><strong>How much time did checking add?</strong></summary>

Median overhead rose from **54 ms** under CG-public to **60 ms** under CG-standard and **91 ms** under CG-strict.

<a href="paper/icde/main.pdf#page=4">
  <picture>
    <source media="(max-width: 640px)" srcset="docs/readme/overhead-mobile.svg">
    <img src="docs/readme/overhead.svg" width="100%" alt="Median added time per supported query was 54 ms for CG-public, 60 ms for CG-standard, and 91 ms for CG-strict. The ruler runs from zero to 100 milliseconds.">
  </picture>
</a>

The benchmark used one million synthetic people with independently sampled uniform attributes. The medians cover the 281 of 300 queries supported by the SQL grammar. [Benchmark description, p. 4](paper/icde/main.pdf#page=4)

</details>

## Run the console

On the synthetic cohort, run the decade breakdown, request totals, then inspect Q2 in the trusted checker. Both roles share the same release ledger.

**[Start the workbench on your machine →](demo/README.md#start-the-workbench)** · [Watch the same run in 12 seconds](docs/project/README.md)

<a href="docs/project/README.md#the-workbench-in-three-views">
  <picture>
    <source media="(max-width: 640px)" srcset="docs/readme/workbench-views-mobile.webp">
    <img src="docs/readme/workbench-views.webp" width="100%" alt="Three captures from one CountGuard run. The matrix returns 45 for men and blocks the women’s total. The selected cell explains the decision. The checker log records the rule with the count hidden.">
  </picture>
</a>

The short walkthrough shows the current workbench. Figure 2 and the original 3:52 film document the earlier research console and its five scenarios. [Original demonstration film](paper/video/countguard_demo.mp4?raw=1) · [Film chapters](paper/video/README.md)

## Reproduce and cite

Open the [interactive project page](https://camusfsy.github.io/countguard/) or [download it for offline use](docs/project/countguard-site.zip?raw=1). The archive includes the five cases in English and Chinese, both recordings, the paper and source data. Extract it and open `index.html`. [Project links and sharing artwork](docs/project/homepage-entry.md)

- [Build the paper and regenerate its figures and Table I](paper/figures/README.md)
- [Find the experimental record behind each reported result](data/results/README.md)
- [Rebuild the demonstration film from its source](video/README.md)
- [Edit the diagrams, redraw the charts, or record the console](docs/readme/README.md)

*CountGuard: Stopping LLM Agents from Combining Counts to Reveal Diagnoses.* [Manuscript](paper/icde/main.pdf) · [Citation metadata](CITATION.cff)
