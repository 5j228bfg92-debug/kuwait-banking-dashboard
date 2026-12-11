"""Presentation slides shown inside the same app (sidebar -> View -> Presentation slides).

Every number on the slides is read from the live data, so the slides always match the dashboard.
"""
import html

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

LIVE_VIEW = "📊 Live dashboard"
SLIDE_VIEW = "🎤 Presentation slides"
VIDEO_VIEW = "🎬 How-to video"
OVERVIEW_VIEW = "📝 Overview of the slides"

OVERVIEW = [
    ("Title", "Who we are and our question: how are Kuwaiti banks doing, and what moves their share prices?"),
    ("The market", "Kuwait's nine listed banks form an oligopoly: a few big banks, high barriers to entry, and a strong role for the Central Bank and the oil-funded state."),
    ("Where to find the evidence", "A map of the dashboard: prices and oil, economic indicators, news sentiment, headlines, volatility, and the class game."),
    ("What is an API?", "An API lets our website ask other computers for data automatically, so the numbers update by themselves."),
    ("Our data sources", "Four sources: Yahoo Finance for share prices, FRED for oil and US rates, the World Bank for Kuwait's economy, and NewsData.io for news text."),
    ("Sentiment analysis", "How we turn headlines into a score from -1 (negative) to +1 (positive) with VADER, plus the finance words we added."),
    ("Finding 1: loan quality", "Bad loans fell from a peak after 2009 to a low level today, so the banks are safer than before."),
    ("Finding 2: banks and oil", "Bank shares did not move closely with oil in this period, so local factors mattered more."),
    ("Finding 3: the news mood", "The news mood is mixed, mainly because of interest rate changes in the Gulf."),
    ("Who can use this", "Investors, bank managers, regulators and borrowers, and the decision each one can make with the dashboard."),
    ("Limitations", "What our data cannot show yet, and what we would add with more time."),
    ("How we used AI", "AI helped us write and fix the code; the economic thinking and the checking of the data are ours."),
    ("Conclusion", "Kuwaiti banks look healthy, oil was not the main driver lately, and news mood is worth watching."),
]


