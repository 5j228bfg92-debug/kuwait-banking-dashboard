"""Visual layer only: extra ways to SHOW numbers the dashboard already has.

Nothing here downloads data or changes a calculation. Every function takes series that app.py
already computed and draws them as cards, gauges, diagrams or a polished chart.
"""
import html

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

NAVY, NAVY2, GOLD, IVORY, EMERALD, RED = "#0B192C", "#132A45", "#C5A46D", "#F7F5EF", "#168578", "#B42335"


def present_mode():
    return st.session_state.get("present_mode", False)


def show_chart(fig, key=None):
    """Same figure, same data: adds a polished frame, a time-range filter on date charts, and bigger text in presentation mode."""
    is_time = any(getattr(t, "x", None) is not None and len(t.x) > 0 and isinstance(t.x[0], (pd.Timestamp,)) or
                  (getattr(t, "x", None) is not None and len(t.x) > 0 and str(type(t.x[0])).find("datetime") >= 0)
                  for t in fig.data if t.type == "scatter")
    for t in fig.data:
        if t.type == "scatter" and (t.mode or "lines").startswith("lines") and (t.line is None or t.line.width is None):
            t.update(line=dict(width=2.4))
    fig.update_layout(hoverlabel=dict(bgcolor=NAVY, bordercolor=GOLD, font=dict(color=IVORY)),
                      transition=dict(duration=500, easing="cubic-in-out"))
    if is_time and len(fig.data) and fig.layout.xaxis.rangeselector.buttons in (None, ()):
        fig.update_xaxes(showspikes=True, spikecolor=GOLD, spikethickness=1, spikedash="dot",
                         rangeselector=dict(buttons=[dict(count=1, label="1M", step="month", stepmode="backward"),
                                                     dict(count=6, label="6M", step="month", stepmode="backward"),
                                                     dict(count=1, label="YTD", step="year", stepmode="todate"),
                                                     dict(label="All", step="all")],
                                            bgcolor="rgba(197,164,109,0.15)", activecolor=GOLD, bordercolor=GOLD, borderwidth=1,
                                            font=dict(color=IVORY, size=11), x=0, y=1.08))
    if present_mode():
        h = fig.layout.height or 420
        fig.update_layout(height=int(h * 1.3), font=dict(size=16))
    st.plotly_chart(fig, theme=None, key=key, config={"displaylogo": False, "toImageButtonOptions": {"format": "png", "scale": 2}})


def section_nav(sections):
    """Gold pill links that jump to each section of the dashboard."""
    links = "".join(f"<a class='sec-pill' href='#{html.escape(anchor)}' target='_self'><span>{icon}</span>{html.escape(label)}</a>" for icon, label, anchor in sections)
    st.markdown(f"<div class='sec-nav'>{links}</div>", unsafe_allow_html=True)


def _spark(series, w=120, h=34):
    s = series.dropna().tail(60)
    if len(s) < 2:
        return ""
    lo, hi = float(s.min()), float(s.max())
    rng = (hi - lo) or 1.0
    pts = " ".join(f"{i * w / (len(s) - 1):.1f},{h - (float(v) - lo) / rng * (h - 4) - 2:.1f}" for i, v in enumerate(s))
    up = s.iloc[-1] >= s.iloc[0]
    c = EMERALD if up else RED
    return (f"<svg width='{w}' height='{h}' viewBox='0 0 {w} {h}'><polyline points='{pts}' fill='none' stroke='{c}' stroke-width='2' "
            f"stroke-linejoin='round' stroke-linecap='round'/></svg>")


