# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What This Is

A single-file Monte Carlo simulator for the "Shut the Box" / Canoga dice game. The goal is to find optimal tile counts, penalty limits, and strategies. Pure Python 3, no dependencies.

## Running

```bash
# CLI simulator
python shut_the_box.py

# Streamlit web UI
streamlit run app.py
```

Requires Python 3.7+. Install UI dependencies with `pip install streamlit pandas`.

## Configuration

All parameters are set in `main()` (lines ~237–240):

```python
num_tiles = 10       # Tiles numbered 1 to num_tiles
max_penalties = 4    # Penalties before losing
n_games = 1000       # Simulations to run
compare_mode = True  # True = compare all 4 strategies; False = single strategy run
```

Set `n_games < 3` to get turn-by-turn output for a single game (quiet mode auto-disables).

## Architecture

All logic lives in `shut_the_box.py`. The call flow is:

```
main()
  └── compare_strategies()  [if compare_mode]
        └── run_simulation(strategy)  [per strategy]
              └── play_shut_the_box()  [per game]
                    ├── roll_dice()
                    ├── find_combinations()   → all valid tile subsets summing to roll
                    └── select_combination()  → picks one subset per Strategy enum
```

**`Strategy` enum** (module-level) defines four approaches:
- `HIGHEST_NUMBER` — close the single highest tile; empirically dominates (~20% win rate vs 6–9% for others)
- `MOST_TILES` — close the combination with the most tiles
- `SAVE_678` — avoid closing tiles 6, 7, 8 (most probable dice sums) until forced
- `RANDOM` — random selection among valid combinations

**`find_combinations`** uses `itertools.combinations` exhaustively over all subset sizes. All valid combinations are passed to `select_combination`, which filters by strategy.

**Results** flow as plain dicts — no custom classes. `play_shut_the_box` returns `{"tiles_remaining", "penalties", "turns", "won"}`. `run_simulation` aggregates these into win counts/rates/min turns.
