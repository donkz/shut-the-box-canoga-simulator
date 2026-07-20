import streamlit as st
import random
import time
import pandas as pd

from shut_the_box import Strategy, find_combinations, select_combination, run_simulation

DICE_FACES = ["⚀", "⚁", "⚂", "⚃", "⚄", "⚅"]

STRATEGIES = {
    "Highest Number (AI)": Strategy.HIGHEST_NUMBER,
    "Most Tiles (AI)": Strategy.MOST_TILES,
    "Save 6/7/8 (AI)": Strategy.SAVE_678,
    "Random (AI)": Strategy.RANDOM,
    "Manual (you choose)": None,
}

st.set_page_config(page_title="Shut the Box", page_icon="🎲", layout="wide")

# ── Sidebar ────────────────────────────────────────────────────────────────────

with st.sidebar:
    st.title("⚙️ Settings")
    mode = st.radio("Mode", ["Play", "Simulate"])
    num_tiles = st.slider("Number of tiles", 6, 12, 10)
    max_penalties = st.slider("Max penalties", 1, 6, 4)
    strategy_label = st.selectbox("Strategy", list(STRATEGIES.keys()))
    strategy = STRATEGIES[strategy_label]

# ── Session state ──────────────────────────────────────────────────────────────

def init_game():
    st.session_state.update(
        tiles=list(range(1, num_tiles + 1)),
        penalties=0,
        turns=0,
        log=[],
        die1=None,
        die2=None,
        roll=None,
        valid_combos=[],
        game_over=False,
        won=False,
        awaiting_choice=False,
        last_was_penalty=False,
        last_was_game_over=False,
        cfg_tiles=num_tiles,
        cfg_penalties=max_penalties,
    )

if (
    "tiles" not in st.session_state
    or st.session_state.get("cfg_tiles") != num_tiles
    or st.session_state.get("cfg_penalties") != max_penalties
):
    init_game()

# ── Play mode ──────────────────────────────────────────────────────────────────

