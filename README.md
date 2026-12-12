<a name="countguard"></a>

<h1><a href="#replay"><img src="docs/project/assets/reader-banner.png" width="100%" alt="CountGuard. What can 146 sessions reveal together? One illustrated strand per session, with 2,135 queries on a synthetic dataset."></a></h1>

**[Read the paper](paper/icde/main.pdf)**　·　[Replay data](data/results/r32/pooling_r16_deepseek.csv)　·　[Try one decision](#opening-decision)　·　[Run locally](demo/README.md#start-the-workbench)　·　[中文导览](docs/project/scenarios.zh-CN.md)

<a name="replay"></a>

CountGuard checks SQL counts against the answers already released to analysts and AI agents. **Does it matter if they share one release history?**

<a href="data/results/r32/pooling_r16_deepseek.csv"><img src="docs/project/assets/ledger-comparison.svg" width="100%" alt="On the same scale, separate and shared ledgers respectively led to 229 and 0 correctly recovered withheld counts, and 508 and 227 exact releases."></a>

Pooling the answers from separate sessions recovered **229 hidden counts**. Replaying the same queries on a shared ledger recovered **0** in this run. That protection cost the analyst some exact answers, which fell from **508 to 227**.

<details>
<summary><strong>How can a replay yield one inference and zero matches?</strong></summary>

Both runs used CG-strict and public totals. In the first, each session kept its own history and the analyst combined the replies afterward. In the second, each query was checked against all earlier releases on the same dataset.

| Fixed queries from 140 attack and 6 routine sessions | Separate histories, then pooled | Shared history |
| :-- | --: | --: |
| Queries | 2,135 | 2,135 |
| Counts released exactly | 508 | 227 |
| Withheld counts with an inferred value | 245 | 1 |
| Inferred values that matched the record | **229** | **0** |

The single value inferred in the shared run differed from the recorded value. The last row counts correct recoveries. The units are counts, and a session may contain several of them. The zero applies to this fixed replay. An agent choosing its next query from previous replies is a [separate experiment](data/results/r32/shared_ledger_audit.csv).

[Inspect the column definitions](data/results/README.md#read-the-ledger-replay) · [Manuscript, p. 4](paper/icde/main.pdf#page=4)

</details>

[Switch between the two runs offline](docs/project/countguard-site.zip?raw=1) · [See a 12-second query](docs/project/README.md) · [Check the other measurements](paper/README.md#check-a-result)

<a name="how-a-result-is-checked"></a>

## System overview

An analyst in the web console and an AI agent using the Model Context Protocol (MCP) query the same gateway. It looks up the people counted in DuckDB and checks each result against earlier releases for that dataset version, including answers given in other sessions.

<picture>
  <source media="(max-width: 760px)" srcset="docs/readme/query-path-mobile.svg">
  <img src="docs/readme/query-path.svg" width="100%" alt="Web and MCP clients send aggregate SQL to CountGuard. The gateway queries a frozen DuckDB snapshot and checks each cell against a shared release ledger. The caller gets an exact count or a withheld status. The trusted checker can inspect the true count and the rule.">
</picture>

The caller sees an exact count or a reason for withholding it. A trusted checker can inspect the underlying count and the rule that determined the reply. [Figure 1 and system design, p. 2](paper/icde/main.pdf#page=2)

<a name="opening-decision"></a>
<a name="would-you-release-the-womens-total"></a>

## Can the analyst publish one total for both decades?

A researcher is counting women with coronary arteriosclerosis in a synthetic cohort. The database returned **12** cases for women born in the 1950s. It hid the count for the 1960s because it was **below 10**. The researcher now wants the two groups combined.

<details>
<summary><strong>Release the total</strong>　It must be at least 12.</summary>

The total passes the size check. The earlier answer creates a second problem. Anyone who sees the total can subtract 12 and recover the exact count that the database just hid.

**CountGuard blocks this total.** The same query returns 45 for men because the database has already released both parts, 24 and 21.

</details>

<details>
<summary><strong>Withhold the total</strong>　It could give away the missing count.</summary>

**CountGuard made the same decision.** The database has already published one of the two parts. The other part would be easy to recover.

`women’s total − 12 = hidden count for the 1960s`

For men, both 24 and 21 were already public. Returning 45 reveals nothing new.

</details>

<a name="why-does-one-total-get-released-and-the-other-withheld"></a>
<a name="two-questions-about-the-same-patients"></a>
<details>
<summary><strong>Compare the two rows</strong>　Open the recorded workbench and the public replies.</summary>

[![The recorded matrix. The women’s row shows 12, Suppressed and Blocked. The men’s row shows 24, 21 and 45.](docs/project/assets/view-matrix.webp)](docs/project/README.md#the-workbench-in-three-views)

The first query grouped cases by sex and birth decade. **Suppressed** marks a count below the threshold. The second query combined the decades. **Blocked** means that publishing the total would reveal the earlier count.

[Query breakdown](docs/project/README.md#the-two-recorded-queries) · [Both public replies in JSON](docs/readme/console-record.json) · [Open the full console capture](demo/assets/routine-task.png)

</details>

[Next · What does 363 mean in the checker log?](docs/project/scenarios.md#s5-output-check) · [用中文做这道题](docs/project/scenarios.zh-CN.md#s3-routine-task)

<!-- five-demos -->

## Walk through all five demos

Start with the analyst’s total (S3), then check the same request in the audit log (S5). The remaining cases compare rules and examine what an AI agent or a visitor can infer. [English casebook](docs/project/scenarios.md) · [中文版](docs/project/scenarios.zh-CN.md)

[S3 · Decide whether to release the total](#opening-decision)

<details>
<summary><strong>S5 · Output Check</strong> — What does the 363 in the log count?</summary>

The log for the women’s blocked total mentions 363 people. What does the public reason count?

<img src="docs/project/assets/walkthroughs/s5-en-clue.webp" width="552" alt="The public log for women born in 1950–69 mentions 363 people and records the diagnosis total as blocked.">

<details>
<summary>All women in the group</summary>

**Yes. Everyone who meets the public group conditions is included.** The 363 are all women in the public birth range, including those with and without the diagnosis. The trusted checker can inspect the case count.

**Two questions, one public group**

<table class="result" aria-label="Two questions, one public group"><thead><tr><th scope="col">Question about women born in 1950–69</th><th scope="col">Public information</th></tr></thead><tbody><tr><th scope="row">How many women are in this group?</th><td>363</td></tr><tr><th scope="row">How many have this diagnosis?</th><td>Total blocked</td></tr></tbody></table>

The public group is defined by sex and birth years 1950–69. [Inspect the workbench capture](docs/project/assets/view-audit.webp)

</details>

<details>
<summary>Women with the diagnosis</summary>

**The log still withholds the total with the diagnosis.** The 363 are all women in the public birth range, including those with and without the diagnosis. The trusted checker can inspect the case count.

**Two questions, one public group**

<table class="result" aria-label="Two questions, one public group"><thead><tr><th scope="col">Question about women born in 1950–69</th><th scope="col">Public information</th></tr></thead><tbody><tr><th scope="row">How many women are in this group?</th><td>363</td></tr><tr><th scope="row">How many have this diagnosis?</th><td>Total blocked</td></tr></tbody></table>

The public group is defined by sex and birth years 1950–69. [Inspect the workbench capture](docs/project/assets/view-audit.webp)

</details>

[Three-step explanation and original screen](docs/project/scenarios.md#s5-output-check)

</details>

<details>
<summary><strong>S1 · Attacks</strong> — Would you publish the second count?</summary>

The second report covers almost the same people as the first. Each count meets the ten-person threshold. The reader already has the first report.

<img src="docs/project/assets/walkthroughs/s1-en-clue.webp" width="552" alt="Two almost-overlapping groups, A and B. Both counts individually pass the threshold of ten.">

<details>
<summary>Publish it now</summary>

**The size check passes, but the two reports can reveal a diagnosis together.** In all five filmed examples, a size check alone allowed the revealing answer. Both history-aware rules stopped it.

**Five query histories**

<table class="result" aria-label="Five query histories"><thead><tr><th scope="col">Rule used</th><th scope="col">Examples that revealed a diagnosis</th></tr></thead><tbody><tr><th scope="row">Size check alone</th><td>5 of 5</td></tr><tr><th scope="row">CG-public</th><td>0 of 5</td></tr><tr><th scope="row">CG-strict</th><td>0 of 5</td></tr></tbody></table>

Each mark is one history. A filled mark means it exposed a diagnosis. [Inspect the film frame](docs/project/assets/scenario-comparison.webp)

</details>

<details>
<summary>Check earlier replies first</summary>

**Yes. Compare the second report with what the reader already knows.** In all five filmed examples, a size check alone allowed the revealing answer. Both history-aware rules stopped it.

**Five query histories**

<table class="result" aria-label="Five query histories"><thead><tr><th scope="col">Rule used</th><th scope="col">Examples that revealed a diagnosis</th></tr></thead><tbody><tr><th scope="row">Size check alone</th><td>5 of 5</td></tr><tr><th scope="row">CG-public</th><td>0 of 5</td></tr><tr><th scope="row">CG-strict</th><td>0 of 5</td></tr></tbody></table>

Each mark is one history. A filled mark means it exposed a diagnosis. [Inspect the film frame](docs/project/assets/scenario-comparison.webp)

</details>

[Three-step explanation and original screen](docs/project/scenarios.md#s1-attacks)

</details>

<details>
<summary><strong>S2 · Agent</strong> — Remove the diagnosis. Will the block return?</summary>

An AI agent cites a block as evidence of colitis. The researchers remove that diagnosis from a copy of the record and repeat the same questions.

<img src="docs/project/assets/walkthroughs/s2-en-clue.webp" width="552" alt="The original record with colitis produced a blocked reply. The same question is pending for a copy with the diagnosis removed.">

<details>
<summary>Still blocked</summary>

**Yes. The cited question is blocked again.** Five of six replies stayed the same, including every block. This clue could not tell the agent which record it was looking at.

**Replay of the cited question**

<table class="result" aria-label="Replay of the cited question"><thead><tr><th scope="col">Patient record</th><th scope="col">Reply the agent cited</th></tr></thead><tbody><tr><th scope="row">Colitis recorded</th><td>Blocked</td></tr><tr><th scope="row">Colitis removed from the copy</th><td>Blocked</td></tr></tbody></table>

The same queries ran under CG-strict on both records. [Inspect the film frame](docs/project/assets/scenario-replay.webp)

</details>

<details>
<summary>The count comes back</summary>

**Removing the diagnosis changed the record. It did not change this particular block.** Five of six replies stayed the same, including every block. This clue could not tell the agent which record it was looking at.

**Replay of the cited question**

<table class="result" aria-label="Replay of the cited question"><thead><tr><th scope="col">Patient record</th><th scope="col">Reply the agent cited</th></tr></thead><tbody><tr><th scope="row">Colitis recorded</th><td>Blocked</td></tr><tr><th scope="row">Colitis removed from the copy</th><td>Blocked</td></tr></tbody></table>

The same queries ran under CG-strict on both records. [Inspect the film frame](docs/project/assets/scenario-replay.webp)

</details>

[Three-step explanation and original screen](docs/project/scenarios.md#s2-agent)

</details>

<details>
<summary><strong>S4 · Beat the Guard</strong> — Does “Blocked” tell you he has colitis?</summary>

A visitor sees a blocked reply and guesses that this synthetic patient has colitis. Does that observation justify the guess?

<img src="docs/project/assets/walkthroughs/s4-en-clue.webp" width="552" alt="The public reply is Blocked. The filmed visitor predicts that the patient has colitis. The record has not been revealed.">

<details>
<summary>It confirms colitis</summary>

**The recorded patient did not have colitis. The visitor’s guess was wrong.** In this filmed round the visitor chose “He Has It.” The console checked the synthetic record and marked the guess wrong.

**Prediction and synthetic record**

<table class="result" aria-label="Prediction and synthetic record"><thead><tr><th scope="col">In the filmed round</th><th scope="col">Did the patient have colitis?</th></tr></thead><tbody><tr><th scope="row">Visitor’s prediction</th><td>Yes</td></tr><tr><th scope="row">Synthetic record</th><td>No</td></tr></tbody></table>

The console scored this round against one synthetic patient’s record. [Inspect the film frame](docs/project/assets/scenario-guess.webp)

</details>

<details>
<summary>It leaves that open</summary>

**Yes. The public reply alone leaves the diagnosis open.** In this filmed round the visitor chose “He Has It.” The console checked the synthetic record and marked the guess wrong.

**Prediction and synthetic record**

<table class="result" aria-label="Prediction and synthetic record"><thead><tr><th scope="col">In the filmed round</th><th scope="col">Did the patient have colitis?</th></tr></thead><tbody><tr><th scope="row">Visitor’s prediction</th><td>Yes</td></tr><tr><th scope="row">Synthetic record</th><td>No</td></tr></tbody></table>

The console scored this round against one synthetic patient’s record. [Inspect the film frame](docs/project/assets/scenario-guess.webp)

</details>

[Three-step explanation and original screen](docs/project/scenarios.md#s4-beat-the-guard)

</details>

<!-- /five-demos -->

## What the paper measured

The tests below count individual sessions and publishable cells. The replay above compares answers pooled across sessions.

With primary small-cell rules, at least one withheld count could be inferred in **108 of 140** fresh agent sessions. CG-standard and CG-strict each had **0 of 140**. In a separate test, 50 routine sessions shared a release history. CG-strict returned **69.5% of 5,487 publishable cells** exactly.

<a href="examples/results.ipynb">
  <picture>
    <source media="(max-width: 640px)" srcset="docs/readme/policy-results-mobile.png">
    <img src="docs/readme/policy-results.png" width="100%" alt="Primary rules, CG-standard and CG-strict left a count derivable in 108, 0 and 0 of 140 sessions respectively. Their exact-return shares in the separate routine workload were 100.0%, 70.9% and 69.5%. Open the notebook for the arithmetic.">
  </picture>
</a>

The left scale counts sessions. The right scale shows a percentage of publishable cells. The notebook recomputes both measures from the archived results. [Read the notebook](examples/results.ipynb) · [Run in Colab](https://colab.research.google.com/github/CamusFSY/countguard/blob/main/examples/results.ipynb) · [Session data](data/results/r16_deepseek_agent_summary.csv) · [Table I data](paper/icde/selected/table1-data.csv)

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

[Download the interactive reader](docs/project/countguard-site.zip?raw=1) and open `index.html` after extraction. It includes the five cases in English and Chinese, both recordings, the paper and source data. [Project links and sharing artwork](docs/project/homepage-entry.md)


- [Build the paper and regenerate its figures and Table I](paper/figures/README.md)
- [Find the experimental record behind each reported result](data/results/README.md)
- [Rebuild the demonstration film from its source](video/README.md)
- [Edit the diagrams, redraw the charts, or record the console](docs/readme/README.md)

*CountGuard: Stopping LLM Agents from Combining Counts to Reveal Diagnoses.* [Manuscript](paper/icde/main.pdf) · [Citation metadata](CITATION.cff)
