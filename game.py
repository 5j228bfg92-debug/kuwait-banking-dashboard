"""Market Buzz: an in-class game about word of mouth before a share issuance.

How it works
  1. The presenter opens "Market Buzz game" in the sidebar and shows the QR code.
  2. Each classmate scans it. Their phone opens the app with ?play=1, which shows only the game form.
  3. Each player is randomly given one piece of "market talk" about a FICTIONAL bank that is about to
     issue new shares: either positive buzz or negative buzz.
  4. They write the price they would pay, whether they would buy, and their own comment.
  5. The presenter's screen shows the results live: did positive talk raise the price people would pay
     and the share of people who want to buy? Comments are scored with the same sentiment tool as the news.

Responses are kept in the app's memory (shared by every phone connected to the same app) and in
game_responses.csv, so nothing extra has to be set up. They reset if the app restarts.
"""
import io
import random
import threading
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

GAME_VIEW = "Market Buzz game"
GAME_FILE = Path(__file__).parent / "game_responses.csv"
COLUMNS = ["time", "player", "group", "buzz", "price", "buy", "comment", "comment_score"]

BANK = "Gulf Horizon Bank"  # fictional, so no rumours are spread about a real bank
OFFER_PRICE = 500  # fils per share in the new issue

BUZZ = {
    "positive": [
        "People at the diwaniya say Gulf Horizon Bank will report record profits and raise its dividend.",
        "Word on X (Twitter) is that a big Gulf investor wants to buy a large stake in Gulf Horizon Bank.",
        "Friends who work in banking say Gulf Horizon Bank's new digital app is winning lots of young customers.",
    ],
    "negative": [
        "People at the diwaniya say Gulf Horizon Bank is hiding a lot of bad loans.",
        "Word on X (Twitter) is that the Central Bank may fine Gulf Horizon Bank for breaking the rules.",
        "Friends who work in banking say Gulf Horizon Bank's managers are quietly selling their own shares.",
    ],
}


@st.cache_resource
def _store():
    """One shared list of responses for every visitor of this app (phones and the presenter's screen)."""
    rows = []
    if GAME_FILE.exists():
        try:
            rows = pd.read_csv(GAME_FILE).to_dict("records")
        except Exception:
            rows = []
    return {"lock": threading.Lock(), "rows": rows}


def _responses():
    store = _store()
    with store["lock"]:
        return pd.DataFrame(store["rows"], columns=COLUMNS)


def _add(row):
    store = _store()
    with store["lock"]:
        store["rows"].append(row)
        pd.DataFrame(store["rows"], columns=COLUMNS).to_csv(GAME_FILE, index=False)


def _reset():
    store = _store()
    with store["lock"]:
        store["rows"].clear()
        if GAME_FILE.exists():
            GAME_FILE.unlink()


def game_url():
    """The public address of this app with ?play=1 (what the QR code opens)."""
    base = ""
    try:
        base = st.context.url or ""
    except Exception:
        base = ""
    if not base:
        try:
            host = st.context.headers.get("host", "")
            base = f"https://{host}/" if host else ""
        except Exception:
            base = ""
    base = base.split("?")[0].replace("/~/+/", "/").replace("/~/+", "/")
    if not base.endswith("/"):
        base += "/"
    if base.startswith("http://") and "localhost" not in base:
        base = "https://" + base[len("http://"):]
    return base + "?play=1"


def _qr_png(text):
    import qrcode

    img = qrcode.make(text, box_size=10, border=2)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


