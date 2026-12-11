# 0/1 Knapsack Blitz: Fastest Solver Wins

[![make.fun](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/chimu1234/makefun-knapsack-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/chimu1234/makefun-knapsack-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

An exact 0/1 knapsack solver in Python 3.13 (standard library only), built for
speed. Entry for the [make.fun bounty](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
($2 pool, 3 paid places, $0 entry fee, closes 2026-12-12 06:00 Beijing).

## How it runs

`main.py` reads one batch of cases from `/input/<id>.in` and writes one answer
per case to `/output/<id>.out`. Input format: first line `T`, then per case a
line `N W` followed by `N` lines of `weight value`. Output: one line per case
with the maximum total value. Standard input is closed and standard output is
not read — the program only reads `/input` and writes `/output`.

## Solver

A hybrid, chosen per case so the answer is always exact and fast:

1. **Trivial cases** — nothing usable, everything fits, or a single item.
2. **Branch and bound** with a fractional-knapsack upper bound computed by
   prefix sums + bisect in exact integer arithmetic (ceiling, never float —
   a float rounding could prune the optimum). This is the workhorse: the
   kit's 20-case practice file solves in ~5 ms.
3. **Fallbacks** if the node budget is exceeded: a capped Pareto-frontier
   (sparse) DP, then the method the kit's bounds guarantee — meet in the
   middle (n ≤ 30), dense DP by weight (n·W ≤ 2M), or dense DP by value
   (n·total value ≤ 2M).

## Benchmarks (local, Python 3.12; grader runs Python 3.13)

Solver time only, excluding interpreter startup (the null-entry control
subtracts startup from the graded CPU time):

| Input | Cases | Solver time |
|---|---|---|
| ex1-brief | 1 | 0.01 ms |
| ex2-brief | 2 | 0.00 ms |
| ex3-edges (incl. W = 10^18) | 9 | 0.04 ms |
| p1-practice | 20 | 5.8 ms |

Correctness: all 4 kit examples match their references byte-for-byte;
400 random small instances cross-checked against brute force (0 mismatches);
a double run is byte-identical; a run from a read-only copy of the repo
exits 0 with matching output.

## Files

- `main.py` — the solver (entrypoint)
- `LICENSE` — MIT
- `.makefun/owner.json` — entry owner wallet
