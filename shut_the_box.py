import random
from itertools import combinations
from enum import Enum


class Strategy(Enum):
    """Strategy for choosing which combination to close."""
    HIGHEST_NUMBER = "highest_number"      # Close the highest possible number
    MOST_TILES = "most_tiles"              # Close the most tiles possible
    SAVE_678 = "save_678"                  # Avoid closing 6,7,8 (common dice sums)
    RANDOM = "random"                      # Random selection


def roll_dice(quiet=False):
    """Roll two dice and return their sum."""
    die1 = random.randint(1, 6)
    die2 = random.randint(1, 6)
    if not quiet:
        print(f"Rolled: {die1} + {die2} = {die1 + die2}")
    return die1 + die2


def find_combinations(tiles, target):
    """Find all combinations of tiles that sum to the target."""
    valid_combinations = []

    # Check for single tile
    if target in tiles:
        valid_combinations.append([target])

    # Check for combinations of 2 or more tiles
    for r in range(2, len(tiles) + 1):
        for combo in combinations(tiles, r):
            if sum(combo) == target:
                valid_combinations.append(list(combo))

    return valid_combinations


def select_combination(valid_combos, strategy=Strategy.MOST_TILES):
    """
    Select which combination to close based on the chosen strategy.

    Args:
        valid_combos: List of valid combinations that sum to the dice roll
        strategy: Strategy enum for how to choose

    Returns:
        The selected combination to close
    """
    if not valid_combos:
        return None

    if strategy == Strategy.HIGHEST_NUMBER:
        # Choose the combination containing the highest single number
        # If tied, prefer the one with the highest sum of all tiles
        return max(valid_combos, key=lambda c: (max(c), sum(c)))

    elif strategy == Strategy.MOST_TILES:
        # Choose the combination that closes the most tiles
        # If tied, prefer the one with the highest sum
        return max(valid_combos, key=lambda c: (len(c), sum(c)))

    elif strategy == Strategy.SAVE_678:
        # Avoid closing 6, 7, 8 if possible (these are common dice sums)
        # Score combos by how many of 6,7,8 they DON'T contain
        protected_tiles = {6, 7, 8}

        def score_combo(combo):
            protected_count = sum(1 for t in combo if t in protected_tiles)
            # Prefer: fewer protected tiles, then more tiles closed, then higher numbers
            return (-protected_count, len(combo), sum(combo))

        return max(valid_combos, key=score_combo)

    elif strategy == Strategy.RANDOM:
        # Randomly select from valid combinations
        return random.choice(valid_combos)

    else:
        # Default fallback to most tiles
        return max(valid_combos, key=len)


def close_tiles(tiles, tiles_to_close):
    """Remove the specified tiles from the array."""
    for tile in tiles_to_close:
        tiles.remove(tile)
    return tiles


def play_shut_the_box(max_tiles=10, max_penalties=3, strategy=Strategy.MOST_TILES, quiet=False):
    """
    Play a game of Shut the Box.

    Args:
        max_tiles: Number of tiles (1 to max_tiles)
        max_penalties: Maximum penalty points before game over
        strategy: Strategy for choosing which combination to close
        quiet: If True, suppress turn-by-turn output
    """
    tiles = list(range(1, max_tiles + 1))
    penalties = 0
    turn = 0

    if not quiet:
        print("=" * 50)
        print("Welcome to Shut the Box!")
        print(f"Tiles: 1-{max_tiles}, Max Penalties: {max_penalties}")
        print(f"Strategy: {strategy.value}")
        print("=" * 50)

    while tiles and penalties < max_penalties:
        turn += 1
        if not quiet:
            print(f"\n--- Turn {turn} ---")
            print(f"Current tiles: {tiles}")
            print(f"Penalties: {penalties}/{max_penalties}")

        # Roll the dice
        roll = roll_dice(quiet=quiet)

        # Find valid combinations
        valid_combos = find_combinations(tiles, roll)

        if valid_combos:
            # Choose combination based on strategy
            best_combo = select_combination(valid_combos, strategy)
            if not quiet:
                print(f"Valid combinations to close: {valid_combos}")
                print(f"Closing tiles: {best_combo} (strategy: {strategy.value})")
            tiles = close_tiles(tiles, best_combo)
        else:
            if not quiet:
                print(f"No valid combination for {roll}. Penalty!")
            penalties += 1

    # Game over
    if not quiet:
        print("\n" + "=" * 50)
        print("GAME OVER!")

        if not tiles:
            print("Congratulations! You shut the box!")
            print(f"Final penalties: {penalties}")
        else:
            print(f"You reached {max_penalties} penalties.")
            print(f"Remaining tiles: {tiles}")
            remaining_sum = sum(tiles)
            print(f"Score (sum of remaining tiles): {remaining_sum}")

        print("=" * 50)

    return {
        "tiles_remaining": tiles,
        "penalties": penalties,
        "turns": turn,
        "won": len(tiles) == 0
    }


