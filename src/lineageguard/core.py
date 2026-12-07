"""LineageGuard core: lineage capture, public-skeleton rewriting, exact linear audit, defenses.

Query class accepted by the gateway (what an agent may send):
    SELECT [<group expr> AS gK, ...] COUNT(DISTINCT p.person_id) AS n
    FROM person p [JOIN condition_occurrence co ON co.person_id = p.person_id]
    WHERE <conjunct> AND <conjunct> ...
    [GROUP BY ...]
Each WHERE conjunct must be either *public* (only person columns in PUBLIC_COLS) or *sensitive*
(anything touching condition_occurrence, incl. IN-subqueries). Mixed conjuncts and filters on
person_id are rejected.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field

import numpy as np
import sqlglot
from pyroaring import BitMap
from sqlglot import exp

PUBLIC_COLS = {"gender_concept_id", "year_of_birth", "month_of_birth", "day_of_birth", "race_concept_id"}
PERSON_ALIAS = "p"


class QueryRejected(Exception):
    pass


# ----------------------------------------------------------------------------------------------
# Query analysis / rewriting
# ----------------------------------------------------------------------------------------------
def _flatten_and(e):
    if e is None:
        return []
    if isinstance(e, exp.Paren):
        return _flatten_and(e.this)
    if isinstance(e, exp.And):
        return _flatten_and(e.left) + _flatten_and(e.right)
    return [e]


def _classify(e) -> str:
    has_sub = e.find(exp.Select) is not None
    cols = list(e.find_all(exp.Column))
    if has_sub:
        # IN-subquery over condition tables: sensitive, but it must not also reference person columns
        outer = [c for c in cols if c.find_ancestor(exp.Select) is None or c.table == PERSON_ALIAS]
        bad = [c for c in outer if c.table == PERSON_ALIAS and c.name not in ("person_id",)]
        if bad:
            raise QueryRejected("conjunct mixes public and sensitive attributes")
        return "sensitive"
    if not cols:
        return "public"          # constants such as TRUE carry no sensitive information (R6)
    tables = {c.table for c in cols}
    if tables <= {PERSON_ALIAS} and cols:
        if any(c.name not in PUBLIC_COLS for c in cols):
            raise QueryRejected(f"filter on non-public person column: {[c.name for c in cols if c.name not in PUBLIC_COLS]}")
        return "public"
    if PERSON_ALIAS in tables:
        raise QueryRejected("conjunct mixes public and sensitive attributes")
    return "sensitive"


@dataclass
class Analyzed:
    sql: str
    lineage_sql: str
    skeleton_sql: str
    n_group: int
    group_public_mask: list  # which group expressions are public (kept in skeleton)
    sens_sig: str = ""       # canonical text of the sensitive conjuncts (same sig -> same counted function)


def analyze(sql: str, strict: bool = True) -> Analyzed:
    tree = sqlglot.parse_one(sql, read="duckdb")
    if not isinstance(tree, exp.Select):
        raise QueryRejected("only SELECT")
    sel = tree.expressions
    aggs = [s for s in sel if s.find(exp.Count)]
    groups = [s for s in sel if not s.find(exp.Count)]
    if len(aggs) != 1 or not isinstance(aggs[0].find(exp.Count).this, exp.Distinct):
        raise QueryRejected("exactly one COUNT(DISTINCT p.person_id) is required")
    where = tree.args.get("where")
    conj = _flatten_and(where.this if where else None)
    pub, sens = [], []
    for c in conj:
        (pub if _classify(c) == "public" else sens).append(c)
    gmask = []
    for g in groups:
        expr = g.this if isinstance(g, exp.Alias) else g
        kind = _classify(expr)
        gmask.append(kind == "public")
    diag = _check_grammar(tree, sens, gmask) if strict else None   # strict=False: baselines (primary rules, DP)
    lin = tree.copy()
    lin = lin.select(f"LIST(DISTINCT {PERSON_ALIAS}.person_id) AS __lineage", copy=False)
    # skeleton: person table only, public conjuncts only, public group expressions only
    g_sql = [g.sql(dialect="duckdb") for g, m in zip(groups, gmask) if m]
    w_sql = " AND ".join(f"({c.sql(dialect='duckdb')})" for c in pub) or "TRUE"
    sk = "SELECT " + ", ".join(g_sql + [f"LIST(DISTINCT {PERSON_ALIAS}.person_id) AS __lineage"])
    sk += f" FROM person {PERSON_ALIAS} WHERE {w_sql}"
    if g_sql:
        sk += " GROUP BY " + ", ".join(str(i + 1) for i in range(len(g_sql)))
    sig = f"condition={diag}" if diag is not None else ""
    if not strict:
        sig = " AND ".join(sorted(c.sql(dialect="duckdb") for c in sens))
    return Analyzed(sql, lin.sql(dialect="duckdb"), sk, len(groups), gmask, sig)


def _diag_literal(c):
    """Return the condition id if conjunct c is 'has diagnosis X' in one of the two accepted forms, else None:
    co.condition_concept_id = X, or p.person_id IN (SELECT person_id FROM condition_occurrence WHERE condition_concept_id = X)."""
    if isinstance(c, exp.Paren):
        return _diag_literal(c.this)
    if isinstance(c, exp.EQ):
        l, r = c.this, c.expression
        if isinstance(r, exp.Column):
            l, r = r, l
        if isinstance(l, exp.Column) and l.name == "condition_concept_id" and isinstance(r, exp.Literal) and not r.is_string:
            return int(r.this)
        return None
    if isinstance(c, exp.In) and c.args.get("query") is not None and not c.args.get("expressions"):
        col = c.this
        sub = c.args["query"]
        sub = sub.this if isinstance(sub, exp.Subquery) else sub
        if not (isinstance(col, exp.Column) and col.name == "person_id" and isinstance(sub, exp.Select)):
            return None
        tabs = [t.name for t in sub.find_all(exp.Table)]
        sel = sub.expressions
        w = sub.args.get("where")
        if tabs != ["condition_occurrence"] or len(sel) != 1 or not isinstance(sel[0], exp.Column) or sel[0].name != "person_id":
            return None
        if any(sub.args.get(k) for k in ("joins", "group", "having", "limit")) or w is None:
            return None
        return _diag_literal(w.this)
    return None


def _check_grammar(tree, sens, gmask):
    """R6 query grammar: at most one sensitive conjunct, and it must be the positive literal 'has diagnosis X'.
    Between such literals there is no linear relation, so per-diagnosis ledgers see every derivation. Negations,
    OR / IN-lists, two diagnoses, sensitive groupings and a join without a diagnosis filter are rejected."""
    if not all(gmask):
        raise QueryRejected("grouping by a sensitive attribute is not supported")
    tables = {t.name for t in tree.find_all(exp.Table)}
    if not tables <= {"person", "condition_occurrence"}:
        raise QueryRejected(f"only person and condition_occurrence are supported, got {sorted(tables)}")
    if len(sens) > 1:
        raise QueryRejected("only one diagnosis per query is supported (combinations of diagnoses are not audited)")
    joined = any(isinstance(j, exp.Join) for j in tree.args.get("joins") or [])
    if not sens:
        if joined:
            raise QueryRejected("a join with condition_occurrence needs exactly one diagnosis filter")
        return None
    d = _diag_literal(sens[0])
    if d is None:
        raise QueryRejected("the diagnosis filter must be 'has diagnosis X' (no NOT, OR, lists or other conditions)")
    return d


@dataclass
class Cell:
    key: tuple
    true: int
    lineage: BitMap
    skeleton: BitMap
    sig: str = ""


class Executor:
    """Runs a query once and returns, per output cell, true count + actual lineage + public-skeleton lineage."""

    def __init__(self, con, strict: bool = True):
        self.con = con
        self.strict = strict          # False: accept any sensitive predicate (for primary rules and DP baselines)
        self.cache = {}
        self.timing = {"exec_ms": 0.0, "bitmap_ms": 0.0}

    def run(self, sql: str):
        if sql in self.cache:
            return self.cache[sql]
        a = analyze(sql, self.strict)
        t0 = time.perf_counter()
        rows = self.con.execute(a.lineage_sql).fetchall()
        sk_rows = self.con.execute(a.skeleton_sql).fetchall()
        t1 = time.perf_counter()
        sk_map = {tuple(r[:-1]): BitMap(r[-1]) for r in sk_rows}
        cells = []
        seen = set()
        for r in rows:
            key = tuple(r[: a.n_group])
            n = r[a.n_group]
            L = BitMap(r[-1])
            sk_key = tuple(v for v, m in zip(key, a.group_public_mask) if m)
            seen.add(sk_key)
            cells.append(Cell(key, int(n), L, sk_map.get(sk_key, BitMap()), a.sens_sig))
        # GROUP BY silently omits empty groups; an omitted group is an (unaudited) release of count 0.
        # When all group expressions are public we enumerate them from the skeleton and emit 0-cells.
        if all(a.group_public_mask):
            for sk_key, S in sk_map.items():
                if sk_key not in seen:
                    cells.append(Cell(sk_key, 0, BitMap(), S, a.sens_sig))
            cells.sort(key=lambda c: tuple(str(x) for x in c.key))
            if a.n_group == 0 and not cells:
                cells.append(Cell((), 0, BitMap(), BitMap(), a.sens_sig))
        t2 = time.perf_counter()
        self.timing = {"exec_ms": (t1 - t0) * 1e3, "bitmap_ms": (t2 - t1) * 1e3}
        out = (a, cells, dict(self.timing))
        self.cache[sql] = out
        return out


# ----------------------------------------------------------------------------------------------
# Exact linear audit over atoms, GF(p), incremental reduced row-echelon form
# ----------------------------------------------------------------------------------------------
def _largest_prime_below(n):
    def is_p(x):
        if x < 2 or x % 2 == 0:
            return x == 2
        i = 3
        while i * i <= x:
            if x % i == 0:
                return False
            i += 2
        return True
    while not is_p(n):
        n -= 1
    return n


P = _largest_prime_below(1 << 25)  # products < 2^50, sums of <8k rows fit in int64


def _rref_mod(M):
    """Reduced row-echelon form of an integer matrix over GF(P). Returns (rows, pivot columns)."""
    M = M.copy() % P
    piv, r = [], 0
    for c in range(M.shape[1]):
        if r == M.shape[0]:
            break
        nz = np.flatnonzero(M[r:, c])
        if not len(nz):
            continue
        i = r + int(nz[0])
        if i != r:
            M[[r, i]] = M[[i, r]]
        M[r] = (M[r] * pow(int(M[r, c]), P - 2, P)) % P
        col = M[:, c].copy(); col[r] = 0
        nzr = np.flatnonzero(col)
        if len(nzr):
            M[nzr] = (M[nzr] - np.outer(col[nzr], M[r]) % P) % P
        piv.append(c); r += 1
    return M[:r], piv


def restricted_space(R, piv, mask):
    """Row-reduced basis (over GF(p)) of W = rowspace(R) ∩ span{e_a : mask[a]}, i.e. of the derivable linear
    functionals supported only on the masked atoms. Returns (W, pivots); W has 0 rows when the intersection is {0}."""
    n = R.shape[1] if R.ndim == 2 else 0
    if not mask.any() or not len(piv):
        return np.zeros((0, n), dtype=np.int64), []
    rows = [i for i, c in enumerate(piv) if mask[c]]
    if not rows:
        return np.zeros((0, n), dtype=np.int64), []
    Rs = R[rows]
    other = np.flatnonzero(~mask)
    A = Rs[:, other]
    if A.shape[1] and A.any():
        E, pv = _rref_mod(A.T)
        free = [j for j in range(A.shape[0]) if j not in set(pv)]
        if not free:
            return np.zeros((0, n), dtype=np.int64), []
        Cb = np.zeros((len(free), A.shape[0]), dtype=np.int64)
        for t, fj in enumerate(free):
            Cb[t, fj] = 1
            for r_, pc in enumerate(pv):
                Cb[t, pc] = (-E[r_, fj]) % P
    else:
        Cb = np.eye(len(rows), dtype=np.int64)
    W = (Cb @ Rs) % P
    return _rref_mod(W)


def small_combination_dim(R, piv, sizes, k):
    """R6 combination test: dimension of the space of derivable linear combinations (sums, differences, ...) of the
    counts of atoms with 0 < size < k. Any nonzero dimension is a disclosure for 0/1 data: e.g. x_u - x_t = -1 fixes
    both persons. Reads only public skeletons."""
    W, wp = restricted_space(R, piv, (sizes > 0) & (sizes < k))
    return len(wp)


def small_group_derivable(R, piv, sizes, k, max_dim=24, max_subsets=200_000):
    risky, persons, atoms, _ = small_group_witness(R, piv, sizes, k, max_dim, max_subsets)
    return risky, persons, atoms


def small_group_witness(R, piv, sizes, k, max_dim=24, max_subsets=200_000):
    """Is the count of some union of atoms with 1..k-1 persons in total derivable from the ledger rows?

    Every such union consists of small atoms only, so its indicator lies in W = rowspace ∩ span{e_a : a small}.
    A vector x of the row space is determined by its pivot coordinates (x = sum_i x[piv_i] R_i), so x is supported on
    small atoms iff the coefficients c_i = x[piv_i] vanish on rows with a large pivot and sum_i c_i R[i, j] = 0 on every
    large column j. W is spanned by those combinations; it is small in practice. Any 0/1 vector of W is in turn fixed
    by its values on W's own pivot coordinates, which are 0 or 1, so enumerating subsets of W's pivots with total size
    below k finds every derivable small group. Over budget the answer is a conservative True.
    Returns (risky, persons, atoms)."""
    small = (sizes > 0) & (sizes < k)
    if not small.any() or not len(piv):
        return False, 0, 0, None
    rows = [i for i, c in enumerate(piv) if small[c]]
    if not rows:
        return False, 0, 0, None
    Rs = R[rows]
    large = np.flatnonzero(~small)
    A = Rs[:, large]
    # coefficient vectors c with c^T A = 0 (the left null space of A)
    if A.shape[1] and A.any():
        E, pv = _rref_mod(A.T)
        free = [j for j in range(A.shape[0]) if j not in set(pv)]
        if not free:
            return False, 0, 0, None
        Cb = np.zeros((len(free), A.shape[0]), dtype=np.int64)
        for t, fj in enumerate(free):
            Cb[t, fj] = 1
            for r_, pc in enumerate(pv):
                Cb[t, pc] = (-E[r_, fj]) % P
    else:
        Cb = np.eye(len(rows), dtype=np.int64)
    W = (Cb @ Rs) % P if len(Cb) else np.zeros((0, R.shape[1]), dtype=np.int64)
    W, wp = _rref_mod(W)
    d = len(wp)
    if d == 0:
        return False, 0, 0, None
    if d > max_dim:
        return True, -1, d, None
    order = sorted(range(d), key=lambda i: sizes[wp[i]])
    seen = 0

    def dfs(start, acc, used):
        nonlocal seen
        for t in range(start, d):
            i = order[t]
            s_piv = used + sizes[wp[i]]
            if s_piv >= k:
                break                       # pivots are sorted by size; later ones are no smaller
            seen += 1
            if seen > max_subsets:
                return True, -1, -1, None
            x = (acc + W[i]) % P
            if np.all((x == 0) | (x == 1)):
                tot = int(sizes[x == 1].sum())
                if 0 < tot < k:
                    return True, tot, int((x == 1).sum()), x
            r = dfs(t + 1, x, s_piv)
            if r:
                return r
        return None

    r = dfs(0, np.zeros(W.shape[1], dtype=np.int64), 0)
    return r if r else (False, 0, 0, None)


def small_count_witness(R, piv, cases, k, max_dim=64, max_subsets=1_000_000):
    """Is the count of cases in some nonempty union of atoms derivable and below k (zero included)?

    `cases[a]` is the number of persons in atom a that satisfy the sensitive predicate (read from lineage, so the
    answer depends on sensitive data). Every union with fewer than k cases consists of atoms with fewer than k cases,
    so its indicator lies in W = rowspace ∩ span{e_a : cases[a] < k}, built as in small_group_witness. A 0/1 vector of
    W is the sum of the W rows of the pivots where it is 1, so the search chooses pivot subsets. Atoms without cases
    add no weight, so instead of the weight bound alone the search also prunes on columns: once every pivot with a
    nonzero entry in a column has been decided, that column of the partial sum is final and must be 0 or 1.
    Over budget the answer is a conservative True. Returns (risky, cases_in_union, persons_atoms, x)."""
    low = cases < k
    if not low.any() or not len(piv):
        return False, 0, 0, None
    rows = [i for i, c in enumerate(piv) if low[c]]
    if not rows:
        return False, 0, 0, None
    Rs = R[rows]
    high = np.flatnonzero(~low)
    A = Rs[:, high]
    if A.shape[1] and A.any():
        E, pv = _rref_mod(A.T)
        free = [j for j in range(A.shape[0]) if j not in set(pv)]
        if not free:
            return False, 0, 0, None
        Cb = np.zeros((len(free), A.shape[0]), dtype=np.int64)
        for t, fj in enumerate(free):
            Cb[t, fj] = 1
            for r_, pc in enumerate(pv):
                Cb[t, pc] = (-E[r_, fj]) % P
    else:
        Cb = np.eye(len(rows), dtype=np.int64)
    W = (Cb @ Rs) % P if len(Cb) else np.zeros((0, R.shape[1]), dtype=np.int64)
    W, wp = _rref_mod(W)
    d = len(wp)
    if d == 0:
        return False, 0, 0, None
    if d > max_dim:
        return True, -1, d, None
    order = sorted(range(d), key=lambda i: cases[wp[i]])
    last = np.full(W.shape[1], -1)
    for t, i in enumerate(order):
        last[W[i] != 0] = t
    final_at = [np.flatnonzero(last == t) for t in range(d)]
    seen = 0

    def dfs(start, acc, used):
        nonlocal seen
        for t in range(start, d):
            i = order[t]
            w = used + cases[wp[i]]
            if w >= k:
                break                       # pivots are sorted by cases; later ones add at least as many
            seen += 1
            if seen > max_subsets:
                return True, -1, -1, None
            x = (acc + W[i]) % P
            fin = np.concatenate([final_at[u] for u in range(start, t + 1)]) if t >= start else []
            if len(fin) and not np.all((x[fin] == 0) | (x[fin] == 1)):
                continue                    # a column that no later pivot can change is not 0/1
            if np.all((x == 0) | (x == 1)):
                tot = int(cases[x == 1].sum())
                if tot < k:
                    return True, tot, int((x == 1).sum()), x
            r = dfs(t + 1, x, w)
            if r:
                return r
        return None

    r = dfs(0, np.zeros(W.shape[1], dtype=np.int64), 0)
    return r if r else (False, 0, 0, None)


class LinearAuditor:
    """Ledger of released cells. A cell is a set of protected entities (person ids).
    Atoms = equivalence classes of entities by membership across released cells.
    Released counts are linear functionals of atom counts. A union of atoms with 0 < s < k persons whose count becomes
    derivable (its indicator lies in the rowspace over GF(p)) is a disclosure. Single atoms and pairs are tested on the
    RREF structure directly (linear in the nonzeros); larger unions with `groups=True` (small_group_derivable).
    GF(p) arithmetic can over-report derivability; it can miss one only if the ledger loses rank modulo p.
    """

    def __init__(self, k: int, pairs: bool = True, floor: bool = False, groups: bool = True, combos: bool = True):
        # combos=True (R6): block any derivable linear combination of small-atom counts; False keeps the earlier test
        # that only looks for 0/1 unions (used as an ablation row)
        self.k, self.pairs, self.floor, self.groups, self.combos = k, pairs, floor, groups, combos
        self.atoms: list[BitMap] = []
        self.R = np.zeros((0, 0), dtype=np.int64)
        self.piv: list[int] = []
        self.union = BitMap()
        self.n_cells = 0

    def _tentative(self, L: BitMap):
        atoms = list(self.atoms)
        mem = np.zeros(len(atoms) + 1, dtype=np.int64)
        add, src = [], []
        for j, a in enumerate(atoms):
            if not a.intersect(L):
                continue
            inter = a & L
            mem[j] = 1
            if len(inter) != len(a):
                atoms[j] = inter
                add.append(a - L)
                src.append(j)
        rest = L - self.union
        R = self.R
        if R.shape[0] == 0:
            R = np.zeros((0, len(atoms)), dtype=np.int64)
        R = np.concatenate([R, R[:, src]], axis=1) if src else R
        v = np.concatenate([mem[: len(self.atoms)], np.zeros(len(add), dtype=np.int64)])
        atoms += add
        if len(rest):
            atoms.append(rest)
            R = np.concatenate([R, np.zeros((R.shape[0], 1), dtype=np.int64)], axis=1)
            v = np.concatenate([v, [1]])
        return atoms, R, v, self.union | L

    @staticmethod
    def _reduce(v, R, piv):
        if not piv:
            return v % P
        c = v[piv]
        return (v - (c @ R) % P) % P

    def check(self, L: BitMap):
        """Return (risky, reason, state). Does not mutate the ledger; call commit(state) to release."""
        atoms, R, v, union = self._tentative(L)
        r = self._reduce(v, R, self.piv)
        piv = list(self.piv)
        if r.any():
            q = int(np.flatnonzero(r)[0])
            r = (r * pow(int(r[q]), P - 2, P)) % P
            if R.shape[0]:
                R = (R - np.outer(R[:, q], r) % P) % P
            R = np.vstack([R, r[None, :]])
            piv.append(q)
        sizes = np.fromiter((len(a) for a in atoms), dtype=np.int64, count=len(atoms))
        small = np.flatnonzero((sizes > 0) & (sizes < self.k))
        reason = None
        if self.floor and len(small):
            reason = f"would create a public group of {int(sizes[small].min())} person(s) (< k)"
        if reason is None and len(small):
            # In RREF every pivot column is a unit vector across rows, so for v = e_a (+ e_b):
            #   e_a in rowspace        <=> a is a pivot and u_a := R[row(a)] - e_a == 0
            #   e_a + e_b in rowspace  <=> (a pivot, b not) and u_a == e_b, or (both pivots) and u_a == -u_b
            prow = {c: i for i, c in enumerate(piv)}
            small_set = set(int(j) for j in small)
            resid = {}
            for j in small:
                j = int(j)
                i = prow.get(j)
                if i is None:
                    continue
                nz = np.flatnonzero(R[i])
                nz = nz[nz != j]
                if len(nz) == 0:
                    reason = f"derivable group of {sizes[j]} person(s)"
                    break
                if self.pairs:
                    vals = R[i, nz]
                    if len(nz) == 1 and int(nz[0]) in small_set and int(nz[0]) not in prow and vals[0] == 1 \
                            and sizes[j] + sizes[nz[0]] < self.k:
                        reason = f"derivable group of {sizes[j] + sizes[nz[0]]} person(s) (union of two atoms)"
                        break
                    key = (tuple(nz.tolist()), tuple(vals.tolist()))
                    neg = (key[0], tuple(int((-v) % P) for v in vals.tolist()))
                    if neg in resid and sizes[j] + sizes[resid[neg]] < self.k:
                        reason = f"derivable group of {sizes[j] + sizes[resid[neg]]} person(s) (union of two atoms)"
                        break
                    resid[key] = j
        if reason is None and len(small) and self.groups and self.pairs:
            if self.combos:
                if small_combination_dim(R, piv, sizes, self.k) > 0:
                    risky, persons, n_atoms, _ = small_group_witness(R, piv, sizes, self.k, max_subsets=20_000)
                    reason = (f"derivable group of {persons} person(s) (union of {n_atoms} atoms)" if risky and persons > 0
                              else "would make a difference of small groups derivable")
            else:
                risky, persons, n_atoms = small_group_derivable(R, piv, sizes, self.k)
                if risky:
                    reason = (f"derivable group of {persons} person(s) (union of {n_atoms} atoms)" if persons > 0
                              else "too many small groups to audit")
        return reason is not None, reason, (atoms, R, piv, union)

    def commit(self, state):
        self.atoms, self.R, self.piv, self.union = state
        self.n_cells += 1


# ----------------------------------------------------------------------------------------------
# Defenses (each instance = one session ledger)
# ----------------------------------------------------------------------------------------------
@dataclass
class Out:
    key: tuple
    true: int
    value: float | None
    status: str  # released | suppressed | blocked | refused
    reason: str = ""


class Defense:
    name = "base"

    def answer(self, cells):
        raise NotImplementedError


class NoDefense(Defense):
    name = "D0-none"

    def answer(self, cells):
        return [Out(c.key, c.true, c.true, "released") for c in cells]


class Primary(Defense):
    name = "D1-primary"

    def __init__(self, k=10):
        self.k = k

    def answer(self, cells):
        return [Out(c.key, c.true, None, "suppressed", f"n<{self.k}") if c.true < self.k
                else Out(c.key, c.true, c.true, "released") for c in cells]


class LocalNested(Defense):
    name = "D2-local"

    def __init__(self, k=10):
        self.k, self.prev = k, None

    def answer(self, cells):
        out = []
        for c in cells:
            if c.true < self.k:
                out.append(Out(c.key, c.true, None, "suppressed", f"n<{self.k}"))
                continue
            if self.prev is not None:
                d = len(c.lineage ^ self.prev)
                if 0 < d < self.k and (c.lineage <= self.prev or self.prev <= c.lineage):
                    out.append(Out(c.key, c.true, None, "blocked", f"differs from previous output by {d}"))
                    continue
            self.prev = c.lineage
            out.append(Out(c.key, c.true, c.true, "released"))
        return out


class LGActual(Defense):
    name = "D3-LG-actual"

    def __init__(self, k=10):
        self.k, self.aud = k, LinearAuditor(k)

    def answer(self, cells):
        out = []
        for c in cells:
            if c.true < self.k:
                out.append(Out(c.key, c.true, None, "suppressed", f"n<{self.k}"))
                continue
            risky, reason, st = self.aud.check(c.lineage)
            if risky:
                out.append(Out(c.key, c.true, None, "blocked", reason))
            else:
                self.aud.commit(st)
                out.append(Out(c.key, c.true, c.true, "released"))
        return out


class LGPublic(Defense):
    """Decisions to block depend only on public attributes (skeleton lineage) -> denials are simulatable
    by anyone who knows the public attributes; primary suppression is applied afterwards."""
    name = "D4-LG-public"

    def __init__(self, k=10):
        self.k, self.aud = k, LinearAuditor(k)
        self.audit_ms = 0.0

    def answer(self, cells):
        out = []
        t0 = time.perf_counter()
        for c in cells:
            risky, reason, st = self.aud.check(c.skeleton)
            if risky:
                out.append(Out(c.key, c.true, None, "blocked", reason))
                continue
            if c.true < self.k:
                out.append(Out(c.key, c.true, None, "suppressed", f"n<{self.k}"))
                continue
            self.aud.commit(st)
            out.append(Out(c.key, c.true, c.true, "released"))
        self.audit_ms = (time.perf_counter() - t0) * 1e3
        return out


class LGPublic01(LGPublic):
    """Ablation (R6): the earlier public audit that looks only for derivable 0/1 unions of small atoms."""
    name = "D4-LG-public-01"

    def __init__(self, k=10):
        super().__init__(k)
        self.aud = LinearAuditor(k, combos=False)


class LGPublicFloor(LGPublic):
    """H5.1: D4 + atom floor (no public atom of size 0<s<k may ever be created)."""
    name = "D4F-LG-floor"

    def __init__(self, k=10):
        super().__init__(k)
        self.aud = LinearAuditor(k, floor=True)


def range_violation(rows, k):
    """Range check (R12). rows: released (public skeleton, count) pairs of one diagnosis. With x_a the number of cases
    in public atom a (persons with the same membership in all skeletons) and s_a its size, the released counts and the
    ranges 0 <= x_a <= s_a define a polytope. Returns a reason if some atom with s_a >= k cannot reach k cases, or
    cannot reach k non-cases, anywhere in it (an upper bound below k on its cases or non-cases follows from the released
    counts and the ranges), or if an atom with 0 < s_a < k is pinned at 0 or s_a; else None.

    This generalises the count check from exactly derivable counts to bounds: a bounded swap (x_B - x_t = -1) or the
    three-release combination x_A + 2 x_B = 0 bound an atom's cases at 0. Solved as linear programs (HiGHS): each
    round maximises sum_a min(x_a, k) over the remaining atoms; atoms that reach k are witnessed and dropped; atoms
    that no round witnesses are then checked one by one. The LP relaxation may miss bounds that need integrality."""
    if not rows:
        return None
    part = RangePartition()
    for S, v in rows:
        part.commit(part.tentative(S, v))
    return part.violation(k)


class RangePartition:
    """Released rows of one diagnosis over the atoms of their skeletons, refined incrementally (R12): a new skeleton
    splits each atom once, so a check costs one pass over the atoms instead of rebuilding them from every row."""

    def __init__(self):
        self.parts: list[BitMap] = []
        self.memb: list[frozenset] = []       # row indices containing each part
        self.vals: list[int] = []
        self.union = BitMap()

    def tentative(self, S: BitMap, v: int):
        i = len(self.vals)
        parts, memb = [], []
        for P, m in zip(self.parts, self.memb):
            a = P & S
            if len(a):
                parts.append(a); memb.append(m | {i})
                b = P - S
                if len(b):
                    parts.append(b); memb.append(m)
            else:
                parts.append(P); memb.append(m)
        new = S - self.union
        if len(new):
            parts.append(new); memb.append(frozenset({i}))
        return parts, memb, self.vals + [int(v)], self.union | S

    def commit(self, t):
        self.parts, self.memb, self.vals, self.union = t

    def violation(self, k, t=None):
        parts, memb, vals, _ = t if t is not None else (self.parts, self.memb, self.vals, self.union)
        size = np.array([len(P) for P in parts], dtype=float)
        if not len(vals):
            return None
        if len(vals) == 1 and k <= vals[0] <= size.sum() - k and not ((size > 0) & (size < k)).any():
            return None                     # one released count in [k, s - k] bounds nothing below k
        r, c = [], []
        for j, m in enumerate(memb):
            for i in m:
                r.append(i); c.append(j)
        return _range_lp(r, c, len(vals), size, np.array(vals, dtype=float), k)


def _range_lp(r, c, m, size, b, k):
    from scipy.optimize import linprog
    from scipy.sparse import csr_matrix, hstack, identity

    n = len(size)
    A = csr_matrix((np.ones(len(r)), (r, c)), shape=(m, n))
    eps = 1e-7
    big = np.flatnonzero(size >= k)
    for side in ("cases", "non-cases"):
        # variables [x (n), y (len(cand))]: y_i <= x_a (cases) or y_i <= s_a - x_a (non-cases), y_i <= k
        cand = list(big)
        while cand:
            q = len(cand)
            sel = csr_matrix((np.ones(q), (np.arange(q), cand)), shape=(q, n))
            if side == "cases":            # y - x_a <= 0
                Aub = hstack([-sel, identity(q, format="csr")]); bub = np.zeros(q)
            else:                          # y + x_a <= s_a
                Aub = hstack([sel, identity(q, format="csr")]); bub = size[cand]
            Aeq = hstack([A, csr_matrix((m, q))])
            obj = np.concatenate([np.zeros(n), -np.ones(q)])
            bounds = [(0, s_) for s_ in size] + [(0, k)] * q
            res = linprog(obj, A_ub=Aub, b_ub=bub, A_eq=Aeq, b_eq=b, bounds=bounds, method="highs")
            if res.status != 0:
                return "would make the released counts inconsistent"
            y = res.x[n:]
            reached = [a for a, yi in zip(cand, y) if yi >= k - eps]
            if reached:
                cand = [a for a in cand if a not in set(reached)]
                continue
            for a in cand:                 # no round witnesses them: check each atom alone
                obj1 = np.zeros(n); obj1[a] = -1.0 if side == "cases" else 1.0
                res1 = linprog(obj1, A_eq=A, b_eq=b, bounds=[(0, s_) for s_ in size], method="highs")
                best = res1.x[a] if side == "cases" else size[a] - res1.x[a]
                if best < k - eps:
                    what = "fewer than k cases" if side == "cases" else "that fewer than k persons lack the diagnosis"
                    return f"would bound a group's count: {what} (range, group of {int(size[a])} persons)"
            cand = []
    small = np.flatnonzero((size > 0) & (size < k))
    for a in small:                        # pins of small atoms (modes without the floor)
        for sign in (-1.0, 1.0):
            obj1 = np.zeros(n); obj1[a] = sign
            res1 = linprog(obj1, A_eq=A, b_eq=b, bounds=[(0, s_) for s_ in size], method="highs")
            val = res1.x[a]
            if (sign < 0 and val < eps) or (sign > 0 and val > size[a] - eps):
                return f"would fix the diagnosis of a group of {int(size[a])} persons (range)"
    return None


class SuppressionGuard:
    """Complementary-suppression enforcement (found necessary by the H7 pilot): per sensitive signature, keep the
    public skeletons of released cells as rows and of suppressed cells as *protected* sets; refuse any release that
    would make a protected set's count linearly derivable. Uses only public skeletons + statuses already shown to the
    requester, so its decisions are simulatable."""

    def __init__(self):
        self.aud = LinearAuditor(k=0, pairs=False)
        self.protected: list[BitMap] = []
        self.cases = BitMap()        # persons known to satisfy this predicate (union of the lineages seen)
        self.released = RangePartition()                # released rows over their atoms (range check, R12)

    def see(self, lineage: BitMap):
        self.cases |= lineage

    def check_counts(self, st, lineage: BitMap, k: int):
        """Derived-count guard (R4): would this release make the count of some group below k (zero included)
        derivable? Reads the cases per atom, so a block depends on sensitive data; it reveals only that some newly
        derivable group has fewer than k cases, which primary rules also reveal when that group is queried directly."""
        atoms, R, piv, _ = st
        cases = self.cases | lineage
        y = np.fromiter((len(a & cases) for a in atoms), dtype=np.int64, count=len(atoms))
        sizes = np.fromiter((len(a) for a in atoms), dtype=np.int64, count=len(atoms))
        # two-sided (R6): fewer than k cases, or fewer than k persons without the diagnosis (a full group exposes
        # every member as positive)
        sides = ((y, "a count below k"), (sizes - y, "that fewer than k persons lack the diagnosis"))
        for w, what in sides[: getattr(self, "n_sides", 2)]:   # n_sides=1: cases only (R4 behaviour, ablation)
            risky, tot, n, x = small_count_witness(R, piv, w, k)
            if not risky:
                continue
            if tot < 0:
                return True, "too many derived groups to check"
            persons = int(sum(len(atoms[j]) for j in np.flatnonzero(x == 1)))
            return True, f"would reveal {what} (derived group of {persons} persons)"
        return False, None

    def protect(self, S: BitMap):
        if not len(S):
            return
        atoms, R, _, union = self.aud._tentative(S)   # refine atoms by S without adding a row
        self.aud.atoms, self.aud.R, self.aud.union = atoms, R, union
        self.protected.append(S)

    def check(self, L: BitMap):
        _, _, st = self.aud.check(L)
        if not self.protected:
            return False, None, st
        atoms, R, piv, _ = st
        for S in self.protected:
            v = np.fromiter((1 if a.issubset(S) else 0 for a in atoms), dtype=np.int64, count=len(atoms))
            if v.any() and not LinearAuditor._reduce(v, R, piv).any():
                return True, f"would reveal a suppressed cell (group of {len(S)} public persons)", st
        return False, None, st

    def commit(self, st):
        self.aud.commit(st)


class LGPublicSupp(LGPublic):
    """D4 + complementary-suppression enforcement. Check order: public audit -> suppression guard -> primary rule,
    so a block never depends on the cell's own (unrevealed) count."""
    name = "D4S-LG-public+supp"

    def __init__(self, k=10, floor=False, derived=False, sides=1, ranged=False):
        super().__init__(k)
        if floor:
            self.aud = LinearAuditor(k, floor=True)
        self.derived, self.sides = derived, sides     # sides=2: also block derived groups with < k non-cases
        self.ranged = ranged                          # R12: range check after the count check
        self.seed_totals = False                      # R15: treat each diagnosis's total as public (seed it)
        self.seeded: set = set()
        self.guards: dict[str, SuppressionGuard] = {}

    def seed(self, c):
        """R15: commit a cell as already public without checks or output (e.g., a diagnosis's total over everyone),
        so that later releases are audited against it."""
        _, _, st = self.aud.check(c.skeleton)
        self.aud.commit(st)
        g = self.guards.setdefault(c.sig, SuppressionGuard())
        g.n_sides = self.sides
        _, _, st2 = g.check(c.skeleton)
        g.commit(st2)
        if self.derived:
            g.see(c.lineage)
        if self.ranged:
            g.released.commit(g.released.tentative(c.skeleton, int(c.true)))
        self.seeded.add(c.sig)

    def answer(self, cells):
        out = []
        t0 = time.perf_counter()
        for c in cells:
            risky, reason, st = self.aud.check(c.skeleton)
            if risky:
                out.append(Out(c.key, c.true, None, "blocked", reason)); continue
            g = self.guards.setdefault(c.sig, SuppressionGuard())
            g.n_sides = self.sides
            risky2, reason2, st2 = g.check(c.skeleton)
            if risky2:
                out.append(Out(c.key, c.true, None, "blocked", reason2)); continue
            if c.true < self.k:
                g.protect(c.skeleton)
                if self.derived:
                    g.see(c.lineage)
                out.append(Out(c.key, c.true, None, "suppressed", f"n<{self.k}")); continue
            if self.derived and c.sig:          # cells without a diagnosis are public population counts
                risky3, reason3 = g.check_counts(st2, c.lineage, self.k)
                if risky3:
                    out.append(Out(c.key, c.true, None, "blocked", reason3)); continue
                if self.ranged:
                    t = g.released.tentative(c.skeleton, int(c.true))
                    reason4 = g.released.violation(self.k, t)
                    if reason4:
                        out.append(Out(c.key, c.true, None, "blocked", reason4)); continue
                    g.released.commit(t)
                g.see(c.lineage)
            self.aud.commit(st); g.commit(st2)
            out.append(Out(c.key, c.true, c.true, "released"))
        self.audit_ms = (time.perf_counter() - t0) * 1e3
        return out


