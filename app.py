import streamlit as st
import random

# ---------------------------------------------------------------------------
# Game constants
# ---------------------------------------------------------------------------
SNAKES = {16: 6, 47: 26, 49: 11, 56: 53, 62: 19, 64: 60, 87: 24, 93: 73, 95: 75, 98: 78}
LADDERS = {1: 38, 4: 14, 9: 31, 21: 42, 28: 84, 36: 44, 51: 67, 71: 91, 80: 100}

PLAYER_EMOJIS = ["🔴", "🔵", "🟢", "🟡"]
PLAYER_COLORS = ["#FF4444", "#4488FF", "#44BB44", "#FFCC00"]
PLAYER_BG = ["#FFDDDD", "#DDEEFF", "#DDFFD8", "#FFFACC"]

DICE_FACES = {1: "⚀", 2: "⚁", 3: "⚂", 4: "⚃", 5: "⚄", 6: "⚅"}


# ---------------------------------------------------------------------------
# Board helpers
# ---------------------------------------------------------------------------
def square_to_row_col(sq: int):
    """Convert square number (1-100) to (row, col) in boustrophedon order.

    Row 0 is the top row of the rendered board (squares 91-100).
    Bottom row (row 9) holds squares 1-10.
    """
    sq -= 1  # 0-indexed
    board_row = sq // 10  # 0 = bottom, 9 = top
    board_col = sq % 10
    if board_row % 2 == 1:
        board_col = 9 - board_col
    display_row = 9 - board_row  # flip so row 0 is top of rendered grid
    return display_row, board_col


def build_cell_map():
    """Return a dict mapping (display_row, col) → square_number."""
    m = {}
    for sq in range(1, 101):
        r, c = square_to_row_col(sq)
        m[(r, c)] = sq
    return m


CELL_MAP = build_cell_map()
# Reverse: square → (row, col) for quick lookup
SQ_TO_RC = {sq: rc for rc, sq in CELL_MAP.items()}


