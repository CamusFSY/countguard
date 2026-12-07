"""R12 range check: bounds from released counts and 0 <= x <= s (no data needed)."""
import itertools
import random

import numpy as np
from pyroaring import BitMap

from lineageguard.core import range_violation  # noqa: E402

K = 10


def groups():
    return BitMap(range(0, 16)), BitMap(range(16, 32)), BitMap(range(32, 200)), BitMap(range(200, 400))


def test_three_release_combination_is_blocked():
    A, B, C, D = groups()
    assert range_violation([(A | B | C, 12), (B | D, 15)], K) is None          # first two releases are harmless
    assert range_violation([(A | B | C, 12), (B | D, 15), (C | D, 27)], K)      # x_A + 2 x_B = 0


def test_all_positive_direction_is_blocked():
    A, B, C, D = groups()
    sA, sB = len(A), len(B)
    xC, xD = 100, 120
    rows = [(A | B | C, sA + sB + xC), (B | D, sB + xD), (C | D, xC + xD)]   # A, B entirely positive
    assert "lack" in range_violation(rows, K)


def test_bounded_swap_is_blocked():
    allp, t, B = BitMap(range(400)), BitMap([5]), BitMap(range(6, 22))
    assert range_violation([(allp - t, 30), (allp - B, 31)], K)                # x_B - x_t = -1


def test_single_and_nested_releases_pass():
    allp, women = BitMap(range(400)), BitMap(range(200))
    assert range_violation([(allp, 30)], K) is None
    assert range_violation([(allp, 30), (women, 15)], K) is None


def brute_max(rows, parts, k):
    """Exhaustive integer check on tiny instances: does every atom with s >= k reach k cases and k non-cases?"""
    sizes = [len(p) for p in parts]
    ok_c = [False] * len(parts); ok_n = [False] * len(parts)
    for x in itertools.product(*[range(s + 1) for s in sizes]):
        if all(sum(x[j] for j, p in enumerate(parts) if p.issubset(S)) == v for S, v in rows):
            for j, s in enumerate(sizes):
                ok_c[j] |= x[j] >= k; ok_n[j] |= s - x[j] >= k
    return all(ok_c[j] and ok_n[j] for j, s in enumerate(sizes) if s >= k)


def test_lp_agrees_with_integer_search_on_random_small_ledgers():
    rng = random.Random(7)
    k, agree, n = 3, 0, 0
    for _ in range(200):
        persons = list(range(18))
        rows = []
        truth = {p: rng.random() < 0.3 for p in persons}
        for _ in range(rng.randint(1, 3)):
            S = BitMap(p for p in persons if rng.random() < 0.5)
            if len(S):
                rows.append((S, sum(truth[p] for p in S)))
        if not rows:
            continue
        parts, seen = [], BitMap()
        for S, _ in rows:
            nxt = []
            for P in parts:
                if len(P & S): nxt.append(P & S)
                if len(P - S): nxt.append(P - S)
            if len(S - seen): nxt.append(S - seen)
            parts, seen = nxt, seen | S
        if max(len(p) for p in parts) > 7 or len(parts) > 4:
            continue
        lp_safe = range_violation(rows, k) is None or "persons) (range)" in (range_violation(rows, k) or "")
        lp_bound = range_violation(rows, k)
        int_ok = brute_max(rows, parts, k)
        small_pin = lp_bound is not None and "fix the diagnosis" in lp_bound
        if small_pin:
            continue
        n += 1
        # LP finds a bound only if the integer search finds one too (sound); integrality can hide extra bounds
        if lp_bound is not None:
            assert not int_ok
        agree += (lp_bound is None) == int_ok
    assert n > 50 and agree / n > 0.9
