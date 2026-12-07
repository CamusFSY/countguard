# CountGuard

CountGuard audits aggregate SQL queries against the release history of a synthetic health dataset. It tracks the people counted in each output cell and the people matching its public predicates. A shared ledger decides which counts can be released, suppressed or blocked.

[Paper (PDF)](paper/icde/main.pdf) · [Demo film (MP4, 3 min 52 s)](paper/video/countguard_demo.mp4) · [Editable figures and data](paper/figures/README.md)

## Run the demonstration

Use Python 3.12 on macOS or Linux. The ledger uses POSIX file locking. From the repository root, install the dependencies and fetch the three synthetic OMOP tables used in the paper.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python data/fetch_eunomia.py
python demo/web/server.py
```

Open [the local console](http://127.0.0.1:8600). Under **Routine task**, count a diagnosis by sex and birth decade, then by sex. **Output check** displays the rule and true count for each decision in the current console session. Both views run on the local checker’s machine. **Demo film** contains the full recorded demonstration, including the agent session. The local console and MCP server work offline after setup.

For an MCP client, configure the repository's virtual-environment Python as the command and `demo/mcp_server.py` as its argument, using absolute paths. The server uses stdio. `describe_schema` returns its supported grammar. `run_aggregate_sql` returns released counts and cell statuses. The Python package retains its research name, `lineageguard`.

The default mode is `lg-strict` (CG-strict). Both entry points use the `eunomia-gibleed-5.3` ledger by default. `LG_PROJECT` identifies a dataset version and `LG_STATE_DIR` selects its local state directory. Use the same identifier, directory and mode for clients querying the same frozen dataset. Checker logs contain true counts and belong inside the trusted environment.

The data loader obtains Eunomia GiBleed 5.3 from a pinned OHDSI revision and checks the archive's SHA-256 before extracting the required CSVs. [EunomiaDatasets](https://github.com/OHDSI/EunomiaDatasets/tree/3d349dcdd79cc346b8e36eb837e49feffe7f7497)

## Paper, figures and film

- The manuscript is in `paper/icde`. Build it with `latexmk -pdf main.tex` from that directory, using pdfLaTeX, BibTeX and the IEEEtran class.
- `paper/figures` contains the drawing scripts and Figure 3's estimates and confidence limits. `data/results` contains aggregate evaluation records for the figures, table and replay comparison. [Figure sources](paper/figures/README.md)
- `video` contains the Remotion composition, narration, screenshots, fonts and audio used in the film. [Rebuild the film](video/README.md) · [Media credits](video/MUSIC_CREDITS.md)

## Check the implementation

```sh
python -m pytest -q
PYTHONPATH=src python tests/test_groups.py
PYTHONPATH=src python tests/test_combinations.py
PYTHONPATH=src python tests/test_derived.py
```

The standalone checks compare the ledger decisions against small exhaustive or exact-rational reference calculations.