# ---------------------------------------------------------------------------
# Session state initialisation
# ---------------------------------------------------------------------------
def init_state():
    defaults = {
        "num_players": 2,
        "positions": [0] * 4,   # 0 = not yet on board
        "current_player": 0,
        "game_over": False,
        "winner": None,
        "log": [],
        "last_dice": None,
        "bonus_turn": False,
        "bonus_turn_enabled": True,
        "awaiting_roll": True,
        "players_in_game": 2,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def reset_game(num_players: int, bonus_enabled: bool):
    st.session_state.positions = [0] * 4
    st.session_state.current_player = 0
    st.session_state.game_over = False
    st.session_state.winner = None
    st.session_state.log = []
    st.session_state.last_dice = None
    st.session_state.bonus_turn = False
    st.session_state.bonus_turn_enabled = bonus_enabled
    st.session_state.awaiting_roll = True
    st.session_state.players_in_game = num_players


# ---------------------------------------------------------------------------
# Game logic
# ---------------------------------------------------------------------------
def do_roll():
    if st.session_state.game_over:
        return

    dice = random.randint(1, 6)
    st.session_state.last_dice = dice

    cp = st.session_state.current_player
    old_pos = st.session_state.positions[cp]

    # First move: a player starts at 0; any roll puts them on that square
    new_pos = old_pos + dice
    if new_pos > 100:
        # Overshoot — stay put
        log_entry = (
            f"{PLAYER_EMOJIS[cp]} **Player {cp+1}** rolled {DICE_FACES[dice]} ({dice}) "
            f"— overshot! Stays at {old_pos}."
        )
        st.session_state.log.insert(0, log_entry)
        _advance_turn(dice, overshoot=True)
        return

    log_entry = (
        f"{PLAYER_EMOJIS[cp]} **Player {cp+1}** rolled {DICE_FACES[dice]} ({dice}): "
        f"{old_pos if old_pos else '🏁'} → {new_pos}"
    )

    if new_pos in SNAKES:
        dest = SNAKES[new_pos]
        log_entry += f" 🐍 Snake! Slid down to **{dest}**"
        new_pos = dest
    elif new_pos in LADDERS:
        dest = LADDERS[new_pos]
        log_entry += f" 🪜 Ladder! Climbed up to **{dest}**"
        new_pos = dest

    st.session_state.positions[cp] = new_pos
    st.session_state.log.insert(0, log_entry)

    if new_pos == 100:
        st.session_state.game_over = True
        st.session_state.winner = cp
        st.session_state.log.insert(
            0,
            f"🏆 **Player {cp+1} wins!** {PLAYER_EMOJIS[cp]}"
        )
        return

    _advance_turn(dice, overshoot=False)


def _advance_turn(dice: int, overshoot: bool):
    n = st.session_state.players_in_game
    if (
        not overshoot
        and st.session_state.bonus_turn_enabled
        and dice == 6
    ):
        st.session_state.bonus_turn = True
        st.session_state.log.insert(
            0,
            f"🎉 **Player {st.session_state.current_player+1}** rolled a 6 — bonus turn!"
        )
    else:
        st.session_state.bonus_turn = False
        st.session_state.current_player = (st.session_state.current_player + 1) % n


# ---------------------------------------------------------------------------
# Board rendering (HTML)
# ---------------------------------------------------------------------------
def render_board():
    n = st.session_state.players_in_game
    positions = st.session_state.positions

    # Build a map: square → list of player indices there
    sq_players: dict[int, list[int]] = {}
    for i in range(n):
        p = positions[i]
        if p > 0:
            sq_players.setdefault(p, []).append(i)

    rows_html = []
    for row in range(10):
        cells = []
        for col in range(10):
            sq = CELL_MAP[(row, col)]

            # Background colour
            if sq in SNAKES:
                bg = "#FFDDDD"
                border = "2px solid #CC0000"
                indicator = "<span style='font-size:10px;'>🐍</span>"
            elif sq in LADDERS:
                bg = "#DDFFD8"
                border = "2px solid #009900"
                indicator = "<span style='font-size:10px;'>🪜</span>"
            else:
                bg = "#F8F8F8" if (row + col) % 2 == 0 else "#EEEEEE"
                border = "1px solid #CCCCCC"
                indicator = ""

            # Player tokens
            tokens = ""
            if sq in sq_players:
                token_str = "".join(PLAYER_EMOJIS[i] for i in sq_players[sq])
                tokens = f"<div style='font-size:14px;line-height:1.2;'>{token_str}</div>"

            # Highlight current player's square
            cp_sq = positions[st.session_state.current_player]
            extra_border = ""
            if sq == cp_sq and not st.session_state.game_over:
                extra_border = "box-shadow:0 0 0 3px gold inset;"

            cells.append(
                f"<td style='width:58px;height:58px;text-align:center;vertical-align:middle;"
                f"background:{bg};border:{border};{extra_border}padding:2px;font-size:11px;font-weight:bold;'>"
                f"<div>{sq}</div>{indicator}{tokens}"
                f"</td>"
            )
        rows_html.append("<tr>" + "".join(cells) + "</tr>")

    table = (
        "<table style='border-collapse:collapse;margin:auto;'>"
        + "".join(rows_html)
        + "</table>"
    )
    st.markdown(table, unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Main app
# ---------------------------------------------------------------------------
def main():
    st.set_page_config(page_title="Snakes & Ladders", page_icon="🎲", layout="wide")
    init_state()

    # ---- Sidebar ----
    with st.sidebar:
        st.title("🎲 Snakes & Ladders")
        st.divider()

        num_players = st.slider("Number of players", 2, 4, st.session_state.players_in_game)
        bonus_enabled = st.toggle(
            "Bonus turn on 6",
            value=st.session_state.bonus_turn_enabled,
            help="Roll a 6 and you get another turn."
        )

        if st.button("🔄 New Game", use_container_width=True):
            reset_game(num_players, bonus_enabled)
            st.rerun()

        st.divider()
        st.subheader("Legend")
        st.markdown(
            "<span style='color:#CC0000;'>■</span> **Snake head** (slide down)<br>"
            "<span style='color:#009900;'>■</span> **Ladder base** (climb up)",
            unsafe_allow_html=True,
        )
        st.divider()
        st.subheader("Players")
        for i in range(st.session_state.players_in_game):
            pos = st.session_state.positions[i]
            marker = " ◀ current" if i == st.session_state.current_player and not st.session_state.game_over else ""
            st.markdown(
                f"{PLAYER_EMOJIS[i]} **Player {i+1}** — square **{pos if pos else '🏁 start'}**{marker}"
            )

        st.divider()
        st.caption("Snakes: 16→6, 47→26, 49→11, 56→53, 62→19, 64→60, 87→24, 93→73, 95→75, 98→78")
        st.caption("Ladders: 1→38, 4→14, 9→31, 21→42, 28→84, 36→44, 51→67, 71→91, 80→100")

    # ---- Main area ----
    col_board, col_right = st.columns([3, 1])

    with col_board:
        st.subheader("Board")
        render_board()

    with col_right:
        st.subheader("Controls")

        if st.session_state.game_over:
            w = st.session_state.winner
            st.success(f"🏆 Player {w+1} wins! {PLAYER_EMOJIS[w]}")
        else:
            cp = st.session_state.current_player
            bt = " (bonus turn!)" if st.session_state.bonus_turn else ""
            st.info(
                f"{PLAYER_EMOJIS[cp]} **Player {cp+1}'s turn**{bt}"
            )

            if st.button("🎲 Roll Dice", use_container_width=True, type="primary"):
                do_roll()
                st.rerun()

            if st.session_state.last_dice is not None:
                d = st.session_state.last_dice
                st.markdown(
                    f"<div style='text-align:center;font-size:80px;line-height:1;'>"
                    f"{DICE_FACES[d]}</div>"
                    f"<div style='text-align:center;font-weight:bold;'>Rolled: {d}</div>",
                    unsafe_allow_html=True,
                )

        st.divider()
        st.subheader("Game Log")
        if st.session_state.log:
            for entry in st.session_state.log[:25]:
                st.markdown(f"- {entry}")
        else:
            st.caption("No moves yet.")


if __name__ == "__main__":
    main()
