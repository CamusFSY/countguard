"""Draw both panels of Figure 3 from the reported estimates and session summaries."""
import csv
from decimal import Decimal, ROUND_HALF_UP
from figure_style import BLUE, INK, LINE, MUTED, ORANGE, PAPER, Plate

HERE = PAPER / 'figures'
MODES = {'Primary rules':'D1-primary', 'CG-standard':'R16-LG-standard', 'CG-strict':'R16-LG-strict'}
SEARCH = {'Primary rules, no ledger':'Primary rules, no ledger', 'Ledger per target':'Ledger per target',
          '+ seeded totals':'Per target + totals', 'One ledger per dataset':'Per dataset + totals',
          'Stronger search, one ledger':'Stronger search, shared', 'Public attributes only':'Public attributes only'}
COLOUR = {'above':ORANGE, 'within':BLUE, 'ref':MUTED}


def results():
    with (HERE / 'fig_results_source.csv').open(newline='') as f:
        records = list(csv.DictReader(f))
    points = {(r['panel'], r['row'], r['diagnosis']): r for r in records}
    expected = {(panel, row, disease) for panel, rows in [('a', SEARCH), ('b', MODES)]
                for row in rows for disease in ('uc', 'epilepsy')}
    if len(records) != len(expected) or set(points) != expected:
        raise ValueError('Source rows do not match the reported experiments.')
    with (PAPER.parent / 'data/results/r16_deepseek_agent_summary.csv').open(newline='') as f:
        sessions = list(csv.DictReader(f))
    plate = Plate(252,168)
    plate.text(1, 6, '(a) Held-out Search', 9.0, bold=True)
    plate.text(250, 6.5, 'Best of 600 candidates', 7.5, color=MUTED, align='right')
    plate.line(1, 12, 251, 12, INK, .65)
    plate.text(1, 20, 'Configuration', 7.9, italic=True)
    for left, name in ((92, 'Ulcerative Colitis'), (176, 'Epilepsy')):
        plate.text(left+33, 20, name, 8.2, bold=True, align='center')
        # Each condition uses the same linear scale. The two rules mark chance and the pre-registered bound.
        for v, dash, col in ((.5, (0,(1,1.4)), MUTED), (.6, (0,(3,1.8)), MUTED)):
            x = left + (v-.3)/.7*50
            for top, bottom in [(26,91),(113,142)]:
                plate.line(x, top, x, bottom, col, .55, dash)
        plate.line(left,145,left+50,145,LINE,.55)
        for v in (.3,.5,.8,1.0):
            x=left+(v-.3)/.7*50
            plate.line(x,145,x,147.5,MUTED,.55)
            plate.text(x,152,f'{v:.1f}',6.5,align='center',color=MUTED)
    plate.text(1, 101, '(b) Agent', 9, bold=True)
    plate.text(85, 101.5, 'Leaks', 7.6, italic=True, align='right')
    plate.text(250, 101.5, 'DeepSeek-V4.1-Flash', 7.5, color=MUTED, align='right')
    plate.line(1, 107, 251, 107, INK, .65)
    for panel, rows, ys in [('a', SEARCH, [31,42,53,64,75,88]), ('b', MODES, [115,126,137])]:
        for (row, name), y in zip(rows.items(),ys):
            plate.text(1,y,name if panel=='a' else row,7.65, color=MUTED if row=='Public attributes only' else INK)
            if panel == 'b':
                group = [s for s in sessions if s['gateway'] == name]
                leaked = sum(int(s['sessions_supp_new']) for s in group)
                total = sum(int(s['n']) for s in group)
                plate.text(85, y, f'{leaked}/{total}', 7.05, align='right', color=MUTED)
            for left, disease in ((92,'uc'),(176,'epilepsy')):
                r = points[panel,row,disease]
                lo, mid, hi = [float(r[k]) for k in ('ci_lo','value','ci_hi')]
                if not .3 <= lo <= mid <= hi <= 1:
                    raise ValueError(f'Interval outside the plot range: {r}')
                color = COLOUR[r['verdict']]
                x0,xc,x1=[left+(v-.3)/.7*50 for v in (lo,mid,hi)]
                plate.line(x0,y,x1,y,color,.9,z=3)
                for x in (x0,x1):
                    plate.line(x,y-1.55,x,y+1.55,color,.65,z=3)
                plate.ax.plot(xc,y,marker='o' if disease=='uc' else 'D',ms=3.3,
                              markeredgewidth=.65,markeredgecolor=color,
                              markerfacecolor='white' if r['verdict']=='ref' else color,zorder=4)
                estimate = Decimal(r['value']).quantize(Decimal('.01'),rounding=ROUND_HALF_UP)
                plate.text(left+73.8,y,str(estimate),7.6,align='right',color=color)
    plate.text(1,151,'Balanced accuracy',7.7,italic=True)
    plate.line(2,162,13,162,MUTED,.6,(0,(1,1.4)));plate.text(16,162,'Chance 0.50',7.15)
    plate.line(71,162,82,162,MUTED,.6,(0,(3,1.8)));plate.text(85,162,'Pre-registered bound 0.60',7.15)
    return plate


if __name__ == '__main__':
    results().save(PAPER / 'icde' / 'fig_results')
