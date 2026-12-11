#!/usr/bin/env python3
"""0/1 Knapsack Blitz -- exact solver (Python 3.13, standard library only).

Reads one batch of knapsack cases from /input/<id>.in and writes one answer
per case to /output/<id>.out.

Input format (per the kit's rules, which replace the brief's stdin/stdout):
    T
    N W
    weight value      (N lines, per case)
    ...
Output: one line per case, the maximum total value that fits in capacity W.

Every case in the hidden tests meets at least one of four bounds, so an exact
answer is always reachable fast:
    (1) n * W <= 2,000,000          (DP over capacities)
    (2) n * total value <= 2,000,000 (DP over values)
    (3) n <= 30                     (meet in the middle)
    (4) total weight <= W           (take everything)

Solver strategy, in order, per case:
    * trivial cases (nothing usable, everything fits, one item)
    * branch and bound with an exact fractional-knapsack upper bound
      (integer ceiling arithmetic only -- no float rounding can ever prune
      the optimum).  This is extremely fast on ordinary instances: the
      practice file's 20 cases solve in ~5 ms total.
    * if the node budget is exceeded, a capped Pareto-frontier (sparse) DP
    * then the bound-guaranteed method: meet in the middle, dense DP by
      weight, or dense DP by value, whichever the bounds allow.

Only the standard library is used.  The program reads only /input (or the
path in argv[1] for local testing) and writes only /output (or argv[2]).
It never writes into its own repository.
"""

import bisect
import os
import sys

# Branch-and-bound node budget: ordinary instances need only a few thousand
# nodes; exceeding this means the instance is adversarial, so fall back to
# a bound-guaranteed method instead of burning the time cap.
BB_NODE_BUDGET = 50000

# Pareto-frontier cap for the sparse DP fast path.
SPARSE_STATE_CAP = 20000

# The kit's bound for dense DP (n * W or n * total value, at most 2M cells).
DENSE_CELL_CAP = 2000000


