<h1 align="center">
  <picture>
    <source media="(max-width: 620px)" srcset="docs/readme/cover-mobile.webp">
    <img src="docs/readme/cover.webp" width="100%" alt="CountGuard — disclosure control for aggregate SQL. Two successive queries on synthetic health data release the men's total of 45 and block the women's total.">
  </picture>
</h1>

<p align="center"><strong><a href="paper/icde/main.pdf">Paper&nbsp;(PDF)</a> &emsp; <a href="paper/video/countguard_demo.mp4?raw=1">Demo&nbsp;film&nbsp;(3:52)</a> &emsp; <a href="#run-the-console">Run&nbsp;locally</a> &emsp; <a href="paper/figures/README.md">Figures&nbsp;and&nbsp;data</a></strong></p>

A coarser table can reveal a count that a more detailed table withheld. In the example above, the men's counts of 24 and 21 can be added and released. Returning the women's total would expose their suppressed count for the 1960s. **CountGuard** is an MCP-compatible SQL gateway that checks each answer against all earlier releases from the same dataset, including answers returned to other clients. [System diagram (Figure 1)](paper/icde/selected/fig1.pdf)

<details>
<summary><strong>See the two queries in the public console</strong> · 8-second replay</summary>

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="demo/assets/routine-task.png">
  <img src="docs/readme/routine-replay.webp" width="100%" alt="In the public console, the routine task first groups synthetic counts by sex and birth decade. After switching to sex alone, 45 is released for men and the women's total is blocked.">
</picture>

Recorded on a fresh CG-strict ledger. [Static screenshot](demo/assets/routine-task.png) · [Console and checker guide](demo/README.md)

</details>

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

A withheld count was derivable in **108 of 140** attack sessions under primary rules and **0 of 140** under each of CG-standard and CG-strict. In a separate workload of 50 routine sessions sharing one ledger, CG-strict returned **69% of 5,487 publishable cells** exactly. [Session results](data/results/r16_deepseek_agent_summary.csv) · [Table I data](paper/icde/selected/table1-data.csv)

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

Open **[the local console](http://127.0.0.1:8600)**. To reproduce the example on a fresh ledger, leave **Coronary arteriosclerosis** selected in **Routine task**, run **Sex and birth decade**, then run **Sex**. Open **Output check** to see which rule fired. The film covers all five research scenarios, including the recorded agent session. [MCP setup and tests](demo/README.md) · [Film chapters and credits](paper/video/README.md)

## Reproduce and cite

- [Build the paper and regenerate its figures and Table I](paper/figures/README.md)
- [Find the experimental record behind each reported result](data/results/README.md)
- [Rebuild the demonstration film from its source](video/README.md)
- [Edit the cover, redraw the accuracy chart, or record the console replay](docs/readme/README.md)

**Shuyang Feng**, Shenzhen University. *CountGuard: Stopping LLM Agents from Combining Counts to Reveal Diagnoses.* [Manuscript](paper/icde/main.pdf) · [Citation metadata](CITATION.cff)