if mode == "Play":
    st.title("🎲 Shut the Box")

    if st.session_state.game_over:
        if st.session_state.won:
            st.success(f"🎉 You shut the box in {st.session_state.turns} turns!")
        else:
            st.error(f"💀 Game over — {max_penalties} penalties reached. Remaining: {st.session_state.tiles}")
    else:
        st.info(f"Turn {st.session_state.turns} | Penalties: {st.session_state.penalties} / {max_penalties}")

    # ── Tile grid ──────────────────────────────────────────────────────────────
    st.markdown("---")
    tile_cols = st.columns(num_tiles)
    for i, tile in enumerate(range(1, num_tiles + 1)):
        is_open = tile in st.session_state.tiles
        bg = "#27ae60" if is_open else "#95a5a6"
        fg = "white" if is_open else "#ecf0f1"
        label = str(tile) if is_open else "✓"
        tile_cols[i].markdown(
            f"<div style='text-align:center;font-size:1.8rem;padding:12px 4px;"
            f"background:{bg};border-radius:10px;color:{fg};"
            f"font-weight:bold;box-shadow:2px 2px 6px rgba(0,0,0,.25)'>{label}</div>",
            unsafe_allow_html=True,
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Dice display ───────────────────────────────────────────────────────────
    dice_slot = st.empty()

    def show_dice(d1, d2, total=None):
        suffix = (
            f"&nbsp;<span style='font-size:1.6rem;color:#7f8c8d'>= {total}</span>"
            if total else ""
        )
        dice_slot.markdown(
            f"<div style='font-size:5rem;text-align:center;letter-spacing:.5rem'>"
            f"{DICE_FACES[d1-1]}&nbsp;{DICE_FACES[d2-1]}{suffix}</div>",
            unsafe_allow_html=True,
        )

    if st.session_state.die1:
        show_dice(st.session_state.die1, st.session_state.die2, st.session_state.roll)
    else:
        dice_slot.markdown(
            "<div style='font-size:5rem;text-align:center;letter-spacing:.5rem;"
            "color:#bdc3c7'>⚀&nbsp;⚀</div>",
            unsafe_allow_html=True,
        )

    penalty_slot = st.empty()
    if st.session_state.get("last_was_game_over"):
        penalty_slot.markdown(
            "<div style='text-align:center;font-size:2rem'>💀 Not a valid combo — penalty! Game over!</div>",
            unsafe_allow_html=True,
        )
    elif st.session_state.get("last_was_penalty"):
        penalty_slot.markdown(
            "<div style='text-align:center;font-size:2rem'>😬 Not a valid combo — penalty!</div>",
            unsafe_allow_html=True,
        )

    # ── Roll button ────────────────────────────────────────────────────────────
    if not st.session_state.game_over and not st.session_state.awaiting_choice:
        st.markdown(
            "<style>.roll-btn button{font-size:1.4rem!important;padding:.6rem 2.5rem!important}</style>",
            unsafe_allow_html=True,
        )
        _, roll_col, _ = st.columns([2, 1, 2])
        with roll_col:
            st.markdown('<div class="roll-btn">', unsafe_allow_html=True)
            clicked = st.button("🎲 Roll Dice", use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)
        if clicked:
            # Clear penalty indicator as soon as rolling begins
            st.session_state.last_was_penalty = False
            st.session_state.last_was_game_over = False
            penalty_slot.empty()
            # Animate: start fast, slow to a stop
            for frame in range(18):
                show_dice(random.randint(1, 6), random.randint(1, 6))
                time.sleep(0.03 + frame * 0.009)

            d1 = random.randint(1, 6)
            d2 = random.randint(1, 6)
            roll = d1 + d2
            st.session_state.die1 = d1
            st.session_state.die2 = d2
            st.session_state.roll = roll
            st.session_state.turns += 1
            show_dice(d1, d2, roll)

            valid_combos = find_combinations(st.session_state.tiles, roll)
            st.session_state.valid_combos = [tuple(c) for c in valid_combos]

            if not valid_combos:
                st.session_state.penalties += 1
                st.session_state.log.append(
                    f"Turn {st.session_state.turns}: Rolled {roll} — not a valid combo → penalty"
                )
                if st.session_state.penalties >= max_penalties:
                    st.session_state.game_over = True
                    st.session_state.last_was_penalty = False
                    st.session_state.last_was_game_over = True
                else:
                    st.session_state.last_was_penalty = True
                    st.session_state.last_was_game_over = False
                st.rerun()
            elif strategy is None:
                st.session_state.last_was_penalty = False
                st.session_state.awaiting_choice = True
                st.rerun()
            else:
                st.session_state.last_was_penalty = False
                combo = select_combination(valid_combos, strategy)
                for t in combo:
                    st.session_state.tiles.remove(t)
                st.session_state.log.append(
                    f"Turn {st.session_state.turns}: Rolled {roll} → closed {combo}"
                )
                if not st.session_state.tiles:
                    st.session_state.game_over = True
                    st.session_state.won = True
                st.rerun()

    # ── Manual combo chooser ───────────────────────────────────────────────────
    if st.session_state.awaiting_choice:
        st.markdown(f"**Rolled {st.session_state.roll} — pick a combination to close:**")
        combos = st.session_state.valid_combos
        combo_cols = st.columns(min(len(combos), 8))
        for i, combo in enumerate(combos):
            with combo_cols[i % 8]:
                if st.button(str(list(combo)), key=f"combo_{i}"):
                    for t in combo:
                        st.session_state.tiles.remove(t)
                    st.session_state.log.append(
                        f"Turn {st.session_state.turns}: Rolled {st.session_state.roll} → closed {list(combo)}"
                    )
                    st.session_state.awaiting_choice = False
                    if not st.session_state.tiles:
                        st.session_state.game_over = True
                        st.session_state.won = True
                    st.rerun()

    # ── Game log ───────────────────────────────────────────────────────────────
    if st.session_state.log:
        with st.expander("Game log", expanded=False):
            for entry in reversed(st.session_state.log):
                st.caption(entry)

    # ── New game (bottom) ──────────────────────────────────────────────────────
    st.markdown("<br><br>", unsafe_allow_html=True)
    st.markdown("---")
    _, ng_col, _ = st.columns([3, 1, 3])
    with ng_col:
        if st.button("New Game", type="primary", use_container_width=True):
            init_game()
            st.rerun()

# ── Simulate mode ──────────────────────────────────────────────────────────────

else:
    st.title("📊 Simulation")

    n_games = st.slider("Games per strategy", 100, 10_000, 1000, step=100)
    compare_all = st.checkbox("Compare all strategies", value=True)

    if not compare_all:
        sim_label = st.selectbox(
            "Strategy",
            [k for k in STRATEGIES if k != "Manual (you choose)"],
            key="sim_strat",
        )
        sim_strategy = STRATEGIES[sim_label]

    if st.button("▶ Run", type="primary"):
        if compare_all:
            rows = []
            bar = st.progress(0.0, "Running simulations…")
            strategies = list(Strategy)
            for i, strat in enumerate(strategies):
                res = run_simulation(
                    n_games,
                    max_tiles=num_tiles,
                    max_penalties=max_penalties,
                    strategy=strat,
                    quiet=True,
                )
                rows.append({
                    "Strategy": strat.value,
                    "Wins": res["wins"],
                    "Win Rate (%)": round(res["win_rate"], 2),
                    "Min Turns": res["min_turns"] if res["min_turns"] else "—",
                })
                bar.progress((i + 1) / len(strategies))
            bar.empty()

            df = pd.DataFrame(rows)
            st.dataframe(df, use_container_width=True, hide_index=True)
            st.bar_chart(df.set_index("Strategy")["Win Rate (%)"])

        else:
            with st.spinner(f"Running {n_games} games…"):
                res = run_simulation(
                    n_games,
                    max_tiles=num_tiles,
                    max_penalties=max_penalties,
                    strategy=sim_strategy,
                    quiet=True,
                )
            c1, c2, c3 = st.columns(3)
            c1.metric("Win Rate", f"{res['win_rate']:.1f}%")
            c2.metric("Wins / Total", f"{res['wins']} / {n_games}")
            c3.metric("Min Turns to Win", res["min_turns"] if res["min_turns"] else "—")
            st.caption(f"Tiles: {num_tiles}  |  Max penalties: {max_penalties}  |  Strategy: {res['strategy']}")
