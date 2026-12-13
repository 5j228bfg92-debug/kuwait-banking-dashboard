"""Presentation slides shown inside the same app (sidebar -> View -> Presentation slides).

Every number on the slides is read from the live data, so the slides always match the dashboard.
"""
import html
import json
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components
from qa import render_qa

LIVE_VIEW = "Live dashboard"
SLIDE_VIEW = "Presentation slides"
VIDEO_VIEW = "How-to video"
OVERVIEW_VIEW = "Overview of the slides"

OVERVIEW = [
    ("Title", "Our question: how healthy are Kuwait's banks, and what moves their share prices?"),
    ("How we built this website", "Claude helped write the code, APIs bring live data, GitHub stores the code, and Streamlit runs the site."),
    ("The Economics of Kuwait's Credit Market", "Demand, supply, price, risks and opportunities for bank loans in Kuwait."),
    ("Our idea and the market", "One live site on Kuwait's banks. 9 listed banks, a few big ones lead (an oligopoly), and the Central Bank sets the rules."),
    ("What is on our dashboard", "Prices and oil, the economy, the news mood, risk, and a class game."),
    ("What is an API?", "A way for one computer to get data from another automatically. Used in banking, stock, maps and payment apps, and in our site."),
    ("Our 4 data sources", "Yahoo Finance, FRED, the World Bank and NewsData.io."),
    ("How sentiment analysis works", "Why news text matters. VADER scores each headline from -1 (bad) to +1 (good), with finance words we added."),
    ("Finding 1: fewer bad loans", "Bad loans are much lower than after 2009, so the banks are safer."),
    ("Finding 2: banks do not simply follow oil", "Oil moved a lot, bank shares much less: local factors matter more."),
    ("Finding 3: the news mood, and your turn", "The mood of the news, plus a QR code to play the Market Buzz game."),
    ("How the dashboard supports market analysis", "Who decides what with it: Investors, bank managers, the Central Bank, families and businesses."),
    ("Limits", "Recent news only, late yearly data, unofficial share prices."),
    ("How we used AI", "AI helped with the code; the economics and the checking are ours."),
    ("Conclusion", "Banks look healthy, oil is not the main driver, and talk can move prices."),
]


def render_overview():
    st.header("Before the slides: what we will cover")
    st.markdown(
        "<div class='note-box'>A one-line, simple summary of each of our 15 slides. "
        "Next come the slides, then a short video of the website, then the Market Buzz game for the class.</div>",
        unsafe_allow_html=True,
    )
    rows = "".join(
        f"<tr><td style='width:42px;font-weight:700;color:#C5A46D'>{i}</td><td style='width:230px'><b>{html.escape(t)}</b></td><td>{html.escape(d)}</td></tr>"
        for i, (t, d) in enumerate(OVERVIEW, start=1)
    )
    st.markdown(f"<table class='slide-table'>{rows}</table>", unsafe_allow_html=True)

NPL = "Non-performing loans (% of total loans)"
SPREAD = "Interest rate spread: lending minus deposit (%)"


def _card(title, body_html):
    st.markdown(
        f"<div class='slide-card'><h2 class='slide-title'>{title}</h2>{body_html}</div>",
        unsafe_allow_html=True,
    )


def _bullets(items):
    return "<ul class='slide-list'>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def _notes(text):
    """Speaker notes are switched off: the slides show only what the audience should see."""
    return None


def _go_live():
    st.session_state["view"] = LIVE_VIEW


SLIDE_AUDIO = Path(__file__).parent / "media" / "slides"


def _audio_for(n):
    """Narration for slide n: English voice, and its length in seconds."""
    f = SLIDE_AUDIO / f"slide_{n:02d}.mp3"
    try:
        dur = json.loads((SLIDE_AUDIO / "durations.json").read_text()).get(str(n))
    except Exception:
        dur = None
    return (f, dur) if f.exists() and dur else (None, None)


def _go(n):
    st.session_state["slide"] = n


