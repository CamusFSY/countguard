"""Draw two views of the public console replies as editable vector figures."""

from html import escape
import json
from math import ceil, log, sqrt
from pathlib import Path
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
PAPER, INK, MUTED, RULE = "#faf8f1", "#1e2633", "#525765", "#cecac1"
BLUE, BLUE_EDGE, BLUE_SIDE = "#5266c5", "#263a83", "#344a99"
LAVENDER = ("#a2a6eb", "#6670ae", "#7780bf")
RUST, PEACH = "#94492f", "#f3c7a1"
GROUPS = ((8507, "Men"), (8532, "Women"))
DECADES = (1950, 1960)


def label(x, y, content, size=16, *, color=INK, family="sans", weight=400, anchor="start"):
    faces = {"sans": "Inter,Arial,sans-serif", "serif": "Georgia,Liberation Serif,serif",
             "mono": "ui-monospace,Consolas,Liberation Mono,monospace"}
    return (f'<text x="{x:g}" y="{y:g}" text-anchor="{anchor}" font-family="{faces[family]}" '
            f'font-size="{size:g}" font-weight="{weight}" fill="{color}">{escape(str(content))}</text>')


def polygon(points, fill, stroke=None):
    coords = " ".join(f"{x:.2f},{y:.2f}" for x, y in points)
    edge = f' stroke="{stroke}" stroke-width=".8" stroke-linejoin="round"' if stroke else ""
    return f'<polygon points="{coords}" fill="{fill}"{edge}/>'


def surface(cols, rows, width, center):
    """Return a common oblique projection centered on the printed field."""
    u = width / (cols + rows)
    v = u * .46
    cx, cy = center

    def project(col, row):
        return (cx + (col - row - (cols - rows) / 2) * u,
                cy + (col + row - (cols + rows) / 2) * v)
    return project


def outline(project, x, y, width, height):
    return [project(x, y), project(x + width, y), project(x + width, y + height), project(x, y + height)]


def raised(top, depth, face, right, front, edge=None):
    lowered = [(x, y + depth) for x, y in top]
    return (polygon([top[1], top[2], lowered[2], lowered[1]], right)
            + polygon([top[2], top[3], lowered[3], lowered[2]], front)
            + polygon(top, face, edge))


