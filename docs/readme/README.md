# README visuals

| Graphic | Editable source | Evidence |
| --- | --- | --- |
| [Live workbench](../../demo/assets/routine-task.png) | [Running UI](../../demo/web/static/) · [Browser recorder](render.py) | [Public responses, capture sizes and screenshot hashes](console-record.json) |
| [Project sharing image](../project/social-preview.png) | [Editable SVG](../project/social-preview.svg) | [Matrix crop](../project/assets/matrix-detail.png) from the [mobile workbench](../../demo/assets/routine-task-mobile.png) |
| [Two workload results](policy-results.png) · [Phone layout](policy-results-mobile.png) | [Executed notebook and Matplotlib plot](../../examples/results.ipynb) | [Fresh agent sessions](../../data/results/r16_deepseek_agent_summary.csv) · [Routine exact-return shares](../../paper/icde/selected/table1-data.csv) |
| [Query path](query-path.svg) | [SVG drawing](query-path.svg) · [Layout script](query_path.py) | The query path and the two roles in [Section II of the paper](../../paper/icde/main.pdf) |
| [Agent accuracy](accuracy.webp) | [Plotting script](accuracy.py) | Six point estimates and 95% bootstrap limits in the [fresh-session summary](../../data/results/r16_deepseek_agent_summary.csv) |
| [Exact returns](utility.svg) | [SVG chart](utility.svg) · [Plotting script](utility.py) | [Table I](../../paper/icde/selected/table1-data.csv) and [three confirmation orders](../../data/results/r33/strata_confirm_summary.csv) |


The exact-return chart uses the final public, standard, and strict rows of Table I. For the mixed workload it reads `exact_utility_tableI` for the `crowd` rows. The open circle and filled diamond pair the `none` and `sex_20y` settings within each order. All shares use the Table I denominator of 5,487 publishable cells.

## Render the scientific figures

For the homepage comparison, run [the results notebook](../../examples/results.ipynb). In its kernel, call `comparison_figure().savefig("policy-results.png", dpi=170)` for the wide layout and `comparison_figure(stacked=True).savefig("policy-results-mobile.png", dpi=170)` for the phone layout. The published images live in `docs/readme/`.

From the repository root, install the plotting dependencies and regenerate the figures.

~~~sh
python -m pip install -r paper/figures/requirements.txt
python docs/readme/query_path.py
python docs/readme/accuracy.py
python docs/readme/utility.py
~~~

## Capture the actual product

The repository homepage zooms in on the result matrix. The full desktop screenshot in the console guide and the 390 × 844 phone screenshot come from the same run. Chromium captures both at two device pixels per CSS pixel. The walkthrough records the two requests as they are submitted and inspected.

The [desktop crop](../project/assets/matrix-desktop.png) covers 1,614 × 730 source pixels starting at (660, 470). The [phone crop](../project/assets/matrix-detail.png) covers 716 × 608 pixels starting at (32, 736). The project page makes the two total cells selectable so the reader can inspect the matching public JSON. To reproduce the crops from these screenshots, run the following at the repository root.

~~~sh
ffmpeg -y -i demo/assets/routine-task.png -vf crop=1614:730:660:470 -frames:v 1 docs/project/assets/matrix-desktop.png
ffmpeg -y -i demo/assets/routine-task-mobile.png -vf crop=716:608:32:736 -frames:v 1 docs/project/assets/matrix-detail.png
~~~

Install [the console and synthetic data](../../README.md#run-the-console), FFmpeg, and Playwright. The recorder uses installed Chromium when available.

~~~sh
python -m pip install playwright
python -m playwright install chromium ffmpeg
~~~

Start an isolated demo ledger in one terminal.

~~~sh
COUNTGUARD_DATA_DIR="$PWD/data/raw/GiBleed_5.3" LG_PROJECT=readme-eunomia-synthetic \
  LG_MODE=lg-strict LG_STATE_DIR="$(mktemp -d)" python demo/web/server.py
~~~

In a second terminal, run `python docs/readme/render.py`. It verifies the four breakdown decisions and two total decisions before capturing the UI and the walkthrough. The [capture record](console-record.json) includes the public replies, viewport dimensions, device scale and PNG hashes. [Current screenshots and video](../../demo/assets/) · [Original research film](../../paper/video/README.md)

The [GitHub walkthrough](../project/README.md) uses a GIF made from the same MP4. To refresh it after recording, run this command at the repository root.

~~~sh
ffmpeg -y -i demo/assets/console-walkthrough.mp4 \
  -filter_complex '[0:v]fps=8,scale=960:-1:flags=lanczos,split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4' \
  -loop 0 docs/project/assets/walkthrough.gif
~~~