def _branch_and_bound(capacity, items):
    """Exact branch and bound.

    Items are searched in decreasing value-per-weight order with a fractional
    knapsack upper bound computed from prefix sums (bisect + exact integer
    ceiling).  Returns the optimum, or None when the node budget is hit.
    """
    items = sorted(items, key=lambda it: (-it[1] / it[0], -it[1]))
    n = len(items)
    ws = [w for w, _v in items]
    vs = [v for _w, v in items]
    pw = [0] * (n + 1)
    pv = [0] * (n + 1)
    for i in range(n):
        pw[i + 1] = pw[i] + ws[i]
        pv[i + 1] = pv[i] + vs[i]

    # Greedy incumbent: pack in efficiency order.
    cap = capacity
    best = 0
    for w, v in items:
        if w <= cap:
            cap -= w
            best += v

    nodes = 0
    stack = [(0, capacity, 0)]
    push = stack.append
    pop = stack.pop
    br = bisect.bisect_right
    while stack:
        i, cap, val = pop()
        nodes += 1
        if nodes > BB_NODE_BUDGET:
            return None
        if i >= n or cap == 0:
            if val > best:
                best = val
            continue
        # Fractional bound: fill items i..j-1 whole, item j fractionally.
        base = pw[i]
        target = base + cap
        j = br(pw, target, i + 1, n + 1) - 1
        bound = val + (pv[j] - pv[i])
        rem = target - pw[j]
        if j < n and rem > 0:
            # Exact ceiling: a float here could round below the true bound
            # and wrongly prune the optimum.
            bound += -(-vs[j] * rem // ws[j])
        if bound <= best:
            continue
        w = ws[i]
        v = vs[i]
        push((i + 1, cap, val))
        if w <= cap:
            push((i + 1, cap - w, val + v))
    return best


def _sparse(capacity, items, state_cap=None):
    """Pareto-frontier DP over (weight, value) states.

    Keeps only non-dominated states, sorted by weight with strictly
    increasing value.  Returns the optimum, or None when the frontier
    grows past state_cap (caller falls back to a guaranteed method).
    """
    ws = [0]
    vs = [0]
    for w, v in items:
        nws = []
        nvs = []
        for wi, vi in zip(ws, vs):
            nw = wi + w
            if nw > capacity:
                break
            nws.append(nw)
            nvs.append(vi + v)
        # Merge the old frontier with the new states, dropping dominated ones.
        mws = []
        mvs = []
        i = 0
        j = 0
        n1 = len(ws)
        n2 = len(nws)
        best = -1
        while i < n1 or j < n2:
            if j >= n2 or (i < n1 and ws[i] <= nws[j]):
                cw, cv = ws[i], vs[i]
                i += 1
            else:
                cw, cv = nws[j], nvs[j]
                j += 1
            if cv > best:
                if mws and mws[-1] == cw:
                    if cv > mvs[-1]:
                        mvs[-1] = cv
                    continue
                mws.append(cw)
                mvs.append(cv)
                best = cv
        ws, vs = mws, mvs
        if state_cap is not None and len(ws) > state_cap:
            return None
    return vs[-1] if vs else 0


def _meet_in_the_middle(capacity, items):
    """Exact meet in the middle (for small n)."""
    n = len(items)
    half = n // 2

    def subsets(part):
        states = [(0, 0)]
        for w, v in part:
            states += [(sw + w, sv + v) for sw, sv in states]
        states = [(w, v) for w, v in states if w <= capacity]
        states.sort()
        pw = []
        pv = []
        best = -1
        for w, v in states:
            if v > best:
                pw.append(w)
                pv.append(v)
                best = v
        return pw, pv

    aw, av = subsets(items[:half])
    bw, bv = subsets(items[half:])
    best = 0
    for w, v in zip(bw, bv):
        i = bisect.bisect_right(aw, capacity - w) - 1
        if i >= 0:
            total = v + av[i]
            if total > best:
                best = total
    return best


def _dp_weight(capacity, items):
    """Dense DP over capacities: dp[c] = best value with capacity c."""
    dp = [0] * (capacity + 1)
    for w, v in items:
        d = dp
        for c in range(capacity, w - 1, -1):
            nv = d[c - w] + v
            if nv > d[c]:
                d[c] = nv
    return dp[capacity]


def _dp_value(capacity, items):
    """Dense DP over values: dp[v] = least weight achieving value v."""
    total_v = 0
    for _w, v in items:
        total_v += v
    inf = 1 << 62
    dp = [inf] * (total_v + 1)
    dp[0] = 0
    for w, v in items:
        d = dp
        for c in range(total_v, v - 1, -1):
            nw = d[c - v] + w
            if nw < d[c]:
                d[c] = nw
    for c in range(total_v, -1, -1):
        if dp[c] <= capacity:
            return c
    return 0


def solve_case(capacity, items):
    """Exact maximum value for one case; items are (weight, value) pairs."""
    free = 0
    paid = []
    for w, v in items:
        if v <= 0:
            continue
        if w == 0:
            free += v  # zero-weight items are always taken (defensive;
            # the rules guarantee weights >= 1)
        elif w <= capacity:
            paid.append((w, v))
    if not paid:
        return free

    total_w = 0
    total_v = 0
    for w, v in paid:
        total_w += w
        total_v += v
    if total_w <= capacity:
        return free + total_v
    if len(paid) == 1:
        return free + paid[0][1]

    best = _branch_and_bound(capacity, paid)
    if best is not None:
        return free + best
    best = _sparse(capacity, paid, SPARSE_STATE_CAP)
    if best is not None:
        return free + best
    n = len(paid)
    if n <= 34:
        return free + _meet_in_the_middle(capacity, paid)
    if n * capacity <= DENSE_CELL_CAP:
        return free + _dp_weight(capacity, paid)
    if n * total_v <= DENSE_CELL_CAP:
        return free + _dp_value(capacity, paid)
    return free + _sparse(capacity, paid)


def solve_batch(data):
    """Solve a whole input file; returns the answer lines."""
    nums = list(map(int, data.split()))
    if not nums:
        return []
    t = nums[0]
    pos = 1
    answers = []
    for _ in range(t):
        if pos + 1 >= len(nums):
            break
        n = nums[pos]
        capacity = nums[pos + 1]
        pos += 2
        items = []
        for _ in range(n):
            items.append((nums[pos], nums[pos + 1]))
            pos += 2
        answers.append(str(solve_case(capacity, items)))
    return answers


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    jobs = []
    if os.path.isdir(in_dir):
        for name in sorted(os.listdir(in_dir)):
            if name.endswith(".in"):
                jobs.append((os.path.join(in_dir, name), name[:-3]))
    if not jobs and len(sys.argv) > 1:
        path = sys.argv[1]
        jobs.append((path, os.path.splitext(os.path.basename(path))[0]))
        if len(sys.argv) > 2:
            out_dir = sys.argv[2]
    if not jobs:
        return 0
    os.makedirs(out_dir, exist_ok=True)
    for in_path, case_id in jobs:
        with open(in_path, "rb") as fh:
            data = fh.read()
        answers = solve_batch(data)
        out_path = os.path.join(out_dir, case_id + ".out")
        with open(out_path, "w", encoding="utf-8") as fh:
            if answers:
                fh.write("\n".join(answers))
                fh.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