def bank_cards(prices, short_name):
    """One profile card per bank: latest price (fils and KWD), daily change and a 60-day line. Same Yahoo Finance prices as the charts."""
    cards = []
    for bank in prices.columns:
        s = prices[bank].dropna()
        if len(s) < 2:
            continue
        chg = (s.iloc[-1] / s.iloc[-2] - 1) * 100
        short = short_name(bank)
        cls = "up" if chg >= 0 else "dn"
        cards.append(
            f"<div class='bank-card'><div class='bank-top'><div class='bank-badge'>{html.escape(short[:5])}</div>"
            f"<div><div class='bank-name'>{html.escape(bank)}</div><div class='bank-date'>Close {s.index[-1]:%d %b %Y}</div></div></div>"
            f"<div class='bank-mid'><div><div class='bank-price'>{s.iloc[-1]:,.0f} <span>fils</span></div>"
            f"<div class='bank-kwd'>KWD {s.iloc[-1] / 1000:,.3f}</div></div>{_spark(s)}</div>"
            f"<div class='bank-chg {cls}'>{'▲' if chg >= 0 else '▼'} {chg:+.2f}% on the day</div></div>"
        )
    if cards:
        st.markdown("<div class='bank-grid'>" + "".join(cards) + "</div>", unsafe_allow_html=True)


def relationship_diagram():
    """The economic links this dashboard looks at, drawn as flows. Concepts only: the charts below hold the data."""
    flows = [
        ("Oil prices", "Economic activity", "Banking performance", "Section 1 compares bank shares with Brent oil."),
        ("Interest rates", "Borrowing costs", "Loan demand", "Section 2 shows Kuwait's lending rate and the US rate."),
        ("Inflation", "Purchasing power", "Banking activity", "Section 2 shows Kuwait's inflation."),
    ]
    icons = ["🛢️", "🏦", "📈", "%", "💳", "📊", "🏷️", "🛒", "🏛️"]
    rows = []
    for n, (a, b, c, where) in enumerate(flows):
        ia, ib, ic = icons[n * 3:n * 3 + 3]
        rows.append(
            f"<div class='rel-row'><div class='rel-node'><span>{ia}</span>{a}</div><div class='rel-arrow'><i></i></div>"
            f"<div class='rel-node'><span>{ib}</span>{b}</div><div class='rel-arrow'><i></i></div>"
            f"<div class='rel-node'><span>{ic}</span>{c}</div><div class='rel-where'>{where}</div></div>"
        )
    st.markdown("<div class='rel-box'><div class='rel-title'>Economic relationships we look at</div>" + "".join(rows) +
                "<div class='rel-foot'>Course concepts, shown as a map. The charts below show what the data says.</div></div>", unsafe_allow_html=True)


def health_gauges(macro, specs):
    """Gauges and bars for the latest World Bank values already on the page (each with its year)."""
    cols = st.columns(len(specs))
    for col, (label, title, axis_max, kind) in zip(cols, specs):
        s = macro.get(label, pd.Series(dtype="float64")).dropna()
        if s.empty:
            continue
        v, yr = float(s.iloc[-1]), s.index[-1]
        if kind == "gauge":
            fig = go.Figure(go.Indicator(mode="gauge+number", value=v, number=dict(suffix="%", valueformat=".2f", font=dict(color=IVORY, size=34)),
                                         title=dict(text=f"{title}<br><span style='font-size:12px;color:#8C7245'>World Bank, {yr}</span>", font=dict(size=15, color=NAVY)),
                                         gauge=dict(axis=dict(range=[0, axis_max], tickcolor=NAVY), bar=dict(color=GOLD, thickness=0.28),
                                                    bgcolor="#0F2138", borderwidth=1, bordercolor="#1F3A5C",
                                                    steps=[dict(range=[0, axis_max], color="#F1EBDD")])))
            fig.update_layout(height=230, margin=dict(t=70, b=10, l=25, r=25))
            with col:
                st.plotly_chart(fig, theme=None, config={"displayModeBar": False}, key=f"g_{label}")
        else:
            pct = max(0.0, min(100.0, v / axis_max * 100))
            col.markdown(
                f"<div class='bar-card'><div class='bar-t'>{html.escape(title)}</div><div class='bar-v'>{v:.1f}%</div>"
                f"<div class='bar-track'><div class='bar-fill' style='width:{pct:.1f}%'></div></div>"
                f"<div class='bar-s'>Scale 0 to {axis_max}% · World Bank, {yr}</div></div>",
                unsafe_allow_html=True,
            )


