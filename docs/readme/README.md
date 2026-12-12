# README visuals

| Graphic | Editable source | Evidence |
| --- | --- | --- |
| [Why block a total above 10?](hidden-total.svg) · [Phone layout](hidden-total-mobile.svg) | [Homepage figure script](hidden_total.py) | Two [recorded public replies](console-record.json) on the same synthetic cohort |
| [Five-scenario guide](../project/scenarios.md) · [中文](../project/scenarios.zh-CN.md) | [Crop the three research-console details](scenario_crops.py) | The [original film captures](../../video/public/ui4/) supply S1, S2 and S4. S3 and S5 use the [current workbench captures](../project/README.md#the-workbench-in-three-views). |
| [Five illustrated examples](../project/assets/walkthroughs/) | [English and Chinese text](../project/tour-stories.json) · [Guide and diagram generator](story_tour.py) | The time beside each recorded screen points to the corresponding scene in the original film. |
| [Live workbench](../../demo/assets/routine-task.png) | [Running UI](../../demo/web/static/) · [Browser recorder](render.py) | [Public responses, capture sizes and screenshot hashes](console-record.json) |
| [Decade counts](decision-decades.svg) · [Totals by sex](decision-totals.svg) | [Editable vector drawing script](decision_figure.py) | The two [public replies](console-record.json) contain 24, 21 and 12 in the breakdown and 45 in the totals. |
| [Console gallery](workbench-views.webp) · [Phone layout](workbench-views-mobile.webp) | [Capture and layout script](workbench_views.py) | [Original panels](../project/README.md#the-workbench-in-three-views) |
| [Figure 3B in context](../project/assets/paper-detail.webp) · [Three film stills](../project/assets/film-stills.webp) | [Paper and film layout script](research_media.py) | The detail is cropped from page 3 of the [committed PDF](../../paper/icde/main.pdf). Film images are frames from the [original master](../../paper/video/README.md). |
| [Workbench cover](../project/assets/readme-cover.png) · [Social cover](../project/social-preview.png) · [Chinese two-image story](../project/homepage-entry.md#中文分享图) | [Editable banner](../project/assets/readme-cover.svg) · [Cover generator](cover.py) | [Original Q1 workbench capture](../project/assets/first-query.webp) and its [unmodified cell crop](../project/assets/first-query-detail.webp). The second Chinese image uses the [Q2 workbench capture](../project/assets/matrix-desktop.png). |
| [Two workload results](policy-results.png) · [Phone layout](policy-results-mobile.png) | [Executed notebook and Matplotlib plot](../../examples/results.ipynb) | [Fresh agent sessions](../../data/results/r16_deepseek_agent_summary.csv) · [Routine exact-return shares](../../paper/icde/selected/table1-data.csv) |
| [System overview](query-path.svg) · [Phone layout](query-path-mobile.svg) | [Vector drawing script](query_path.py) | The query path and two roles in [Section II of the paper](../../paper/icde/main.pdf#page=2) and the [gateway implementation](../../src/lineageguard/gateway.py) |
| [Agent accuracy](accuracy.webp) | [Plotting script](accuracy.py) | Six point estimates and 95% bootstrap limits in the [fresh-session summary](../../data/results/r16_deepseek_agent_summary.csv) |
| [Median query overhead](overhead.svg) · [Phone layout](overhead-mobile.svg) | [Ruler and marker layout](overhead.py) | The three medians reported in the Cost paragraph on [page 4](../../paper/icde/main.pdf#page=4) |
| [Exact returns](utility.svg) | [SVG chart](utility.svg) · [Plotting script](utility.py) | [Table I](../../paper/icde/selected/table1-data.csv) and [three confirmation orders](../../data/results/r33/strata_confirm_summary.csv) |


The exact-return chart uses the final public, standard, and strict rows of Table I. For the mixed workload it reads `exact_utility_tableI` for the `crowd` rows. The open circle and filled diamond pair the `none` and `sex_20y` settings within each order. All shares use the Table I denominator of 5,487 publishable cells.

The query diagrams align the earlier decade counts, the requested total and the reason. A dot stands for one person in a released count. Selecting Q2 can move the 24 and 21 dots into the group of 45. The withheld decade has a fixed hatch and carries no magnitude. Both diagrams work offline and with reduced motion.

The workbench and the web figures follow the [film’s colour scheme](../../video/src/theme.ts). Blue identifies the gateway and its **Blocked** replies. The console uses green for **Released** and grey for **Suppressed**. The orange dot in the cover marks the case that subtraction would expose. The [print figures](../../paper/figures/figure_style.py) retain the manuscript palette. [web_style.py](web_style.py) generates the [shared CSS](../../demo/web/static/palette.css) and the project mark. The web figures use the regular and semibold faces of [Inter](../../video/public/fonts/LICENSE-Inter.txt). Each editable SVG carries its own font subset. To rebuild the shared palette and font subsets from the original OTFs, run `python docs/readme/web_style.py` with FontTools installed.

## Build the cover and the replay chart

[Figure 1](../../paper/icde/main.pdf#page=2) plots everyone in the two cohorts. The [cover](../project/assets/reader-banner.png) uses the same two queries but plots **one dot per colitis case**. The [drawing script](cohort_figure.py) reads the cohorts and counts from the [figure source](../../paper/figures/draw_overview.py). The checker sees both counts. The agent sees 48 and a refusal. Both illustrations explain a published example with synthetic records.

The [editable layout](frontispiece.html) supplies the README banner and the [landscape sharing image](../project/reader-share.png). [The replay chart](ledger_comparison.py) reads the [replay CSV](../../data/results/r32/pooling_r16_deepseek.csv) and draws [both measures](../project/assets/ledger-comparison.svg) on the same scale. The interactive reader uses its HTML table for the ledger switch. The [five case links](case_index.py) open the English and Chinese guides. Their times come from the story records and are checked against the [film chapter track](../../paper/video/chapters.vtt).

The six [resource links](entry_cards.py) use their natural widths at 26 px high. Paper format and recording length are part of the links. Each SVG has a dark theme and an accessible label in the README. The cover and the first link open the [project page](https://camusfsy.github.io/countguard/). Its own navigation uses HTML for keyboard focus and offline playback. The local setup link opens GitHub.

Run these commands with Python, Pillow, FontTools, Playwright and Chromium.

~~~sh
python docs/readme/web_style.py
python docs/readme/cohort_figure.py
python docs/readme/ledger_comparison.py
python docs/readme/render_frontispiece.py
python docs/readme/entry_cards.py
python docs/readme/case_index.py
python docs/readme/story_tour.py --figures
python docs/project/package_site.py
~~~

## Render the scientific figures

For the homepage comparison, run [the results notebook](../../examples/results.ipynb). In its kernel, call `comparison_figure().savefig("policy-results.png", dpi=170)` for the wide layout and `comparison_figure(stacked=True).savefig("policy-results-mobile.png", dpi=170)` for the phone layout. The published images live in `docs/readme/`.

From the repository root, install the plotting dependencies and regenerate the figures.

~~~sh
python -m pip install -r paper/figures/requirements.txt
python docs/readme/query_path.py
python docs/readme/accuracy.py
python docs/readme/utility.py
python docs/readme/overhead.py
python docs/readme/decision_figure.py
python docs/readme/hidden_total.py
python docs/readme/scenario_crops.py
~~~

Run `python docs/readme/research_media.py` with Pillow, PyMuPDF and FFmpeg to rebuild the paper detail, film stills and film poster. Edit the [WebVTT chapter track](../../paper/video/chapters.vtt) and run `python docs/project/film_index.py` to update both chapter lists. The workbench reads the same track.

Run `python docs/readme/cover.py` to export the workbench example, the 1,280 × 640 sharing cover and the two 1,080 × 1,080 Chinese cards. The generator uses the workbench’s gate mark, Inter and Noto Sans CJK SC on the rendering machine for Chinese lettering. With a fresh local console, `python docs/readme/cover.py --capture-url http://127.0.0.1:8600` recaptures the first reply and the selected cell. It verifies the returned rows before saving the pixels.

The three-step explanations are in [tour-stories.json](../project/tour-stories.json). The questions, choices and recorded outcomes are in [tour-decisions.json](../project/tour-decisions.json). Run `python docs/readme/story_tour.py --figures` to regenerate both guides, both offline players, the four follow-up examples on the homepage and their illustrations. The clue drawings use the same HTML and CSS in the reader and in the GitHub image exports. Export uses Pillow, Playwright, Chromium, the bundled Inter faces and a Chinese sans-serif font such as Noto Sans CJK SC. Rebuild the downloadable edition with `python docs/project/package_site.py`.

## Capture the actual product

The console gallery in the README’s quick start follows the two requests through the running product. To rearrange the saved lossless crops, run `python docs/readme/workbench_views.py`. To capture them again on a fresh ledger, run `python docs/readme/workbench_views.py --capture http://127.0.0.1:8600` after starting the console as described below. The gallery uses a 414-pixel-wide Chromium viewport at two device pixels per CSS pixel. It checks both public replies against the recording and keeps underlying counts hidden.

The full desktop screenshot in the console guide and the 390 × 844 phone screenshot come from the walkthrough. The recording shows the same two requests as they are submitted and inspected.

The recorder uses the matrix and total-cell bounds from the live browser to produce the [desktop crop](../project/assets/matrix-desktop.png), [phone crop](../project/assets/matrix-detail.png) and [clickable cell positions](../project/assets/matrix-geometry.css). The capture record stores those coordinates in screenshot pixels. The same run also refreshes the video poster and the GIF.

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

The [GitHub walkthrough](../project/README.md) plays the GIF made from the recorded MP4.