# ---------------------------------------------------------------------
# Phone page (opened from the QR code)
# ---------------------------------------------------------------------
def render_phone(score_texts):
    st.markdown(
        "<style>[data-testid='stSidebar'], [data-testid='stSidebarCollapsedControl'] {display:none;}"
        ".block-container {max-width: 560px; padding: 1.2rem 1.2rem !important;}</style>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<div class='hero'><h1 style='font-size:1.5rem'>🎮 Market Buzz</h1>"
        "<p>Does what people say before a share issue change what you would pay?</p></div>",
        unsafe_allow_html=True,
    )
    if "buzz_group" not in st.session_state:
        st.session_state["buzz_group"] = random.choice(["positive", "negative"])
        st.session_state["buzz_text"] = random.choice(BUZZ[st.session_state["buzz_group"]])
    if st.session_state.get("buzz_done"):
        st.success("Thank you! Your answer is on the presenter's screen. Look up to see the class results.")
        return

    st.markdown(
        f"<div class='note-box'><b>{BANK}</b> (a fictional Kuwaiti bank) is about to sell new shares "
        f"at <b>{OFFER_PRICE} fils</b> per share.<br><br>Before the sale, you hear this:<br>"
        f"<i>“{st.session_state['buzz_text']}”</i></div>",
        unsafe_allow_html=True,
    )
    with st.form("buzz_form"):
        player = st.text_input("Your first name or a nickname (optional)", max_chars=20)
        price = st.number_input("What price would you pay per share? (fils)", min_value=100, max_value=1500, value=OFFER_PRICE, step=10)
        buy = st.radio(f"Would you buy shares at {OFFER_PRICE} fils?", ["Yes", "No"], horizontal=True)
        comment = st.text_input("What would you tell a friend about this bank? (one sentence)", max_chars=140)
        sent = st.form_submit_button("Send my answer", type="primary", width="stretch")
    if sent:
        score = 0.0
        if comment.strip():
            try:
                _, scores, _ = score_texts([comment.strip()], "VADER")
                score = float(scores[0])
            except Exception:
                score = 0.0
        _add(
            {
                "time": pd.Timestamp.now(tz="Asia/Kuwait").strftime("%H:%M:%S"),
                "player": player.strip() or "Anonymous",
                "group": st.session_state["buzz_group"],
                "buzz": st.session_state["buzz_text"],
                "price": float(price),
                "buy": buy == "Yes",
                "comment": comment.strip(),
                "comment_score": score,
            }
        )
        st.session_state["buzz_done"] = True
        st.rerun()


