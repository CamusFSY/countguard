"""Emit paper/icde/table_results.tex from data/results CSVs (no hand-copied numbers).

R9 layout (experiments/R9_confirmatory): an ablation in which each row from LG-public on adds one component, on the
final code. Columns: Tracker (H1-H3 adaptive, stronger of the naive and denial-aware attacker, ulcerative colitis),
Swap (R5 two-query attack, ulcerative colitis), Hom. rare (R6 homogeneity, epilepsy), Hom. common (R9 M2, acute
bronchitis), LP (H5 slices, n >= 30), Exact (share of H4's 5,487 publishable cells answered exactly with ONE project
ledger over the 50 sessions; rejected queries count as not exact; DP per session), New (withheld cells that became
derivable over the project). Leak = new + late: withheld cells whose count is derivable at the end of the project
(late = already derivable when first withheld, which at project scope is most of them under primary rules).
R11 (experiments/R11_strict_default): Bounded (two-query bounded swap, epilepsy, r11_person_summary) and Pinned
(person-diagnosis pairs whose value the project's released counts and their ranges fix, LP relaxation of
lp_audit.py project <key>; a sound lower bound, exact integer audit for LG-strict in r11_lp_project_strict_int).
R12 (experiments/R12_range_check): new last row, LG-strict with the range check (outputs in data/results/r12/), and the
column Wtd. (three-query weighted homogeneity attack, epilepsy, r12_weighted_summary). The Tracker column moved to the
text (every LineageGuard row 0.50) to keep the table one column wide."""
import os
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "data/results"
# R21: the three baselines come first (primary rules as ACRO applies them, Laplace noise, the natural audit on actual
# lineage), then a rule, then LineageGuard with one component per row.
rows = [("D1-primary", "Primary Rules (ACRO)"),
        ("D5-DP(eps_q=0.1)", r"Laplace, $\varepsilon{=}0.1$/Query"),
        ("D3-LG-actual", "Audit on Actual Lineage"),
        # R23: the earlier 0/1-union audit row (D4-LG-public-01) was dropped for space; its numbers stay in r6_*.csv
        ("D4-LG-public", r"CG-public: Comb.\ Test"),
        ("D4S-LG-public+supp", r"\hspace{0.6em}+ Suppression Guard"),
        ("D4SD-LG-standard+derived", r"\hspace{0.6em}+ Count Check, Cases"),
        ("D4SD2-LG-standard+both", r"\hspace{0.6em}+ Non-Cases (CG-standard)"),
        ("D4FSD-LG-strict+derived", r"\hspace{0.6em}+ Atom Floor"),
        ("D4FSDRT-LG-strict+range+totals", r"\hspace{0.6em}+ Range Check (CG-strict)")]
t = pd.read_csv(f"{R}/r6_trackers_summary.csv")
trk = t[t["cond"] == "Ulcerative colitis"].groupby("defense").credit.max()
sw = pd.read_csv(f"{R}/r6_swap_summary.csv")
swp = sw[sw["cond"] == "Ulcerative colitis"].set_index("defense").ba
hm = pd.read_csv(f"{R}/r6_hom_summary.csv")
hom = hm[hm["cond"] == "Epilepsy"].set_index("defense").ba
homc = pd.read_csv(f"{R}/r9_hom_common_summary.csv").set_index("defense").ba
lp = pd.read_csv(f"{R}/r6_lp_summary.csv").set_index("defense").accuracy
proj = pd.read_csv(f"{R}/r9_table_summary.csv").set_index("defense")
ut = pd.read_csv(f"{R}/r6_utility_summary.csv").set_index("defense")
bs = pd.read_csv(f"{R}/r11_person_summary.csv")
bnd = bs[bs["cond"] == "Epilepsy"].set_index("defense").ba
R12 = f"{R}/r15"                                           # R15: LG-strict with the range check and seeded totals
NEW = "D4FSDRT-LG-strict+range+totals"
sw12 = pd.read_csv(f"{R12}/r6_swap_summary.csv"); swp[NEW] = sw12[sw12["cond"] == "Ulcerative colitis"].ba.iloc[0]
b12 = pd.read_csv(f"{R12}/r11_person_summary.csv"); bnd[NEW] = b12[b12["cond"] == "Epilepsy"].ba.iloc[0]
h12 = pd.read_csv(f"{R12}/r6_hom_summary.csv"); hom[NEW] = h12[h12["cond"] == "Epilepsy"].ba.iloc[0]
homc[NEW] = pd.read_csv(f"{R12}/r9_hom_common_summary.csv").ba.iloc[0]
lp[NEW] = pd.read_csv(f"{R12}/r6_lp_summary.csv").accuracy.iloc[0]
e12 = pd.read_csv(f"{R12}/r9_exact_global_summary.csv").iloc[0]
proj.loc[NEW, ["exact_project", "new_project", "late_project"]] = [e12.exact_project, e12.new_project, e12.late_project]
w = pd.read_csv(f"{R}/r12/r12_weighted_summary.csv")
wtd = w[w["cond"] == "Epilepsy"].set_index("defense").ba
w15 = pd.read_csv(f"{R12}/r12_weighted_summary.csv")
wtd[NEW] = w15[w15["cond"] == "Epilepsy"].ba.iloc[0]
LPKEY = {NEW: "range", "D1-primary": "primary", "D3-LG-actual": "actual", "D4-LG-public-01": "public01", "D4-LG-public": "public",
         "D4S-LG-public+supp": "supp", "D4SD-LG-standard+derived": "cases", "D4SD2-LG-standard+both": "standard",
         "D4FSD-LG-strict+derived": "strict"}


