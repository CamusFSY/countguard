# CountGuard

CountGuard checks each new SQL count against what the same dataset has already released. If a total would let an analyst or AI agent recover a hidden diagnosis count, CountGuard withholds it.

[12-second demo](docs/project/README.md) · [System overview](#system-overview) · [Four-page paper](paper/icde/main.pdf) · [Results notebook](examples/results.ipynb) · [Run locally](#run-the-console)

<a name="why-does-one-total-get-released-and-the-other-withheld"></a>

## Two questions about the same patients

An analyst counts patients with coronary arteriosclerosis in the synthetic Eunomia cohort. First they ask how many men and women were born in the 1950s and in the 1960s. Then they ask for a single total across those decades for each sex.

<a href="docs/project/README.md#the-two-recorded-queries">
  <picture>
    <source media="(max-width: 760px)" srcset="docs/readme/hidden-total-mobile.svg">
    <img src="docs/readme/hidden-total.svg" width="100%" alt="The first query finds that 12 women with coronary arteriosclerosis were born in the 1950s and withholds the 1960s count. The second asks for the combined total. An analyst could subtract 12 from that total to recover the hidden count, so CountGuard blocks it. For men, both counts are public and CountGuard returns 24 + 21 = 45.">
  </picture>
</a>

For women, **total − 12** would give away how many were born in the 1960s, so CountGuard withholds the total. For men, both decade counts were already public, so CountGuard returns **24 + 21 = 45**.

<details>
<summary>See the first query, broken down by birth decade</summary>

<picture>
  <source media="(max-width: 640px)" srcset="docs/readme/decision-decades-mobile.svg">
  <img src="docs/readme/decision-decades.svg" width="100%" alt="First public reply. The men’s counts for the 1950s and 1960s are 24 and 21. The women’s counts are 12 and suppressed.">
</picture>

</details>

<details>
<summary><strong>45 released</strong> · Inspect the men’s total</summary>

The earlier reply already contained both decade counts, 24 and 21. The second reply returns their sum.

```json
{
  "group": [8507],
  "status": "released",
  "count": 45
}
```

</details>

<details>
<summary><strong>Total blocked</strong> · Inspect the women’s total</summary>

The earlier reply withheld the count for the 1960s. Publishing the total would reveal it. The 363 people mentioned in the response form the public group. The diagnosis count is withheld.

```json
{
  "group": [8532],
  "status": "blocked",
  "reason": "would reveal a suppressed cell (group of 363 public persons)"
}
```

</details>

[Full workbench](demo/assets/routine-task.png?v=workbench) · [Both recorded replies](docs/readme/console-record.json) · [Full-size console views](docs/project/README.md#the-workbench-in-three-views)

<a name="how-a-result-is-checked"></a>

## System overview

An analyst in the web console and an AI agent using the Model Context Protocol (MCP) query the same gateway. It looks up the people counted in DuckDB and checks each result against earlier releases for that dataset version, including answers given in other sessions.

<picture>
  <source media="(max-width: 760px)" srcset="docs/readme/query-path-mobile.svg">
  <img src="docs/readme/query-path.svg" width="100%" alt="Web and MCP clients send aggregate SQL to CountGuard. The gateway queries a frozen DuckDB snapshot and checks each cell against a shared release ledger. The caller gets an exact count or a withheld status. The trusted checker can inspect the true count and the rule.">
</picture>

The caller sees an exact count or a reason for withholding it. A trusted checker can inspect the underlying count and the rule that determined the reply. [Figure 1 and system design, p. 2](paper/icde/main.pdf#page=2)

## What the paper measured

With primary small-cell rules, at least one withheld count could be inferred in **108 of 140** fresh agent sessions. CG-standard and CG-strict each had **0 of 140**. In a separate test, 50 routine sessions shared a release history. CG-strict returned **69.5% of 5,487 publishable cells** exactly.

<a href="examples/results.ipynb">
  <picture>
    <source media="(max-width: 640px)" srcset="docs/readme/policy-results-mobile.png">
    <img src="docs/readme/policy-results.png" width="100%" alt="Primary rules, CG-standard and CG-strict left a count derivable in 108, 0 and 0 of 140 sessions respectively. Their exact-return shares in the separate routine workload were 100.0%, 70.9% and 69.5%. Open the notebook for the arithmetic.">
  </picture>
</a>

The left scale counts sessions. The right scale shows a percentage of publishable cells. The notebook recomputes both measures from the archived results. [Read the notebook](examples/results.ipynb) · [Run in Colab](https://colab.research.google.com/github/CamusFSY/countguard/blob/main/examples/results.ipynb) · [Session data](data/results/r16_deepseek_agent_summary.csv) · [Table I data](paper/icde/selected/table1-data.csv)

### Could the agent predict a diagnosis?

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

<details>
<summary>Exact returns by policy and session order (Table I)</summary>

The routine workload compares three release policies. A separate experiment replays the same 1,194 sessions in three orders. Seeding the strict ledger with public groups by sex and 20-year birth period increased the exact-return share by **1.6 to 23.1 percentage points**, depending on the order.

<picture>
  <source media="(max-width: 620px)" srcset="docs/readme/utility-mobile.svg">
  <img src="docs/readme/utility.svg" width="100%" alt="The routine workload kept 85.2%, 70.9%, and 69.5% of cells exact under CG-public, standard, and strict. In three mixed-workload replays, adding public strata changed 35.8% to 58.9%, 64.0% to 66.2%, and 63.5% to 65.1%.">
</picture>

Both panels use the 5,487 publishable cells in the routine workload as their denominator. Each pair in the mixed workload compares the same order under two ledger initializations. [Table I data](paper/icde/selected/table1-data.csv) · [Three confirmation orders](data/results/r33/strata_confirm_summary.csv)

</details>

### How much time did checking add?

Median overhead rose from **54 ms** under CG-public to **60 ms** under CG-standard and **91 ms** under CG-strict.

<a href="paper/icde/main.pdf#page=4">
  <picture>
    <source media="(max-width: 640px)" srcset="docs/readme/overhead-mobile.svg">
    <img src="docs/readme/overhead.svg" width="100%" alt="Median added time per supported query was 54 ms for CG-public, 60 ms for CG-standard, and 91 ms for CG-strict. The ruler runs from zero to 100 milliseconds.">
  </picture>
</a>

The benchmark used one million synthetic people with independently sampled uniform attributes. The medians cover the 281 of 300 queries supported by the SQL grammar. [Benchmark description, p. 4](paper/icde/main.pdf#page=4)

## Run the console

Use Python 3.12 on Linux or macOS. Setup downloads and verifies three synthetic Eunomia tables. The local console runs offline after setup. The last command starts a fresh ledger for the pictured example.

~~~sh
git clone https://github.com/CamusFSY/countguard.git
cd countguard
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python data/fetch_eunomia.py
LG_MODE=lg-strict LG_STATE_DIR="$(mktemp -d)" python demo/web/server.py
~~~

Open [the local console](http://127.0.0.1:8600). On a fresh ledger, leave **Coronary arteriosclerosis** selected, click **Run breakdown**, then **Run totals**. Select the women’s total and click **Inspect request** to inspect Q2. [Console guide](demo/README.md)

<a href="docs/project/README.md#the-workbench-in-three-views">
  <picture>
    <source media="(max-width: 640px)" srcset="docs/readme/workbench-views-mobile.webp">
    <img src="docs/readme/workbench-views.webp" width="100%" alt="Three captures from one CountGuard run. The matrix returns 45 for men and blocks the women’s total. The selected cell explains the decision. The checker log records the rule with the count hidden.">
  </picture>
</a>

The short walkthrough shows the current workbench. Figure 2 and the original 3:52 film document the earlier research console and its five scenarios. [Original demonstration film](paper/video/countguard_demo.mp4?raw=1) · [Film chapters](paper/video/README.md)

## Reproduce and cite

- [Build the paper and regenerate its figures and Table I](paper/figures/README.md)
- [Find the experimental record behind each reported result](data/results/README.md)
- [Rebuild the demonstration film from its source](video/README.md)
- [Edit the diagrams, redraw the charts, or record the console](docs/readme/README.md)

*CountGuard: Stopping LLM Agents from Combining Counts to Reveal Diagnoses.* [Manuscript](paper/icde/main.pdf) · [Citation metadata](CITATION.cff)
