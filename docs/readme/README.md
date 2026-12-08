# README visuals

The [editable cover](cover.html) illustrates two successive routine requests on the synthetic Eunomia data. It uses the project's console mark and the Inter and JetBrains Mono fonts distributed with the film. The narrow cover lays out the same ledger beneath the project name. [Font credits](../../video/MUSIC_CREDITS.md)

The accuracy chart reads the six rows in the [fresh-session agent summary](../../data/results/r16_deepseek_agent_summary.csv). Each point and its two interval limits come from that file. Mobile readers see the same axes and values in stacked panels. [Chart source](accuracy.py)

## Render the static assets

From the repository root, use Python 3.12 with the figure dependencies, Pillow and Playwright. The exporter uses installed Chromium when available. Otherwise install the browser with `python -m playwright install chromium`.

~~~sh
python -m pip install -r paper/figures/requirements.txt Pillow playwright
python docs/readme/render.py
python docs/readme/accuracy.py
~~~

## Record the console replay

Install the [console dependencies and synthetic data](../../README.md#run-the-console). In one terminal, start the console with its own empty state directory so the example begins with a fresh release history.

~~~sh
COUNTGUARD_DATA="$PWD/data/raw/GiBleed_5.3" LG_PROJECT=readme-eunomia-synthetic \
  LG_MODE=lg-strict LG_STATE_DIR="$(mktemp -d)" python demo/web/server.py
~~~

In a second terminal, run `python docs/readme/render.py --record-console`. The recorder uses the local interface on port 8600. It checks the released values and withholding decisions before saving the eight-second WebP. The existing [static screenshot](../../demo/assets/routine-task.png) is the reduced-motion alternative.