def render_overview():
    st.header("Before the slides: what we will cover")
    st.markdown(
        "<div class='note-box'>A one-line, plain-English summary of each of our 13 slides. "
        "Next come the slides, then a short video of the website, then the Market Buzz game for the class.</div>",
        unsafe_allow_html=True,
    )
    rows = "".join(
        f"<tr><td style='width:42px;font-weight:700;color:#1D8A8A'>{i}</td><td style='width:230px'><b>{html.escape(t)}</b></td><td>{html.escape(d)}</td></tr>"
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


def render_slides(ctx):
    prices, oil, macro = ctx["prices"], ctx["oil"], ctx["macro"]
    selected, news, method = ctx["selected"], ctx["news"], ctx["method"]
    pct_change, oil_correlation = ctx["pct_change"], ctx["oil_correlation"]
    correlation_sentence, oil_source = ctx["correlation_sentence"], ctx["oil_source"]
    first = selected[0]

    # ---------- numbers used on the slides ----------
    bank_move = pct_change(prices[first])
    oil_move = pct_change(oil) if oil is not None and not oil.empty else None
    corr = oil_correlation(prices[first].dropna(), oil) if oil_move is not None else None
    vols = (prices[selected].pct_change().rolling(30).std() * (252 ** 0.5) * 100).dropna(how="all")
    last_vol = vols.iloc[-1].dropna().sort_values() if not vols.empty else pd.Series(dtype=float)
    npl = macro.get(NPL, pd.Series(dtype=float))
    spread = macro.get(SPREAD, pd.Series(dtype=float))
    n_news = 0 if news.empty else len(news)
    if n_news:
        mean_score = news["score"].mean()
        counts = news["label"].value_counts()
    latest_price = prices[first].dropna().iloc[-1]

    total = 13
    if "slide" not in st.session_state:
        st.session_state["slide"] = 1
    n = st.session_state["slide"]

    # ---------- navigation ----------
    c1, c2, c3 = st.columns([1, 4, 1])
    with c1:
        if st.button("◀ Previous", disabled=n <= 1, key="prev_top"):
            st.session_state["slide"] = n - 1
            st.rerun()
    with c2:
        st.progress(n / total, text=f"Slide {n} of {total}")
    with c3:
        if st.button("Next ▶", disabled=n >= total, key="next_top"):
            st.session_state["slide"] = n + 1
            st.rerun()

    # ---------- slides ----------
    if n == 1:
        st.markdown(
            """
            <div class='slide-title-page'>
              <div class='big'>🏦 Kuwaiti Banking Sector Dashboard</div>
              <div class='sub'>How are Kuwaiti banks doing, and what moves their share prices?</div>
              <div class='who'>Sara Alkanderi &amp; Dana Almusallam<br>MBA 551 Managerial Economics</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        _notes("Introduce yourselves, the course and the project in one sentence. Say the whole presentation uses the live website you are about to show.")

    elif n == 2:
        _card(
            "The market and our question",
            _bullets([
                "<b>Market:</b> Kuwait's banking sector: nine banks listed on Boursa Kuwait (NBK, KFH, Boubyan, Gulf Bank, CBK, ABK, Burgan, KIB and Warba), both conventional (such as NBK) and Islamic (such as KFH and Boubyan).",
                "<b>Market structure:</b> a concentrated oligopoly. The two largest banks, NBK and KFH, hold most of the sector's assets, so a few firms set the tone for prices, rates and lending.",
                "<b>High barriers to entry:</b> a banking licence from the Central Bank of Kuwait (CBK), large capital requirements and limits on foreign banks keep new competitors out.",
                "<b>Regulation and the state:</b> the CBK sets the discount rate and lending rules, and the government and state-owned companies are major depositors, so oil revenue flows into the banks as deposits.",
                "Kuwait's economy depends heavily on oil, and banks lend to businesses and households, so their health reflects the whole economy.",
                "<b>Our question:</b> Is the Kuwaiti banking sector healthy, and what drives bank share prices: oil, interest rates, loan quality or the news?",
            ]),
        )
        _notes("State the question clearly: this is what the dashboard helps answer. Mention banks are a good lens on the economy because they sit between savers and borrowers.")

    elif n == 3:
        _card(
            "Where to find the evidence in our dashboard",
            _bullets([
                "<b>1. Share prices and oil:</b> do banks move with oil?",
                "<b>2. World Bank and FRED indicators:</b> growth, inflation, credit, interest spread, bad loans, bank capital and broad money (supply side), and Kuwait's lending rate vs the US policy rate.",
                "<b>3. News sentiment vs price:</b> is the mood of the news turning?",
                "<b>4. Headlines table:</b> the exact text that was scored, with a link to each article.",
                "<b>5. Volatility:</b> which bank the market treats as riskier.",
                "<b>6. Market Buzz game:</b> the class scans a QR code and we test live whether word of mouth before a share issue changes demand.",
            ]),
        )
        st.button("Open the live dashboard for the demo ▶", on_click=_go_live, key="go_live")
        _notes("Do the live demo here: click the button, scroll through the five sections in 2 minutes, then come back with View -> Presentation slides. Every chart has a 'What this means' box and a source label.")

    elif n == 4:
        _card(
            "What is an API?",
            _bullets([
                "An <b>API</b> (application programming interface) is a way for one program to ask another program for data, like a waiter taking your order to the kitchen.",
                "Our dashboard sends a <b>request</b> (a web address) and gets back <b>structured data</b> (a list of numbers or articles) instead of a web page.",
                "No copy and paste: when the source updates, our dashboard updates.",
            ])
            + "<p class='code'>Example request (World Bank, bad loans in Kuwait):<br>"
            "api.worldbank.org/v2/country/KWT/indicator/FB.AST.NPER.ZS?format=json</p>",
        )
        _notes("Keep it simple. Some APIs need a key, which is like a password that identifies you. Ours is stored in the website's secret settings, not on the page.")

    elif n == 5:
        example_npl = f"{npl.iloc[-1]:.2f}% of loans in {npl.index[-1]}" if not npl.empty else "n/a"
        _card(
            "Data we obtained through APIs",
            "<table class='slide-table'><tr><th>Source</th><th>What we take</th><th>Example from our dashboard now</th></tr>"
            f"<tr><td>Yahoo Finance (yfinance library)</td><td>Daily bank share prices</td><td>{html.escape(first)} last price: {latest_price:,.1f} fils</td></tr>"
            f"<tr><td>FRED API (St. Louis Fed)</td><td>Daily Brent crude oil price and the US federal funds rate</td><td>Brent oil source in use now: {html.escape(oil_source)}</td></tr>"
            f"<tr><td>World Bank API</td><td>Yearly indicators for Kuwait, including capital and broad money</td><td>Non-performing loans: {example_npl}</td></tr>"
            f"<tr><td>NewsData.io API</td><td>Recent news headlines (text)</td><td>{n_news} relevant headlines saved</td></tr></table>",
        )
        _notes("Say clearly that three different databases are used and one of them (NewsData.io) is textual. Mention the Yahoo data comes through a free library, and the news needs a key.")

    elif n == 6:
        rows = ""
        if n_news:
            sample = pd.concat([news.sort_values("score").head(1), news.sort_values("score").tail(1)]).drop_duplicates("title")
            for _, r in sample.iterrows():
                rows += f"<tr><td>{html.escape(str(r['title']))}</td><td>{r['score']:+.2f}</td><td>{r['label']}</td></tr>"
        _card(
            "How sentiment analysis works",
            _bullets([
                f"<b>Text analysed:</b> the headlines of news articles about Kuwait's banks and the Gulf economy ({n_news} headlines).",
                f"<b>Tool used here:</b> {method}. It has a dictionary where words carry scores (for example 'growth' is positive, 'fall' is negative) and combines them into one score from -1 (very negative) to +1 (very positive).",
                "A score of +0.05 or more is labelled positive, -0.05 or less negative, anything between is neutral.",
                "<b>Our fix for finance:</b> VADER's general word list can misread finance headlines (it scored 'CBK warns banks of penalties' as positive), so we added finance words such as 'warns', 'penalties', 'default' and 'profit' with their own scores.",
                "<b>Limits:</b> a word list cannot read context, so it still misses some meaning. <b>Stronger option:</b> FinBERT, an AI model trained on financial text. It runs on a laptop, but is too heavy for the free website.",
            ])
            + ("<table class='slide-table'><tr><th>Headline</th><th>Score</th><th>Label</th></tr>" + rows + "</table>" if rows else ""),
        )
        _notes("Walk through one example row. Be honest: scoring headlines only is a simple approach, and a word list can miss context (sarcasm, negation).")

    elif n == 7:
        _card("Finding 1: loan quality is much better than it used to be", "")
        if not npl.empty:
            peak_year, peak = int(npl.idxmax()), float(npl.max())
            fig = go.Figure(go.Scatter(x=npl.index, y=npl.values, mode="lines+markers"))
            fig.update_layout(title="Non-performing loans (% of total loans), Kuwait. Source: World Bank", height=330, margin=dict(t=50, b=20))
            st.plotly_chart(fig, theme=None, key="s7")
            st.markdown(
                "<div class='note-box'><b>What is happening:</b> bad loans peaked at "
                f"{peak:.1f}% of all loans in {peak_year} and are {npl.iloc[-1]:.2f}% in {npl.index[-1]}. "
                "Banks have cleaned up their loan books, so a shock to borrowers is less likely to threaten the banks.</div>",
                unsafe_allow_html=True,
            )
        _notes("This is dashboard section 2. Explain NPL in one sentence: loans that borrowers are not repaying. A falling ratio means lower credit risk.")

    elif n == 8:
        _card("Finding 2: do bank shares follow oil?", "")
        fig = go.Figure()
        for b in selected:
            s = prices[b].dropna()
            fig.add_trace(go.Scatter(x=s.index, y=s / s.iloc[0] * 100, name=b))
        if oil is not None and not oil.empty:
            o = oil.dropna()
            fig.add_trace(go.Scatter(x=o.index, y=o / o.iloc[0] * 100, name="Brent oil", line=dict(dash="dash", color="#4A5560")))
        fig.update_layout(title=f"Share prices and Brent oil, start of period = 100. Sources: Yahoo Finance, {oil_source}", height=360, margin=dict(t=50, b=20), legend=dict(orientation="h", y=-0.2))
        st.plotly_chart(fig, theme=None, key="s8")
        if corr is None:
            txt = "there is not enough overlapping data to measure the link."
        elif abs(corr) < 0.2:
            txt = f"the weekly correlation is {corr:.2f}, which is weak. Bank shares were driven more by domestic factors than by oil."
        elif corr > 0:
            txt = f"the weekly correlation is {corr:.2f}: banks tended to rise when oil rose."
        else:
            txt = f"the weekly correlation is {corr:.2f}: banks tended to move against oil in this period."
        move = f"{first} moved {bank_move:+.1f}%" + (f" while Brent moved {oil_move:+.1f}%" if oil_move is not None else "")
        all_banks = correlation_sentence(prices, selected, oil) if oil is not None and not oil.empty and len(selected) > 1 else ""
        st.markdown(f"<div class='note-box'><b>What is happening:</b> {html.escape(move)}; {html.escape(txt)} {html.escape(all_banks)}</div>", unsafe_allow_html=True)
        _notes("Oil is far more volatile than the banks. Correlation near zero does not mean oil is irrelevant: oil affects government spending and deposits, but over this period other factors dominated.")

    elif n == 9:
        _card("Finding 3: what the news mood tells us", "")
        if n_news:
            fig = go.Figure(go.Bar(x=["Positive", "Neutral", "Negative"], y=[counts.get("positive", 0), counts.get("neutral", 0), counts.get("negative", 0)], marker_color=["#0B7A3E", "#5B6670", "#B42335"]))
            fig.update_layout(title=f"Headlines by sentiment ({method}). Source: NewsData.io", height=300, margin=dict(t=50, b=20))
            fig.update_yaxes(dtick=1)
            st.plotly_chart(fig, theme=None, key="s9")
            spread_txt = f" The gap between lending and deposit rates (the banks' margin) is {spread.iloc[-1]:.2f} points in {spread.index[-1]}." if not spread.empty else ""
            st.markdown(
                f"<div class='note-box'><b>What is happening:</b> across {n_news} headlines the average score is {mean_score:+.2f}, so the mood is mixed. "
                "Recent news is about Gulf central banks raising interest rates. Higher rates usually widen what banks earn on loans, "
                f"but also make borrowing harder, which is why the mood is not clearly positive.{html.escape(spread_txt)}</div>",
                unsafe_allow_html=True,
            )
        else:
            st.info("No headlines loaded yet. Add the NewsData.io key and press Refresh all data.")
        _notes("Be honest about the sample size: with the free plan we have only a few days of headlines, so we treat this as an early signal, not proof.")

    elif n == 10:
        if not last_vol.empty:
            low, high = last_vol.index[0], last_vol.index[-1]
            vol_line = f"Today {html.escape(low)} has the lowest 30-day volatility ({last_vol.iloc[0]:.1f}%) and {html.escape(high)} the highest ({last_vol.iloc[-1]:.1f}%)."
        else:
            vol_line = ""
        _card(
            "Who can use these findings, and for which decision?",
            "<table class='slide-table'><tr><th>User</th><th>Finding they use</th><th>Decision it informs</th></tr>"
            f"<tr><td>Investor / portfolio manager</td><td>Volatility and weak link to oil. {vol_line}</td><td>Which bank to hold, and whether to hedge against oil price falls</td></tr>"
            "<tr><td>Bank risk manager or regulator (such as the central bank)</td><td>Bad-loan ratio and interest spread</td><td>How much capital to hold and whether credit conditions need tightening</td></tr>"
            "<tr><td>Business owner or household borrower</td><td>Rate-hike news and the interest spread</td><td>Whether to borrow now at a fixed rate or wait</td></tr></table>",
        )
        _notes("Pick one user and tell the story of one decision, for example an investor choosing between two banks with different volatility.")

    elif n == 11:
        _card(
            "Limitations and next steps",
            _bullets([
                f"<b>Small news sample:</b> the free news plan returns recent articles only ({n_news} relevant headlines now). The history grows each time the app runs.",
                "<b>Simple sentiment:</b> a word-list tool on headlines. FinBERT would be more accurate for finance.",
                "<b>Data quality:</b> World Bank bank-credit data breaks after 2019 (a change in measurement), so we show it only up to 2019. That means we cannot yet answer one question from our plan: whether recent growth is turning into more lending. World Bank data is yearly and arrives with a delay.",
                "<b>Unofficial share prices:</b> Yahoo Finance has no official API, so we read it through the free yfinance library. Oil now comes from FRED's official API. The CBK discount rate has no free API, so we follow it through the news.",
                "<b>Next steps:</b> longer news history, more banks, and testing whether sentiment leads prices.",
            ]),
        )
        _notes("Showing limitations honestly is a strength. Connect each limitation to what you would do with more time or a paid plan.")

    elif n == 12:
        _card(
            "How we used AI to build the dashboard",
            _bullets([
                "<b>Tool:</b> we used an AI assistant to help write and debug the Python (Streamlit) code and to design the layout.",
                "<b>What AI did:</b> wrote first drafts of the code that calls each API, fixed errors, and suggested chart layouts and colours.",
                "<b>What we did:</b> chose the market, the question, the data sources and the indicators; checked every chart against the original data; and wrote the economic interpretation in the 'What this means' boxes.",
                "<b>What we checked:</b> we read the sentiment scores headline by headline, found cases VADER got wrong, and fixed them with finance words.",
                "<b>Lesson:</b> AI speeds up the coding, but the economic reasoning and the checking of the data are ours.",
            ]),
        )
        _notes("Name the exact AI tool you used and give one concrete example of a bug it helped fix.")

    else:
        _card(
            "Conclusion",
            _bullets([
                "Kuwaiti banks look healthier on loan quality than in the past.",
                "Bank shares were not tightly tied to oil in this period.",
                "The news mood is mixed, driven by interest-rate changes in the Gulf.",
                "Our dashboard brings prices, economic indicators and news into one live page.",
            ])
            + "<p class='thanks'>Thank you. Questions?</p>",
        )
        _notes("Finish with the answer to the question from slide 2 in one sentence, then take questions. Switch back to the live dashboard if someone asks to see a chart again.")

    # ---------- bottom navigation ----------
    b1, b2, b3 = st.columns([1, 4, 1])
    with b1:
        if st.button("◀ Previous", disabled=n <= 1, key="prev_bot"):
            st.session_state["slide"] = n - 1
            st.rerun()
    with b3:
        if st.button("Next ▶", disabled=n >= total, key="next_bot"):
            st.session_state["slide"] = n + 1
            st.rerun()
