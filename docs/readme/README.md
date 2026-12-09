# README visuals

| Graphic | Editable source | Evidence |
| --- | --- | --- |
| [Release-ledger cover](cover-desktop.webp) | [HTML layout](cover.html) | Two consecutive routine requests on the synthetic Eunomia cohort |
| [Query path](query-path.svg) | [SVG drawing](query-path.svg) · [Layout script](query_path.py) | The query path and the two roles in [Section II of the paper](../../paper/icde/main.pdf) |
| [Agent accuracy](accuracy.webp) | [Plotting script](accuracy.py) | Six point estimates and 95% bootstrap limits in the [fresh-session summary](../../data/results/r16_deepseek_agent_summary.csv) |
| [Exact returns](utility.svg) | [SVG chart](utility.svg) · [Plotting script](utility.py) | [Table I](../../paper/icde/selected/table1-data.csv) and [three confirmation orders](../../data/results/r33/strata_confirm_summary.csv) |
| [A decision in the console](console-views.webp) | [Desktop SVG](console-views.svg) · [Mobile SVG](console-views-mobile.svg) · [Layout script](console_figure.py) | [Researcher screen](../../demo/assets/routine-task.png) and [two entries in the checker’s log](console-record.json) from one run |

The query path, exact-return chart, and console figure have separate narrow layouts. The console SVG embeds a real screenshot. Its labels, rules, and connector are editable. Open the [responsive preview](console-views.html) locally to inspect either layout. The cover uses fonts distributed with the film. [Font credits](../../video/MUSIC_CREDITS.md)

The exact-return chart uses the final public, standard, and strict rows of Table I. For the mixed workload it reads `exact_utility_tableI` for the `crowd` rows. The open circle and filled diamond pair the `none` and `sex_20y` settings within each order. All shares use the Table I denominator of 5,487 publishable cells.

## Render the figures

From the repository root, use Python 3.12. The artwork exporter uses installed Chromium when available. Otherwise install a browser with `python -m playwright install chromium`.

~~~sh
python -m pip install -r paper/figures/requirements.txt Pillow playwright
python docs/readme/query_path.py
python docs/readme/accuracy.py
python docs/readme/utility.py
python docs/readme/render.py
~~~

## Record the console

Install the [console dependencies and synthetic data](../../README.md#run-the-console). In one terminal, start the console with its own empty state directory.

~~~sh
COUNTGUARD_DATA_DIR="$PWD/data/raw/GiBleed_5.3" LG_PROJECT=readme-eunomia-synthetic \
  LG_MODE=lg-strict LG_STATE_DIR="$(mktemp -d)" python demo/web/server.py
~~~

In a second terminal, run `python docs/readme/render.py --record-console`. The recorder submits the two routine requests in the browser and checks their public decisions. It records an eight-second replay, captures the researcher’s screen, then opens **Output check**. It copies the group, decision, and rule for the two withheld results into `console-record.json`. The figure’s line starts at the edge of the blocked row measured in the screenshot.

The [desktop figure](console-views.svg) includes the query controls. The [mobile figure](console-views-mobile.svg) uses a capture of the [phone’s result table](client-result-mobile.png) and puts the log below it. To edit the annotations without running the gateway, change `console_figure.py` and run `python docs/readme/render.py` from the repository root.
