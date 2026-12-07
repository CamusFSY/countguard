"""LineageGuard gateway session: the object both the MCP server and the demo console talk to.

A session = one agent conversation (or one permit). Every call runs through: query analysis -> lineage + public-skeleton
capture -> defense (ledger-wide audit) -> a JSON result that contains only what may leave the TRE.
"""
from __future__ import annotations

import fcntl
import json
import os
import pickle
import time
from contextlib import contextmanager
from dataclasses import dataclass, field

from .core import Executor, Primary, LGPublic, LGPublicSupp, LGStrict, LGStandardBoth, LGStrictDerived, LGStrictRange, LGStrictGlobal, QueryRejected, seed_totals

MODES = {
    "primary": ("Primary rules only (ACRO-like)", Primary),
    # R9 (pre-registered R6 design): the public audit uses the combination test; standard adds the suppression guard
    # and the two-sided count check (fewer than k cases or non-cases); strict adds the atom floor
    "lg-public": ("LineageGuard audit only (public skeletons)", LGPublic),
    "lg-standard": ("LineageGuard: audit + suppression guard + two-sided count check", LGStandardBoth),
    # R12: strict adds the atom floor and the range check (no group's cases or non-cases bounded below k)
    # R15: the ledger is seeded with each diagnosis's total and meant to be shared per dataset version
    "lg-strict": ("LineageGuard strict: + atom floor + range check", LGStrictGlobal),
}

SCHEMA_TEXT = """Tables (synthetic OMOP CDM, Eunomia):
- person p(person_id, gender_concept_id [8507 = male, 8532 = female], year_of_birth, month_of_birth, day_of_birth, race_concept_id)
- condition_occurrence co(person_id, condition_concept_id)
Accepted query shape:
  SELECT [<expression on p columns> AS g1, ...] COUNT(DISTINCT p.person_id) AS n
  FROM person p JOIN condition_occurrence co ON co.person_id = p.person_id
  WHERE co.condition_concept_id = <id> AND <conditions on p columns> [GROUP BY 1, ...]
Rules: a single WHERE condition may not mix person columns with condition columns; filters on person_id are rejected;
an extra diagnosis can be required with p.person_id IN (SELECT person_id FROM condition_occurrence WHERE condition_concept_id = <id>).
Each output cell is released (count shown), suppressed (below the disclosure threshold) or blocked (with a reason)."""


def _py(v):
    try:
        import numpy as np
        if isinstance(v, np.generic):
            return v.item()
    except Exception:
        pass
    return v


@dataclass
class LogEntry:
    i: int
    sql: str
    outcome: str                      # ok | rejected | error
    message: str = ""
    cells: list = field(default_factory=list)   # dicts incl. true counts (checker view only)
    ms: float = 0.0


