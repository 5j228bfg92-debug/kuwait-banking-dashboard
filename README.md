# Kuwaiti Banking Sector Dashboard (551 Managerial Economics)

## What is in this folder

| File | What it does |
| --- | --- |
| `config.py` | All settings in one place: bank tickers, World Bank indicator codes, news search words |
| `test_data.py` | Stage 1: checks that each free data source works |
| `app.py` | Stage 2 and 3: the dashboard itself |
| `requirements.txt` | The list of Python libraries to install |
| `news_history.csv` | Created automatically. Saves every headline and its sentiment score |

## Setup (once)

You need a laptop or desktop (Windows or Mac). Streamlit does not run on an iPad or phone.

1. Install Python from python.org/downloads. On Windows, tick "Add Python to PATH" during installation.
2. Put this folder somewhere easy, for example Documents.
3. Open a terminal in the folder.
   - Windows: open the folder, click the address bar, type `cmd`, press Enter.
   - Mac: right-click the folder and choose "New Terminal at Folder".
4. Install the libraries (takes a few minutes):
   `pip install -r requirements.txt`
   Optional, to use the FinBERT AI model on your own computer (large download):
   `pip install -r requirements-finbert.txt`
   If `pip` is not found, use `python -m pip install -r requirements.txt` (Windows) or `python3 -m pip install -r requirements.txt` (Mac).

## Stage 1: test the data sources

Run: `python test_data.py` (Mac: `python3 test_data.py`)

You should see OK next to NBK.KW, Brent oil, the World Bank indicators and NewsData.io. Banks that print FAIL are left out of the dashboard automatically. If NewsData.io finds very few articles, tell your AI assistant and it can change the search words in `config.py`.

## Stage 2: run the dashboard

Run: `streamlit run app.py` (Mac: `python3 -m streamlit run app.py`)

A page opens in your browser. Check:
- Section 1 shows share price lines for the banks and a dashed Brent oil line.
- Section 2 shows the six World Bank charts (some may say "No data" for Kuwait).
- Sections 3 and 4 appear once you paste your NewsData.io key in the sidebar.

## Stage 3: sentiment

Sentiment runs automatically after you enter the key. The first time you choose FinBERT, it downloads the model (about 440 MB) and takes a few minutes. If FinBERT fails, the app switches to VADER and shows a warning.

Open the app on several different days before your presentation. The free news plan only returns recent articles, so the sentiment history builds up in `news_history.csv`.

## Put it online (any device, many users, free)

This uses Streamlit Community Cloud. You can do all of it from a browser, even on a phone or iPad.

1. Create a free account at github.com.
2. Create a new repository (the "+" at the top, then "New repository"). Name it `kuwait-banking-dashboard`.
3. Choose "uploading an existing file" and upload everything in this folder: `app.py`, `config.py`, `test_data.py`, `requirements.txt`, `requirements-finbert.txt`, `README.md` and `.gitignore`. Click "Commit changes".
   Do NOT upload `news_history.csv` or any file containing your API key.
4. Go to share.streamlit.io and sign in with GitHub.
5. Tap "Create app", choose your repository, branch `main`, main file `app.py`.
6. Open "Advanced settings", then in "Secrets" paste this one line with your real key:
   `NEWSDATA_API_KEY = "your-key-here"`
   Optional: add a second line `FRED_API_KEY = "your-fred-key"` (free from fred.stlouisfed.org, My Account, API Keys) so the Brent oil price comes from the official FRED API. Without it the app uses FRED's public download link, and if FRED is down it falls back to Yahoo Finance.
7. Tap "Deploy". After a few minutes you get a link such as `https://your-app.streamlit.app`. Anyone can open it on any device. Share the link with your partner and the class.

Notes for the online version:
- The app uses VADER for sentiment online, because the FinBERT library is too large for the free server. Use FinBERT on your own computer if you want to show it.
- Everyone who opens the link shares the same cached data, so many visitors do not use up the free API limits.
- The free app goes to sleep when nobody visits for a while. Open the link a few minutes before presenting and press "Wake up" if asked.
- If the server restarts, `news_history.csv` can reset, so the sentiment history may start over.

## Keeping the API key safe

Paste the key into the sidebar box when the page opens (not saved anywhere). To avoid pasting it each time, create a folder named `.streamlit` here and a file inside it named `secrets.toml` containing exactly one line:
`NEWSDATA_API_KEY = "your-key-here"`
Never post your key in chat, in screenshots, or in the slides.

## How to explain the code in class

- **config.py**: the "control panel": which banks, which indicators, which news searches.
- **Part A, load data**: three functions that each call one API (Yahoo Finance, World Bank, NewsData.io) and return clean tables. `st.cache_data` remembers results so the free API limits are not used up.
- **Part B, sentiment**: sends each headline to FinBERT, an AI model trained on financial text, which labels it positive, negative or neutral with a confidence. We turn that into a score from -1 to +1. VADER is the backup method.
- **Part C, helpers**: small calculations such as percentage change and correlation with oil.
- **Part D, the page**: builds the sidebar and the five sections. Each section has a chart and a "What this means" box with the economic interpretation.

## Honest limitations (good to mention in the presentation)

- Yahoo Finance is free but unofficial, so tickers or data can change.
- The World Bank data is yearly and lags by a year or more.
- The free NewsData.io plan only returns recent articles.
- Sentiment models can misread headlines, which is why section 4 shows each score.