def run_simulation(n_games, max_tiles=10, max_penalties=3, strategy=Strategy.MOST_TILES, quiet=True):
    """
    Run multiple games of Shut the Box and return summary statistics.

    Args:
        n_games: Number of games to play
        max_tiles: Number of tiles (1 to max_tiles)
        max_penalties: Maximum penalty points before game over
        strategy: Strategy for choosing which combination to close
        quiet: If True, suppress turn-by-turn output for each game

    Returns:
        Dictionary with wins, losses, and minimum turns
    """
    wins = 0
    losses = 0
    min_turns = None
    all_turns = []

    for i in range(n_games):
        result = play_shut_the_box(max_tiles=max_tiles, max_penalties=max_penalties, strategy=strategy, quiet=quiet)
        all_turns.append(result['turns'])

        if result['won']:
            wins += 1
            if min_turns is None or result['turns'] < min_turns:
                min_turns = result['turns']
        else:
            losses += 1

    return {
        "wins": wins,
        "losses": losses,
        "min_turns": min_turns,
        "total_games": n_games,
        "win_rate": (wins / n_games) * 100 if n_games > 0 else 0,
        "tiles": max_tiles,
        "strategy": strategy.value
    }


def compare_strategies(n_games=1000, max_tiles=10, max_penalties=3):
    """
    Compare all strategies by running simulations for each.

    Args:
        n_games: Number of games per strategy
        max_tiles: Number of tiles (1 to max_tiles)
        max_penalties: Maximum penalty points before game over

    Returns:
        Dictionary mapping strategy to results
    """
    results = {}

    for strategy in Strategy:
        print(f"Running {n_games} games with strategy: {strategy.value}...")
        summary = run_simulation(
            n_games,
            max_tiles=max_tiles,
            max_penalties=max_penalties,
            strategy=strategy,
            quiet=True
        )
        results[strategy] = summary

    return results


def main():
    """Main function to run the game."""
    print("Shut the Box Game Simulator")
    print("-" * 30)

    # You can customize these parameters
    num_tiles = 10  # Tiles numbered 1 to num_tiles
    max_penalties = 4  # Number of penalties before game over
    n_games = 1000  # Number of games to simulate
    compare_mode = True  # Set to True to compare all strategies

    if compare_mode:
        # Compare all strategies
        print(f"\nComparing strategies with {n_games} games each...\n")
        results = compare_strategies(n_games, max_tiles=num_tiles, max_penalties=max_penalties)

        print("\n" + "=" * 60)
        print("STRATEGY COMPARISON")
        print("=" * 60)
        print(f"Number of tiles: {num_tiles}")
        print(f"Max penalties: {max_penalties}")
        print(f"{'Strategy':<20} {'Wins':<8} {'Win Rate':<12} {'Min Turns'}")
        print("-" * 60)

        for strategy, summary in results.items():
            min_turns_str = str(summary['min_turns']) if summary['min_turns'] else "N/A"
            print(f"{strategy.value:<20} {summary['wins']:<8} {summary['win_rate']:.2f}%{'':<6} {min_turns_str}")

        print("=" * 60)
        print(f"Number of tiles: {num_tiles}")
        print(f"Max penalties: {max_penalties}")
    else:
        # Run single strategy simulation
        strategy = Strategy.HIGHEST_NUMBER  # Change strategy here
        quiet = n_games > 3

        print(f"\nRunning {n_games} games with strategy: {strategy.value}...\n")
        summary = run_simulation(
            n_games,
            max_tiles=num_tiles,
            max_penalties=max_penalties,
            strategy=strategy,
            quiet=quiet
        )

        # Print summary
        print("=" * 50)
        print("SIMULATION SUMMARY")
        print("=" * 50)
        print(f"  Strategy: {summary['strategy']}")
        print(f"  Total games: {summary['total_games']}")
        print(f"  Number of tiles: {summary['tiles']}")
        print(f"  Wins: {summary['wins']}")
        print(f"  Losses: {summary['losses']}")
        print(f"  Win rate: {summary['win_rate']:.2f}%")
        if summary['min_turns'] is not None:
            print(f"  Minimum turns to win: {summary['min_turns']}")
        else:
            print("  Minimum turns to win: N/A (no wins)")
        print("=" * 50)


if __name__ == "__main__":
    main()
