# README visuals

| Graphic | Editable source | Evidence |
| --- | --- | --- |
| [Release-ledger cover](cover-desktop.webp) | [HTML layout](cover.html) | Two consecutive routine requests on the synthetic Eunomia cohort |
| [Query path](query-path.svg) | [SVG drawing](query-path.svg) · [Layout script](query_path.py) | The query path and the two roles in [Section II of the paper](../../paper/icde/main.pdf) |
| [Agent accuracy](accuracy.webp) | [Plotting script](accuracy.py) | Six point estimates and 95% bootstrap limits in the [fresh-session summary](../../data/results/r16_deepseek_agent_summary.csv) |
| [Exact returns](utility.svg) | [SVG chart](utility.svg) · [Plotting script](utility.py) | [Table I](../../paper/icde/selected/table1-data.csv) and [three confirmation orders](../../data/results/r33/strata_confirm_summary.csv) |
| [Two console views](console-views.webp) | [HTML layout](console-views.html) · [Recorder](render.py) | [Researcher table excerpt](researcher-excerpt.webp) and [checker table excerpt](checker-excerpt.webp) from the same request |

The two SVG figures retain editable text and shapes. Each has a narrow layout for mobile screens. The cover and console layouts use the Inter and JetBrains Mono fonts already distributed with the film. [Font credits](../../video/MUSIC_CREDITS.md)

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

In a second terminal, run `python docs/readme/render.py --record-console`. The recorder checks the two returned groups and their decisions, saves the eight-second replay, then captures selected columns from the running interface. Each still pairs the original header with the second request's two rows. The researcher excerpt shows the group, returned count and decision. The checker excerpt shows the decision and rule. The labels above the excerpts identify the corresponding console tabs. [Full console screenshot](../../demo/assets/routine-task.png)
