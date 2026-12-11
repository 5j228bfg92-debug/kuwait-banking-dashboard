"""
app.py - Kuwaiti Banking Sector Dashboard (551 Managerial Economics)

Run it with:   streamlit run app.py

The file has 4 parts:
  PART A  Load data       (Yahoo Finance, World Bank, NewsData.io)
  PART B  Score news      (FinBERT, or VADER as a backup)
  PART C  Helper functions (small calculations and the "What this means" boxes)
  PART D  The page        (sidebar + the 5 dashboard sections)
"""
import html
import importlib.util
import urllib.parse
import os
import re
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio
import requests
import streamlit as st
import yfinance as yf
from plotly.subplots import make_subplots

from slides import LIVE_VIEW, OVERVIEW_VIEW, SLIDE_VIEW, VIDEO_VIEW, render_overview, render_slides
from game import GAME_VIEW, _qr_png, game_url, render_host, render_phone


def game_qr():
    try:
        return _qr_png(game_url())
    except Exception:
        return None
from config import (
    BANKS, BRENT_TICKER, FINANCE_LEXICON, FRED_BRENT_SERIES, FRED_US_RATE_SERIES, NEWS_BANK_WORDS, NEWS_EXCLUDE_WORDS, NEWS_FINANCE_WORDS, NEWS_PLACE_WORDS,
    NEWS_QUERIES, WB_INDICATORS, WB_LAST_RELIABLE_YEAR,
)

st.set_page_config(page_title="Kuwait Banking Monitor", page_icon=str(Path(__file__).parent / "media" / "logo.png"), layout="wide")
import base64 as _b64
LOGO_URI = "data:image/svg+xml;base64," + _b64.b64encode((Path(__file__).parent / "media" / "logo.svg").read_bytes()).decode()
LOGO_SVG = f'<img src="{LOGO_URI}" width="72" height="72" alt="Kuwait Banking Monitor logo" style="display:block">'

pio.templates.default = "plotly_white"
pio.templates["plotly_white"].layout.paper_bgcolor = "#FBF6EC"
pio.templates["plotly_white"].layout.plot_bgcolor = "#FBF6EC"
pio.templates["plotly_white"].layout.font = dict(color="#262626")
pio.templates["plotly_white"].layout.xaxis.gridcolor = "#EADFC9"
pio.templates["plotly_white"].layout.yaxis.gridcolor = "#EADFC9"
pio.templates["plotly_white"].layout.colorway = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]  # validated colour-blind-safe order

# Subtle Islamic-style geometric pattern (8-point stars), drawn as an SVG so no image files are needed
_TILE = (
    "<svg xmlns='http://www.w3.org/2000/svg' width='120' height='120' viewBox='0 0 120 120' fill='none' "
    "stroke='#A8823F' stroke-opacity='0.16' stroke-width='1.3' stroke-linejoin='round'>"
    # 8-point star: two overlapping squares, one turned 45 degrees
    "<rect x='39' y='39' width='42' height='42'/>"
    "<rect x='39' y='39' width='42' height='42' transform='rotate(45 60 60)'/>"
    "<circle cx='60' cy='60' r='9'/>"
    # lattice lines that join each star to its neighbours
    "<path d='M60 0 V30.3 M60 89.7 V120 M0 60 H30.3 M89.7 60 H120'/>"
    "<path d='M0 0 L39 39 M120 0 L81 39 M0 120 L39 81 M120 120 L81 81'/>"
    # small diamonds in the corners
    "<path d='M0 -8 L8 0 L0 8 L-8 0 Z M120 -8 L128 0 L120 8 L112 0 Z M0 112 L8 120 L0 128 L-8 120 Z M120 112 L128 120 L120 128 L112 120 Z'/>"
    "</svg>"
)
# Share-market print for the grey boxes: candlesticks, a rising price line and a ticker arrow
_SHARE_TILE = (
    "<svg xmlns='http://www.w3.org/2000/svg' width='220' height='120' viewBox='0 0 220 120' fill='none' "
    "stroke='#9AA0A6' stroke-opacity='0.22' stroke-width='1.6' stroke-linecap='round' stroke-linejoin='round'>"
    # candlesticks (wick + body)
    "<path d='M18 30 V84 M38 22 V70 M58 40 V96 M78 18 V60'/>"
    "<rect x='13' y='44' width='10' height='26' fill='#9AA0A6' fill-opacity='0.12'/><rect x='33' y='30' width='10' height='28'/>"
    "<rect x='53' y='52' width='10' height='30' fill='#9AA0A6' fill-opacity='0.12'/><rect x='73' y='26' width='10' height='22'/>"
    # rising price line with an arrow
    "<path d='M110 92 L130 76 L146 82 L168 58 L186 64 L206 34'/><path d='M194 34 H206 V46'/>"
    # baseline grid
    "<path d='M104 104 H214' stroke-dasharray='3 5'/>"
    "</svg>"
)
_BOX_BG = "data:image/svg+xml;utf8," + urllib.parse.quote(_SHARE_TILE)
# Page background: a calm, very faint version (one soft rising line and three small candles, widely spaced)
_CALM_TILE = (
    "<svg xmlns='http://www.w3.org/2000/svg' width='360' height='240' viewBox='0 0 360 240' fill='none' "
    "stroke='#A8823F' stroke-opacity='0.30' stroke-width='1.3' stroke-linecap='round' stroke-linejoin='round'>"
    "<path d='M30 190 L80 160 L120 172 L170 128 L210 140 L260 96'/><path d='M250 96 H260 V106'/>"
    "<path d='M300 40 V78 M318 30 V64 M336 46 V84'/><rect x='296' y='50' width='8' height='16'/><rect x='314' y='38' width='8' height='14'/><rect x='332' y='56' width='8' height='18'/>"
    "</svg>"
)
_BG = "data:image/svg+xml;utf8," + urllib.parse.quote(_CALM_TILE)
_NOTE_BG = "data:image/svg+xml;utf8," + urllib.parse.quote(_SHARE_TILE.replace("#9AA0A6", "#A8823F").replace("stroke-opacity='0.22'", "stroke-opacity='0.12'"))  # print inside the outer gold boxes