def tile_field(count, center, pitch, group, first_decade=None):
    """One visible tile for each person in a released count."""
    if count == 0:
        return '<g class="tile-field" data-count="0"/>'
    def cost(cols):
        rows = ceil(count / cols)
        return abs(log(cols / rows / 1.65)) + 4 * (cols * rows - count) / count
    cols = min(range(1, min(count, 3 * ceil(sqrt(count))) + 1), key=cost)
    rows = ceil(count / cols)
    width = pitch * (cols + rows)
    project = surface(cols, rows, width, center)
    faces = [f'<g class="tile-field" data-count="{count}">']
    for index in sorted(range(count), key=lambda i: i // rows + i % rows):
        col, row = index // rows, index % rows
        top = outline(project, col + .055, row + .055, .89, .89)
        later = first_decade is not None and index >= first_decade
        if first_decade is not None:
            shift = 1 if later else -1
            top = [(x + shift * width * .024, y + shift * width * .013) for x, y in top]
        decade = group[1] if len(group) == 2 else DECADES[int(later)]
        ordinal = index - first_decade if later else index
        key = f"{group[0]}-{decade}-{ordinal}"
        colors = LAVENDER if decade == DECADES[1] else (BLUE, BLUE_EDGE, BLUE_SIDE)
        faces.append(f'<g class="unit" data-position="{key}">' + raised(top, pitch * .31, *colors) + '</g>')
    return "".join(faces) + "</g>"


def seal(center, width):
    """A constant redaction symbol. Its geometry has no count input."""
    project = surface(7, 5, width, center)
    top = outline(project, 0, 0, 7, 5)
    edges = raised(top, width * .032, PEACH, "#a86242", "#ca8058", RUST)
    hatch = polygon(top, "url(#hatch)")
    # A single ink band is the print convention for a missing numeric reply.
    band = polygon(outline(project, 1.25, 2.10, 4.50, .80), RUST)
    return '<g class="redaction">' + edges + hatch + band + '</g>'


def mark(row, center, pitch, stamp_width, first_decade=None):
    if row["status"] == "released":
        return tile_field(row["count"], center, pitch, row["group"], first_decade)
    if row["status"] not in ("suppressed", "blocked") or "count" in row:
        raise ValueError("A masked public reply must contain only its status and reason.")
    return seal(center, stamp_width)


def group_panel(rows, earlier, sex, name, first_query, x, y, width, mobile):
    parts = [label(x, y, name, 18, weight=600)]
    center = x + width / 2
    pitch = width * (.040 if mobile else .048)
    stamp_width = width * (.43 if mobile else .46)
    if first_query:
        for i, decade in enumerate(DECADES):
            row = rows[sex, decade]
            cx = x + width * (.245 if i == 0 else .755)
            parts.append(mark(row, (cx, y + (57 if mobile else 86)), pitch, stamp_width))
            value = row.get("count", row["status"].capitalize())
            color = BLUE_EDGE if row["status"] == "released" else RUST
            parts.append(label(cx, y + (119 if mobile else 167), value, 29 if isinstance(value, int) else 22,
                               color=color, family="serif", anchor="middle"))
            parts.append(label(cx, y + (140 if mobile else 191), f"{decade}s", 13, color=MUTED, anchor="middle"))
    else:
        row = rows[sex,]
        previous = [earlier[sex, decade] for decade in DECADES]
        released = row["status"] == "released"
        split = None
        if released and all(r["status"] == "released" for r in previous):
            if sum(r["count"] for r in previous) != row["count"]:
                raise ValueError("The released total must match its two recorded components.")
            split = previous[0]["count"]
        art_width = width * (.56 if mobile else .70)
        art_center = (x + width * .70, y + 65) if mobile else (center, y + 81)
        parts.append(mark(row, art_center, pitch, stamp_width, split))
        if split is not None and not mobile:
            for j, prior in enumerate(previous):
                side = -1 if j == 0 else 1
                lx = center + side * width * .47
                ly = y + 41
                end_x = center + side * art_width * .22
                end_y = art_center[1] + (-13 if j == 0 else 3)
                anchor = "start" if j == 0 else "end"
                parts.append(label(lx, ly, f'{prior["group"][1]}s · {prior["count"]}', 13,
                                   color=MUTED, family="mono", anchor=anchor))
                parts.append(f'<path d="M{lx:.1f} {ly+6:.1f}h{(-side)*43}L{end_x:.1f} {end_y:.1f}" fill="none" stroke="#667187"/>')
                parts.append(f'<circle cx="{end_x:.1f}" cy="{end_y:.1f}" r="2.8" fill="{INK}" stroke="{PAPER}"/>')
        elif not released and not mobile:
            periods = ", ".join(f'{r["group"][1]}s' for r in previous if r["status"] == "suppressed")
            lx, ly = center + width * .47, y + 41
            ex, ey = center + stamp_width * .18, art_center[1] - 8
            callout = f"{periods} · suppressed" if periods else "Blocked reply"
            parts.append(label(lx, ly, callout, 13,
                               color=MUTED, family="mono", anchor="end"))
            parts.append(f'<path d="M{lx:.1f} {ly+6:.1f}h-43L{ex:.1f} {ey:.1f}" fill="none" stroke="#876f63"/>')
            parts.append(f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="2.8" fill="{RUST}" stroke="{PAPER}"/>')
        value = str(row.get("count", row["status"].capitalize()))
        text_y = y + (80 if mobile else 199)
        parts.append(label(x, text_y, value, (48 if released else 36) if mobile else (66 if released else 55),
                           color=BLUE_EDGE if released else RUST, family="serif"))
        caption = "Exact total" if released else "No numeric reply"
        if mobile:
            if split is not None:
                caption = f'{split} + {previous[1]["count"]} released'
            parts.append(label(x, text_y + 23, caption, 13, color=MUTED))
        else:
            parts.append(label(x + (96 if released else 202), text_y - 3, caption, 16, color=MUTED))
    return parts


def draw(request, earlier, mobile):
    first = request["query"] == 1
    rows = {tuple(row["group"]): row for row in request["rows"]}
    width = 384 if mobile else 960
    height = 476 if mobile else 365
    inset = 18 if mobile else 34
    title = "Counts by birth decade" if first else "Totals by sex"
    description = ("The men's decade counts are 24 and 21. The women's counts are 12 and suppressed."
                   if first else "The men's total is 45. The women's total is blocked.")
    pieces = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
        f'<title id="title">Q{request["query"]}. {title}</title>',
        f'<desc id="desc">{description} Each blue tile represents one person in a released count. Hatching encodes a withheld reply and has no numerical scale.</desc>',
        '<defs><pattern id="hatch" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(29)"><path d="M0 0V7" stroke="#ae6848" stroke-width="1.45"/></pattern></defs>',
        f'<rect width="{width}" height="{height}" fill="{PAPER}"/>',
        label(inset, 37 if mobile else 46, f'Q{request["query"]}', 15, color=MUTED, family="mono"),
        label(inset + (38 if mobile else 51), 38 if mobile else 48, title, 24 if mobile else 31, family="serif"),
    ]
    if not mobile:
        pieces.append(label(width - inset, 45, "Eunomia  /  CG-strict", 14, color=MUTED, family="mono", anchor="end"))
    head_rule = 55 if mobile else 68
    pieces.append(f'<path d="M{inset} {head_rule}H{width-inset}" stroke="{RULE}"/>')
    for i, (sex, name) in enumerate(GROUPS):
        if mobile:
            x, y = inset, 83 + i * 172
            if i:
                pieces.append(f'<path d="M{inset} {y-22}H{width-inset}" stroke="{RULE}"/>')
            panel_width = width - 2 * inset
        else:
            x, y, panel_width = inset + 480 * i, 103, 410
        pieces.extend(group_panel(rows, earlier, sex, name, first, x, y, panel_width, mobile))
    if not mobile:
        pieces.append(f'<path d="M475 90V311" stroke="{RULE}"/>')
    legend_y = height - (43 if mobile else 23)
    pieces.append(f'<path d="M{inset} {legend_y-20}H{width-inset}" stroke="{RULE}"/>')
    pieces.append(f'<rect x="{inset}" y="{legend_y-9}" width="10" height="10" fill="{BLUE}"/>')
    pieces.append(label(inset + 18, legend_y, "One tile = one person counted", 14 if mobile else 13, color=MUTED))
    hatch_x = inset if mobile else 364
    hatch_y = legend_y + (23 if mobile else 0)
    pieces.append(f'<rect x="{hatch_x}" y="{hatch_y-9}" width="13" height="10" fill="{PEACH}" stroke="{RUST}"/><rect x="{hatch_x}" y="{hatch_y-9}" width="13" height="10" fill="url(#hatch)"/>')
    pieces.append(label(hatch_x + 21, hatch_y, "Hatching = value withheld", 14 if mobile else 13, color=MUTED))
    pieces.append("</svg>")
    stage = "decades" if first else "totals"
    device = "-mobile" if mobile else ""
    (HERE / f"decision-{stage}{device}.svg").write_text("\n".join(pieces) + "\n", encoding="utf-8")


def add_motion_coordinates(mobile):
    """Map positions in the two count drawings for the project page's optional transition."""
    svg_ns = "http://www.w3.org/2000/svg"
    device = "-mobile" if mobile else ""
    first = ET.parse(HERE / f"decision-decades{device}.svg")
    path = HERE / f"decision-totals{device}.svg"
    last = ET.parse(path)

    def tile_geometry(tile):
        face = tile.findall(f"{{{svg_ns}}}polygon")[-1]
        points = [tuple(map(float, p.split(","))) for p in face.get("points").split()]
        x, y = points[0]
        return x, y, max(px for px, _ in points) - min(px for px, _ in points)

    tiles = './/*[@data-position]'
    origins = {node.get("data-position"): tile_geometry(node) for node in first.findall(tiles)}
    for node in last.findall(tiles):
        ox, oy, size = origins[node.get("data-position")]
        x, y, target_size = tile_geometry(node)
        scale = size / target_size
        node.set("data-from", f"{scale:.6f},0,0,{scale:.6f},{ox-scale*x:.4f},{oy-scale*y:.4f}")
    ET.register_namespace("", svg_ns)
    path.write_text(ET.tostring(last.getroot(), encoding="unicode") + "\n", encoding="utf-8")


def sharing_cover():
    inner = (HERE / "decision-totals.svg").read_text()
    inner = inner.replace('width="960" height="365"', 'x="35" y="153" width="1210" height="460"')
    inner = inner.replace('id="title"', 'id="frame-title"').replace('id="desc"', 'id="frame-desc"')
    inner = inner.replace('aria-labelledby="title desc"', 'aria-labelledby="frame-title frame-desc"')
    cover = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="640" viewBox="0 0 1280 640" role="img" aria-labelledby="title desc">',
        '<title id="title">CountGuard</title><desc id="desc">Two public replies on synthetic Eunomia data. One total is released and one is blocked.</desc>',
        f'<rect width="1280" height="640" fill="{PAPER}"/>',
        label(66, 110, "CountGuard", 88, family="serif"),
        label(1220, 100, "Disclosure control for aggregate SQL", 23, color=MUTED, anchor="end"),
        f'<path d="M66 138H1219" stroke="{INK}" stroke-width="1.5"/>', inner, '</svg>',
    ]
    (HERE.parent / "project/social-preview.svg").write_text("\n".join(cover) + "\n", encoding="utf-8")


if __name__ == "__main__":
    record = json.loads((HERE / "console-record.json").read_text(encoding="utf-8"))
    if record["policy"] != "CG-strict" or [r["query"] for r in record["requests"]] != [1, 2]:
        raise ValueError("Expected the two published CG-strict requests.")
    earlier = {tuple(row["group"]): row for row in record["requests"][0]["rows"]}
    for request in record["requests"]:
        for mobile in (False, True):
            draw(request, earlier, mobile)
    for mobile in (False, True):
        add_motion_coordinates(mobile)
    sharing_cover()