def _fullscreen_button():
    """Full-screen presentation mode: hides the sidebar and header and enlarges the slide; Esc or the button exits."""
    components.html(
        """
<style>
  body {margin: 0; font-family: "Source Sans Pro", Arial, sans-serif;}
  button {width: 100%; padding: 9px 12px; border-radius: 10px; border: 1px solid #C5A46D; cursor: pointer; font-weight: 700; font-size: 0.95rem;
          background: linear-gradient(180deg, #D6BC8A, #C5A46D); color: #0B192C;}
  button:hover {background: #B08F57;}
</style>
<button id="fs">⛶ Full-screen presentation</button>
<script>
const doc = window.parent.document;
let st = doc.getElementById("present-css");
if (!st) { st = doc.createElement("style"); st.id = "present-css"; doc.head.appendChild(st); }
st.textContent = `
    body.present [data-testid="stSidebar"], body.present [data-testid="stHeader"], body.present .hero, body.present .ticker,
    body.present .live-bar, body.present [data-testid="stSidebarCollapsedControl"], body.present .footer {display: none !important;}
    body.present .block-container [data-testid="stElementContainer"]:has(.hero, .ticker, .live-bar, .footer),
    body.present .block-container [data-testid="stElementContainer"]:has(style):not(:has(.slide-card, .note-box, .slide-title-page, table, img, iframe)) {display: none !important;}
    body.present [data-testid="stMain"] {padding-top: 0 !important;}
    body.present .block-container {max-width: 100% !important; padding: 0.7rem 2.5rem 0.5rem 2.5rem !important; margin-top: 0 !important; border-radius: 0 !important; min-height: 100vh;}
    body.present .block-container [data-testid="stVerticalBlock"] {gap: 0.7rem !important;}
    body.present .slide-card {padding: 22px 44px !important; margin-bottom: 0 !important;}
    body.present .slide-card:has(> h2:only-child) {padding: 10px 36px !important;}
    body.present .slide-card:has(> h2:only-child) h2 {margin: 0 !important; padding-bottom: 6px !important;}
    body.present .slide-card, body.present .slide-card li, body.present .slide-card p, body.present .slide-card td,
    body.present .slide-table td, body.present .slide-table th {font-size: clamp(1.05rem, 2.4vh, 1.6rem) !important; line-height: 1.5 !important;}
    body.present .note-box, body.present .note-box li {font-size: clamp(1rem, 2.2vh, 1.45rem) !important;}
    body.present .flow-step {font-size: clamp(1rem, 2.2vh, 1.4rem) !important;}
    body.present .slide-card h2 {font-size: clamp(1.8rem, 4.2vh, 2.8rem) !important;}
    body.present .slide-title-page {min-height: 86vh; display: flex; flex-direction: column; justify-content: center;}
    body.present .slide-title-page .big {font-size: 3.6rem !important;}
    body.present .slide-title-page .sub {font-size: 1.9rem !important;}`;
const btn = document.getElementById("fs");
function label() { btn.textContent = doc.body.classList.contains("present") ? "✕ Exit full screen" : "⛶ Full-screen presentation"; }
label();
btn.onclick = async () => {
  if (doc.body.classList.contains("present")) {
    doc.body.classList.remove("present");
    if (doc.fullscreenElement) { try { await doc.exitFullscreen(); } catch (e) {} }
  } else {
    doc.body.classList.add("present");
    try { await doc.documentElement.requestFullscreen(); } catch (e) {}
  }
  label();
};
if (!window.parent.__fsHooked) {
  window.parent.__fsHooked = true;
  doc.addEventListener("fullscreenchange", () => { if (!doc.fullscreenElement) doc.body.classList.remove("present"); });
}
</script>
""",
        height=46,
    )


