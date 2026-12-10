"""
STAGE 1 - test the three free data sources BEFORE running the dashboard.

Run it with:   python test_data.py

It prints OK or FAIL for every bank ticker, every World Bank indicator and
NewsData.io. Your NewsData key is typed in hidden and is never saved.
"""
import getpass
import os

import requests
import yfinance as yf

from config import BANKS, BRENT_TICKER, NEWS_QUERIES, WB_INDICATORS

print("\n=== 1. YAHOO FINANCE (bank share prices and Brent oil) ===")
all_tickers = [t for options in BANKS.values() for t in options] + [BRENT_TICKER]
for ticker in all_tickers:
    try:
        history = yf.Ticker(ticker).history(period="1mo")
        if history.empty:
            print(f"  FAIL  {ticker}: no data returned")
        else:
            last = history["Close"].dropna().iloc[-1]
            print(f"  OK    {ticker}: {len(history)} trading days, last close {last:.3f}")
    except Exception as err:
        print(f"  FAIL  {ticker}: {err}")

print("\n=== 2. WORLD BANK (Kuwait macro indicators) ===")
for label, code in WB_INDICATORS.items():
    url = f"https://api.worldbank.org/v2/country/KWT/indicator/{code}"
    try:
        reply = requests.get(url, params={"format": "json", "per_page": 100, "date": "2005:2030"}, timeout=20)
        data = reply.json()
        rows = data[1] if len(data) > 1 and data[1] else []
        values = [(r["date"], r["value"]) for r in rows if r["value"] is not None]
        if values:
            print(f"  OK    {code} ({label}): {len(values)} years, latest {values[0][0]} = {values[0][1]:.2f}")
        else:
            print(f"  FAIL  {code} ({label}): the World Bank has no values for Kuwait")
    except Exception as err:
        print(f"  FAIL  {code} ({label}): {err}")

print("\n=== 3. NEWSDATA.IO (English news about Kuwaiti banks) ===")
key = os.environ.get("NEWSDATA_API_KEY") or getpass.getpass(
    "Paste your NewsData.io API key (hidden), or just press Enter to skip: "
)
if not key:
    print("  Skipped.")
else:
    for query in NEWS_QUERIES:
        try:
            reply = requests.get(
                "https://newsdata.io/api/1/latest",
                params={"apikey": key, "q": query, "language": "en"},
                timeout=20,
            ).json()
            if reply.get("status") == "success":
                articles = reply.get("results", [])
                print(f"  OK    '{query}': {len(articles)} articles")
                for article in articles[:3]:
                    print(f"          - {article.get('title')}")
            else:
                print(f"  FAIL  '{query}': {reply.get('results')}")
        except Exception as err:
            print(f"  FAIL  '{query}': {err}")

print("\nDone. Banks that print FAIL will simply be left out of the dashboard.\n")
