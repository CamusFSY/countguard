"""Draw the two recorded replies side by side with their public release history."""

import argparse
from html import escape
import json
from pathlib import Path
import xml.etree.ElementTree as ET

from web_style import AMBER, FAMILY, INK, MUTED, PAPER, RULE, RUST, TEAL, WASH, svg_type

HERE = Path(__file__).resolve().parent
DECADES = (1950, 1960)
GROUPS = ((8507, "Men"), (8532, "Women"))


def label(x, y, content, size=16, *, color=INK, weight=400, anchor="start"):
    return (f'<text x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-family="{FAMILY}" '
            f'font-size="{size:g}" font-weight="{weight}" fill="{color}">{escape(str(content))}</text>')


def rule(x, y, end, color=RULE):
    return f'<path d="M{x:g} {y:g}H{end:g}" fill="none" stroke="{color}"/>'


def arrow(x, y, width):
    return (f'<path d="M{x:g} {y:g}h{width}m-5 -4 5 4-5 4" fill="none" '
            f'stroke="{MUTED}" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>')


def dots(x, y, count, group, decade, origins, *, merge=False):
    """Keep the identity of each public unit when two columns join in the total."""
    parts = [f'<g class="dot-field" data-count="{count}" aria-hidden="true">']
    for ordinal in range(count):
        cx = x + (ordinal // 3) * 5
        cy = y + (ordinal % 3) * 5
        key = f"{group}-{decade}-{ordinal}"
        motion = ""
        if merge:
            ox, oy = origins[key]
            motion = f' data-from="1,0,0,1,{ox-cx:g},{oy-cy:g}"'
        else:
            origins[key] = (cx, cy)
        parts.append(f'<g class="unit" data-position="{key}"{motion}><circle cx="{cx:g}" cy="{cy:g}" '
                     f'r="1.85" fill="{TEAL}"/></g>')
    return "".join(parts) + "</g>"


def redaction(x, y):
    # This mark describes a decision. Its size is independent of the hidden count.
    return (f'<g class="redaction" aria-hidden="true"><rect x="{x:g}" y="{y:g}" width="30" height="8" '
            f'fill="{AMBER}" stroke="{RUST}" stroke-width=".7"/><rect x="{x:g}" y="{y:g}" '
            'width="30" height="8" fill="url(#hatch)"/></g>')


def checked_rows(record):
    first, second = record["requests"]
    if record["policy"] != "CG-strict" or (first["query"], second["query"]) != (1, 2):
        raise ValueError("Expected the two recorded CG-strict replies.")
    by_decade = {tuple(r["group"]): r for r in first["rows"]}
    by_sex = {tuple(r["group"]): r for r in second["rows"]}
    cases = []
    for group, name in GROUPS:
        earlier = [by_decade[group, decade] for decade in DECADES]
        total = by_sex[group,]
        for row in [*earlier, total]:
            if (row["status"] == "released") != ("count" in row):
                raise ValueError("Only a released public reply can carry a count.")
        if total["status"] == "released":
            if any(r["status"] != "released" for r in earlier) or sum(r["count"] for r in earlier) != total["count"]:
                raise ValueError("The released total must match the published operands.")
        elif ([r["status"] for r in earlier] != ["released", "suppressed"] or
              total["status"] != "blocked" or "would reveal" not in total.get("reason", "")):
            raise ValueError("Expected one withheld decade count followed by a blocked total.")
        cases.append((group, name, earlier, total))
    if [case[3]["status"] for case in cases] != ["released", "blocked"]:
        raise ValueError("This comparison describes one released total and one blocked total.")
    return cases


def explanation(first, released, earlier, mobile):
    if first:
        if released:
            return ["Both decade counts are public."]
        return (["The 1960s count is below the release threshold."] if mobile else
                ["The 1960s count is below", "the release threshold."])
    if released:
        return (["Both decade counts were already public."] if mobile else
                ["Both decade counts", "were already public."])
    known = earlier[0]["count"]
    return ([f"Subtracting {known} from the total would reveal", "the withheld 1960s count."] if mobile else
            [f"Subtracting {known} from the total", "would reveal the 1960s count."])


def case_row(case, index, first, mobile, origins):
    group, name, earlier, total = case
    released = total["status"] == "released"
    if mobile:
        top = 67 + 179 * index
        a, b, result, right = 19, 121, 244, 365
        group_y, heading_y, value_y = top + 17, top + 43, top + 84
        reason_x, reason_y = 19, top + 130
        dot_y = value_y + 12
    else:
        top = 93 + 107 * index
        a, b, result, right = 146, 300, 489, 650
        group_y, value_y = top + 48, top + 49
        reason_x, reason_y = 679, top + 37
        dot_y = value_y + 15

    parts = [label(19 if mobile else 29, group_y, name, 18 if mobile else 20, weight=600)]
    if not first:
        band_top = top + 23 if mobile else top + 7
        band_height = 89 if mobile else 84
        fill, edge = (WASH, TEAL) if released else (AMBER, RUST)
        parts.append(f'<rect x="{result}" y="{band_top}" width="{right-result}" height="{band_height}" fill="{fill}"/>')
        parts.append(f'<path d="M{result+1} {band_top}v{band_height}" stroke="{edge}" stroke-width="2"/>')
    rx = result + (11 if mobile else 14)
    if mobile:
        for x, heading in [(a, "1950s"), (b, "1960s"), (rx, "Total")]:
            parts.append(label(x, heading_y, heading, 13, color=MUTED))

    for x, row, decade in zip((a, b), earlier, DECADES, strict=True):
        if row["status"] == "released":
            parts.append(label(x, value_y, row["count"], 35 if mobile else 40, weight=600, color=TEAL))
            if first:
                parts.append(dots(x + 2, dot_y, row["count"], group, decade, origins))
        else:
            parts.append(label(x, value_y-2, "Suppressed", 16 if mobile else 22, weight=600, color=RUST))
            parts.append(redaction(x, dot_y - 2))
    if first:
        parts.append(label(rx, value_y-2, "Not asked", 16 if mobile else 21, color=MUTED))
    else:
        parts.append(label(87 if mobile else 239, value_y-5, "+", 21, color=MUTED))
        parts.append(arrow(219 if mobile else 445, value_y-11, 16 if mobile else 25))
        if released:
            parts.append(label(rx, value_y, total["count"], 38 if mobile else 43, weight=600, color=TEAL))
            parts.append(label(rx+(54 if mobile else 68), value_y-4, "Released",
                               12 if mobile else 15, weight=600, color=TEAL))
            dot_x = rx + 2
            for decade, row in zip(DECADES, earlier, strict=True):
                count = row["count"]
                parts.append(dots(dot_x, dot_y, count, group, decade, origins, merge=True))
                dot_x += ((count + 2) // 3) * 5 + 3
        else:
            parts.append(label(rx, value_y-1, "Blocked", 24 if mobile else 33, weight=600, color=RUST))
            parts.append(label(rx, dot_y+8, "No count returned", 12 if mobile else 14, color=RUST))
    for i, line in enumerate(explanation(first, released, earlier, mobile)):
        parts.append(label(reason_x, reason_y+20*i, line, 15 if mobile else 16, color=INK))
    return parts


def draw(cases, first, mobile, origins):
    width, height = (384, 476) if mobile else (960, 365)
    title = "Counts by birth decade" if first else "One total is already known"
    men, women = cases
    details = (f"The first query releases {men[2][0]['count']} and {men[2][1]['count']} for men. "
               f"For women it releases {women[2][0]['count']} and suppresses the 1960s count.")
    if not first:
        details += f" The men's total of {men[3]['count']} adds two published counts. The women's total would expose the withheld count."
    margin = 19 if mobile else 29
    pieces = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
              f'<title id="title">{title}</title><desc id="desc">{details}</desc>', svg_type(),
              f'<defs><pattern id="hatch" width="4" height="4" patternUnits="userSpaceOnUse" patternTransform="rotate(32)"><path d="M0 0V4" stroke="{RUST}" stroke-width="1"/></pattern></defs>',
              f'<rect width="{width}" height="{height}" fill="{PAPER}"/>',
              label(margin, 32 if mobile else 36, title, 24 if mobile else 29, weight=600)]
    if mobile and not first:
        pieces.extend([label(19, 54, "Earlier reply", 13, color=MUTED),
                       arrow(203, 49, 22), label(255, 54, "New query", 13, color=MUTED)])
    if not mobile:
        if not first:
            pieces.extend([label(146, 58, "Earlier reply", 13, color=MUTED),
                           label(503, 58, "New query", 13, color=MUTED)])
        pieces.append(label(width-margin, 35, "Eunomia  /  CG-strict", 14, color=MUTED, anchor="end"))
        for x, value in [(29, "Group"), (146, "Born in the 1950s"), (300, "Born in the 1960s"),
                         (503, "Total"), (679, "Why")]:
            pieces.append(label(x, 78, value, 14, color=MUTED, weight=600))
    for y in ((61, 232, 415) if mobile else (88, 196, 303)):
        pieces.append(rule(margin, y, width-margin))
    for i, case in enumerate(cases):
        pieces.extend(case_row(case, i, first, mobile, origins))
    legend_y = 440 if mobile else 338
    pieces.extend([f'<circle cx="{margin+2}" cy="{legend_y-4}" r="2" fill="{TEAL}"/>',
                   label(margin+12, legend_y, "One dot = one person counted", 13, color=MUTED)])
    key_x = margin if mobile else 400
    key_y = legend_y+22 if mobile else legend_y
    pieces.extend([redaction(key_x,key_y-8),label(key_x+39,key_y,"Suppressed = count withheld",13,color=MUTED),'</svg>'])
    basename = "decision-decades" if first else "decision-totals"
    device = "-mobile" if mobile else ""
    (HERE / f"{basename}{device}.svg").write_text("\n".join(pieces)+"\n", encoding="utf-8")


def sharing_cover():
    drawing = ET.parse(HERE / "decision-totals.svg").getroot()
    for tag in ("metadata", "style"):
        drawing.remove(drawing.find("{http://www.w3.org/2000/svg}" + tag))
    inner = ET.tostring(drawing, encoding="unicode")
    inner = inner.replace('width="960" height="365"', 'x="35" y="153" width="1210" height="460"')
    inner = inner.replace('id="title"', 'id="frame-title"').replace('id="desc"', 'id="frame-desc"')
    inner = inner.replace('aria-labelledby="title desc"', 'aria-labelledby="frame-title frame-desc"')
    cover = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="640" viewBox="0 0 1280 640" role="img" aria-labelledby="title desc">',
        '<title id="title">CountGuard</title><desc id="desc">Two public replies on synthetic Eunomia data. One total is released and one is blocked.</desc>',
        svg_type(),
        f'<rect width="1280" height="640" fill="{PAPER}"/>',
        label(66, 110, "CountGuard", 81, weight=600),
        label(1220, 100, "Disclosure control for aggregate SQL", 23, color=MUTED, anchor="end"),
        f'<path d="M66 138H1219" stroke="{INK}" stroke-width="1.5"/>', inner, '</svg>',
    ]
    (HERE.parent / "project/social-preview.svg").write_text("\n".join(cover) + "\n", encoding="utf-8")


def render_sharing_png():
    from shutil import which
    from playwright.sync_api import sync_playwright

    project = HERE.parent / "project"
    with sync_playwright() as driver, driver.chromium.launch(executable_path=which("chromium")) as browser:
        page = browser.new_page(viewport={"width": 1280, "height": 640}, device_scale_factor=1)
        cover = (project / "social-preview.svg").read_text(encoding="utf-8")
        page.set_content("<style>body{margin:0}svg{display:block}</style>" + cover)
        page.evaluate("document.fonts.ready")
        page.screenshot(path=project / "social-preview.png")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cover-png", action="store_true", help="also export the sharing cover in Chromium")
    args = parser.parse_args()
    cases = checked_rows(json.loads((HERE / "console-record.json").read_text(encoding="utf-8")))
    for mobile in (False, True):
        origins = {}
        draw(cases, True, mobile, origins)
        draw(cases, False, mobile, origins)
    ET.register_namespace("", "http://www.w3.org/2000/svg")
    sharing_cover()
    if args.cover_png:
        render_sharing_png()
