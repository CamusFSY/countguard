# Paper, figures and Table I

[Paper and results guide](../README.md) · [Four-page paper](../icde/main.pdf) · [LaTeX source](../icde/main.tex) · [Experimental records](../../data/results/README.md)

| In the paper | Editable source or capture | Paper output |
| --- | --- | --- |
| Figure 1 · Query path and shared ledger | [Editable SVG](../icde/selected/fig1.svg) | [PDF](../icde/selected/fig1.pdf) |
| Figure 2 · Console and checker | [Console capture](../icde/selected/fig_console_a.pdf) · [Checker capture](../icde/fig_console_b.pdf) | [Paper, page 3](../icde/main.pdf#page=3) |
| Figure 3 · Held-out search and agent results | [Panel A SVG](../icde/selected/fig3a.svg) · [Panel B SVG](../icde/selected/fig3b.svg) · [Estimates and intervals](fig_results_source.csv) | [Both panels, PDF](../icde/selected/fig3.pdf) |
| Table I · Designed attacks and project outcomes | [LaTeX table](../icde/selected/table1.tex) · [Numeric cells](../icde/selected/table1-data.csv) | [Paper, page 3](../icde/main.pdf#page=3) |

## Build the paper

The vector figures and native LaTeX table are already included. Use pdfLaTeX, BibTeX, `latexmk` and the IEEEtran class. Run these commands from the repository root.

~~~sh
cd paper/icde
latexmk -pdf -halt-on-error main.tex
~~~

The output is `paper/icde/main.pdf`. Author information lives in [authors.tex](../icde/authors.tex).

## Regenerate the artwork

Start at the repository root. Figure 1 and both panels of Figure 3 were rendered with Python 3.12, Matplotlib 3.10.8 and PyMuPDF 1.26.6. The figure dependencies can also be installed into the quick-start environment.

~~~sh
python -m pip install -r paper/figures/requirements.txt
python paper/figures/draw_overview.py
python paper/figures/draw_results.py
python src/make_paper_table.py
~~~

The scripts write to `paper/icde/selected`. Each accepts `--out DIRECTORY` to write elsewhere. Figure 1 also accepts `--readme-preview paper/figures/cohort-detail.png` to regenerate the [enlarged ledger detail](cohort-detail.png). The table generator uses only the Python standard library. To change its typesetting, edit the [table template](table1-template.tex). Row labels and source columns are in the [generator](../../src/make_paper_table.py). Figure 2 uses vector captures from the research console.

## Read Figure 3

The whiskers show 95% bootstrap intervals. In panel A, the first shared-ledger search has point estimates of 0.570 for colitis and 0.555 for epilepsy. Both intervals cross the pre-registered 0.60 bound. Panel B contains the three policies evaluated on fresh agent sessions. Its fractions count sessions that left a withheld count derivable, out of 140 attack sessions per policy. Section V reports the separate shared-ledger follow-up. [Figure values](fig_results_source.csv) · [Agent summary](../../data/results/r16_deepseek_agent_summary.csv) · [Shared-ledger follow-up](../../data/results/r32/shared_agent_summary.csv)
