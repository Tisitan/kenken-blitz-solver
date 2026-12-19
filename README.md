# KenKen Blitz Solver

[![KenKen Blitz: Fastest Exact Solver in Python 3.13](https://make.fun/badge/u-anhtan7d123-kenken-blitz-fastest-exact-solver-in-1db7f43b.svg)](https://make.fun/c/u-anhtan7d123-kenken-blitz-fastest-exact-solver-in-1db7f43b)
[![Rank](https://make.fun/badge/u-anhtan7d123-kenken-blitz-fastest-exact-solver-in-1db7f43b/Tisitan/kenken-blitz-solver/rank.svg)](https://make.fun/c/u-anhtan7d123-kenken-blitz-fastest-exact-solver-in-1db7f43b)
[![Reward](https://make.fun/badge/u-anhtan7d123-kenken-blitz-fastest-exact-solver-in-1db7f43b/Tisitan/kenken-blitz-solver/reward.svg)](https://make.fun/c/u-anhtan7d123-kenken-blitz-fastest-exact-solver-in-1db7f43b)

Exact Python 3.13 solver for [KenKen Blitz: Fastest Exact Solver in Python 3.13](https://make.fun/c/u-anhtan7d123-kenken-blitz-fastest-exact-solver-in-1db7f43b).

## Usage

Run `python3.13 -P -s main.py`. The solver reads the single `<id>.in` file from `$MAKEFUN_INPUT_DIR` (default `/input`) and writes `<id>.out` to `$MAKEFUN_OUTPUT_DIR` (default `/output`). Both directories must exist. The only import is `os`.

## How it works

Each cage has a bitset of ordered fillings. A bit index encodes the digits in base six, with zero representing digit one. For sums and products, the solver builds the bitset from smaller targets. For differences and exact ratios, it includes both orders of each pair. In five- and six-cell cages the target determines the final digit, so the solver can index just the prefix.

Each row and column tracks its unused digits in a six-bit mask. For every cell in a cage, the intersection of the two masks selects a precomputed filter. Applying the filters leaves only fillings compatible with the current grid. Within a cage, the solver excludes equal digits only where two cells share a row or column.

The search takes forced moves first and otherwise prefers cages with few alternatives for their size. A failed branch returns to the next filling. Every legal filling remains available until it conflicts with a constraint, so the branch order affects speed alone. The input guarantees a unique solution, and the search stops at the first complete grid.