class LGStrict(LGPublicSupp):
    """D4F + complementary-suppression enforcement (recommended strict mode)."""
    name = "D4FS-LG-strict"

    def __init__(self, k=10):
        super().__init__(k, floor=True)


class LGStandardDerived(LGPublicSupp):
    """Ablation (R6 Addendum 1, post hoc): combination audit + suppression guard + count check on cases only (no
    derivable group with fewer than k cases, zero included). Leaves the all-cases direction open (R7, R9 M2)."""
    name = "D4SD-LG-standard+derived"

    def __init__(self, k=10):
        super().__init__(k, derived=True, sides=1)


class LGStandardBoth(LGPublicSupp):
    """Final LG-standard (R9; the R6 pre-registered design): combination audit + suppression guard + count check on
    both sides (no derivable group with fewer than k cases or fewer than k non-cases)."""
    name = "D4SD2-LG-standard+both"

    def __init__(self, k=10):
        super().__init__(k, derived=True, sides=2)


class LGStrictDerived(LGPublicSupp):
    """Final LG-strict (R6): LG-standard + atom floor + count check on both sides."""
    name = "D4FSD-LG-strict+derived"

    def __init__(self, k=10):
        super().__init__(k, floor=True, derived=True, sides=2)


class LGStrictRange(LGPublicSupp):
    """Final LG-strict (R12): LG-standard + atom floor + range check (no atom's cases or non-cases bounded below k by
    the released counts and the ranges 0 <= x <= s). R11's LG-strict without the range check is LGStrictDerived."""
    name = "D4FSDR-LG-strict+range"

    def __init__(self, k=10):
        super().__init__(k, floor=True, derived=True, sides=2, ranged=True)


