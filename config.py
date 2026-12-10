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
}

# Some World Bank series for Kuwait change abruptly (the bank-credit series falls from about
# 92% of GDP in 2019 to about 6% in 2020). That looks like a change in how the data is
# measured, not a real fall in lending, so we only show the series up to the last reliable year.
WB_LAST_RELIABLE_YEAR = {
    "Domestic credit to private sector by banks (% of GDP)": 2019,
}

# Relevance filter for headlines: NewsData.io search is loose, so we keep an article only if
# its title/summary mentions the region AND a finance topic (or names one of our banks).
NEWS_PLACE_WORDS = ["kuwait", "cbk", "central bank of", "gulf", "gcc", "boursa", "opec", "nbk", "kfh", "boubyan", "burgan", "warba", "gulf bank"]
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
    "employees", "awareness", "ramadan offer", "cashback",
]

# NewsData.io search queries (the free plan returns recent English news only)
NEWS_QUERIES = [
    "Kuwait AND (bank OR banks OR banking)",
    "Kuwait AND (economy OR oil OR \"interest rates\" OR \"central bank\")",
    "NBK OR KFH OR Boubyan OR \"Burgan Bank\" OR \"Warba Bank\"",
    "\"Gulf Bank\" OR \"Boursa Kuwait\" OR \"Central Bank of Kuwait\" OR \"Kuwait Finance House\"",
]
