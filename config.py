"""
config.py - the settings in ONE place.

If a bank ticker does not work, or you want to add an indicator, change it here.
Both test_data.py and app.py read these settings.
"""

# Each bank has a list of possible Yahoo Finance tickers. The app tries them in
# order and uses the first one that returns prices. Banks with no working
# ticker are dropped automatically and listed in the sidebar.
BANKS = {
    "National Bank of Kuwait (NBK)": ["NBK.KW"],
    "Kuwait Finance House (KFH)": ["KFH.KW"],
    "Boubyan Bank": ["BOUBYAN.KW"],
    "Gulf Bank": ["GBK.KW"],
    "Burgan Bank": ["BURG.KW", "BURGAN.KW"],
    "Warba Bank": ["WARBABANK.KW", "WARB.KW"],
    "Al Ahli Bank of Kuwait (ABK)": ["ABKK.KW", "ABK.KW"],
    "Commercial Bank of Kuwait (CBK)": ["CBK.KW"],
    "Kuwait International Bank (KIB)": ["KIB.KW"],
}

# Brent crude oil futures on Yahoo Finance
BRENT_TICKER = "BZ=F"

# World Bank indicator codes (country code for Kuwait = KWT)
WB_INDICATORS = {
    "GDP growth (% per year)": "NY.GDP.MKTP.KD.ZG",
    "Inflation, consumer prices (% per year)": "FP.CPI.TOTL.ZG",
    "Domestic credit to private sector by banks (% of GDP)": "FD.AST.PRVT.GD.ZS",
    "Lending interest rate (%)": "FR.INR.LEND",
    "Interest rate spread: lending minus deposit (%)": "FR.INR.LNDP",
    "Non-performing loans (% of total loans)": "FB.AST.NPER.ZS",
    # Supply side: how much money and capital the banking system has to lend
    "Bank capital to assets (%)": "FB.BNK.CAPA.ZS",
    "Broad money (% of GDP)": "FM.LBL.BMNY.GD.ZS",
}

# FRED (Federal Reserve Bank of St. Louis): official free API. Brent crude, daily, US$ per barrel.
# With a free key (fred.stlouisfed.org -> My Account -> API Keys) saved as FRED_API_KEY in the
# Streamlit secrets, the app uses the FRED API. Without a key it uses FRED's public download link.
FRED_BRENT_SERIES = "DCOILBRENTEU"
# US federal funds rate (monthly, %). Kuwait's interest rates follow US rates closely.
FRED_US_RATE_SERIES = "FEDFUNDS"

# VADER is a general word list. These finance words are added so headlines such as
# "CBK warns banks of penalties" are not scored as positive. Scores run from -4 to +4.
FINANCE_LEXICON = {
    "warns": -2.0, "warning": -2.0, "penalty": -2.0, "penalties": -2.0, "fine": -1.0, "fined": -2.0,
    "default": -3.0, "defaults": -3.0, "losses": -2.0, "loss": -2.0, "downgrade": -2.5, "downgrades": -2.5,
    "falls": -1.5, "fall": -1.5, "drop": -1.5, "drops": -1.5, "slump": -2.5, "deficit": -1.5,
    "attack": -2.5, "war": -2.5, "sanctions": -2.0, "hike": -0.8, "hikes": -0.8,
    "profit": 2.0, "profits": 2.0, "earnings": 1.0, "upgrade": 2.0, "upgrades": 2.0, "growth": 1.5,
    "surplus": 1.5, "dividend": 1.5, "dividends": 1.5, "record": 1.0, "rises": 1.0, "gains": 1.5,
}

# Some World Bank series for Kuwait change abruptly (the bank-credit series falls from about
# 92% of GDP in 2019 to about 6% in 2020). That looks like a change in how the data is
# measured, not a real fall in lending, so we only show the series up to the last reliable year.
WB_LAST_RELIABLE_YEAR = {
    "Domestic credit to private sector by banks (% of GDP)": 2019,
}

# Relevance filter for headlines: NewsData.io search is loose, so we keep an article only if
# its title/summary mentions the region AND a finance topic (or names one of our banks).
NEWS_PLACE_WORDS = ["kuwait", "cbk", "central bank of kuwait", "boursa", "nbk", "kfh", "boubyan", "burgan", "warba", "gulf bank"]
NEWS_FINANCE_WORDS = [
    "bank", "loan", "credit", "interest rate", "economy", "economic", "oil", "brent", "stock",
    "share", "market", "sukuk", "financ", "inflation", "gdp", "dinar", "profit", "earnings",
    "investment", "lending", "deficit", "budget", "discount rate", "rate hike", "rate cut", "basis points",
]
NEWS_BANK_WORDS = ["boubyan", "burgan bank", "warba bank", "gulf bank", "kuwait finance house", "national bank of kuwait", "central bank of kuwait"]

# Retail promotions say little about a bank's finances, so we drop them
NEWS_EXCLUDE_WORDS = [
    "mastercard", "visa card", "cardholders", "% off", "discount at", "draw", "draws", "winners",
    "raffle", "giveaway", "promotion", "campaign", "blood donation", "awards", "honors", "honours",
    "employees", "awareness", "ramadan offer", "cashback", "football", "tournament", "marathon", "sponsor",
]

# NewsData.io search queries (the free plan returns recent English news only)
NEWS_QUERIES = [
    "Kuwait AND (bank OR banks OR banking)",
    "Kuwait AND (economy OR oil OR \"interest rates\" OR \"central bank\")",
    "NBK OR KFH OR Boubyan OR \"Burgan Bank\" OR \"Warba Bank\"",
    "\"Gulf Bank\" OR \"Boursa Kuwait\" OR \"Central Bank of Kuwait\" OR \"Kuwait Finance House\"",
]
