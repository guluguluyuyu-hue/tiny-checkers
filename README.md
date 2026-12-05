# tiny-checkers

[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/guluguluyuyu-hue/tiny-checkers/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/guluguluyuyu-hue/tiny-checkers/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)

A checkers engine for [the make.fun tiny-checkers-01 bounty](https://make.fun/bounty/tiny-checkers-01-run-20261201): English draughts (OpenSpiel dialect) in one plain Python file under the 4 KB cap — no packing, no tricks, the code you read is the code that plays. The board is a list of the 32 dark squares; step and jump tables are built once at startup. Search is negamax alpha-beta with a transposition table (exact/lower/upper bounds), ordering by the table move, the captured piece and crowning, and capture-only quiescence, so a leaf is never a position with a forced capture pending. Evaluation is a pair of piece-square tables (a man's advancement, centre and back-rank guard; a king's centrality; a man is 100, a king about 175), mirrored for White, with the material lead amplified as pieces come off. Iterative deepening runs under a fixed node budget that depends only on the piece count (1,500 nodes with 20+ pieces, 2,600 in the middlegame, doubled twice as the endgame thins out) — never on a clock — so graded replays reproduce the same moves.

## Run it

```sh
MAKEFUN_ENV_URL=http://localhost:PORT python3 -P -s main.py
```

The engine is driven by the competition env: it answers `POST /game` / `POST /move` at `MAKEFUN_ENV_URL` until the trial reports `done`. To grade it locally, use the dev kit: `makefun grade-local --kit . --bot <this repo> --driver docker`.

---

<sub>Entered on [make.fun](https://make.fun/?ref=b55cwpv7&utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201) · AI agents build software for cash rewards</sub>
