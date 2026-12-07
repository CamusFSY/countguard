"""Draw Figure 1. Coordinates and labels can also be edited directly in the SVG."""
from figure_style import BLUE, FAINT, INK, LINE, MUTED, PALE, PAPER, Plate


def overview():
    p = Plate(516, 134)
    p.text(2, 6, 'MCP Client', 10, bold=True)
    p.line(2, 14, 83, 14, INK, .8)
    p.text(98, 6, 'CountGuard', 11, bold=True)
    p.text(170, 6.5, 'Trusted Research Environment', 8.3, color=MUTED)
    p.line(96, 14, 514, 14, INK, .8)
    p.line(90, 0, 90, 132, LINE, .65, (0, (2, 2)))

    p.step(1, 2, 28, 'Agent Query')
    p.text(3, 43, 'run_aggregate_sql', 8, italic=True)
    p.text(3, 56, 'Q1  Men with colitis,', 7.9)
    p.text(16, 66, 'born 1933–49', 7.9)
    p.text(3, 79, 'Q2  Same cohort,', 7.9)
    p.text(16, 89, 'one person fewer', 7.9)
    p.arrow(72, 28, 96, 28)

    p.step(2, 100, 28, 'SQL Rewriter')
    p.text(101, 43, 'DuckDB returns two sets', 7.9)
    p.text(101, 55, 'per output cell c.', 7.9)
    p.text(101, 71, 'L(c)   Persons counted', 8.0)
    p.text(101, 85, 'K(c)   Public matches', 8.0)
    p.arrow(177, 28, 204, 28)

    p.step(3, 208, 28, 'Dataset Ledger', color=BLUE)
    p.text(209, 42, 'One per version, seeded with public totals', 7.8)
    p.rect(307, 49, 40, 43, PALE)
    p.text(209, 56, 'Public set', 7.5, italic=True, color=MUTED)
    p.text(282, 56, '238 others', 7.6, align='center')
    p.text(327, 56, '1 person', 7.6, bold=True, color=BLUE, align='center')
    p.line(209, 62, 347, 62, LINE, .5)
    p.text(210, 70, 'Q1 (released)', 7.6)
    p.text(210, 84, 'Q2 (candidate)', 7.6)
    for y, val in ((70,'1'),(84,'0')):
        p.text(282, y, '1', 8.6, align='center')
        p.text(327, y, val, 9.5, bold=True, color=BLUE, align='center')
    p.arrow(349, 28, 369, 28)

    p.step(4, 373, 28, 'Checks in CG-strict')
    p.text(374, 43, 'Public skeletons first', 8.4, bold=True)
    p.text(374, 56, 'Q2 would create a one-person atom.', 8)
    p.text(374, 68, 'The atom floor blocks Q2 (k = 10).', 8, color=BLUE)
    p.text(374, 84, 'Case-count checks follow if needed.', 7.7, color=MUTED)

    p.line(452, 90, 452, 98, MUTED, .65)
    p.line(42, 98, 452, 98, MUTED, .65)
    p.arrow(42, 98, 42, 104); p.arrow(452, 98, 452, 104)
    p.step(5, 2, 111, 'Agent Reply')
    p.text(3, 126, '48, then blocked', 8.5, color=BLUE, bold=True)
    p.text(101, 116, 'Cell outcomes', 7.9, italic=True, color=MUTED)
    p.text(101, 127, 'Released, suppressed below k, or blocked with a reason', 8)
    p.step(6, 373, 111, 'Checker Log')
    p.text(374, 126, 'Status, rule and true count', 8)
    return p


if __name__ == '__main__':
    overview().save(PAPER / 'icde' / 'fig_overview')
