"""Draw the CountGuard system overview in desktop and phone reading orders."""

from html import escape
from pathlib import Path

from web_style import INK, MUTED, PAPER, RULE, RELEASE, BLUE, WASH, svg_type

HERE = Path(__file__).resolve().parent
DESCRIPTION = (
    "An analyst uses the web console or an AI agent uses an MCP client. CountGuard "
    "rewrites the aggregate SQL against a frozen DuckDB snapshot to find the people "
    "counted and the group defined by public filters. The per-cell audit checks that "
    "public group first and consults a release ledger shared across sessions on the "
    "same dataset version. The caller receives an exact count or a withheld status "
    "with a reason. A trusted checker can inspect the true count and the decision log."
)


def text(x, y, value, size=16, *, color=INK, bold=False):
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{600 if bold else 400}" '
            f'fill="{color}">{escape(value)}</text>')


def lines(x, y, values, size=15, *, color=MUTED, step=21):
    return ''.join(text(x, y + i * step, value, size, color=color) for i, value in enumerate(values))


def wire(d, *, start=False, end=True):
    heads = ' marker-start="url(#tip)"' if start else ''
    if end:
        heads += ' marker-end="url(#tip)"'
    return f'<path d="{d}" class="wire"{heads}/>'


def panel(x, y, width, height, *, highlight=False):
    fill = WASH if highlight else PAPER
    return (f'<rect x="{x}" y="{y}" width="{width}" height="{height}" '
            f'rx="3" fill="{fill}" stroke="{RULE}" stroke-width="1.15"/>')


def client(x, y, name, role):
    return text(x, y, name, 19, bold=True) + text(x, y+23, role, 15, color=MUTED)


def storage(x, y, width, height, title, details, *, ledger=False, compact=False):
    color = BLUE if ledger else MUTED
    content = [panel(x, y, width, height, highlight=ledger)]
    if ledger:
        content.append(f'<path d="M{x+1} {y+3}v{height-6}" stroke="{BLUE}" stroke-width="2"/>')
    content.append(text(x+14, y+26, title, 15.5 if compact else 17, color=BLUE if ledger else INK, bold=True))
    content.append(lines(x+14, y+(43 if compact else 48), details, 14, color=color, step=18))
    return ''.join(content)


def public_reply(x, y):
    return ''.join([text(x, y, "Public reply", 21, bold=True),
                    text(x, y+29, "Exact count", 17, color=RELEASE, bold=True),
                    text(x+107, y+29, "or", 14, color=MUTED),
                    text(x, y+53, "Suppressed / Blocked", 15, color=BLUE, bold=True),
                    text(x, y+74, "with a reason", 15, color=MUTED)])


def checker(x, y):
    return ''.join([text(x, y, "Trusted checker", 20, bold=True),
                    text(x, y+27, "Private decision log", 16),
                    lines(x, y+51, ["True count and rule", "for each decision."])])


def wide():
    x, y, width, height = 207, 29, 515, 290
    return 1000, 350, [
        panel(x, y, width, height),
        text(228, 66, "CountGuard gateway", 24, bold=True),
        f'<path d="M228 84H701" stroke="{RULE}"/>',
        client(20, 115, "Web console", "Analyst"),
        client(20, 221, "MCP client", "AI agent"),
        wire("M155 111H174V215H155", end=False),
        wire("M174 123H222"),
        text(232, 129, "Rewrite SQL", 19, bold=True),
        lines(232, 156, ["Find who was counted", "and who met the public filters."]),
        wire("M407 123H463"),
        text(477, 129, "Audit each cell", 19, bold=True),
        lines(477, 156, ["Check the public group first.", "Test against earlier releases."]),
        wire("M270 192V222", start=True),
        wire("M523 192V222", start=True),
        storage(229, 229, 218, 72, "DuckDB", ["Frozen data snapshot"]),
        storage(468, 229, 232, 72, "Shared release ledger", ["One per dataset version"], ledger=True),
        wire("M638 123H758", end=False),
        wire("M758 123V73H790"), wire("M758 123V230H790"),
        public_reply(800, 77), checker(800, 235),
    ]


def narrow():
    return 390, 523, [
        client(21, 30, "Web console", "Analyst"),
        client(220, 30, "MCP client", "AI agent"),
        wire("M76 65V76H280V65", end=False),
        wire("M171 76V96"),
        panel(16, 102, 358, 266),
        text(30, 133, "CountGuard gateway", 23, bold=True),
        f'<path d="M30 148H361" stroke="{RULE}"/>',
        text(31, 177, "Rewrite SQL", 18, bold=True),
        lines(31, 199, ["Find the people counted", "and the public group."], 14, step=19),
        storage(224, 157, 136, 71, "DuckDB", ["Frozen data", "snapshot"], compact=True),
        wire("M202 182H219", start=True),
        wire("M48 229V249"),
        text(31, 275, "Audit each cell", 18, bold=True),
        lines(31, 298, ["Check the public group", "first, then earlier releases."], 14, step=19),
        storage(224, 255, 136, 82, "Release ledger", ["Shared per", "dataset version"], ledger=True, compact=True),
        wire("M202 278H219", start=True),
        wire("M94 327V385H284", end=False),
        wire("M94 385V405"), wire("M284 385V405"),
        public_reply(21, 433), checker(215, 433),
    ]


def render(mobile):
    width, height, elements = narrow() if mobile else wide()
    definition = (f'<defs><marker id="tip" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="8" '
                  'markerHeight="8" markerUnits="userSpaceOnUse" orient="auto-start-reverse">'
                  f'<path d="M1 1l5 3-5 3" fill="none" stroke="{MUTED}" stroke-width="1.4" '
                  'stroke-linecap="round" stroke-linejoin="round"/></marker></defs>')
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
             f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
             '<title id="title">CountGuard system overview</title>',
             f'<desc id="desc">{escape(DESCRIPTION)}</desc>', svg_type(), definition,
             f'<style>.wire{{fill:none;stroke:{MUTED};stroke-width:1.4;stroke-linejoin:round}}</style>',
             f'<rect width="{width}" height="{height}" fill="{PAPER}"/>', *elements, '</svg>']
    suffix = "-mobile" if mobile else ""
    (HERE / f"query-path{suffix}.svg").write_text("\n".join(parts) + "\n", encoding="utf-8")


if __name__ == "__main__":
    render(False)
    render(True)