def vol_heatmap(volatility):
    """The 30-day volatility from the chart above, averaged by month, as a heatmap."""
    monthly = volatility.resample("ME").mean().dropna(how="all")
    if monthly.empty:
        return
    z = monthly.T
    fig = go.Figure(go.Heatmap(z=z.values, x=[d.strftime("%b %Y") for d in z.columns], y=list(z.index),
                               colorscale=[[0, "#F7F5EF"], [0.5, "#C5A46D"], [1, "#0B192C"]],
                               colorbar=dict(title="%"), hovertemplate="%{y}<br>%{x}: %{z:.1f}%<extra></extra>"))
    fig.update_layout(title="Monthly average of the 30-day volatility (%)", height=110 + 46 * len(z.index), margin=dict(t=50, b=30, l=10, r=10))
    st.plotly_chart(fig, theme=None, config={"displaylogo": False})


CSS = """
<style>
.sec-nav {display: flex; flex-wrap: wrap; gap: 10px; margin: 0.4rem 0 1.2rem 0;}
.sec-pill {display: inline-flex; align-items: center; gap: 8px; padding: 9px 16px; border-radius: 999px; text-decoration: none !important;
  background: rgba(255,255,255,0.75); border: 1px solid rgba(197,164,109,0.5); color: #0B192C !important; font-weight: 600; font-size: 0.9rem;
  box-shadow: 0 4px 12px rgba(11,25,44,0.06); transition: all .2s ease;}
.sec-pill span {font-size: 1rem;}
.sec-pill:hover {background: #0B192C; color: #F7F5EF !important; transform: translateY(-2px); box-shadow: 0 8px 18px rgba(11,25,44,0.18);}
.bank-grid {display: grid; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); gap: 14px; margin: 0.6rem 0 1.2rem 0;}
.bank-card {background: linear-gradient(150deg, rgba(255,255,255,0.9), rgba(247,245,239,0.7)); border: 1px solid rgba(197,164,109,0.4); border-radius: 16px;
  padding: 14px 16px; box-shadow: 0 8px 22px rgba(11,25,44,0.07); transition: transform .2s ease, box-shadow .2s ease; animation: rise .6s ease both;}
.bank-card:hover {transform: translateY(-4px); box-shadow: 0 16px 30px rgba(11,25,44,0.13);}
.bank-top {display: flex; gap: 12px; align-items: center;}
.bank-badge {width: 46px; height: 46px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: 800; font-size: 0.74rem;
  color: #C5A46D !important; background: radial-gradient(circle at 30% 30%, #1B3556, #0B192C); border: 2px solid #C5A46D; letter-spacing: 0.5px; flex-shrink: 0;}
.bank-name {font-family: 'Playfair Display', Georgia, serif; font-weight: 700; color: #0B192C !important; font-size: 0.98rem; line-height: 1.2;}
.bank-date {font-size: 0.74rem; color: #8C7245 !important; letter-spacing: 0.5px; text-transform: uppercase; margin-top: 2px;}
.bank-mid {display: flex; justify-content: space-between; align-items: flex-end; margin-top: 10px;}
.bank-price {font-family: 'Playfair Display', Georgia, serif; font-size: 1.55rem; font-weight: 700; color: #0B192C !important;}
.bank-price span {font-size: 0.85rem; color: #8C7245 !important;}
.bank-kwd {font-size: 0.8rem; color: #5B6670 !important;}
.bank-chg {margin-top: 8px; display: inline-block; padding: 3px 10px; border-radius: 999px; font-size: 0.82rem; font-weight: 700;}
.bank-chg.up {background: #DDF1EC; color: #0F6E64 !important;} .bank-chg.dn {background: #FBE5E8; color: #B42335 !important;}
@keyframes rise {from {opacity: 0; transform: translateY(10px);} to {opacity: 1; transform: none;}}
.rel-box {background: radial-gradient(120% 140% at 0% 0%, #1B3556 0%, #0B192C 70%); border-radius: 18px; padding: 18px 22px; margin: 0.6rem 0 1.2rem 0;
  border-bottom: 3px solid #C5A46D; box-shadow: 0 14px 30px rgba(11,25,44,0.22);}
.rel-title {font-family: 'Playfair Display', Georgia, serif; color: #F7F5EF !important; font-size: 1.25rem; font-weight: 700; margin-bottom: 10px;}
.rel-row {display: flex; align-items: center; gap: 8px; flex-wrap: wrap; padding: 8px 0; border-top: 1px solid rgba(197,164,109,0.2);}
.rel-node {display: flex; align-items: center; gap: 8px; background: rgba(247,245,239,0.08); border: 1px solid rgba(197,164,109,0.45); color: #F7F5EF !important;
  padding: 8px 14px; border-radius: 12px; font-weight: 600; font-size: 0.92rem; min-width: 150px;}
.rel-node span {font-size: 1.1rem;}
.rel-arrow {width: 46px; height: 2px; background: rgba(197,164,109,0.35); position: relative; overflow: hidden;}
.rel-arrow i {position: absolute; top: -3px; left: -12px; width: 12px; height: 8px; background: linear-gradient(90deg, transparent, #C5A46D); animation: flow 1.6s linear infinite;}
.rel-arrow::after {content: ""; position: absolute; right: 0; top: -4px; border: 5px solid transparent; border-left-color: #C5A46D;}
@keyframes flow {from {left: -12px;} to {left: 46px;}}
.rel-where {color: #E2CB9C !important; font-size: 0.82rem; margin-left: 8px; font-style: italic;}
.rel-foot {color: #9FB0C6 !important; font-size: 0.78rem; margin-top: 8px;}
.bar-card {background: rgba(255,255,255,0.8); border: 1px solid rgba(197,164,109,0.4); border-radius: 16px; padding: 16px 18px; height: 100%; box-shadow: 0 8px 22px rgba(11,25,44,0.07);}
.bar-t {font-weight: 600; color: #0B192C !important; font-size: 0.95rem;} .bar-v {font-family: 'Playfair Display', Georgia, serif; font-size: 2rem; font-weight: 700; color: #0B192C !important; margin: 6px 0;}
.bar-track {height: 10px; border-radius: 10px; background: #F1EBDD; overflow: hidden;}
.bar-fill {height: 100%; border-radius: 10px; background: linear-gradient(90deg, #168578, #C5A46D); animation: grow 1.2s ease-out both; transform-origin: left;}
@keyframes grow {from {transform: scaleX(0);} to {transform: scaleX(1);}}
.bar-s {font-size: 0.75rem; color: #8C7245 !important; margin-top: 6px;}
.hero h1 {background: linear-gradient(90deg, #FFFFFF 0%, #F3E6C9 50%, #FFFFFF 100%); -webkit-background-clip: text; background-clip: text;}
.hero-sub {font-family: 'Playfair Display', Georgia, serif; font-style: italic; color: #E2CB9C !important; font-size: 1.25rem !important; margin-top: 2px !important;}
.hero h1 {animation: titleIn 1.1s cubic-bezier(.2,.8,.2,1) both;} .hero-sub {animation: titleIn 1.1s .25s cubic-bezier(.2,.8,.2,1) both;}
@keyframes titleIn {from {opacity: 0; letter-spacing: 6px; filter: blur(4px);} to {opacity: 1; filter: none;}}
.ov-table tr td {border-top: none !important;}
.ov-table tr {transition: background .2s;} .ov-table tr:hover td {background: #F1EBDD !important;}
.ov-table td:first-child {text-align: center;}
.ov-table td:first-child span {display: inline-flex; width: 30px; height: 30px; border-radius: 50%; align-items: center; justify-content: center; background: #0B192C; color: #C5A46D !important; font-weight: 700;}
[data-testid="stSpinner"] i, .stSpinner > div {border-color: #C5A46D transparent transparent transparent !important;}
.block-container [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"] {animation: rise .5s ease both;}
</style>
"""

PRESENT_CSS = """
<style>
.block-container {max-width: 100% !important;}
.stApp p, .stApp li, .note-box li, .chart-note {font-size: 1.18rem !important;}
[data-testid="stMetricValue"] {font-size: 2.6rem !important;}
[data-testid="stMarkdownContainer"] h2, .stApp h2 {font-size: 2.3rem !important;}
.ticker, .side-chip {display: none !important;}
</style>
"""
