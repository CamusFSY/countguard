"""Alternative architecture drawings at the same double-column width as the manuscript."""
from figure_style import BLUE, INK, LINE, MUTED, PALE, PAPER, Plate


def pipeline():
    p = Plate(516, 134)
    p.text(1, 8, 'Aggregate Query', 10.5, bold=True)
    p.text(110, 8, 'CountGuard Gateway', 10.5, bold=True)
    p.text(226, 8, 'Trusted Research Environment', 8, color=MUTED)
    p.line(1, 15, 91, 15, INK, .8); p.line(106, 15, 515, 15, INK, .8)
    p.line(98, 2, 98, 117, LINE, .65, (0,(2,2)))
    p.step(1, 2, 32, 'MCP Client'); p.text(3, 47, 'run_aggregate_sql', 8, italic=True)
    p.text(3, 61, 'A sequence of counts', 8); p.arrow(78, 32, 106, 32)
    p.step(2, 110, 32, 'Analyze and Rewrite')
    p.text(111, 47, 'DuckDB returns two bitmaps', 8)
    p.text(111, 61, 'L(c)   Persons counted', 8)
    p.text(111, 75, 'K(c)   Public matches', 8)
    p.arrow(196, 58, 221, 58)
    p.step(3, 225, 32, 'Dataset Ledger', color=BLUE)
    p.text(226, 47, 'One per dataset version', 8)
    p.text(226, 61, 'Public diagnosis totals', 8)
    p.text(226, 75, '+ earlier releases', 8)
    p.arrow(313, 32, 332, 32)
    p.step(4, 336, 32, 'Audit the Candidate')
    p.text(337, 47, 'Public skeletons first', 8.5, bold=True)
    p.text(337, 60, 'Atom floor*, combination, suppression guard', 8)
    p.text(337, 76, 'Then case counts', 8.5, bold=True)
    p.text(337, 89, 'Small-cell rule, count check, range check*', 8)
    p.text(337, 100, '* CG-strict only', 7.2, color=MUTED, italic=True)
    p.line(1, 106, 515, 106, LINE, .6)
    p.step(5, 2, 117, 'Reply to Agent'); p.text(2, 130, 'Release, suppress, or block with a reason', 8)
    p.text(172, 119, 'Q1  48 released', 8); p.text(247, 119, 'Q2  blocked', 8, bold=True, color=BLUE)
    p.step(6, 360, 117, 'Trusted Checker'); p.text(360, 130, 'Status, rule and true count', 8)
    return p


def sequence():
    p = Plate(516, 134)
    lanes = [46,191,346,470]
    for x,t in zip(lanes, ['MCP Client','Query Gateway','Dataset Ledger','Checker']):
        p.text(x, 8, t, 10, color=BLUE if t=='Dataset Ledger' else INK, bold=True, align='center')
        p.line(x, 18, x, 130, LINE, .65, (0,(2,2)))
    p.line(114, 16, 514, 16, INK, .65); p.text(464, 24,'Trusted environment',7,italic=True,color=MUTED,align='center')
    p.arrow(46, 36, 191, 36); p.step(1, 52, 28, 'run_aggregate_sql',size=8.1)
    p.step(2, 199, 45, 'Rewrite in DuckDB',size=8.3)
    p.text(199, 57, 'L(c) persons counted, K(c) public matches', 7.8)
    p.arrow(191, 74, 346, 74); p.step(3, 202, 66.5, 'Audit candidate cell',size=8.2)
    p.rect(352, 35, 98, 42, PALE)
    p.text(357, 43, 'One Ledger per Version',8.3,bold=True,color=BLUE)
    p.text(357, 55, 'Seeded diagnosis totals',7.8); p.text(357, 67, '+ prior releases',7.8)
    p.step(4, 200, 84, 'Public checks, then case checks',size=8.3)
    p.arrow(346, 93, 191, 93)
    p.arrow(191, 111, 46, 111); p.step(5, 56, 103, 'Return cell status',size=8.3)
    p.text(51, 123, 'Q1  48 released     Q2  blocked',8.0,color=BLUE)
    p.arrow(191, 118, 470, 118); p.step(6, 289, 110, 'Log status, rule and true count',size=8.3)
    return p


if __name__ == '__main__':
    destination = PAPER / 'figures' / 'alternatives'
    pipeline().save(destination / 'A-query-path', ('svg',))
    sequence().save(destination / 'C-message-sequence', ('svg',))