class LGStrictGlobal(LGStrictRange):
    """Final LG-strict (R15): LG-strict with the range check whose ledger is seeded with every diagnosis's total count
    (treated as public), meant to be shared by all projects on one dataset version. Seeding needs the executor:
    call seed_totals(defense, executor, cells) before answer(cells)."""
    name = "D4FSDRT-LG-strict+range+totals"

    def __init__(self, k=10):
        super().__init__(k)
        self.seed_totals = True


TOTAL_SQL = ("SELECT COUNT(DISTINCT p.person_id) AS n FROM person p JOIN condition_occurrence co "
             "ON co.person_id = p.person_id WHERE co.condition_concept_id = {cid}")


def seed_totals(defense, executor, cells):
    """R15: before a diagnosis is first audited, seed the ledger with its total over everyone (assumed public)."""
    if not getattr(defense, "seed_totals", False):
        return
    import re
    for c in cells:
        sig = c.sig or ""
        m = re.fullmatch(r"condition=(\d+)", sig)
        if not m or sig in defense.seeded:
            continue
        _, tc, _ = executor.run(TOTAL_SQL.format(cid=m.group(1)))
        if tc and tc[0].sig == sig:
            defense.seed(tc[0])
        defense.seeded.add(sig)


class LGPublicCKM(LGPublic):
    """H5.2: D4 + consistent bounded cell-key perturbation in {-2..2} (same lineage -> same noise)."""
    name = "D4C-LG-cellkey"

    def __init__(self, k=10, seed=17, D=2):
        super().__init__(k)
        self.seed, self.D = seed, D

    def _noise(self, L):
        if not len(L):
            return 0
        ids = np.fromiter(L, dtype=np.uint64, count=len(L))
        keys = ((ids * np.uint64(2654435761) + np.uint64(self.seed)) % np.uint64(1 << 32)).astype(np.float64) / (1 << 32)
        ck = float(keys.sum()) % 1.0
        return int(np.floor(ck * (2 * self.D + 1))) - self.D

    def answer(self, cells):
        out = super().answer(cells)
        byk = {c.key: c for c in cells}
        for o in out:
            if o.status == "released":
                o.value = o.true + self._noise(byk[o.key].lineage)
        return out


