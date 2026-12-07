"""R6: the combination test blocks exactly when some nonzero linear combination of small-atom counts is derivable.

For random ledgers the GF(p) dimension of W = rowspace ∩ span{e_a : 0 < |a| < k} is compared with the exact rational
dimension rank(R) + #small - rank([R; E_small]). Also checks the swap example: after 'band minus t' and 'band minus u'
the earlier 0/1 test passes while the combination test blocks.
Run: .venv/bin/python tests/test_combinations.py"""

import numpy as np
from pyroaring import BitMap

from lineageguard.core import LinearAuditor, small_combination_dim  # noqa: E402
from test_groups import QSpace  # noqa: E402

K = 10


def exact_dim(rows, sizes, k):
    small = [j for j, s in enumerate(sizes) if 0 < s < k]
    if not small:
        return 0
    rR = len(QSpace(rows).piv)
    E = [[1 if j == a else 0 for j in range(len(sizes))] for a in small]
    return rR + len(small) - len(QSpace(rows + E).piv)


def swap_example():
    band = BitMap(range(0, 60))
    t, u = 7, 30
    old, new = LinearAuditor(K, combos=False), LinearAuditor(K)
    for aud in (old, new):
        _, _, st = aud.check(band - BitMap([t])); aud.commit(st)
    r_old = old.check(band - BitMap([u]))
    r_new = new.check(band - BitMap([u]))
    assert not r_old[0], r_old[1]
    assert r_new[0], "combination test should block the swap"
    print("swap example: earlier test releases, combination test blocks:", r_new[1])


def run(trials=600, seed=5):
    rng = np.random.default_rng(seed)
    st = dict(decisions=0, positive=0, mismatch=0)
    for _ in range(trials):
        U = int(rng.integers(15, 60))
        aud = LinearAuditor(k=10**9, pairs=False)        # build a ledger without blocking
        cells = []
        for _ in range(int(rng.integers(2, 10))):
            i, j = sorted(rng.integers(0, U, 2).tolist())
            r = rng.random()
            S = BitMap(range(i, j + 1)) if r < 0.4 else (BitMap(range(i, j + 1)) - BitMap([int(rng.integers(i, j + 1))]) if r < 0.7
                                                         else BitMap(np.flatnonzero(rng.random(U) < rng.uniform(0.3, 0.9)).tolist()))
            if not len(S):
                continue
            _, _, s = aud.check(S)
            atoms, R, piv, _ = s
            if len(atoms) > 16:
                break
            sizes = np.fromiter((len(a) for a in atoms), dtype=np.int64, count=len(atoms))
            rows = [[1 if a.issubset(c) else 0 for a in atoms] for c in cells + [S]]
            d_gf = small_combination_dim(R, piv, sizes, K)
            d_q = exact_dim(rows, list(sizes), K)
            st["decisions"] += 1; st["positive"] += d_q > 0; st["mismatch"] += (d_gf > 0) != (d_q > 0)
            aud.commit(s); cells.append(S)
    return st


if __name__ == "__main__":
    swap_example()
    s = run()
    print(s)
    assert s["mismatch"] == 0, s
    print("OK")