# ---------------------------------------------------------------------
# Presenter page (sidebar -> Market Buzz game)
# ---------------------------------------------------------------------
def render_host():
    st.header("Market Buzz: an in-class game on word of mouth")
    url = game_url()
    left, right = st.columns([1, 2])
    with left:
        st.image(_qr_png(url), caption="Scan with your phone camera", width=260)
        st.caption(url)
    with right:
        st.markdown(
            "<div class='note-box'><b>How to play.</b> Scan the code. Your phone gives you one piece of market talk "
            f"about <b>{BANK}</b>, a fictional bank selling new shares at <b>{OFFER_PRICE} fils</b>. Half the class hears "
            "<b>positive</b> talk and half hears <b>negative</b> talk, chosen at random. Then say what price you would pay, "
            "whether you would buy, and what you would tell a friend.<br><br>"
            "<b>The economics:</b> before a share issue, investors have little hard information, so word of mouth shapes the "
            "bank's reputation and the demand curve for its shares. If positive talk shifts demand to the right, the bank can "
            "sell more shares at a higher price. This is the same idea as the news sentiment section of the dashboard.</div>",
            unsafe_allow_html=True,
        )
        refresh, reset_col = st.columns(2)
        if refresh.button("🔄 Update results", width="stretch"):
            st.rerun()
        with reset_col.popover("Host: start a new round", width="stretch"):
            st.write("This deletes every answer so far.")
            if st.button("Yes, clear all answers", type="primary"):
                _reset()
                st.rerun()

    df = _responses()
    st.subheader(f"Live class results ({len(df)} answers)")
    if df.empty:
        st.info("No answers yet. Ask the class to scan the QR code, then press 'Update results'.")
        return

    df["buy"] = df["buy"].astype(str).str.lower().isin(["true", "1", "yes"])
    groups = df.groupby("group").agg(players=("price", "size"), avg_price=("price", "mean"), buy_share=("buy", "mean"), avg_comment=("comment_score", "mean"))
    groups = groups.reindex(["positive", "negative"])

    m = st.columns(4)
    pos, neg = groups.loc["positive"], groups.loc["negative"]
    m[0].metric("Avg price, positive talk", f"{pos.avg_price:,.0f} fils" if pd.notna(pos.avg_price) else "n/a")
    m[1].metric("Avg price, negative talk", f"{neg.avg_price:,.0f} fils" if pd.notna(neg.avg_price) else "n/a")
    m[2].metric("Would buy, positive talk", f"{pos.buy_share:.0%}" if pd.notna(pos.buy_share) else "n/a")
    m[3].metric("Would buy, negative talk", f"{neg.buy_share:.0%}" if pd.notna(neg.buy_share) else "n/a")

    c1, c2 = st.columns(2)
    colours = ["#168578", "#f47230"]
    with c1:
        fig = go.Figure(go.Bar(x=["Positive talk", "Negative talk"], y=groups["avg_price"].values, marker_color=colours, text=[f"{v:,.0f}" if pd.notna(v) else "" for v in groups["avg_price"].values], textposition="outside"))
        fig.add_hline(y=OFFER_PRICE, line_dash="dash", line_color="#A9B4C2", annotation_text=f"Offer price {OFFER_PRICE} fils")
        fig.update_layout(title="Average price the class would pay (fils)", height=340, margin=dict(t=50, b=20), showlegend=False)
        st.plotly_chart(fig, theme=None, key="g_price")
    with c2:
        fig = go.Figure(go.Bar(x=["Positive talk", "Negative talk"], y=(groups["buy_share"] * 100).values, marker_color=colours, text=[f"{v:.0%}" if pd.notna(v) else "" for v in groups["buy_share"].values], textposition="outside"))
        fig.update_layout(title="Share of the class that would buy (%)", height=340, margin=dict(t=50, b=20), yaxis_range=[0, 110], showlegend=False)
        st.plotly_chart(fig, theme=None, key="g_buy")

    # demand curve: how many players would buy at each price
    price_grid = list(range(300, 801, 25))
    fig = go.Figure()
    for name, colour in zip(["positive", "negative"], colours):
        prices = df.loc[df["group"] == name, "price"]
        if not prices.empty:
            fig.add_trace(go.Scatter(x=[(prices >= p).sum() for p in price_grid], y=price_grid, mode="lines+markers", name=f"{name.capitalize()} talk", line=dict(color=colour, shape="hv")))
    fig.update_layout(title="The class's demand curves: how many would buy at each price", xaxis_title="Number of players willing to pay at least this price", yaxis_title="Price (fils)", height=380, margin=dict(t=50, b=20), legend=dict(orientation="h", y=-0.25))
    st.plotly_chart(fig, theme=None, key="g_demand")

    gap = (pos.avg_price - neg.avg_price) if pd.notna(pos.avg_price) and pd.notna(neg.avg_price) else None
    first = (
        f"Players who heard good talk would pay <b>{gap:+,.0f} fils</b> more on average than those who heard bad talk."
        if gap is not None else "Results for both groups appear once each group has at least one answer."
    )
    bullets = [
        first,
        "A gap between the two demand curves means talk moved demand, even though the bank and the offer were exactly the same.",
        "That is why the dashboard tracks the news mood: what people say about a bank can move its share price before any hard numbers come out.",
    ]
    st.markdown(
        "<div class='note-box'><div class='note-title'>What this means</div><ul class='note-list'>"
        + "".join(f"<li>{b}</li>" for b in bullets) + "</ul></div>",
        unsafe_allow_html=True,
    )

    with st.expander("See every answer and the sentiment score of each comment"):
        show = df[["time", "player", "group", "price", "buy", "comment", "comment_score"]].iloc[::-1]
        # an HTML table in the page's own table style, so it matches the light and the dark look
        st.markdown("<div style='overflow-x:auto'>" + show.to_html(index=False, classes="news-table", border=0) + "</div>", unsafe_allow_html=True)
