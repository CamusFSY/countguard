# CountGuard

**CountGuard is a disclosure-control gateway for aggregate SQL.** Two counts can each clear a minimum-size rule yet reveal a withheld value together. CountGuard checks each new answer against a dataset-wide release ledger before returning it to an analyst or an AI agent.

**[Paper (PDF)](paper/icde/main.pdf) · [Demo MP4 (3:52)](paper/video/countguard_demo.mp4?raw=1) · [Quick start](#run-the-console) · [Figures and data](paper/figures/README.md)**

<a href="paper/icde/selected/fig1.pdf">
  <picture>
    <source media="(max-width: 620px)" srcset="paper/figures/cohort-detail.png">
    <img src="paper/icde/selected/fig1.svg" width="100%" alt="Two requests cover 239 and 238 people. The shared ledger identifies the one person excluded from the second request.">
  </picture>
</a>

*Figure 1. The second request excludes one of 239 people. The client sees “blocked.” Only the trusted checker sees the withheld count.* [Full figure](paper/icde/selected/fig1.pdf)

## Run the console

Use Python 3.12 on Linux or macOS. The setup downloads three synthetic [Eunomia](https://github.com/OHDSI/EunomiaDatasets/tree/3d349dcdd79cc346b8e36eb837e49feffe7f7497) tables and verifies the source archive. After setup, the console runs locally without an API key.

~~~sh
git clone https://github.com/CamusFSY/countguard.git
cd countguard
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python data/fetch_eunomia.py
python demo/web/server.py
~~~

Open **[the local console](http://127.0.0.1:8600)**. On a fresh ledger, leave **Coronary arteriosclerosis** selected and run **Sex and birth decade**. Then switch to **Sex** and run again. The men's total of 45 is released. The women's total is blocked because it would expose a cell withheld in the first result. Open **Output check** to inspect the decisions. [Console screenshot and MCP setup](demo/README.md)

The downloadable console includes **Routine task** and **Output check**. The film walks through all five research scenarios, including the recorded agent session. [Film and media credits](paper/video/README.md)

## What the paper measured

The experiments use 2,694 synthetic people from Eunomia and a minimum cell size of ten.

| Measurement | Primary small-cell rules | CountGuard strict |
| --- | ---: | ---: |
| Agent balanced accuracy on ulcerative colitis | 0.955 | 0.490 |
| Agent balanced accuracy on epilepsy | 0.950 | 0.488 |
| Attack sessions leaving a withheld count derivable | 108 / 140 | 0 / 140 |
| Publishable cells returned exactly during routine use | 100% | 69% |

The first three rows summarize 100 colitis and 40 epilepsy sessions per policy, each starting on a fresh ledger. Chance balanced accuracy is 0.50. Unknown or missing predictions receive half credit. The last row comes from a separate workload of 50 routine sessions sharing one ledger, with 5,487 publishable cells. [Agent estimates and 95% intervals](data/results/r16_deepseek_agent_summary.csv) · [Table I data](paper/icde/selected/table1-data.csv)

## Reproduce and cite

- [Build the four-page paper and redraw its figures and table](paper/figures/README.md)
- [Find the experimental records behind a result](data/results/README.md)
- [Run the gateway checks](demo/README.md#check-the-gateway) or [rebuild the film](video/README.md)

**Shuyang Feng**, Shenzhen University. *CountGuard: Stopping LLM Agents from Combining Counts to Reveal Diagnoses*. [Manuscript](paper/icde/main.pdf) · [Cite this repository](CITATION.cff)