def render_slides(ctx):
    prices, oil, macro = ctx["prices"], ctx["oil"], ctx["macro"]
    selected, news, method = ctx["selected"], ctx["news"], ctx["method"]
    pct_change, oil_correlation = ctx["pct_change"], ctx["oil_correlation"]
    oil_source, qr = ctx["oil_source"], ctx.get("qr")
    first = selected[0]

    # ---------- numbers used on the slides (all live) ----------
    bank_move = pct_change(prices[first])
    oil_move = pct_change(oil) if oil is not None and not oil.empty else None
    corr = oil_correlation(prices[first].dropna(), oil) if oil_move is not None else None
    vols = (prices[selected].pct_change().rolling(30).std() * (252 ** 0.5) * 100).dropna(how="all")
    last_vol = vols.iloc[-1].dropna().sort_values() if not vols.empty else pd.Series(dtype=float)
    npl = macro.get(NPL, pd.Series(dtype=float))
    n_news = 0 if news.empty else len(news)
    mean_score = news["score"].mean() if n_news else 0.0
    counts = news["label"].value_counts() if n_news else pd.Series(dtype=int)

    total = 15
    st.session_state.setdefault("slide", 1)
    st.session_state.setdefault("autoplay", True)
    n = st.session_state["slide"]
    auto = st.session_state["autoplay"]
    # slide 2 is "How we built this website", slide 3 the credit-market economics table; the rest follow
    k = n if n == 1 else (0 if n == 2 else (-1 if n == 3 else n - 2))

    # ---------- controls ----------
    c1, c2, c3, c4 = st.columns([1, 3, 1.4, 1])
    c1.button("◀ Previous", disabled=n <= 1, key="prev_top", on_click=_go, args=(n - 1,))
    c2.progress(n / total, text=f"Slide {n} of {total}")
    if auto:
        c3.button("⏸ Stop auto-play", key="auto_btn", on_click=lambda: st.session_state.update(autoplay=False))
    else:
        c3.button("▶ Auto-play with voice", key="auto_btn", on_click=lambda: st.session_state.update(autoplay=True))
    c4.button("Next ▶", disabled=n >= total, key="next_top", on_click=_go, args=(n + 1,))
    _fullscreen_button()
    from tour import start_button
    start_button("🎤 Let the AI presenter present the slides (explains each one, then asks for questions)", key="guide_present", mode="present")

    # ---------- slides (short and simple: one idea per slide) ----------
    if k == 1:
        import base64
        logo = '<img src="data:image/svg+xml;base64,' + base64.b64encode((Path(__file__).parent / "media" / "logo.svg").read_bytes()).decode() + '" width="120" height="120" alt="logo" style="display:inline-block">'
        st.markdown(
            f"""
            <div class='slide-title-page'>
              <div style='margin-bottom:14px'>{logo}</div>
              <div class='big'>Kuwait Banking Monitor</div>
              <div class='sub'>How healthy are Kuwait's banks, and what moves their share prices?</div>
              <div class='who'>Sara Alkanderi &amp; Dana Almusallam<br>MBA 551 Managerial Economics</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    elif k == 0:
        st.markdown("<div class='slide-card'><h2 class='slide-title'>How we built this website</h2></div>", unsafe_allow_html=True)
        step = "flex:1;font-size:1rem;background:#FFFFFF;border:1px solid #E3E6EB;border-top:4px solid {c};border-radius:12px;padding:14px 12px;text-align:center;min-width:150px"
        arrow = "<div style='align-self:center;font-size:1.8rem;color:#C5A46D;padding:0 6px'>➜</div>"
        flow = (
            "<div style='display:flex;gap:4px;align-items:stretch;flex-wrap:wrap;margin:6px 0 14px 0'>"
            f"<div class='flow-step' style='{step.format(c='#0B192C')}'><div style='margin-bottom:4px'><svg width='38' height='38' viewBox='0 0 24 24' fill='none' stroke='#C5A46D' stroke-width='1.7' stroke-linecap='round' stroke-linejoin='round'><rect x='4' y='7' width='16' height='12' rx='3'/><circle cx='9' cy='13' r='1.3'/><circle cx='15' cy='13' r='1.3'/><path d='M12 7V4M10 4h4'/></svg></div><b>1. Claude (AI)</b><br>We described what we wanted; Claude helped write and fix the Python code.</div>{arrow}"
            f"<div class='flow-step' style='{step.format(c='#0B192C')}'><div style='margin-bottom:4px'><svg width='38' height='38' viewBox='0 0 24 24' fill='none' stroke='#C5A46D' stroke-width='1.7' stroke-linecap='round' stroke-linejoin='round'><circle cx='12' cy='12' r='9'/><path d='M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18'/></svg></div><b>2. Live data (APIs)</b><br>The code asks World Bank, FRED, Yahoo Finance and NewsData.io for fresh data.</div>{arrow}"
            f"<div class='flow-step' style='{step.format(c='#0B192C')}'><div style='margin-bottom:4px'><svg width='38' height='38' viewBox='0 0 24 24' fill='none' stroke='#C5A46D' stroke-width='1.7' stroke-linecap='round' stroke-linejoin='round'><path d='M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z'/></svg></div><b>3. GitHub</b><br>All the code is saved online in our GitHub repository.</div>{arrow}"
            f"<div class='flow-step' style='{step.format(c='#0B192C')}'><div style='margin-bottom:4px'><svg width='38' height='38' viewBox='0 0 24 24' fill='none' stroke='#C5A46D' stroke-width='1.7' stroke-linecap='round' stroke-linejoin='round'><path d='M7 18a4 4 0 0 1-.5-8A6 6 0 0 1 18 9a4 4 0 0 1 0 9z'/><path d='M12 16v-5M9.5 13.5 12 11l2.5 2.5'/></svg></div><b>4. Streamlit</b><br>Streamlit Cloud reads the code from GitHub and runs the website for free.</div>"
            "</div>"
        )
        st.markdown(flow, unsafe_allow_html=True)
        st.markdown("<div class='note-box'>Every time someone opens the site, it downloads the latest data, so the numbers <b>update every day</b>. "
                    "When we change the code on GitHub, the website <b>updates by itself</b>.</div>", unsafe_allow_html=True)

    elif k == -1:
        rows = [
            ("Demand", "Driven by household borrowing, business investment and government-linked projects. Demand for credit rises when oil revenue and economic activity are strong."),
            ("Supply", "Banks' ability to lend depends on deposits, capital and liquidity, and on CBK rules."),
            ("Price", "The price of credit follows interest rates, which in Kuwait are closely tied to global rates, especially US rates."),
            ("Risks", "Oil price swings, interest rate changes, loan quality and regional geopolitical events."),
            ("Opportunities", "Diversification plans, digital banking and growing financing needs."),
        ]
        table = "<table class='slide-table'><tr><th>Aspect</th><th>Explanation</th></tr>" + "".join(
            f"<tr><td style='width:190px'><b>{a}</b></td><td>{e}</td></tr>" for a, e in rows) + "</table>"
        _card("The Economics of Kuwait's Credit Market: Demand, Supply and Price", table)

    elif k == 2:
        _card("Our idea and the market", _bullets([
            "<b>Our idea:</b> one live website that shows how healthy Kuwait's banks are and what moves their share prices.",
            "<b>9 banks</b> listed on Boursa Kuwait. NBK and KFH are the biggest.",
            "A few big banks lead: an <b>oligopoly</b>. New banks find it hard to enter.",
            "The <b>Central Bank</b> sets the rules, and oil money flows into the banks as deposits.",
        ]))

    elif k == 3:
        _card("What is on our dashboard", _bullets([
            "<b>Prices and oil:</b> do bank shares follow oil?",
            "<b>The economy:</b> growth, interest rates, bad loans.",
            "<b>The news:</b> is the mood positive or negative?",
            "<b>Risk:</b> which bank's share price swings the most?",
            "<b>A class game:</b> does talk change what people pay?",
        ]))

    elif k == 4:
        _card("What is an API?", _bullets([
            "An API lets one computer <b>ask another for data</b> automatically.",
            "Our website asks for data <b>automatically</b>, so the numbers <b>update every day</b>.",
            "<b>Where APIs are used:</b> banking and stock apps (live balances and prices), weather and maps, online payments, travel booking.",
            "<b>Our 4 APIs:</b> Yahoo Finance, FRED, World Bank and NewsData.io.",
        ]) + "<p class='code'>Example: api.worldbank.org/v2/country/KWT/indicator/FB.AST.NPER.ZS</p>")

    elif k == 5:
        _card("Our 4 data sources",
            "<table class='slide-table'><tr><th>Source</th><th>What we get</th></tr>"
            "<tr><td>Yahoo Finance</td><td>Bank share prices and the Brent oil price</td></tr>"
            "<tr><td>FRED (US Federal Reserve)</td><td>US interest rate (and a backup oil price)</td></tr>"
            "<tr><td>World Bank</td><td>Kuwait's economy and banks</td></tr>"
            "<tr><td>NewsData.io</td><td>News headlines (text)</td></tr></table>")

    elif k == 6:
        _card("How sentiment analysis works (the news mood)", _bullets([
            f"<b>Text analysed:</b> news headlines about Kuwait's banks and economy ({n_news} headlines now).",
            "<b>Why text matters:</b> the news shows the market's mood <b>before</b> hard numbers like profits come out.",
            "A tool called <b>VADER</b> gives each headline a score from <b>-1 (bad)</b> to <b>+1 (good)</b>.",
            "We added finance words, like <b>'penalties' = bad</b> and <b>'profit' = good</b>.",
            "Score <b>+0.05 or more = positive</b>, <b>-0.05 or less = negative</b>, anything in between = neutral.",
            "It is quick and free, but it can miss meaning. <b>FinBERT</b>, an AI trained on finance text, is stronger but too heavy for the free server.",
        ]))
        if n_news:
            ex = news.dropna(subset=["title"]).head(4)
            rows = "".join(
                f"<tr><td>{html.escape(str(r['title']))}</td><td style='text-align:right;font-weight:700'>{r['score']:+.2f}</td>"
                f"<td><span class='pill pill-{html.escape(str(r['label']))}'>{html.escape(str(r['label']))}</span></td></tr>"
                for _, r in ex.iterrows()
            )
            st.markdown("<table class='slide-table'><tr><th>Live example: headline</th><th>Score</th><th>Label</th></tr>" + rows + "</table>",
                        unsafe_allow_html=True)

    elif k == 7:
        _card("Finding 1: fewer bad loans", "")
        if not npl.empty:
            fig = go.Figure(go.Scatter(x=npl.index, y=npl.values, mode="lines+markers"))
            fig.update_layout(title="Bad loans (% of all loans), Kuwait. Source: World Bank", height=320, margin=dict(t=50, b=20))
            st.plotly_chart(fig, theme=None, key="s7")
            st.markdown(f"<div class='note-box'>Bad loans peaked at <b>{float(npl.max()):.1f}%</b> in {int(npl.idxmax())}. "
                        f"Now they are only <b>{npl.iloc[-1]:.1f}%</b>. Kuwait's banks are safer than before.</div>", unsafe_allow_html=True)

    elif k == 8:
        _card("Finding 2: banks do not simply follow oil", "")
        fig = go.Figure()
        for b in selected:
            s_ = prices[b].dropna()
            fig.add_trace(go.Scatter(x=s_.index, y=s_ / s_.iloc[0] * 100, name=b))
        if oil is not None and not oil.empty:
            o = oil.dropna()
            fig.add_trace(go.Scatter(x=o.index, y=o / o.iloc[0] * 100, name="Brent oil", line=dict(dash="dash", color="#4A5560")))
        fig.update_layout(title=f"Start = 100. Sources: Yahoo Finance, {oil_source}", height=340, margin=dict(t=50, b=20), legend=dict(orientation="h", y=-0.2))
        st.plotly_chart(fig, theme=None, key="s8")
        if oil_move is not None and bank_move is not None:
            link = "weak" if corr is None or abs(corr) < 0.3 else "strong"
            st.markdown(f"<div class='note-box'>Oil moved <b>{oil_move:+.0f}%</b>, but {html.escape(first)} moved only <b>{bank_move:+.0f}%</b>. "
                        f"The link is <b>{link}</b>: local factors matter more.</div>", unsafe_allow_html=True)

    elif k == 9:
        _card("Finding 3: the news mood, and your turn", "")
        left, right = st.columns([3, 2])
        with left:
            if n_news:
                fig = go.Figure(go.Bar(x=["Positive", "Neutral", "Negative"], y=[counts.get("positive", 0), counts.get("neutral", 0), counts.get("negative", 0)], marker_color=["#168578", "#5B6670", "#B42335"]))
                fig.update_layout(title=f"News headlines by mood. Source: NewsData.io", height=300, margin=dict(t=50, b=20))
                st.plotly_chart(fig, theme=None, key="s9")
                mood = "positive" if mean_score > 0.1 else "negative" if mean_score < -0.1 else "mixed"
                st.markdown(f"<div class='note-box'>The news mood is <b>{mood}</b> ({mean_score:+.2f}). "
                            "Talk about a bank can move its share price before any hard numbers come out.</div>", unsafe_allow_html=True)
        with right:
            if qr:
                st.image(qr, width=230)
            st.markdown("<div class='note-box'><b>Your turn: scan to play Market Buzz.</b><br>"
                        "You hear one rumour about a bank selling new shares. Would you buy? "
                        "Let's see if talk changes what the class pays.</div>", unsafe_allow_html=True)

    elif k == 10:
        vol_line = ""
        if not last_vol.empty:
            vol_line = f" Today {html.escape(last_vol.index[0])} is the calmest ({last_vol.iloc[0]:.0f}%)."
        _card("How the dashboard supports market analysis",
            "<table class='slide-table'><tr><th>Who</th><th>Decision</th></tr>"
            f"<tr><td>Investor</td><td>Which bank to buy, and how risky it is.{vol_line}</td></tr>"
            "<tr><td>Bank manager or Central Bank</td><td>Are bad loans or rates becoming a problem?</td></tr>"
            "<tr><td>Family or business borrowing money</td><td>Borrow now, or wait for rates to change?</td></tr></table>")

    elif k == 11:
        _card("Limits", _bullets([
            f"The free news plan gives only recent headlines ({n_news} now).",
            "World Bank data is yearly and late. Some series stop in 2019.",
            "Yahoo share prices are free but not an official feed.",
        ]))

    elif k == 12:
        _card("How we used AI", _bullets([
            "AI helped us <b>write and fix the code</b> and design the pages.",
            "<b>We</b> chose the market, the data and the indicators, and checked every chart.",
            "<b>We</b> wrote the economic meaning of each result.",
        ]))

    else:
        _card("Conclusion", _bullets([
            "Kuwait's banks look <b>healthy</b>: bad loans are low.",
            "Bank shares did <b>not</b> simply follow oil.",
            "The news mood is worth watching: <b>talk can move prices</b>.",
        ]) + "<p class='thanks'>Thank you! Questions?</p>")
        from tour import start_button
        start_button("▶ Start the live AI tour of the website")
        render_qa()

    # ---------- auto-play: speak this slide in English, then go to the next one ----------
    # The audio plays in the page; a tiny script presses "Next" when it ends, so nothing waits on the server.
    if auto:
        audio, dur = _audio_for(n)
        if audio is not None:
            st.audio(str(audio), format="audio/mpeg", autoplay=True)
            components.html(
                f"""<script>
                // slide {n}
                const doc = window.parent.document;
                function nextBtn() {{ return [...doc.querySelectorAll('button')].find(b => b.innerText.trim() === 'Next ▶'); }}
                function hook(tries) {{
                  const players = doc.querySelectorAll('audio');
                  const a = players[players.length - 1];
                  if (!a) {{ if (tries < 40) setTimeout(() => hook(tries + 1), 250); return; }}
                  if (a.dataset.hooked === '{n}') return;
                  a.dataset.hooked = '{n}';
                  a.addEventListener('ended', () => setTimeout(() => {{ const b = nextBtn(); if (b && !b.disabled) b.click(); }}, 900));
                  a.play().catch(() => {{}});
                }}
                hook(0);
                </script>""",
                height=0,
            )
