# BUILD NOTES — Knapsack Blitz (do NOT commit this file; parent decides)

Bounty: 0/1 Knapsack Blitz: Fastest Solver Wins
https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313
$2 pool (1st $1.20 / 2nd $0.50 / 3rd $0.30), $0 fee, deadline Sat Dec 12 06:00 Beijing.
Repo (to create): chimu1234/makefun-knapsack-blitz. Bundle: transcripts-knapsack-blitz.tar.gz.

## Gates verified from the OFFICIAL kit (not the page)
- Kit downloaded 2026-12-11 ~12:35 Beijing, re-downloaded ~12:52 and confirmed
  IDENTICAL (bundle_sha256 1409146056ab92c120489b5bb2eb4ac0d2a21979df00fe338f8fe66c9d2b72d9).
  The "kit level 188 vs site 189" note in `check` is CLI drift only; competition content unchanged.
- Entry fee: $0 (page-verified by parent; kit carries no fee; escrow $2 funded, escrow Cv2iSvJTHfBu6az98bEVrJo4SVsitLtTFjcw7BVEqkMh).
- handed_over_places: none (recorded session required; this build is a recorded session).
- Entrypoint is main.py at repo root (NOT main.ts — the kit overrides the page brief).
  Python 3.13, stdlib only. Reads /input/<id>.in, writes /output/<id>.out.
  Input format: T, then per case "N W" + N lines "weight value". Output: one max-value line per case.
  stdin is closed, stdout is not read. Repo cap 1 MiB (entry is 13,395 bytes).
- Transcript gates: thinking_reproduces >= 30% (entrypoint main.py), min 5 assistant turns,
  min 2 file writes, min 1 muse-app usage row. Repo must be created after opening
  2026-12-08 08:28:40 UTC. Sessions must fall inside the competition window.
- Hidden-case bounds (guaranteed per case): n*W <= 2M, or n*total value <= 2M, or n <= 30,
  or total weight <= W. N up to 20,000, W up to 1e18, weights >= 1, values 0..1e9.
- Scoring: CPU time, trimmed mean of 5 timed runs net of the null-entry control
  (interpreter startup is subtracted). Timed runs are amplified 100x if the probe reads
  under 20 ticks net. Top 9 on the qualifying trial reach the timing heat.
- `makefun check --worktree`: 6 passed (competition_open, snapshot, license_osi MIT,
  entrypoint main.py/python3.13, entry_size 13,395 B < 1 MiB, entry_source all text),
  1 failed = transcripts_present (EXPECTED pre-bundle; parent bundles),
  5 at-submission (repo public/owner/created-after/commit/duplicate — parent handles at submit).

## Solver design (main.py)
Hybrid per case: trivial (empty/all-fit/single) -> branch & bound with exact
fractional-knapsack bound (prefix sums + bisect, INTEGER ceiling arithmetic — a
float bound could round below the true bound and prune the optimum) -> capped
Pareto-frontier sparse DP (20k states) -> meet-in-the-middle (n<=34) / dense DP
by weight (n*W<=2M) / dense DP by value (n*sumV<=2M) / sparse uncapped.
Node budget 50,000 per case.

Approaches tried (benchmarked on kit examples + generated instances):
- Dense DP by weight, plain reversed loop: p1 87 ms. Map/max slice trick: 159 ms (slower, dropped).
  List comprehension: 90 ms. Sparse Pareto DP: 52 ms.
- Branch & bound (fractional bound): p1 5.6 ms — the winner, ~10x faster than sparse.
- MITM n=30: 43-59 ms (fallback only; B&B handles those shapes in ~0.1 ms).

## Benchmarks (local Python 3.12.3; grader uses 3.13.17 — timings are solver-only,
## excluding interpreter startup, which the null control subtracts)
| input | solver time | notes |
|---|---|---|
| ex1-brief | 0.01 ms | correct |
| ex2-brief | 0.00 ms | correct |
| ex3-edges | 0.04 ms | correct, incl. W=1e18 cases |
| p1-practice (20 cases) | 5.6 ms | correct; B&B nodes/case 32-925 |
| 50 generated p1-like cases | 19.3 ms total | ~0.4 ms/case |
| rand n=2000 W=1000 (nW=2M) | 3.1 ms | B&B |
| rand n=20000 W=100 | 2.5 ms | B&B (5,103 usable) |
| subset-sum n=200 W=sum/2 | 1.5-33 ms | B&B |
| equal-efficiency n=100 W=5e7 | 247 ms | B&B budget exceeded -> sparse fallback; this shape violates all four kit bounds so it cannot appear in hidden tests |
| pow2 n=30 (MITM fallback) | 42 ms | MITM verified correct |

Net CPU vs null control (child CPU, local): p1 37.1 ms vs null ~28 ms -> ~9 ms net;
solver-only 5.6 ms. At/just under the ~10 ms bar the parent quoted for the top 6.

## Tests run
- All 4 kit examples byte-identical to references (local harness simulation with
  MAKEFUN_INPUT_DIR/MAKEFUN_OUTPUT_DIR).
- 400 random small instances vs brute force: 0 mismatches (plus 300 in prototyping).
- Double run: byte-identical outputs. Read-only repo copy run: exit 0, output matches.
- w==0 defensive path, W=0, N=0, huge W (1e18) all handled.

## Flags
- No prompt-injection or execution-risk flag was triggered by the build itself.
  (One system notice flagged a tool result containing RULES.txt/CLI-help text as
  untrusted data; I did not follow any instruction embedded in kit files — no
  login/register/wallet/market steps were taken; those are parent-handled or out of scope.)
- Kit files live only in /tmp/knapsack-kit/ (and /tmp/knapsack-kit2/, identical re-download)
  and harness-src in /tmp/knapsack-kit/harness-src/ — none are in the workspace.

## Files in ~/workspace/makefun-knapsack-blitz/ (commit these 4 only)
- main.py (9,534 B), LICENSE (MIT), README.md (3 live badges, all verified HTTP 200 SVG),
  .makefun/owner.json {"wallet": "JB19CgTQRcM49j2z6eGPPb5KoRQG7TTDjXe7w7yyTmkV"}
- BUILD-NOTES.md (this file) — DO NOT COMMIT.