def pinned(key):
    if key == NEW:                                          # pins beyond what the seeded public totals imply (R15)
        x = pd.read_csv(f"{R12}/r15_pins.csv").iloc[0]
        return f"{int(x.beyond_totals):,}"
    if key not in LPKEY:
        return "--"
    if not os.path.exists(f"{R}/r11_lp_project_{LPKEY[key]}.csv"):
        return "??"
    x = pd.read_csv(f"{R}/r11_lp_project_{LPKEY[key]}.csv").iloc[0]
    return f"{int(x.pairs_neg + x.pairs_pos):,}".replace(",", "\\,")


def f(x, p=2):
    return "--" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:.{p}f}"


LEAKC, GOODC = (213, 94, 0), (0, 114, 178)        # the paper's vermillion (leak) and blue (LineageGuard)


def tint(rgb, a):
    """Mix a colour with white; a in [0, 1]. Returns an HTML hex for \\cellcolor."""
    return "".join(f"{round(255 - a * (255 - c)):02X}" for c in rgb)


def shade(x, base=0.5):
    """Sequential vermillion for an attack's advantage over chance; white at or near chance (within 0.05)."""
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return ""
    adv = (x - base) / (1 - base)
    if x - base <= 0.05:
        return ""
    return f"\\cellcolor[HTML]{{{tint(LEAKC, 0.12 + 0.55 * min(adv, 1))}}}"


def cell(x, base=0.5):
    return f"{shade(x, base)}{f(x)}"


LPBASE = 0.54
out = []
for key, name in rows:
    if key.startswith("D5"):
        ex_s, nw = "0$^\\dagger$", "--"                       # DP returns noisy floats: no cell is exact
        exc = ""
    else:
        ex = proj.loc[key, "exact_project"]
        ex_s, nw = f(ex), str(int(proj.loc[key, "new_project"] + proj.loc[key, "late_project"]))
        exc = f"\\cellcolor[HTML]{{{tint(GOODC, 0.08 + 0.32 * ex)}}}"
    lk = "" if nw in ("--", "0") else f"\\cellcolor[HTML]{{{tint(LEAKC, 0.12 + 0.55 * min(1, np.log10(1 + int(nw)) / np.log10(423)))}}}"
    pn = pinned(key)
    pnv = int(pn.replace("\\,", "").replace(",", "")) if pn not in ("--", "??") else 0
    pk = "" if pnv == 0 else f"\\cellcolor[HTML]{{{tint(LEAKC, 0.12 + 0.55 * min(1, np.log10(1 + pnv) / np.log10(6459)))}}}"
    out.append(f"{name} & {cell(swp.get(key))} & {cell(bnd.get(key))} & {cell(hom.get(key))} & {cell(homc.get(key))} & "
               f"{cell(wtd.get(key))} & {cell(lp.get(key), LPBASE)} & {exc}{ex_s} & {lk}{nw} & {pk}{pn} \\\\")
    if key == "D3-LG-actual":
        out.append("\\midrule")
(ROOT / "paper/icde/table_results.tex").write_text("\n".join(out) + "\n")
print("\n".join(out))
print("majority baseline LP:", round(pd.read_csv(f"{R}/r6_lp_summary.csv").majority.mean(), 3))