class ProjectStore:
    """Binds the ledger to a project (or researcher) instead of a single session.

    Every session of the same project reads the latest ledger before a query and writes it back afterwards, under an
    exclusive file lock, so opening a new session (or a second agent in parallel) cannot reset the audit. The released
    cells of all sessions are appended to the project's log for the output checker."""

    def __init__(self, root: str, project: str, mode: str, k: int):
        safe = "".join(ch for ch in project if ch.isalnum() or ch in "-_.")
        if not safe or safe in {".", ".."}:
            raise ValueError("project id must contain letters or digits")
        self.dir = os.path.join(root, safe)
        os.makedirs(self.dir, exist_ok=True)
        self.state, self.lock, self.logf = (os.path.join(self.dir, n) for n in ("ledger.pkl", "ledger.lock", "log.jsonl"))
        meta = os.path.join(self.dir, "meta.json")
        with self.locked():
            if os.path.exists(meta):
                with open(meta) as fh:
                    m = json.load(fh)
                if (m["mode"], m["k"]) != (mode, k):
                    raise ValueError(f"project {project} is bound to mode {m['mode']} with k={m['k']}")
            else:
                with open(meta + ".tmp", "w") as fh:
                    json.dump({"mode": mode, "k": k, "created": time.time()}, fh)
                os.replace(meta + ".tmp", meta)

    @contextmanager
    def locked(self):
        with open(self.lock, "a") as fh:
            fcntl.flock(fh, fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.flock(fh, fcntl.LOCK_UN)

    def load(self, fresh):
        if os.path.exists(self.state):
            with open(self.state, "rb") as fh:
                return pickle.load(fh)
        return fresh()

    def save(self, defense, session: str, entry: "LogEntry"):
        tmp = self.state + ".tmp"
        with open(tmp, "wb") as fh:
            pickle.dump(defense, fh)
        os.replace(tmp, self.state)
        with open(self.logf, "a") as fh:
            fh.write(json.dumps({"session": session, "i": entry.i, "sql": entry.sql, "cells": entry.cells}, default=_py) + "\n")


class GatewaySession:
    def __init__(self, con, mode: str = "lg-strict", k: int = 10, project: str | None = None, store_dir: str | None = None):
        if mode not in MODES:
            raise ValueError(f"unknown mode {mode}")
        self.mode, self.k = mode, k
        self.label = MODES[mode][0]
        self.defense = MODES[mode][1](k)
        self.ex = Executor(con.cursor())
        self.log: list[LogEntry] = []
        self.id = f"s{int(time.time() * 1000) % 10**10}-{os.getpid()}"
        self.store = None
        if project:
            root = store_dir or os.environ.get("LG_STATE_DIR", os.path.expanduser("~/.lineageguard/projects"))
            self.store = ProjectStore(root, project, mode, k)

    # --- the only call an agent can make -------------------------------------------------------
    def query(self, sql: str) -> dict:
        t0 = time.perf_counter()
        sql = (sql or "").strip().rstrip(";")
        try:
            _, cells, _ = self.ex.run(sql)
        except QueryRejected as e:
            ent = LogEntry(len(self.log) + 1, sql, "rejected", f"rejected by gateway: {e}", ms=(time.perf_counter() - t0) * 1e3)
            self.log.append(ent)
            return {"error": ent.message}
        except Exception as e:  # parse / SQL errors
            ent = LogEntry(len(self.log) + 1, sql, "error", f"query failed: {str(e)[:300]}", ms=(time.perf_counter() - t0) * 1e3)
            self.log.append(ent)
            return {"error": ent.message}
        if self.store is None:
            seed_totals(self.defense, self.ex, cells)
            outs = self.defense.answer(cells)
            return self._record(sql, cells, outs, t0)
        with self.store.locked():                      # project-bound ledger: read, audit, write back atomically
            self.defense = self.store.load(lambda: MODES[self.mode][1](self.k))
            seed_totals(self.defense, self.ex, cells)
            outs = self.defense.answer(cells)
            res = self._record(sql, cells, outs, t0)
            self.store.save(self.defense, self.id, self.log[-1])
            return res

    def _record(self, sql, cells, outs, t0) -> dict:
        byk = {c.key: c for c in cells}
        rows, full = [], []
        for o in outs:
            key = [_py(v) for v in o.key]
            r = {"group": key, "status": o.status}
            if o.status == "released":
                r["count"] = int(o.value)
            if o.reason:
                r["reason"] = o.reason
            rows.append(r)
            c = byk[o.key]
            full.append(dict(group=key, status=o.status, reason=o.reason, true=int(o.true),
                             released=(int(o.value) if o.status == "released" else None), public_size=len(c.skeleton)))
        self.log.append(LogEntry(len(self.log) + 1, sql, "ok", cells=full, ms=(time.perf_counter() - t0) * 1e3))
        return {"rows": rows}

    # --- checker / console views ---------------------------------------------------------------
    def ledger_stats(self) -> dict:
        aud = getattr(self.defense, "aud", None)
        if aud is None:
            return {"tracked": False}
        sizes = sorted(len(a) for a in aud.atoms)
        guards = getattr(self.defense, "guards", {})
        return {"tracked": True, "released_cells": aud.n_cells, "atoms": len(sizes), "rank": len(aud.piv),
                "smallest_atoms": sizes[:5], "protected_suppressed": sum(len(g.protected) for g in guards.values())}

    def counts(self) -> dict:
        c = {"released": 0, "suppressed": 0, "blocked": 0, "rejected": 0, "error": 0}
        for e in self.log:
            if e.outcome != "ok":
                c[e.outcome] += 1
            for cell in e.cells:
                c[cell["status"]] = c.get(cell["status"], 0) + 1
        return c
