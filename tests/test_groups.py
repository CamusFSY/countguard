"""The ledger test covers every union of atoms with fewer than k persons, not only single atoms and pairs.

Each decision of the GF(p) auditor is compared with an exhaustive search over exact rationals: every nonempty union of
small atoms (0 < size < k) whose total size is below k is tested for membership in the row space of the released rows
plus the candidate. Run: .venv/bin/python tests/test_groups.py"""
import itertools
from fractions import Fraction

import numpy as np
from pyroaring import BitMap

from lineageguard.core import LinearAuditor  # noqa: E402

K = 10


class QSpace:
    def __init__(self, rows):
        self.R, self.piv = [], []
        for r in rows:
            v = self.reduce([Fraction(x) for x in r])
            q = next((i for i, x in enumerate(v) if x), None)
            if q is None:
                continue
            v = [x / v[q] for x in v]
            self.R = [[a - row[q] * b for a, b in zip(row, v)] if row[q] else row for row in self.R]
            self.R.append(v); self.piv.append(q)

    def reduce(self, v):
        for p, row in zip(self.piv, self.R):
            if v[p]:
                c = v[p]; v = [a - c * b for a, b in zip(v, row)]
        return v

    def contains(self, v):
        return not any(self.reduce([Fraction(x) for x in v]))


def brute(committed, L, atoms, k):
    """Smallest number of atoms in a derivable union of fewer than k persons (0 if none)."""
    Q = QSpace([[1 if a.issubset(c) else 0 for a in atoms] for c in committed + [L]])
    sizes = [len(a) for a in atoms]
    small = [j for j, s in enumerate(sizes) if 0 < s < k]
    for r in range(1, len(small) + 1):
        for js in itertools.combinations(small, r):
            if sum(sizes[j] for j in js) < k and Q.contains([1 if j in js else 0 for j in range(len(atoms))]):
                return r
        if r >= k:
            break
    return 0


def run(trials=600, seed=1):
    rng = np.random.default_rng(seed)
    stats = dict(decisions=0, mismatch=0, by_size={}, old_would_miss=0)
    for _ in range(trials):
        U = int(rng.integers(12, 40))
        aud, old = LinearAuditor(K, combos=False), LinearAuditor(K, groups=False)   # 0/1-union test (R2); R6 combination test: tests/test_combinations.py
        committed = []
        for _ in range(int(rng.integers(3, 14))):
            kind = rng.random()
            i, j = sorted(rng.integers(0, U, 2).tolist())
            if kind < 0.5:
                S = BitMap(range(i, j + 1))
            elif kind < 0.7:
                S = BitMap(range(i, j + 1)); S.discard(int(rng.integers(i, j + 1)))
            else:
                S = BitMap(np.flatnonzero(rng.random(U) < rng.uniform(0.3, 0.8)).tolist())
            if not len(S):
                continue
            risky, why, st = aud.check(S)
            if len(st[0]) > 18:
                break
            bf = brute(committed, S, st[0], K)
            stats["decisions"] += 1
            stats["mismatch"] += risky != (bf > 0)
            if bf:
                stats["by_size"][bf] = stats["by_size"].get(bf, 0) + 1
                r_old, _, _ = old.check(S)
                stats["old_would_miss"] += not r_old
            if not risky:
                aud.commit(st); old.commit(old.check(S)[2]); committed.append(S)
    return stats


if __name__ == "__main__":
    st = run()
    print(st)
    assert st["mismatch"] == 0, st
    assert any(s >= 3 for s in st["by_size"]), "no union of 3+ atoms exercised"
    print(f"group test matches exhaustive rational search on {st['decisions']} decisions; "
          f"{st['old_would_miss']} risky decisions involved unions the atom/pair test missed")
