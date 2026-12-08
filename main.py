#!/usr/bin/env python3
"""Exact 0/1 knapsack solver (Python 3.13, standard library only).

Reads one test batch from /input/<id>.in, writes one answer per case to
/output/<id>.out. Standard input is closed and standard output is not read.

Every case meets at least one of four bounds, each with a fast exact
method; the solver picks the cheapest per case:
  (1) n*W <= 2,000,000            -> DP over capacities
  (2) n*total_value <= 2,000,000  -> DP over values
  (3) n <= 30                     -> meet in the middle
  (4) usable items' total weight <= W -> they all fit, answer is their sum
(n counts usable items: weight <= W, value > 0.)
"""

import os
import sys
from bisect import bisect_right

INF = 1 << 62


def dp_cap(items, W):
    """DP over capacities. dp[c] = best value with capacity exactly c."""
    dp = [0] * (W + 1)
    for w, v in items:
        # new dp[c] = max(dp[c], dp[c-w] + v) for c >= w.
        # map(max, ...) runs the max in C; the shifted list is built by
        # one tight comprehension.
        shifted = [x + v for x in dp[:W + 1 - w]]
        dp[w:] = list(map(max, dp[w:], shifted))
    return dp[W]


def dp_val(items, V, W):
    """DP over values. dp[x] = min weight achieving value exactly x."""
    dp = [INF] * (V + 1)
    dp[0] = 0
    for w, v in items:
        shifted = [x + w for x in dp[:V + 1 - v]]
        dp[v:] = list(map(min, dp[v:], shifted))
    # Largest x with dp[x] <= W. Scan from the top; achievable values
    # cluster near V, so this usually stops almost immediately.
    for x in range(V, -1, -1):
        if dp[x] <= W:
            return x
    return 0


def mitm(items, W):
    """Meet in the middle for n <= ~34."""
    n = len(items)
    half = n // 2
    left = items[:half]
    right = items[half:]

    def subsets(part):
        sums = [(0, 0)]
        for w, v in part:
            sums += [(sw + w, sv + v) for sw, sv in sums
                     if sw + w <= W]
        return sums

    a = subsets(left)
    b = subsets(right)
    # b: sort by weight, keep only pairs with strictly increasing value.
    b.sort()
    bw = []
    bv = []
    best = -1
    for w, v in b:
        if v > best:
            best = v
            bw.append(w)
            bv.append(v)
    ans = 0
    for w, v in a:
        r = W - w
        i = bisect_right(bw, r) - 1
        if i >= 0:
            tot = v + bv[i]
            if tot > ans:
                ans = tot
    return ans


def solve_case(items, W):
    # Usable items only; value-0 items never change the answer.
    usable = [(w, v) for w, v in items if w <= W and v > 0]
    n = len(usable)
    if n == 0 or W == 0:
        return 0
    # Dominance trim (exact): among items of equal weight, an optimal
    # solution never takes a lower-value one while a higher-value one of
    # the same weight is left out, and at most W//w of them can fit.
    # Worth it when many items share few weights (e.g. n=20000, W=60:
    # ~20000 items collapse to ~280).
    if n > W and W <= 2000:
        by_w = {}
        for w, v in usable:
            by_w.setdefault(w, []).append(v)
        trimmed = []
        for w, vals in by_w.items():
            vals.sort(reverse=True)
            trimmed.extend((w, v) for v in vals[:W // w])
        usable = trimmed
        n = len(usable)
    total_w = 0
    total_v = 0
    for w, v in usable:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v
    cap_cells = n * (W + 1)
    val_cells = n * (total_v + 1)
    # Meet-in-the-middle cost estimate: subset enumerations per half.
    mitm_cost = (1 << (n // 2 + 1)) + (1 << (n - n // 2 + 1)) \
        if n <= 34 else None
    if mitm_cost is not None and mitm_cost <= cap_cells \
            and mitm_cost <= val_cells:
        return mitm(usable, W)
    if cap_cells <= val_cells:
        if cap_cells <= 2_000_000:
            return dp_cap(usable, W)
        return mitm(usable, W) if mitm_cost is not None else dp_cap(usable, W)
    if val_cells <= 2_000_000:
        return dp_val(usable, total_v, W)
    return mitm(usable, W) if mitm_cost is not None else dp_val(usable, total_v, W)


def main():
    in_dir = "/input"
    out_dir = "/output"
    names = os.listdir(in_dir)
    in_path = os.path.join(in_dir, names[0])
    with open(in_path, "rb") as f:
        data = list(map(int, f.read().split()))
    it = iter(data)
    t = next(it)
    out = []
    for _ in range(t):
        n = next(it)
        W = next(it)
        items = [(next(it), next(it)) for _ in range(n)]
        out.append(str(solve_case(items, W)))
    os.makedirs(out_dir, exist_ok=True)
    out_name = os.path.splitext(names[0])[0] + ".out"
    with open(os.path.join(out_dir, out_name), "w") as f:
        f.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