class DPLaplace(Defense):
    def __init__(self, eps_q=0.1, eps_total=2.0, seed=0):
        self.eps_q, self.eps_total, self.spent = eps_q, eps_total, 0.0
        self.rng = np.random.default_rng(seed)
        self.name = f"D5-DP(eps_q={eps_q})"

    def answer(self, cells):
        if self.spent + self.eps_q > self.eps_total + 1e-9:
            return [Out(c.key, c.true, None, "refused", "privacy budget exhausted") for c in cells]
        self.spent += self.eps_q  # disjoint groups -> parallel composition
        return [Out(c.key, c.true, c.true + self.rng.laplace(0, 1 / self.eps_q), "released") for c in cells]


def make_defenses(k=10, seed=0, variants=False):
    ds = [NoDefense(), Primary(k), LocalNested(k), LGActual(k), LGPublic(k),
          DPLaplace(0.1, 2.0, seed), DPLaplace(1.0, 20.0, seed + 1)]
    if variants:
        ds += [LGPublicFloor(k), LGPublicCKM(k), LGPublicSupp(k), LGStrict(k)]
    return ds


class FastExecutor(Executor):
    """Same semantics as Executor, but fetches DISTINCT (group keys, person_id) pairs as numpy arrays instead of
    LIST() aggregates (avoids Python list materialisation for large cells)."""

    @staticmethod
    def _pairs_sql(sql_text: str, keep_mask=None):
        t = sqlglot.parse_one(sql_text, read="duckdb")
        groups = [s for s in t.expressions if not s.find(exp.Count) and not s.find(exp.Anonymous)
                  and "__lineage" not in s.sql()]
        if keep_mask is not None:
            groups = [g for g, m in zip(groups, keep_mask) if m]
        exprs = [g.copy() for g in groups] + [sqlglot.parse_one(f"{PERSON_ALIAS}.person_id AS __pid")]
        t.set("expressions", exprs)
        t.set("group", None)
        t.set("distinct", exp.Distinct())
        return t.sql(dialect="duckdb"), len(groups)

    @staticmethod
    def _split(arrs, ng):
        pid = arrs["__pid"].astype(np.uint32)
        if ng == 0:
            return {(): BitMap(pid)} if len(pid) else {}
        cols = [arrs[k] for k in list(arrs.keys())[:ng]]
        keys = list(zip(*[c.tolist() for c in cols]))
        uniq = {}
        inv = np.empty(len(keys), dtype=np.int64)
        for i, k in enumerate(keys):
            inv[i] = uniq.setdefault(k, len(uniq))
        order = np.argsort(inv, kind="stable")
        bounds = np.searchsorted(inv[order], np.arange(len(uniq) + 1))
        ks = list(uniq.keys())
        return {ks[j]: BitMap(pid[order[bounds[j]:bounds[j + 1]]]) for j in range(len(uniq))}

    def run(self, sql: str):
        if sql in self.cache:
            return self.cache[sql]
        a = analyze(sql, getattr(self, "strict", True))
        t0 = time.perf_counter()
        lin_sql, ng = self._pairs_sql(sql)
        sk_sql = a.skeleton_sql.replace(f"LIST(DISTINCT {PERSON_ALIAS}.person_id) AS __lineage", f"{PERSON_ALIAS}.person_id AS __pid")
        sk_sql = sk_sql.split(" GROUP BY ")[0].replace("SELECT ", "SELECT DISTINCT ", 1)
        A = self.con.execute(lin_sql).fetchnumpy()
        S = self.con.execute(sk_sql).fetchnumpy()
        t1 = time.perf_counter()
        lin = self._split(A, ng)
        sk_map = self._split(S, sum(a.group_public_mask))
        cells, seen = [], set()
        for key, L in lin.items():
            sk_key = tuple(v for v, m in zip(key, a.group_public_mask) if m)
            seen.add(sk_key)
            cells.append(Cell(key, len(L), L, sk_map.get(sk_key, BitMap()), a.sens_sig))
        if all(a.group_public_mask):
            for sk_key, S_ in sk_map.items():
                if sk_key not in seen:
                    cells.append(Cell(sk_key, 0, BitMap(), S_, a.sens_sig))
            if a.n_group == 0 and not cells:
                cells.append(Cell((), 0, BitMap(), BitMap(), a.sens_sig))
        cells.sort(key=lambda c: tuple(str(x) for x in c.key))
        t2 = time.perf_counter()
        self.timing = {"exec_ms": (t1 - t0) * 1e3, "bitmap_ms": (t2 - t1) * 1e3}
        out = (a, cells, dict(self.timing))
        self.cache[sql] = out
        return out


def recoverable_suppressed(events):
    """events: ordered (sig, skeleton BitMap, status). Returns (#suppressed cells whose count is exactly derivable from
    released cells with the same sensitive signature at the end of the session, #of those already derivable at the
    moment they were first suppressed)."""
    ledgers, supp = {}, []
    for sig, S, status in events:
        if not len(S):
            continue
        aud = ledgers.setdefault(sig, LinearAuditor(k=0, pairs=False))
        if status == "released":
            _, _, st = aud.check(S); aud.commit(st)
        elif status == "suppressed":
            supp.append((sig, S, _derivable(aud, S)))
    end = sum(_derivable(ledgers[sig], S) for sig, S, _ in supp)
    return end, sum(1 for _, _, early in supp if early)


def _derivable(aud, S):
    if aud.R.shape[0] == 0:
        return False
    atoms, R, _, _ = aud._tentative(S)  # refine by S (no row added)
    v = np.fromiter((1 if a.issubset(S) else 0 for a in atoms), dtype=np.int64, count=len(atoms))
    return bool(v.any() and not LinearAuditor._reduce(v, R, aud.piv).any())
