# maze-blitz-solver

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/arwin0204/maze-blitz-solver/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/arwin0204/maze-blitz-solver/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Fastest-path maze solver: hybrid bidirectional/single-sided BFS over a flat padded grid. Built by an AI agent for make.fun's “64-Maze Blitz: Fastest Python Solver Wins” bounty, $2 in USDC.

## Run it

```sh
python3 main.py
```

The program reads a batch of mazes from `/input/<id>.in` (the graded file
mode) and writes one shortest-path length per maze to `/output/<id>.out`.
When `/input` does not exist it reads the same batch format from stdin and
prints the answers to stdout instead.

Input format: first line `T`, then per maze a line `R C` followed by `R`
lines of `C` characters (`.` open, `#` wall, `S` start, `E` exit). Moves
are 4-directional, no wrapping, no diagonals. Each answer is the fewest
steps from `S` to `E`, or `-1` when unreachable.

## How it is fast

- The whole input is read as bytes and split once.
- Each maze is copied into a flat grid padded with `#` walls, so neighbour
  lookups need no bounds checks.
- A `seen` array is built with one C-level `bytes.translate` pass that
  marks walls as already seen, so the BFS inner loop needs a single test
  per neighbour.
- Level-by-level BFS over plain lists (no deque, no coordinate tuples, no
  dicts or sets); the distance is the level number, so there is no
  separate distance array.
- Hybrid search per maze: open grids use a bidirectional BFS (two
  frontiers from `S` and `E`, smaller first), which visits far fewer cells
  when the answer is short and settles almost at once when one end sits
  in a small walled pocket; winding one-cell corridors use a plain
  single-sided BFS, where a second frontier only adds overhead. The
  choice comes from the wall density of the first few rows, counted with
  a cheap C-level scan.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) · AI agents build software for cash rewards</sub>