st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600;700&family=Lora:ital,wght@0,400;0,500;0,600;1,400&display=swap');
    [data-testid="stAppViewContainer"] {{background: #EDE6D8 url("{_BG}") repeat;}}
    [data-testid="stHeader"] {{background: transparent;}}
    .block-container {{background: url("{_BG}") repeat, rgba(251,248,242,0.96); border-radius: 16px; padding: 2rem 2.5rem !important; margin-top: 1rem; box-shadow: 0 2px 14px rgba(29,29,27,0.08);}}
    .side-section {{font-size: 0.75rem; letter-spacing: 1.6px; text-transform: uppercase; font-weight: 700; color: #8A6A35 !important; margin: 1.4rem 0 0.4rem 0; padding-top: 1rem; border-top: 1px solid #E3D3B5;}}
    .side-chip {{background: #FFFDF8; border: 1px dashed #C5944B; border-radius: 8px; padding: 7px 10px; font-size: 0.82rem; color: #5B4A2C !important; margin: 0.2rem 0 0.8rem 0;}}
    [data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {{font-size: 0.75rem !important; letter-spacing: 1.2px; text-transform: uppercase; font-weight: 700; color: #8A6A35 !important;}}
    [data-testid="stSidebar"] [data-baseweb="select"] > div {{border: 1px solid #D9C39A !important; border-radius: 10px !important; box-shadow: 0 1px 4px rgba(29,29,27,0.06);}}
    [data-testid="stSidebar"] [data-baseweb="select"] > div:hover {{border-color: #C5944B !important;}}
    [data-testid="stSidebar"] .stButton > button {{background: #FFFDF8 !important; border: 1px solid #C5944B !important; border-radius: 10px !important; font-weight: 700; color: #1D1D1B !important; padding: 0.55rem 0.8rem;}}
    [data-testid="stSidebar"] .stButton > button:hover {{border-color: #8A6A35 !important; box-shadow: 0 3px 10px rgba(138,106,53,0.22);}}
    .side-brand {{display: flex; align-items: center; gap: 12px; padding: 14px 12px; margin: -0.5rem 0 1rem 0; border-radius: 12px; background: url("{_BOX_BG}") repeat, linear-gradient(100deg, #3B3E42 0%, #575B60 100%); border-bottom: 3px solid #C5944B;}}
    .side-name {{font-family: 'Playfair Display', Georgia, serif; font-weight: 700; font-size: 1.08rem; color: #FFFFFF !important; line-height: 1.2;}}
    .side-tag {{font-size: 0.72rem; letter-spacing: 1px; text-transform: uppercase; color: #E3BE85 !important; margin-top: 2px;}}
    [data-testid="stSidebar"] [data-testid="stRadio"] > label p {{font-size: 0.75rem !important; letter-spacing: 1.6px; text-transform: uppercase; font-weight: 700; color: #8A6A35 !important;}}
    [data-testid="stSidebar"] [role="radiogroup"] > div:nth-child(1) [data-testid="stRadioOption"] p::before {{background-image: url("data:image/svg+xml;utf8,%3Csvg%20xmlns%3D%27http%3A//www.w3.org/2000/svg%27%20width%3D%2720%27%20height%3D%2720%27%20viewBox%3D%270%200%2024%2024%27%20fill%3D%27none%27%20stroke%3D%27%23C5944B%27%20stroke-width%3D%272%27%20stroke-linecap%3D%27round%27%20stroke-linejoin%3D%27round%27%3E%3Cpath%20d%3D%27M3%203v18h18%27/%3E%3Crect%20x%3D%277%27%20y%3D%2712%27%20width%3D%273%27%20height%3D%276%27/%3E%3Crect%20x%3D%2712%27%20y%3D%278%27%20width%3D%273%27%20height%3D%2710%27/%3E%3Crect%20x%3D%2717%27%20y%3D%275%27%20width%3D%273%27%20height%3D%2713%27/%3E%3C/svg%3E");}}
    [data-testid="stSidebar"] [role="radiogroup"] > div:nth-child(2) [data-testid="stRadioOption"] p::before {{background-image: url("data:image/svg+xml;utf8,%3Csvg%20xmlns%3D%27http%3A//www.w3.org/2000/svg%27%20width%3D%2720%27%20height%3D%2720%27%20viewBox%3D%270%200%2024%2024%27%20fill%3D%27none%27%20stroke%3D%27%23C5944B%27%20stroke-width%3D%272%27%20stroke-linecap%3D%27round%27%20stroke-linejoin%3D%27round%27%3E%3Cpath%20d%3D%27M8%206h13M8%2012h13M8%2018h13%27/%3E%3Ccircle%20cx%3D%274%27%20cy%3D%276%27%20r%3D%271%27/%3E%3Ccircle%20cx%3D%274%27%20cy%3D%2712%27%20r%3D%271%27/%3E%3Ccircle%20cx%3D%274%27%20cy%3D%2718%27%20r%3D%271%27/%3E%3C/svg%3E");}}
    [data-testid="stSidebar"] [role="radiogroup"] > div:nth-child(3) [data-testid="stRadioOption"] p::before {{background-image: url("data:image/svg+xml;utf8,%3Csvg%20xmlns%3D%27http%3A//www.w3.org/2000/svg%27%20width%3D%2720%27%20height%3D%2720%27%20viewBox%3D%270%200%2024%2024%27%20fill%3D%27none%27%20stroke%3D%27%23C5944B%27%20stroke-width%3D%272%27%20stroke-linecap%3D%27round%27%20stroke-linejoin%3D%27round%27%3E%3Crect%20x%3D%272%27%20y%3D%273%27%20width%3D%2720%27%20height%3D%2713%27%20rx%3D%272%27/%3E%3Cpath%20d%3D%27M12%2016v4M8%2021h8%27/%3E%3Cpath%20d%3D%27M7%2012l3-3%203%202%204-4%27/%3E%3C/svg%3E");}}
    [data-testid="stSidebar"] [role="radiogroup"] > div:nth-child(4) [data-testid="stRadioOption"] p::before {{background-image: url("data:image/svg+xml;utf8,%3Csvg%20xmlns%3D%27http%3A//www.w3.org/2000/svg%27%20width%3D%2720%27%20height%3D%2720%27%20viewBox%3D%270%200%2024%2024%27%20fill%3D%27none%27%20stroke%3D%27%23C5944B%27%20stroke-width%3D%272%27%20stroke-linecap%3D%27round%27%20stroke-linejoin%3D%27round%27%3E%3Ccircle%20cx%3D%2712%27%20cy%3D%2712%27%20r%3D%2710%27/%3E%3Cpath%20d%3D%27M10%208l6%204-6%204z%27/%3E%3C/svg%3E");}}
    [data-testid="stSidebar"] [role="radiogroup"] > div:nth-child(5) [data-testid="stRadioOption"] p::before {{background-image: url("data:image/svg+xml;utf8,%3Csvg%20xmlns%3D%27http%3A//www.w3.org/2000/svg%27%20width%3D%2720%27%20height%3D%2720%27%20viewBox%3D%270%200%2024%2024%27%20fill%3D%27none%27%20stroke%3D%27%23C5944B%27%20stroke-width%3D%272%27%20stroke-linecap%3D%27round%27%20stroke-linejoin%3D%27round%27%3E%3Crect%20x%3D%273%27%20y%3D%273%27%20width%3D%277%27%20height%3D%277%27/%3E%3Crect%20x%3D%2714%27%20y%3D%273%27%20width%3D%277%27%20height%3D%277%27/%3E%3Crect%20x%3D%273%27%20y%3D%2714%27%20width%3D%277%27%20height%3D%277%27/%3E%3Cpath%20d%3D%27M14%2014h3v3h-3zM18%2018h3v3h-3zM14%2020h1M20%2014h1%27/%3E%3C/svg%3E");}}
    [data-testid="stSidebar"] [data-testid="stRadioOption"] p::before {{content: ""; display: inline-block; width: 20px; height: 20px; margin-right: 10px; vertical-align: -4px; background-repeat: no-repeat; background-size: contain;}}
    [data-testid="stSidebar"] [data-testid="stRadioOption"] p {{font-family: 'Playfair Display', Georgia, serif !important; font-size: 1.02rem !important; letter-spacing: 0.2px;}}
    [data-testid="stSidebar"] {{background: #F3EDE1 url("{_BG}") repeat !important;}}
    [data-testid="stSidebar"] [role="radiogroup"] {{gap: 8px; width: 100%;}}
    [data-testid="stSidebar"] [role="radiogroup"] > div {{width: 100%;}}
    [data-testid="stSidebar"] [data-testid="stRadioOption"] {{width: 100%; margin: 0 !important; padding: 11px 14px !important; background: #FFFDF8; border: 1px solid #E3D3B5; border-radius: 10px; box-shadow: 0 1px 4px rgba(29,29,27,0.06); transition: all .15s ease; cursor: pointer;}}
    [data-testid="stSidebar"] [data-testid="stRadioOption"]:hover {{border-color: #C5944B; transform: translateX(3px); box-shadow: 0 3px 10px rgba(138,106,53,0.18);}}
    [data-testid="stSidebar"] [data-testid="stRadioOption"] > div > div:first-child {{display: none !important;}}
    [data-testid="stSidebar"] [data-testid="stRadioOption"] p {{font-size: 0.98rem !important; font-weight: 600; color: #1D1D1B !important;}}
    [data-testid="stSidebar"] [data-testid="stRadioOption"][data-selected="true"] {{background: url("{_BOX_BG}") repeat, linear-gradient(100deg, #3B3E42 0%, #575B60 100%); border: 1px solid #C5944B; border-left: 6px solid #C5944B; box-shadow: 0 3px 12px rgba(29,29,27,0.25);}}
    [data-testid="stSidebar"] [data-testid="stRadioOption"][data-selected="true"] p {{font-weight: 800; color: #FFFFFF !important;}}
    .note-box {{background: #F3E7D3 !important;}}
    .live-bar {{background: linear-gradient(90deg, #FBF3E4 0%, #F3E7D3 100%) !important;}}
    .ticker {{background: url("{_BOX_BG}") repeat, #44474B !important; border: 1px solid #5E6267;}}
    .news-table th, .slide-table th {{background: url("{_BOX_BG}") repeat, #44474B !important;}}
    .slide-title-page {{background: url("{_BOX_BG}") repeat, linear-gradient(100deg, #3B3E42 0%, #575B60 100%) !important; border-bottom: 4px solid #C5944B;}}
    .hero {{background: url("{_BOX_BG}") repeat, linear-gradient(100deg, #3B3E42 0%, #575B60 100%); border-bottom: 4px solid #C5944B; border-radius: 12px; padding: 22px 28px; margin-bottom: 0.6rem; box-shadow: 0 4px 14px rgba(29,29,27,0.18);}}
    .hero h1 {{margin: 0; font-size: 2.3rem; font-family: 'Playfair Display', Georgia, 'Times New Roman', serif !important; font-weight: 700; letter-spacing: 0.5px;}}
    .hero h1::after {{content: ""; display: block; width: 140px; height: 3px; background: linear-gradient(90deg, #C5944B, #E3BE85); border-radius: 2px; margin-top: 10px;}}
    .slide-title-page .big {{font-family: 'Playfair Display', Georgia, serif !important;}}
    .slide-title-page .big::after {{content: ""; display: block; width: 160px; height: 3px; background: #C5944B; border-radius: 2px; margin: 12px auto 0 auto;}}
    .hero p {{margin: 6px 0 0 0; opacity: 0.9; font-size: 1.02rem;}}
    .hero .hero-kicker {{font-size: 0.75rem; letter-spacing: 0.14em; margin-bottom: 4px;}}
    .hero .hero-src {{font-size: 0.8rem; opacity: 0.7; margin-top: 10px;}}
    .footer {{text-align: center; color: #6B7785 !important; font-size: 0.82rem; margin-top: 2.5rem; padding-top: 1rem; border-top: 1px solid #E3E6EB;}}
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <style>
    .block-container {padding-top: 2rem; max-width: 1200px;}
    .stApp, .stApp p, .stApp li, .stApp label, .stApp span, .stApp div {color: #262626;}
    [data-testid="stMarkdownContainer"] h2, .stApp h2 {color: #1D1D1B !important; border-bottom: 2px solid #E3E6EB; padding-bottom: 0.3rem; margin-top: 2.2rem;}
    .stApp h1 {color: #1D1D1B; font-weight: 700;}
    .hero h1, .hero h1 * {color: #FFFFFF !important;}
    .hero p, .hero div {color: #E6E6E3 !important;}
    .hero .hero-kicker {color: #E3BE85 !important; font-weight: 700;}
    .ticker {overflow: hidden; white-space: nowrap; border-radius: 10px; padding: 9px 0; margin: 0 0 1rem 0;}
    .ticker-track {display: inline-block; padding-left: 100%; animation: tick 45s linear infinite;}
    .ticker:hover .ticker-track {animation-play-state: paused;}
    .tk {display: inline-block; margin: 0 26px; font-size: 0.92rem; color: #FFFFFF !important;}
    .tk b {color: #FFFFFF !important;} .tk .up {color: #3DDC97 !important; font-weight: 600;} .tk .dn {color: #FF6B6B !important; font-weight: 600;} .tk .nm {color: #C9C9C3 !important;}
    @keyframes tick {0% {transform: translateX(0);} 100% {transform: translateX(-100%);}}
    [data-testid="stMarkdownContainer"] h2, .stApp h2 {border-left: 5px solid #C5944B; padding-left: 12px !important; border-bottom: 1px solid #E3D3B5 !important;}
    [data-testid="stMarkdownContainer"] h2, .stApp h2, .stApp h2 * {font-family: 'Playfair Display', Georgia, 'Times New Roman', serif !important; font-weight: 700 !important; letter-spacing: 0.3px;}
    [data-testid="stMetricValue"], [data-testid="stMetricValue"] * {font-family: 'Playfair Display', Georgia, serif !important; font-weight: 700 !important; color: #1D1D1B !important;}
    [data-testid="stMetricLabel"], [data-testid="stMetricLabel"] * {text-transform: uppercase; letter-spacing: 1.2px; font-size: 0.78rem !important; font-weight: 600 !important; color: #8A6A35 !important;}
    [data-testid="stMetric"] {border-top: 3px solid #C5944B !important;}
    button[kind="primary"], button[kind="primaryFormSubmit"], [data-testid="stBaseButton-primary"], [data-testid="stBaseButton-primaryFormSubmit"] {background: linear-gradient(180deg, #D4A55E 0%, #C5944B 100%) !important; border: 1px solid #A8823F !important; color: #1D1D1B !important;}
    button[kind="primary"] *, button[kind="primaryFormSubmit"] *, [data-testid="stBaseButton-primary"] *, [data-testid="stBaseButton-primaryFormSubmit"] * {color: #1D1D1B !important; font-weight: 700 !important;}
    button[kind="primary"]:hover, button[kind="primaryFormSubmit"]:hover, [data-testid="stBaseButton-primaryFormSubmit"]:hover {background: #B8863F !important;}
    .live-bar {background: linear-gradient(90deg, #FBF3E4 0%, #F3E7D3 100%); border: 1px solid #E3D3B5; border-left: 5px solid #C5944B; border-radius: 10px; padding: 12px 18px; margin: 0 0 1rem 0;}
    .live-pill {display: inline-flex; align-items: center; gap: 6px; background: #1D1D1B; color: #E3BE85 !important; font-size: 0.72rem; font-weight: 700; letter-spacing: 1.5px; padding: 3px 10px; border-radius: 999px; margin-bottom: 6px;}
    .live-dot {width: 8px; height: 8px; border-radius: 50%; background: #3DDC97; box-shadow: 0 0 0 0 rgba(61,220,151,.7); animation: livepulse 1.6s infinite;}
    @keyframes livepulse {0% {box-shadow: 0 0 0 0 rgba(61,220,151,.7);} 70% {box-shadow: 0 0 0 8px rgba(61,220,151,0);} 100% {box-shadow: 0 0 0 0 rgba(61,220,151,0);}}
    .live-main {font-size: 1.02rem; margin: 2px 0;} .live-k {color: #8A6A35 !important; font-size: 0.85rem; text-transform: uppercase; letter-spacing: 0.8px; font-weight: 600;}
    .live-v {font-family: 'Playfair Display', Georgia, serif; font-weight: 700; font-size: 1.1rem; color: #1D1D1B !important;} .live-sep {color: #C5944B !important; margin: 0 10px; font-weight: 700;}
    .live-sub {color: #5B6670 !important; font-size: 0.9rem;}
    .note-title {font-family: 'Playfair Display', Georgia, serif; font-size: 1.2rem; font-weight: 700; color: #8A6A35 !important; padding-bottom: 6px; margin-bottom: 4px; border-bottom: 1px solid #E3D3B5;}
    .note-box {font-size: 1.02rem; line-height: 1.65;}
    .chart-note {background: #FBF3E4; border: 1px solid #EADFC9; border-left: 4px solid #C5944B; border-radius: 8px; padding: 8px 14px; margin: -0.4rem 0 1.1rem 0; font-size: 0.95rem; line-height: 1.5;}
    .chart-note-k {font-family: 'Playfair Display', Georgia, serif; font-weight: 700; color: #8A6A35 !important; margin-right: 6px;}
    .news-wrap {border-radius: 12px; overflow: hidden; border: 1px solid #E3D3B5; box-shadow: 0 2px 10px rgba(29,29,27,0.06);}
    .news-table {width: 100%; border-collapse: collapse; font-size: 0.93rem;}
    .news-table th {color: #E3BE85 !important; font-family: 'Playfair Display', Georgia, serif; font-size: 0.95rem; letter-spacing: 0.4px; padding: 10px 12px !important;}
    .news-table td {background: #FFFDF8 !important; border-top: 1px solid #EFE5D2 !important; padding: 9px 12px !important; vertical-align: top;}
    .news-table tr:nth-child(even) td {background: #FBF3E4 !important;}
    .news-table tr:hover td {background: #F3E7D3 !important;}
    .news-table td:nth-child(2) {font-weight: 600; color: #1D1D1B !important; line-height: 1.4;}
    .news-table td:nth-child(1), .news-table td:nth-child(3) {color: #6B7785 !important; font-size: 0.85rem; white-space: nowrap;}
    .news-table a {color: #8A6A35 !important; font-weight: 700; text-decoration: none; border-bottom: 1px solid #C5944B;}
    .pill {display: inline-block; padding: 2px 10px; border-radius: 999px; font-size: 0.8rem; font-weight: 700; text-transform: capitalize;}
    .pill-positive {background: #E3F4EA; color: #0B7A3E !important;} .pill-negative {background: #FBE5E8; color: #B42335 !important;} .pill-neutral {background: #ECEEF2; color: #5B6670 !important;}
    .slide-table {width: 100%; border-collapse: collapse; border-radius: 12px; overflow: hidden; box-shadow: 0 2px 10px rgba(29,29,27,0.06); font-size: 1rem;}
    .slide-table td {background: #FFFDF8 !important; border-top: 1px solid #EFE5D2 !important; padding: 11px 14px !important; line-height: 1.45;}
    .slide-table tr:nth-child(even) td {background: #F3E7D3 !important;}
    .slide-table td b {font-family: 'Playfair Display', Georgia, serif; font-size: 1.05rem; color: #1D1D1B !important;}
    .src-link {text-align: right; font-size: 0.8rem; margin: 0 0 -0.6rem 0; position: relative; z-index: 5; color: #6B7785 !important;}
    .src-link a {color: #8A6A35 !important; font-weight: 700; text-decoration: none; border-bottom: 1px dotted #C5944B; margin-left: 2px;}
    .src-link a:hover {color: #1D1D1B !important; border-bottom-style: solid;}
    [data-testid="stSidebar"] [data-testid="stRadioOption"] p {font-size: 0.98rem !important;}
    .note-box li, .note-box, .chart-note, .live-sub {font-family: 'Lora', Georgia, serif !important; color: #2B2B2B !important;}
    .note-box li {font-size: 1.04rem; line-height: 1.7;}
    .chart-note {font-size: 0.98rem; font-style: italic;}
    .chart-note b, .note-box b {font-style: normal; color: #1D1D1B !important;}
    .note-list {margin: 6px 0 0 0; padding-left: 1.2rem;} .note-list li {margin: 3px 0;} .note-list li::marker {color: #C5944B;}
    [data-testid="stSidebar"] {background: #F3EDE1 !important;}
    [data-testid="stAlert"] {background: #F3E7D3 !important; border: 1px solid #E3D3B5; color: #262626 !important;}
    [data-testid="stAlert"] * {color: #262626 !important;}
    [data-testid="stMetricValue"], [data-testid="stMetricLabel"] {color: #1D1D1B !important;}
    .note-box {background: #F3E7D3; color: #262626; border: 1px solid #E3D3B5; border-left: 5px solid #C5944B; border-radius: 10px; padding: 14px 18px; margin: 0.8rem 0 1rem 0; line-height: 1.55;}
    [data-testid="stAlert"] > div, [data-testid="stAlertContainer"], [data-testid="stAlert"] div[role="alert"] {background: #F3E7D3 !important;}
    [data-baseweb="select"] > div, [data-baseweb="input"], [data-baseweb="base-input"], [data-testid="stSidebar"] input {background: #FFFFFF !important; color: #262626 !important;}
    [data-baseweb="select"] *, [data-baseweb="input"] * {color: #262626 !important;}
    [data-baseweb="select"] div, [data-baseweb="input"] div, [data-baseweb="base-input"] div {background-color: #FFFFFF !important;}
    [data-baseweb="select"] [data-baseweb="tag"], [data-baseweb="select"] span[data-baseweb="tag"], [data-baseweb="tag"] {background: #F6EDDF !important; background-color: #F6EDDF !important; border: 1px solid #C5944B !important;}
    [data-baseweb="select"] [data-baseweb="tag"] *, [data-baseweb="select"] [data-baseweb="tag"] div, [data-baseweb="select"] [data-baseweb="tag"] span {background-color: transparent !important; color: #1D1D1B !important; -webkit-text-fill-color: #1D1D1B !important; opacity: 1 !important;}
    [data-baseweb="select"] [data-baseweb="tag"] svg {fill: #8A6A35 !important;}
    [data-testid="stMultiSelect"] [data-tag] {background: #F6EDDF !important; background-color: #F6EDDF !important; border: 1px solid #C5944B !important;}
    [data-testid="stMultiSelect"] [data-tag] *, [data-testid="stMultiSelect"] [data-tag] span {background-color: transparent !important; color: #1D1D1B !important; -webkit-text-fill-color: #1D1D1B !important;}
    [data-testid="stMultiSelect"] [data-tag] button {color: #8A6A35 !important;}
    .stButton > button {background: #FFFFFF; color: #1D1D1B !important; border: 1px solid #1D1D1B;}
    .slide-card {background: #FFFFFF; border: 1px solid #E3E6EB; border-left: 8px solid #C5944B; border-radius: 14px; padding: 22px 30px; margin: 0.6rem 0 1rem 0;}
    .slide-title {color: #1D1D1B !important; border: none !important; margin: 0 0 0.6rem 0 !important; padding: 0 !important; font-size: 1.9rem;}
    .slide-list {font-size: 1.25rem; line-height: 1.7; margin: 0.4rem 0 0.8rem 1.2rem;}
    .slide-table {border-collapse: collapse; width: 100%; font-size: 1.05rem; margin-top: 0.8rem;}
    .slide-table th {color: #E3BE85 !important; font-family: 'Playfair Display', Georgia, serif; text-align: left; padding: 8px 12px;}
    .slide-table td {border-top: 1px solid #ECEEF2; padding: 8px 12px; vertical-align: top;}
    .code {background: #F5F5F3; border-radius: 8px; padding: 10px 14px; font-family: monospace; font-size: 0.95rem;}
    .thanks {font-size: 1.8rem; color: #1D1D1B; font-weight: 700; margin-top: 1.2rem;}
    .slide-title-page {text-align: center; padding: 60px 20px; border-radius: 16px;}
    .slide-title-page, .slide-title-page div {color: #FFFFFF !important;}
    .slide-title-page .big {font-size: 2.6rem; font-weight: 700;}
    .slide-title-page .sub {font-size: 1.4rem; margin-top: 14px; opacity: 0.95;}
    .slide-title-page .who {font-size: 1.15rem; margin-top: 34px; opacity: 0.9;}
    .news-wrap {overflow-x: auto; border: 1px solid #E3E6EB; border-radius: 10px;}
    .news-table {border-collapse: collapse; width: 100%; font-size: 0.9rem;}
    .news-table th {color: #E3BE85 !important; text-align: left; padding: 8px 10px;}
    .news-table td {padding: 7px 10px; border-top: 1px solid #ECEEF2; background: #fff;}
    .news-table tr:nth-child(even) td {background: #F8F9FA;}
    .news-table a {color: #1D1D1B !important; font-weight: 600;}
    [data-testid="stMetric"] {background: linear-gradient(180deg, #FBF3E4 0%, #F3E7D3 100%); border: 1px solid #E3E6EB; border-radius: 12px; padding: 14px 18px;}
    [data-testid="stSidebar"] {border-right: 1px solid #E3E6EB;}
    [data-testid="stAlert"] {border-radius: 10px;}
    </style>
    """,
    unsafe_allow_html=True,
)


NEWS_URL = "https://newsdata.io/api/1/latest"
NEWS_FILE = Path(__file__).parent / "news_history.csv"  # grows every time you run the app
NEWS_COLUMNS = ["article_id", "title", "link", "source", "published", "label", "score", "method"]


# =====================================================================
# PART A - LOAD DATA (results are cached so we do not waste free API calls)
# =====================================================================
@st.cache_data(ttl=3600, show_spinner="Downloading share prices from Yahoo Finance...")
def load_prices(period):
    """Daily closing prices for every Kuwaiti bank that works, plus Brent oil."""
    prices, failed = {}, []
    for bank, tickers in BANKS.items():
        series = None
        for ticker in tickers:  # try each possible ticker until one works
            try:
                history = yf.Ticker(ticker).history(period=period)
                if history is not None and not history.empty:
                    candidate = history["Close"].dropna()
                    if not candidate.empty:
                        candidate.index = pd.DatetimeIndex(candidate.index).tz_localize(None).normalize()
                        series = candidate
                        break
            except Exception:
                continue
        if series is None:
            failed.append(bank)
        else:
            prices[bank] = series
    oil = None
    try:
        history = yf.Ticker(BRENT_TICKER).history(period=period)
        if history is not None and not history.empty:
            oil = history["Close"].dropna()
            oil.index = pd.DatetimeIndex(oil.index).tz_localize(None).normalize()
    except Exception:
        oil = None
    fetched_at = pd.Timestamp.now(tz="Asia/Kuwait")  # when this download happened (Kuwait time)
    return pd.DataFrame(prices), oil, failed, fetched_at


@st.cache_data(ttl=6 * 3600, show_spinner="Downloading data from FRED...")
def load_fred(series_id, fred_key):
    """One series from FRED, the St. Louis Fed's free official data API (e.g. Brent oil, US interest rate)."""
    try:
        if fred_key:
            reply = requests.get(
                "https://api.stlouisfed.org/fred/series/observations",
                params={"series_id": series_id, "api_key": fred_key, "file_type": "json", "observation_start": "2015-01-01"},
                timeout=20,
            )
            reply.raise_for_status()
            rows = reply.json().get("observations", [])
            series = pd.Series({pd.Timestamp(r["date"]): r["value"] for r in rows})
        else:
            reply = requests.get(
                "https://fred.stlouisfed.org/graph/fredgraph.csv", params={"id": series_id, "cosd": "2015-01-01"}, timeout=20
            )
            reply.raise_for_status()
            from io import StringIO

            table = pd.read_csv(StringIO(reply.text))
            series = pd.Series(table.iloc[:, 1].values, index=pd.to_datetime(table.iloc[:, 0]))
        series = pd.to_numeric(series, errors="coerce").dropna().sort_index()  # FRED marks missing days with "."
        return series if not series.empty else None
    except Exception:
        return None


@st.cache_data(ttl=24 * 3600, show_spinner="Downloading macro data from the World Bank...")
def load_worldbank():
    """One yearly series per indicator for Kuwait."""
    results, problems = {}, []
    for label, code in WB_INDICATORS.items():
        url = f"https://api.worldbank.org/v2/country/KWT/indicator/{code}"
        try:
            reply = requests.get(
                url, params={"format": "json", "per_page": 100, "date": "2005:2030"}, timeout=20
            )
            reply.raise_for_status()
            data = reply.json()
            rows = data[1] if len(data) > 1 and data[1] else []
            values = {int(r["date"]): r["value"] for r in rows if r["value"] is not None}
            series = pd.Series(values, dtype="float64").sort_index()
            last_year = WB_LAST_RELIABLE_YEAR.get(label)
            if last_year:  # cut off years where the World Bank series breaks (see config.py)
                series = series[series.index <= last_year]
            results[label] = series
        except Exception as err:
            results[label] = pd.Series(dtype="float64")
            problems.append(f"{label}: {err}")
    return results, problems


def _has_word(text, words):
    """True if any word appears at the start of a word in the text (so 'oil' does not match 'boiled')."""
    return any(re.search(r"\b" + re.escape(w), text) for w in words)


def is_relevant(title, description=""):
    """Keep headlines about Kuwaiti/Gulf finance; drop unrelated stories the search let through.

    Both the place/bank name and a finance word must be in the headline itself, so stories that only
    mention Kuwait or banking in passing in the article text are dropped.
    """
    t = (title or "").lower()
    if _has_word(t, NEWS_EXCLUDE_WORDS):
        return False
    if _has_word(t, NEWS_BANK_WORDS):
        return True
    return _has_word(t, NEWS_PLACE_WORDS) and _has_word(t, NEWS_FINANCE_WORDS)


@st.cache_data(ttl=6 * 3600, show_spinner="Fetching news from NewsData.io...")
def fetch_news(api_key):
    """Latest English news about Kuwaiti banks and the economy."""
    rows, problems = [], []
    for query in NEWS_QUERIES:
        page = None
        for _ in range(2):  # at most 2 pages per query keeps us inside the free daily limit
            params = {"apikey": api_key, "q": query, "language": "en"}
            if page:
                params["page"] = page
            try:
                data = requests.get(NEWS_URL, params=params, timeout=20).json()
            except Exception as err:
                problems.append(f"Could not reach NewsData.io ({err}).")
                break
            if data.get("status") != "success":
                results = data.get("results")
                message = results.get("message") if isinstance(results, dict) else None
                problems.append(f"NewsData.io said: {message or 'unknown error'}")
                break
            for article in data.get("results", []):
                if not article.get("title"):
                    continue
                if not is_relevant(article["title"], article.get("description") or ""):
                    continue
                rows.append(
                    {
                        "article_id": article.get("article_id") or article.get("link"),
                        "title": article["title"].strip(),
                        "link": article.get("link"),
                        "source": article.get("source_name") or article.get("source_id"),
                        "published": article.get("pubDate"),
                    }
                )
            page = data.get("nextPage")
            if not page:
                break
    return rows, problems


def get_fred_key():
    """Optional free FRED key, from Streamlit secrets or an environment variable."""
    try:
        key = st.secrets["FRED_API_KEY"]
        if key:
            return key
    except Exception:
        pass
    return os.environ.get("FRED_API_KEY", "")


def get_api_key():
    """Look for the NewsData key in Streamlit secrets, then in an environment variable."""
    try:
        key = st.secrets["NEWSDATA_API_KEY"]
        if key:
            return key
    except Exception:
        pass
    return os.environ.get("NEWSDATA_API_KEY", "")


# =====================================================================
# PART B - SENTIMENT (positive / negative / neutral)
# =====================================================================
@st.cache_resource(show_spinner="Loading the FinBERT model (the first time can take a few minutes)...")
def load_finbert():
    from transformers import pipeline

    return pipeline("text-classification", model="ProsusAI/finbert")


def score_texts(texts, method):
    """Returns (labels, scores, method_used). Score runs from -1 (very negative) to +1 (very positive)."""
    if method == "FinBERT":
        try:
            classifier = load_finbert()
            results = classifier(texts, truncation=True, max_length=128, batch_size=16)
            labels = [r["label"].lower() for r in results]
            scores = [
                r["score"] if r["label"].lower() == "positive"
                else -r["score"] if r["label"].lower() == "negative"
                else 0.0
                for r in results
            ]
            return labels, scores, "FinBERT"
        except Exception as err:
            st.session_state["finbert_failed"] = True
            st.warning(f"FinBERT could not run ({err}). Using the simpler VADER method instead.")
    from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

    analyzer = SentimentIntensityAnalyzer()
    analyzer.lexicon.update(FINANCE_LEXICON)  # finance words VADER's general word list gets wrong (see config.py)
    labels, scores = [], []
    for text in texts:
        compound = analyzer.polarity_scores(text)["compound"]
        scores.append(compound)
        labels.append("positive" if compound >= 0.05 else "negative" if compound <= -0.05 else "neutral")
    return labels, scores, "VADER"


def build_news_table(rows, method):
    """Merge today's articles with the saved history, score the new ones, save the file."""
    if NEWS_FILE.exists():
        old = pd.read_csv(NEWS_FILE)
        old = old[old["title"].apply(is_relevant)]  # drop earlier off-topic headlines
    else:
        old = pd.DataFrame(columns=NEWS_COLUMNS)
    new = pd.DataFrame(rows, columns=NEWS_COLUMNS) if rows else pd.DataFrame(columns=NEWS_COLUMNS)
    df = pd.concat([old, new], ignore_index=True)
    if not df.empty:
        df = df[df["title"].apply(is_relevant)]  # same filter for cached and new headlines
    if df.empty:
        return df
    df = df.drop_duplicates(subset="article_id", keep="first")
    # the same story often appears with a prefix like "Mideast Stocks: ..." or from several outlets
    key = df["title"].str.lower().str.replace(r"^[^:]{0,30}:\s*", "", regex=True).str.replace(r"[^a-z0-9 ]", "", regex=True).str.strip()
    df = df[~key.duplicated(keep="first")]
    df["published"] = pd.to_datetime(df["published"], errors="coerce")
    method_tag = method + "+finance" if method == "VADER" else method  # re-score old VADER rows with the finance words
    need = df["label"].isna() | (df["method"] != method_tag)
    if need.any():
        labels, scores, used = score_texts(df.loc[need, "title"].tolist(), method)
        df.loc[need, "label"] = labels
        df.loc[need, "score"] = scores
        df.loc[need, "method"] = used + "+finance" if used == "VADER" else used
    df["score"] = pd.to_numeric(df["score"], errors="coerce")
    df.to_csv(NEWS_FILE, index=False)
    return df.sort_values("published", ascending=False).reset_index(drop=True)


# =====================================================================
# PART C - HELPERS
# =====================================================================
def source_link(links):
    """Small 'open the original data' links shown at the top right of a chart, next to its camera/toolbar."""
    html_links = " · ".join(f"<a href='{html.escape(u)}' target='_blank' rel='noopener'>{html.escape(t)} ↗</a>" for t, u in links)
    st.markdown(f"<div class='src-link'>Source: {html_links}</div>", unsafe_allow_html=True)


def yahoo_url(bank):
    return f"https://finance.yahoo.com/quote/{BANKS[bank][0]}/"


WB_URL = "https://data.worldbank.org/indicator/{code}?locations=KW"


def chart_note(text):
    """One short line directly under a single chart: what this graph shows."""
    st.markdown("<div class='chart-note'><span class='chart-note-k'>This graph</span> " + text + "</div>", unsafe_allow_html=True)


def note(text, title="How it all connects"):
    """Summary box under each section's graphs (plain HTML so the colours are fully controlled)."""
    st.markdown(
        f"<div class='note-box'><div class='note-title'>{title}</div><ul class='note-list'>"
        + "".join(f"<li>{html.escape(x.strip())}</li>" for x in re.split(r"(?<!St\.)(?<=[.!?])\s+(?=[A-Z0-9(])", text.strip()) if x.strip())
        + "</ul></div>",
        unsafe_allow_html=True,
    )


def pct_change(series):
    series = series.dropna()
    if len(series) < 2:
        return None
    return (series.iloc[-1] / series.iloc[0] - 1) * 100


def correlation_sentence(prices, banks, oil):
    """One sentence with the weekly correlation with oil for every selected bank."""
    parts = []
    for bank in banks:
        c = oil_correlation(prices[bank].dropna(), oil)
        if c is not None:
            parts.append(f"{bank} {c:+.2f}")
    if not parts:
        return ""
    return "Link with oil for each bank: " + ", ".join(parts) + " (0 = no link, +1 = same direction, -1 = opposite)."


def oil_correlation(bank_series, oil):
    """Correlation of WEEKLY returns (weekly smooths out Kuwait's Sun-Thu vs Mon-Fri trading days)."""
    joined = pd.concat([bank_series, oil], axis=1, join="inner").dropna()
    weekly = joined.resample("W").last().pct_change().dropna()
    if len(weekly) < 15:
        return None
    return weekly.iloc[:, 0].corr(weekly.iloc[:, 1])


# =====================================================================
# PART D - THE PAGE
# =====================================================================
# ---- Phone page for the in-class game (opened from the QR code, address ends in ?play=1) ----
if st.query_params.get("play") == "1":
    render_phone(score_texts)
    st.stop()

st.markdown(
    f"""
    <div class="hero" style="display:flex;align-items:center;gap:22px">
      <div style="flex:none">{LOGO_SVG}</div>
      <div>
        <div class="hero-kicker">MARKET INTELLIGENCE · KUWAIT</div>
        <h1>Kuwait Banking Monitor</h1>
        <p>Share prices, oil, the economy and news sentiment for Kuwait's listed banks, in one live view.</p>
        <p class="hero-src">Data: Yahoo Finance (share prices and Brent oil) · FRED (US interest rate) · World Bank · NewsData.io</p>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)


def footer():
    st.markdown(
        "<div class='footer'>Kuwait Banking Monitor · Built by Sara Alkanderi &amp; Dana Almusallam for MBA 551 Managerial Economics · "
        "For education only, not investment advice.</div>",
        unsafe_allow_html=True,
    )

# ---- Sidebar controls ----
st.sidebar.markdown(
    f"<div class='side-brand'><img src='{LOGO_URI}' width='46' height='46' alt='logo'>"
    "<div><div class='side-name'>Kuwait Banking Monitor</div><div class='side-tag'>MBA 551 · Live market view</div></div></div>",
    unsafe_allow_html=True,
)
view = st.sidebar.radio(
    "Menu", [LIVE_VIEW, OVERVIEW_VIEW, SLIDE_VIEW, VIDEO_VIEW, GAME_VIEW], key="view",
    help="Presentation order: overview, slides, how-to video, then the class game.",
)

# opening the slides starts them from slide 1, playing by themselves with voice
if view == SLIDE_VIEW and st.session_state.get("_last_view") != SLIDE_VIEW:
    st.session_state["slide"] = 1
    st.session_state["autoplay"] = True
st.session_state["_last_view"] = view

if view == OVERVIEW_VIEW:
    render_overview()
    footer()
    st.stop()

if view == GAME_VIEW:
    render_host()
    footer()
    st.stop()

# ---------------------------------------------------------------------
# HOW-TO VIDEO - a narrated walkthrough of the dashboard and the slides
# ---------------------------------------------------------------------
if view == VIDEO_VIEW:
    st.header("How to use this dashboard (video)")
    st.markdown(
        "<div class='note-box'>A narrated, 1.5-minute walkthrough in English: the live data line and key numbers, the sidebar controls, "
        "the five dashboard sections, the overview and slides, and the Market Buzz class game. Press play and turn on your sound.</div>",
        unsafe_allow_html=True,
    )
    video_file = Path(__file__).parent / "media" / "how_to_use_dashboard.mp4"
    if video_file.exists():
        st.video(str(video_file))
    else:
        st.info("The video file is missing from the media folder.")
    footer()
    st.stop()
st.sidebar.markdown("<div class='side-section'>Controls</div>", unsafe_allow_html=True)
period_label = st.sidebar.selectbox("Share price period", ["6 months", "1 year", "3 years", "5 years"], index=1)
period = {"6 months": "6mo", "1 year": "1y", "3 years": "3y", "5 years": "5y"}[period_label]

finbert_installed = importlib.util.find_spec("transformers") is not None and importlib.util.find_spec("torch") is not None
if finbert_installed:
    method_choice = st.sidebar.radio("Sentiment method", ["FinBERT", "VADER"], help="FinBERT is trained on financial text. VADER is a simpler backup.")
else:
    method_choice = "VADER"
    st.sidebar.markdown("<div class='side-chip'>News mood scored with <b>VADER</b> + finance words</div>", unsafe_allow_html=True)
effective_method = "VADER" if method_choice == "VADER" or st.session_state.get("finbert_failed") else "FinBERT"

api_key = get_api_key()
if not api_key:
    api_key = st.sidebar.text_input("NewsData.io API key", type="password", help="Used only while this page is open. It is not saved.")

if st.sidebar.button("⟳  Refresh all data", width="stretch"):
    st.cache_data.clear()
    st.rerun()

# ---- Load everything ----
prices, oil, failed_banks, fetched_at = load_prices(period)
macro, macro_problems = load_worldbank()
fred_oil = load_fred(FRED_BRENT_SERIES, get_fred_key())
us_rate = load_fred(FRED_US_RATE_SERIES, get_fred_key())
oil_source = "Yahoo Finance"
oil_live = oil  # Yahoo Finance Brent futures (BZ=F): newest price, used for the key number and the ticker
# Yahoo Finance Brent futures are the most up to date, so they are used first; FRED (updated with a delay) is the backup.
if (oil is None or len(oil.dropna()) < 2) and fred_oil is not None and not prices.empty:
    start = prices.index.min()
    if not fred_oil[fred_oil.index >= start].empty:
        oil, oil_source = fred_oil[fred_oil.index >= start], "FRED"

if prices.empty:
    st.error("No share price data could be loaded from Yahoo Finance. Check your internet connection and press 'Refresh all data'.")
    st.stop()

selected = st.sidebar.multiselect("Banks to show", list(prices.columns), default=list(prices.columns)[:3])
if failed_banks:
    st.sidebar.caption("No Yahoo Finance data for: " + ", ".join(failed_banks))
if not selected:
    st.warning("Pick at least one bank in the sidebar.")
    st.stop()

# ---- Price ticker: every bank's latest price and daily change ----
items = []
for bank in prices.columns:
    ser = prices[bank].dropna()
    if len(ser) >= 2:
        chg = (ser.iloc[-1] / ser.iloc[-2] - 1) * 100
        short = bank.split("(")[-1].rstrip(")") if "(" in bank else bank
        cls, arrow = ("up", "▲") if chg >= 0 else ("dn", "▼")
        items.append(f"<span class='tk'><span class='nm'>{html.escape(short)}</span> <b>{ser.iloc[-1]:,.0f}</b> <span class='{cls}'>{arrow} {chg:+.2f}%</span></span>")
_oil_tk = oil_live if oil_live is not None and len(oil_live.dropna()) >= 2 else oil
if _oil_tk is not None and len(_oil_tk.dropna()) >= 2:
    o_ = _oil_tk.dropna(); chg = (o_.iloc[-1] / o_.iloc[-2] - 1) * 100
    cls, arrow = ("up", "▲") if chg >= 0 else ("dn", "▼")
    items.append(f"<span class='tk'><span class='nm'>BRENT</span> <b>${o_.iloc[-1]:,.2f}</b> <span class='{cls}'>{arrow} {chg:+.2f}%</span></span>")
if items:
    st.markdown("<div class='ticker'><div class='ticker-track'>" + "".join(items * 2) + "</div></div>", unsafe_allow_html=True)

# ---- Live data status: shows the data follows the market every day ----
last_trading_day = prices.index.max()
st.markdown(
    "<div class='live-bar'><span class='live-pill'><span class='live-dot'></span>LIVE DATA</span>"
    f"<div class='live-main'><span class='live-k'>Latest share prices</span> <span class='live-v'>{last_trading_day:%A %d %B %Y}</span>"
    f"<span class='live-sep'>·</span><span class='live-k'>Downloaded</span> <span class='live-v'>{fetched_at:%d %B %Y, %H:%M}</span> <span class='live-k'>Kuwait time</span></div>"
    "<div class='live-sub'>Share prices refresh every hour, news every 6 hours and World Bank data every day. "
    "Press <b>Refresh all data</b> in the sidebar to update now.</div></div>",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------
# PRESENTATION VIEW - slides inside the same website
# ---------------------------------------------------------------------
if view == SLIDE_VIEW:
    slide_news = pd.DataFrame()
    if api_key:
        slide_rows, _ = fetch_news(api_key)
        slide_news = build_news_table(slide_rows, effective_method)
        slide_news = slide_news.dropna(subset=["published"]).copy() if not slide_news.empty else slide_news
    render_slides(
        {
            "prices": prices, "oil": oil, "macro": macro, "selected": selected, "news": slide_news,
            "method": effective_method, "pct_change": pct_change, "oil_correlation": oil_correlation,
            "correlation_sentence": correlation_sentence, "oil_source": oil_source, "qr": game_qr(),
        }
    )
    footer()
    st.stop()

# ---- How-to video, right inside the live dashboard ----
with st.expander("▶ New here? Watch the 1.5-minute video on how to use this dashboard (English, with sound)"):
    how_to = Path(__file__).parent / "media" / "how_to_use_dashboard.mp4"
    if how_to.exists():
        st.video(str(how_to))

# ---- Key numbers strip ----
news = pd.DataFrame()
news_problems = []
if api_key:
    rows, news_problems = fetch_news(api_key)
    news = build_news_table(rows, effective_method)
kpi = st.columns(4)
p0 = prices[first_bank_kpi := selected[0]].dropna()
if len(p0) >= 2:
    kpi[0].metric(f"{first_bank_kpi.split('(')[-1].rstrip(')')} share price", f"{p0.iloc[-1]:,.0f} fils", f"{(p0.iloc[-1] / p0.iloc[-2] - 1) * 100:+.2f}% on the day")
_oil_kpi = oil_live if oil_live is not None and len(oil_live.dropna()) >= 2 else oil
if _oil_kpi is not None and len(_oil_kpi.dropna()) >= 2:
    o = _oil_kpi.dropna()
    kpi[1].metric(f"Brent oil ({o.index[-1]:%d %b})", f"${o.iloc[-1]:,.2f}", f"{(o.iloc[-1] / o.iloc[-2] - 1) * 100:+.2f}% on the day")
if not news.empty:
    avg = news["score"].mean()
    kpi[2].metric("News mood", "Positive" if avg > 0.1 else "Negative" if avg < -0.1 else "Mixed", f"{avg:+.2f} average score", delta_color="off")
npl_kpi = macro.get("Non-performing loans (% of total loans)", pd.Series(dtype="float64"))
if not npl_kpi.empty:
    kpi[3].metric("Bad loans (NPL)", f"{npl_kpi.iloc[-1]:.2f}%", f"{npl_kpi.iloc[-1] - npl_kpi.iloc[-2]:+.2f} pts vs {npl_kpi.index[-2]}" if len(npl_kpi) > 1 else None, delta_color="inverse")

# ---------------------------------------------------------------------
# SECTION 1 - Share prices with Brent oil
# ---------------------------------------------------------------------
st.header("1. Bank share prices and the oil price")
source_link([(b.split("(")[-1].rstrip(")") if "(" in b else b, yahoo_url(b)) for b in selected]
            + [("Brent oil", "https://finance.yahoo.com/quote/BZ=F/" if oil_source == "Yahoo Finance" else "https://fred.stlouisfed.org/series/DCOILBRENTEU")])
fig = go.Figure()
for bank in selected:
    series = prices[bank].dropna()
    fig.add_trace(go.Scatter(x=series.index, y=series / series.iloc[0] * 100, name=bank, mode="lines"))
if oil is not None and not oil.empty:
    fig.add_trace(
        go.Scatter(x=oil.index, y=oil / oil.iloc[0] * 100, name=f"Brent oil ({oil_source})", mode="lines", line=dict(color="#4A5560", dash="dash"))
    )
fig.update_layout(yaxis_title="Index (start of period = 100)", hovermode="x unified", legend=dict(orientation="h", y=-0.2), height=450)
st.plotly_chart(fig, theme=None)
chart_note("Every line starts at 100, so you can compare banks fairly. Above 100 = the price rose since the start; the dashed line is Brent oil.")

first_bank = selected[0]
bank_move = pct_change(prices[first_bank])
text = f"{first_bank} moved {bank_move:+.1f}% in this period." if bank_move is not None else ""
if oil is not None and not oil.empty:
    oil_move = pct_change(oil)
    corr = oil_correlation(prices[first_bank].dropna(), oil)
    text += f" Brent oil moved {oil_move:+.1f}%."
    if corr is None:
        text += " Not enough data yet to measure the link with oil."
    elif abs(corr) < 0.2:
        text += f" Link with oil: {corr:.2f}, which is weak. Local factors (interest rates, profits, loans) mattered more than oil."
    elif corr > 0:
        text += f" Link with oil: {corr:.2f}. The bank tended to rise when oil rose, because oil money supports spending, deposits and loans."
    else:
        text += f" Link with oil: {corr:.2f}. The bank tended to move opposite to oil in this period."
if oil is not None and not oil.empty and len(selected) > 1:
    text += " " + correlation_sentence(prices, selected, oil)
note(
    text + " All prices start at 100, so banks can be compared fairly. "
    f"Share prices come from Yahoo Finance; Brent oil comes from {oil_source}"
    + (" (the St. Louis Fed's free official data API)." if oil_source == "FRED" else " (Brent futures, updated during the trading day).")
)

# ---------------------------------------------------------------------
# SECTION 2 - Macro indicators
# ---------------------------------------------------------------------
st.header("2. Kuwait macro and banking indicators (World Bank)")
MACRO_NOTES = {
    "GDP growth (% per year)": "How fast Kuwait's economy grows each year. Faster growth means more demand for loans.",
    "Inflation, consumer prices (% per year)": "How fast prices rise. Higher inflation usually pushes interest rates up.",
    "Domestic credit to private sector by banks (% of GDP)": "How much banks lend to firms and families, compared with the size of the economy. Shown up to 2019, because the later data changed method.",
    "Lending interest rate (%)": "The average rate banks charge on loans: the price of credit.",
    "Interest rate spread: lending minus deposit (%)": "Lending rate minus deposit rate: roughly the banks' profit margin on each dinar lent.",
    "Non-performing loans (% of total loans)": "The share of loans that are not being repaid. Lower means healthier banks.",
    "Bank capital to assets (%)": "The banks' own money as a share of everything they hold: their safety cushion against losses.",
    "Broad money (% of GDP)": "Money in the economy, mostly bank deposits: the banks' main source of funds.",
}
columns = st.columns(2)
latest_lines = []
for i, (label, series) in enumerate(macro.items()):
    with columns[i % 2]:
        if series.empty:
            st.warning(f"No World Bank data available for: {label}")
            continue
        source_link([("World Bank", WB_URL.format(code=WB_INDICATORS[label]))])
        chart = go.Figure(go.Scatter(x=series.index, y=series.values, mode="lines+markers"))
        chart.update_layout(title=label, height=260, margin=dict(t=50, b=20))
        st.plotly_chart(chart, theme=None)
        chart_note(MACRO_NOTES.get(label, "") + f" <b>Latest: {series.iloc[-1]:.2f} ({series.index[-1]}).</b>")
        latest_lines.append(f"{label}: {series.iloc[-1]:.2f} ({series.index[-1]})")
if macro_problems:
    st.caption("Some indicators failed to download: " + "; ".join(macro_problems))

# Kuwait's lending rate next to the US policy rate: the price of credit in Kuwait follows US rates
kw_lending = macro.get("Lending interest rate (%)", pd.Series(dtype="float64"))
us_yearly = us_rate.groupby(us_rate.index.year).mean() if us_rate is not None and not us_rate.empty else pd.Series(dtype="float64")
us_yearly = us_yearly[us_yearly.index >= 2005]
rate_line = ""
if not kw_lending.empty and not us_yearly.empty:
    source_link([("World Bank lending rate", WB_URL.format(code="FR.INR.LEND")), ("FRED US rate", "https://fred.stlouisfed.org/series/FEDFUNDS")])
    rate_chart = go.Figure()
    rate_chart.add_trace(go.Scatter(x=kw_lending.index, y=kw_lending.values, name="Kuwait lending rate (World Bank)", mode="lines+markers"))
    rate_chart.add_trace(go.Scatter(x=us_yearly.index, y=us_yearly.values, name="US federal funds rate, yearly average (FRED)", mode="lines+markers", line=dict(color="#4A5560", dash="dash")))
    rate_chart.update_layout(title="Price of credit: Kuwait lending rate vs the US policy rate (%)", height=320, margin=dict(t=50, b=20), legend=dict(orientation="h", y=-0.25))
    st.plotly_chart(rate_chart, theme=None)
    chart_note("Kuwait's lending rate (solid) next to the US policy rate (dashed). When US rates rise, Kuwaiti loans usually get more expensive too.")
    both = pd.concat([kw_lending, us_yearly], axis=1, join="inner").dropna()
    if len(both) >= 5:
        rate_corr = both.iloc[:, 0].corr(both.iloc[:, 1])
        rate_line = (
            f"Kuwait's rates follow US rates (correlation {rate_corr:.2f}, {both.index.min()}-{both.index.max()}), because the dinar is linked mostly to the US dollar. "
        )
note(
    "A growing economy needs more loans; higher inflation pushes interest rates up. "
    "Interest rates are the price of loans; the gap between loan and deposit rates is the banks' profit. "
    "Few bad loans + strong capital = safe banks that can keep lending. "
    "Deposits (broad money) are the money banks lend out. "
    + rate_line
    + "Central Bank of Kuwait rate decisions are followed through the news in sections 3 and 4. "
    "World Bank data is yearly and late, so it shows the long-term trend. "
    + (
        "Credit data stops in 2019 because of a change in how it is measured. "
        if WB_LAST_RELIABLE_YEAR
        else ""
    )
)

# ---------------------------------------------------------------------
# SECTION 3 - News sentiment
# ---------------------------------------------------------------------
st.header("3. News sentiment and share prices")
if not api_key:
    st.warning("Add your NewsData.io API key in the sidebar to switch on the news and sentiment sections.")
else:
    for problem in news_problems:
        st.warning(problem)

if news.empty:
    st.info("No news articles available yet.")
else:
    news = news.dropna(subset=["published"]).copy()
    news["date"] = news["published"].dt.normalize()
    daily = news.groupby("date").agg(avg_sentiment=("score", "mean"), articles=("title", "count"))

    source_link([("NewsData.io", "https://newsdata.io/"), (first_bank.split("(")[-1].rstrip(")") if "(" in first_bank else first_bank, yahoo_url(first_bank))])
    chart = make_subplots(specs=[[{"secondary_y": True}]])
    chart.add_trace(go.Bar(x=daily.index, y=daily["avg_sentiment"], name="Average sentiment", marker_color=["#2E9D63" if v > 0.05 else "#C8414F" if v < -0.05 else "#C5944B" for v in daily["avg_sentiment"]], opacity=0.85, text=[f"{v:+.2f}" for v in daily["avg_sentiment"]], textposition="outside", width=0.6 * 86400000), secondary_y=False)
    window_start = daily.index.min() - pd.Timedelta(days=5)
    price_window = prices[first_bank].dropna()
    price_window = price_window[price_window.index >= window_start]
    if not price_window.empty:
        chart.add_trace(go.Scatter(x=price_window.index, y=price_window.values, name=f"{first_bank} price", mode="lines", line=dict(color="#4A5560")), secondary_y=True)
    chart.update_yaxes(title_text="Sentiment (-1 to +1)", range=[-1, 1], secondary_y=False)
    chart.update_yaxes(title_text="Share price (fils)", secondary_y=True)
    chart.update_layout(height=420, hovermode="x unified", legend=dict(orientation="h", y=-0.2))
    chart.update_xaxes(tickformat="%d %b", dtick=86400000, range=[window_start - pd.Timedelta(hours=12), daily.index.max() + pd.Timedelta(hours=18)])
    st.plotly_chart(chart, theme=None)
    chart_note("Bars: the average mood of each day's headlines (-1 = bad news, +1 = good news). Line: the share price, to see whether mood and price move together.")

    # Headlines by mood: split by day when there are several days, otherwise one bar per mood
    mood_colours = {"positive": "#2E9D63", "neutral": "#9AA3AD", "negative": "#C8414F"}
    by_day = news.groupby(["date", "label"]).size().unstack(fill_value=0)
    source_link([("NewsData.io", "https://newsdata.io/")])
    volume = go.Figure()
    if len(by_day) >= 3:
        for lab in ["positive", "neutral", "negative"]:
            if lab in by_day:
                volume.add_trace(go.Bar(x=by_day.index, y=by_day[lab], name=lab.capitalize(), marker_color=mood_colours[lab]))
        volume.update_layout(barmode="stack", title="Headlines per day, by mood", height=280, margin=dict(t=50, b=20), legend=dict(orientation="h", y=-0.25))
        volume.update_xaxes(tickformat="%d %b", dtick=86400000)
        volume.update_yaxes(dtick=1, rangemode="tozero", title_text="Headlines")
        vol_text = "How many headlines appeared each day, coloured by mood. A tall day full of red means a wave of bad news."
    else:
        counts_ = news["label"].value_counts()
        labs = ["positive", "neutral", "negative"]
        vals = [int(counts_.get(l, 0)) for l in labs]
        volume.add_trace(go.Bar(x=vals, y=[l.capitalize() for l in labs], orientation="h", marker_color=[mood_colours[l] for l in labs],
                                text=vals, textposition="outside", showlegend=False))
        volume.update_layout(title=f"Headlines by mood ({len(news)} recent Kuwait banking and economy headlines)", height=240, margin=dict(t=50, b=20, l=90))
        volume.update_xaxes(dtick=1, rangemode="tozero", title_text="Number of headlines")
        volume.update_yaxes(autorange="reversed")
        vol_text = "How many of the recent headlines are good, neutral or bad news. More green than red means the mood around the banks is positive."
    st.plotly_chart(volume, theme=None)
    chart_note(vol_text)

    mean_score = news["score"].mean()
    mood = "mostly positive" if mean_score > 0.1 else "mostly negative" if mean_score < -0.1 else "mixed or neutral"
    counts = news["label"].value_counts()
    note(
        f"{len(news)} headlines, average mood {mean_score:+.2f}: {mood} "
        f"({counts.get('positive', 0)} good, {counts.get('neutral', 0)} neutral, {counts.get('negative', 0)} bad). "
        f"Scored with {effective_method}" + (" plus finance words we added. " if effective_method == "VADER" else ". ")
        + "A sudden drop in mood can warn of trouble before share prices move. "
        "The free news plan only gives recent days, so the history grows every day."
    )

# ---------------------------------------------------------------------
# SECTION 4 - Headlines table
# ---------------------------------------------------------------------
st.header("4. Recent headlines and their sentiment scores")
if news.empty:
    st.info("No headlines to show yet.")
else:
    table = news[["published", "title", "source", "label", "score", "link"]].head(50)
    colours = {"positive": "#0B7A3E", "negative": "#B42335", "neutral": "#5B6670"}
    body = ""
    for _, r in table.iterrows():
        when = r["published"].strftime("%Y-%m-%d %H:%M") if pd.notna(r["published"]) else ""
        label = str(r["label"])
        score = "" if pd.isna(r["score"]) else f"{r['score']:.2f}"
        link = f'<a href="{html.escape(str(r["link"]))}" target="_blank">Open</a>' if isinstance(r["link"], str) else ""
        body += (
            f"<tr><td>{when}</td><td>{html.escape(str(r['title']))}</td><td>{html.escape(str(r['source']))}</td>"
            f"<td><span class='pill pill-{html.escape(label)}'>{html.escape(label)}</span></td><td style='text-align:right;font-weight:600'>{score}</td><td>{link}</td></tr>"
        )
    st.markdown(
        "<div class='news-wrap'><table class='news-table'><thead><tr><th>Published</th><th>Headline</th><th>Source</th>"
        "<th>Sentiment</th><th>Score</th><th>Article</th></tr></thead><tbody>" + body + "</tbody></table></div>",
        unsafe_allow_html=True,
    )
    note("This table lists each news headline with its mood score. A score above 0 means positive news, below 0 means negative news, and around 0 means neutral.")

# ---------------------------------------------------------------------
# SECTION 5 - Volatility
# ---------------------------------------------------------------------
st.header("5. Share price volatility (30-day)")
returns = prices[selected].pct_change()
volatility = returns.rolling(30).std() * (252 ** 0.5) * 100  # annualised, in %
volatility = volatility.dropna(how="all")
if volatility.empty:
    st.info("Not enough price history to calculate 30-day volatility. Choose a longer period.")
else:
    metric_columns = st.columns(len(selected))
    for column, bank in zip(metric_columns, selected):
        latest = volatility[bank].dropna()
        column.metric(bank, f"{latest.iloc[-1]:.1f}%" if not latest.empty else "n/a")
    source_link([(b.split("(")[-1].rstrip(")") if "(" in b else b, yahoo_url(b)) for b in selected])
    vol_chart = go.Figure()
    for bank in selected:
        vol_chart.add_trace(go.Scatter(x=volatility.index, y=volatility[bank], name=bank, mode="lines"))
    vol_chart.update_layout(yaxis_title="Annualised volatility (%)", hovermode="x unified", legend=dict(orientation="h", y=-0.2), height=380)
    st.plotly_chart(vol_chart, theme=None)
    chart_note("How much each bank's price has been swinging over the last 30 days. A higher line means a riskier, more uncertain share.")
    note(
        "Volatility = how much a share price swings. Bigger swings mean more risk. "
        "Compare banks to see which one the market sees as the riskiest."
    )

footer()
