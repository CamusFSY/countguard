"""A unit chart of the two synthetic queries in the opening example of the paper."""
import ast

from web_style import ROOT, MINT, COPPER, NIGHT_RULE, NIGHT_TEXT, PAPER, svg_type

ASSETS = ROOT / "docs/project/assets"


def paper_example():
    # Read Figure 1 without importing the plotting stack.
    source = ROOT / "paper/figures/draw_overview.py"
    rows = {}
    for item in ast.walk(ast.parse(source.read_text())):
        if isinstance(item, ast.Tuple) and len(item.elts) == 6 and all(isinstance(x, ast.Constant) for x in item.elts):
            _, query, _, _, cohort, count = ast.literal_eval(item)
            if query in ("Q1", "Q2"):
                rows[query] = cohort, count
    if rows != {"Q1": (239, 48), "Q2": (238, 47)}:
        raise ValueError("Check the public cohort example and its accompanying text against Figure 1.")
    return rows["Q1"], rows["Q2"]


def plot(checker):
    rows = paper_example()
    first_count, second_count = rows[0][1], rows[1][1]
    title = "Trusted checker" if checker else "AI agent"
    desc = ("48 cases in the first group, 47 after excluding one man." if checker else
            "The first query returns 48. The agent receives Blocked on the second.")
    elements = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="684" height="394" viewBox="0 0 684 394">',
        f'<title>{title}</title><desc>{desc}</desc>', svg_type(),
        f'<text fill="{PAPER}" x="0" y="25" font-size="27" font-weight="600" letter-spacing="-.8">{title}’s view</text>',
        f'<text fill="{NIGHT_TEXT}" x="684" y="25" text-anchor="end" font-size="24">One dot per case</text>',
        f'<path d="M0 52H684M0 226H684" stroke="{NIGHT_RULE}" stroke-width="2"/>'
    ]
    for i, (group, cases) in enumerate(rows):
        top = 83 + i*174
        elements.append(f'<text x="0" y="{top+18}" fill="{NIGHT_TEXT}" font-size="25">{group} men</text>')
        if i and not checker:
            elements += [
                f'<text x="0" y="{top+98}" fill="{COPPER}" font-weight="600" font-size="63" letter-spacing="-3">Blocked</text>',
                f'<path d="M299 {top+67}H680" stroke="{NIGHT_RULE}" stroke-width="3" stroke-dasharray="8 11"/>',
            ]
            continue
        elements.append(f'<text x="-4" y="{top+116}" fill="{PAPER}" font-weight="600" font-size="96" letter-spacing="-5">{cases}</text>')
        for k in range(first_count):
            x, y = 193 + 43 * (k % 12), top + 5 + 36 * (k // 12)
            if checker and k == second_count:
                style = (f'r="13" fill="{COPPER}"' if i == 0 else
                         f'r="12" fill="none" stroke="{COPPER}" stroke-width="3" stroke-dasharray="5 5"')
            else:
                style = f'r="12" fill="{MINT}"'
            elements.append(f'<circle cx="{x}" cy="{y}" {style}/>')
    elements.append('</svg>')
    return "\n".join(elements)+'\n'


if __name__ == "__main__":
    for mode in ("checker", "agent"):
        (ASSETS / f"cohort-{mode}.svg").write_text(plot(mode == 'checker'), encoding="utf-8")
