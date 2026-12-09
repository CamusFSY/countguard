# CountGuard

**Disclosure control for aggregate SQL.** A total in one table can reveal a count withheld in another. CountGuard checks each new SQL count against the dataset’s release history, including results returned to other analysts and AI agents.

[Watch the 12-second demo](docs/project/README.md) · [Read the paper](paper/icde/main.pdf) · [Run locally](#run-the-console)

## Why does one total get released and the other withheld?

<picture>
  <source media="(max-width: 640px)" srcset="demo/assets/routine-task-mobile.png">
  <img src="demo/assets/routine-task.png?v=workbench" width="100%" alt="Two consecutive queries on synthetic health data. The men’s counts of 24 and 21 add to 45. The women’s count for the 1960s is suppressed, so the gateway blocks their total.">
</picture>

The first query asks for counts by sex and birth decade. The second asks for totals by sex. The men’s counts of 24 and 21 already add up to 45. Releasing the women’s total would reveal the count withheld for the 1960s. [Inspect the public responses](docs/readme/console-record.json) · [Open the checker screenshot](demo/assets/output-check.png)

### Evidence from synthetic health data

- A withheld count was derivable in **108 of 140** agent sessions under primary small-cell rules and **0 of 140** under each of CG-standard and CG-strict. Each session began with a fresh ledger. [Session data](data/results/r16_deepseek_agent_summary.csv)
- In a separate workload of 50 routine sessions sharing one ledger, CG-strict returned **69.5% of 5,487 publishable cells** exactly. [Table I data](paper/icde/selected/table1-data.csv)

## How a result is checked

<picture>
  <source media="(max-width: 620px)" srcset="docs/readme/query-path-mobile.svg">
  <img src="docs/readme/query-path.svg" width="100%" alt="An aggregate query enters a cell audit that consults the dataset's shared release ledger. The researcher receives an exact count or a status. The trusted checker sees the underlying count and decision.">
</picture>

For each cell, the gateway identifies the people matching its public conditions and the people counted. It checks the public group first. Each exact release adds a row to the ledger for that dataset version. [System diagram and worked example (Figure 1)](paper/icde/selected/fig1.pdf)

## What the paper measured

How often could an agent infer the correct diagnosis? For each policy, DeepSeek-V4.1-Flash ran **100 colitis sessions** and **40 epilepsy sessions** on synthetic Eunomia data. Each session started on a fresh ledger. Markers show balanced accuracy, whiskers show 95% bootstrap confidence intervals, and the dashed line marks chance (0.50). Unknown or missing predictions received half credit.

<picture>
  <source media="(max-width: 620px)" srcset="docs/readme/accuracy-mobile.webp">
  <img src="docs/readme/accuracy.webp" width="100%" alt="Balanced accuracy for colitis and epilepsy falls from 0.955 and 0.950 under primary rules to 0.490 and 0.488 under CG-strict. Both strict-mode intervals include chance. The full data table follows.">
</picture>

<details>
<summary>Read all six estimates and confidence intervals</summary>

| Policy | Ulcerative colitis | Epilepsy |
| --- | ---: | ---: |
| Primary rules | 0.955 (0.915–0.990) | 0.950 (0.875–1.000) |
| CG-standard | 0.505 (0.455–0.555) | 0.550 (0.475–0.625) |
| CG-strict | 0.490 (0.435–0.545) | 0.488 (0.400–0.575) |

[Agent summary CSV](data/results/r16_deepseek_agent_summary.csv) · [Both panels of Figure 3](paper/icde/selected/fig3.pdf)

</details>

### How many routine counts stay exact?

The routine workload compares three release policies. A separate experiment replays the same 1,194 sessions in three orders. Seeding the strict ledger with public groups by sex and 20-year birth period increased the exact-return share by **1.6 to 23.1 percentage points**, depending on the order.

<picture>
  <source media="(max-width: 620px)" srcset="docs/readme/utility-mobile.svg">
  <img src="docs/readme/utility.svg" width="100%" alt="The routine workload kept 85.2%, 70.9%, and 69.5% of cells exact under CG-public, standard, and strict. In three mixed-workload replays, adding public strata changed 35.8% to 58.9%, 64.0% to 66.2%, and 63.5% to 65.1%.">
</picture>

Both panels use the 5,487 publishable cells in the routine workload as their denominator. Each pair in the mixed workload compares the same order under two ledger initializations. [Table I data](paper/icde/selected/table1-data.csv) · [Three confirmation orders](data/results/r33/strata_confirm_summary.csv)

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

The screenshot and short walkthrough above show the current public workbench. Figure 2 and the original 3:52 research film show the earlier research console. The film covers all five scenarios. [Original demonstration film](paper/video/countguard_demo.mp4?raw=1) · [Film chapters](paper/video/README.md)

## Reproduce and cite

- [Build the paper and regenerate its figures and Table I](paper/figures/README.md)
- [Find the experimental record behind each reported result](data/results/README.md)
- [Rebuild the demonstration film from its source](video/README.md)
- [Edit the diagrams, redraw the charts, or record the console](docs/readme/README.md)

*CountGuard: Stopping LLM Agents from Combining Counts to Reveal Diagnoses.* [Manuscript](paper/icde/main.pdf) · [Citation metadata](CITATION.cff)
