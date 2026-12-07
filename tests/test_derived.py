"""R4: the derived-count guard finds every derivable union of atoms with fewer than k cases (zero included).

Random ledgers with random case sets; each decision of small_count_witness on the GF(p) ledger is compared with an
exhaustive search over exact rationals: every nonempty union of atoms whose total number of cases is below k is tested
for membership in the row space of the released rows plus the candidate. Every reported witness is also checked.
Run: .venv/bin/python tests/test_derived.py"""
import itertools

import numpy as np
from pyroaring import BitMap

from lineageguard.core import LinearAuditor, small_count_witness  # noqa: E402
from test_groups import QSpace  # noqa: E402

K = 10


def brute(Q, atoms, y, k):
    low = [j for j in range(len(atoms)) if y[j] < k]
    for r in range(1, len(low) + 1):
        for js in itertools.combinations(low, r):
            if sum(y[j] for j in js) < k and Q.contains([1 if j in js else 0 for j in range(len(atoms))]):
                return True
    return False


def run(trials=500, seed=3, side="cases"):
    rng = np.random.default_rng(seed)
    st = dict(decisions=0, risky=0, mismatch=0, budget=0, bad_witness=0, zero_case_witness=0)
    for _ in range(trials):
        U = int(rng.integers(30, 120))
        cases = BitMap(np.flatnonzero(rng.random(U) < rng.uniform(0.02, 0.4)).tolist())
        aud = LinearAuditor(k=0, pairs=False)
        committed = []
        for _ in range(int(rng.integers(2, 10))):
            i, j = sorted(rng.integers(0, U, 2).tolist())
            if rng.random() < 0.6:
                S = BitMap(range(i, j + 1))
            else:
                S = BitMap(np.flatnonzero(rng.random(U) < rng.uniform(0.3, 0.9)).tolist())
            if not len(S):
                continue
            _, _, s = aud.check(S)
            atoms, R, piv, _ = s
            if len(atoms) > 13:
                break
            y = np.fromiter((len(a & cases) for a in atoms), dtype=np.int64, count=len(atoms))
            if side == "noncases":                # R6: the other side of the two-sided check
                y = np.fromiter((len(a) for a in atoms), dtype=np.int64, count=len(atoms)) - y
            risky, tot, n, x = small_count_witness(R, piv, y, K)
            Q = QSpace([[1 if a.issubset(c) else 0 for a in atoms] for c in committed + [S]])
            truth = brute(Q, atoms, y, K)
            st["decisions"] += 1
            if risky and tot < 0:
                st["budget"] += 1
            elif risky != truth:
                st["mismatch"] += 1
            if risky and x is not None:
                if not Q.contains([int(v) for v in x]) or int(y[x == 1].sum()) >= K:
                    st["bad_witness"] += 1
                st["zero_case_witness"] += int(y[x == 1].sum()) == 0
            st["risky"] += risky
            if not risky:                       # the guard releases only safe cells
                aud.commit(s); committed.append(S)
    return st


if __name__ == "__main__":
    for side in ("cases", "noncases"):
        s = run(side=side)
        print(side, s)
        assert s["mismatch"] == 0 and s["bad_witness"] == 0, s
    print("OK")
