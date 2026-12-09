<h1 align="center">
  <picture>
    <source media="(max-width: 620px)" srcset="docs/readme/cover-mobile.webp">
    <img src="docs/readme/cover-desktop.webp" width="100%" alt="CountGuard — disclosure control for aggregate SQL. Two successive queries on synthetic health data release the men's total of 45 and block the women's total.">
  </picture>
</h1>

<p align="center"><strong><a href="paper/icde/main.pdf">Paper&nbsp;(PDF)</a> &emsp; <a href="paper/video/countguard_demo.mp4?raw=1">Demo&nbsp;film&nbsp;(3:52)</a> &emsp; <a href="#run-the-console">Run&nbsp;locally</a> &emsp; <a href="paper/figures/README.md">Figures&nbsp;and&nbsp;data</a></strong></p>

A coarser table can reveal a count that a more detailed table withheld. In the example above, the men's counts of 24 and 21 can be added and released. Returning the women's total would expose their suppressed count for the 1960s. **CountGuard** is an MCP-compatible SQL gateway that checks each answer against all earlier releases from the same dataset, including answers returned to other clients.

## A decision in the console

<picture>
  <source media="(max-width: 620px)" srcset="docs/readme/console-views-mobile.webp?v=2">
  <img src="docs/readme/console-views.webp?v=2" width="100%" alt="The researcher asks for coronary arteriosclerosis counts by sex. CountGuard returns 45 for men and blocks the total for women. A line connects the blocked row to the checker’s log. Request 1 suppressed the count for women born in the 1960s. Request 2 blocked the total.">
</picture>

The margin quotes two entries from the same session. The first request suppressed the count for women born in the 1960s. Publishing the women’s total on the second request would let the researcher recover that count. [Editable figure](docs/readme/console-views.svg) · [Recorded entries](docs/readme/console-record.json)

<details>
<summary><strong>See the two queries in the public console</strong> · 8-second replay</summary>

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="demo/assets/routine-task.png">
  <img src="docs/readme/routine-replay.webp" width="100%" alt="In the public console, the routine task first groups synthetic counts by sex and birth decade. After switching to sex alone, 45 is released for men and the women's total is blocked.">
</picture>

Recorded on a fresh CG-strict ledger. [Full console screenshot](demo/assets/routine-task.png)

</details>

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

A withheld count was derivable in **108 of 140** attack sessions under primary rules and **0 of 140** under each of CG-standard and CG-strict. [Session results](data/results/r16_deepseek_agent_summary.csv)

### How many routine counts stay exact?

CG-strict returned **69% of 5,487 publishable cells** exactly when 50 routine sessions shared one ledger. In a separate experiment, the same 1,194 sessions were replayed in three orders. Seeding the strict ledger with public groups by sex and 20-year birth period increased the exact-return share by **1.6 to 23.1 percentage points**, depending on the order.

<picture>
  <source media="(max-width: 620px)" srcset="docs/readme/utility-mobile.svg">
  <img src="docs/readme/utility.svg" width="100%" alt="The routine workload kept 85.2%, 70.9%, and 69.5% of cells exact under CG-public, standard, and strict. In three mixed-workload replays, adding public strata changed 35.8% to 58.9%, 64.0% to 66.2%, and 63.5% to 65.1%.">
</picture>

Both panels use the 5,487 publishable cells in the routine workload as their denominator. Each pair in the mixed workload compares the same order under two ledger initializations. [Table I data](paper/icde/selected/table1-data.csv) · [Three confirmation orders](data/results/r33/strata_confirm_summary.csv)

## Run the console

Use Python 3.12 on Linux or macOS. Setup downloads and verifies three synthetic Eunomia tables. The local console runs offline after setup.

~~~sh
git clone https://github.com/CamusFSY/countguard.git
cd countguard
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python data/fetch_eunomia.py
python demo/web/server.py
~~~

Open **[the local console](http://127.0.0.1:8600)**. To reproduce the example on a fresh ledger, leave **Coronary arteriosclerosis** selected in **Routine task**, run **Sex and birth decade**, then run **Sex**. Open **Output check** to inspect the decisions for both requests. [Console guide](demo/README.md)

The film covers all five research scenarios, including the recorded agent session. [MCP setup and tests](demo/README.md) · [Film chapters and credits](paper/video/README.md)

## Reproduce and cite

- [Build the paper and regenerate its figures and Table I](paper/figures/README.md)
- [Find the experimental record behind each reported result](data/results/README.md)
- [Rebuild the demonstration film from its source](video/README.md)
- [Edit the diagrams, redraw the charts, or record the console](docs/readme/README.md)

*CountGuard: Stopping LLM Agents from Combining Counts to Reveal Diagnoses.* [Manuscript](paper/icde/main.pdf) · [Citation metadata](CITATION.cff)
