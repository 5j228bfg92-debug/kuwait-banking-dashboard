"""Script of the live AI guide tour (the words it says and what it points at).

Each step: (id, action, target, words)
- action: "" (stay on the page), "nav:<menu item>", or "slide:<n>" (go to slide n)
- target: what the guide points at (read by the tour engine in tour.py)
The voice clips are media/tour/<id>.mp3 (free Piper voice, en_US ryan).
"""

STEPS = [
    ("hello", "nav:Live dashboard", "",
     "Hi! I'm your AI guide. I'll walk you through our live website and our presentation. "
     "Everything you see is live, not a recording. You can pause me, stop me, or ask me a question at any time."),
    ("hero", "", "css:.hero",
     "This is the Kuwait Banking Monitor. It tracks Kuwait's listed banks, the oil price, the economy, and the news, all in one place."),
    ("menu", "", "menu",
     "On the left is the menu. It follows our presentation: the live dashboard, an overview, the slides, a how-to video, and the class game."),
    ("livebar", "", "css:.live-bar",
     "This line shows when the data was downloaded. Share prices refresh every hour, the news every six hours, and World Bank data every day."),
    ("ticker", "", "css:.ticker",
     "The ticker shows each bank's latest share price and today's change, together with the Brent oil price."),
    ("kpi", "", "metrics",
     "These four cards are the key numbers: a bank's share price, the oil price, the mood of the news, and bad loans."),
    ("controls", "", "sideControls",
     "Here you choose the time period and the banks to compare. Every chart updates straight away."),
    ("s1", "", "head+:1. Bank share|.stPlotlyChart",
     "Section one compares bank share prices with the oil price, to test if Kuwait's banks simply follow oil."),
    ("notes", "", "notes",
     "Under every graph there is a short explanation, and next to it a link to the original source of the data."),
    ("s2", "", "head+:2. Kuwait macro|.stPlotlyChart",
     "Section two shows Kuwait's economy from the World Bank: growth, interest rates, and bad loans."),
    ("connect", "", "after:2. Kuwait macro|.note-box",
     "Each section ends with a box that explains, in simple words, how it all connects."),
    ("s3", "", "head+:3. News sentiment|.stPlotlyChart",
     "Section three reads the news. Every headline gets a mood score, from minus one, very negative, to plus one, very positive."),
    ("s4", "", "css:.news-table",
     "Section four lists every headline with its score, so you can see which news moved the mood."),
    ("s5", "", "head+:5. Share price volatility|.stPlotlyChart",
     "Section five measures risk. It shows which bank's share price swings the most."),
    ("slides", "nav:Presentation slides", "slideBody",
     "Now let's open our presentation. It lives inside the same website, so the numbers and charts on the slides are live too."),
    ("slidectrl", "", "slideCtrl",
     "You can move with previous and next, let the slides play with voice, or show them full screen."),
    ("built", "slide:2", "slideBody",
     "Slide two shows how we built the website. Claude helped us write the code, the data comes from live APIs, "
     "GitHub saves the code, and Streamlit runs the site for free."),
    ("credit", "slide:3", "slideBody",
     "Slide three explains the economics of Kuwait's credit market: demand, supply, price, risks, and opportunities."),
    ("api", "slide:6", "slideBody",
     "Slide six explains what an API is: a way for one computer to ask another for data, automatically. "
     "Banking apps, stock apps, maps and weather all use APIs, and our site uses four of them, so the numbers update every day."),
    ("sentiment", "slide:8", "slideBody",
     "Slide eight explains sentiment analysis. A tool called VADER scores each headline, and the table shows live examples."),
    ("f1", "slide:9", "slideBody",
     "Then our findings. Finding one: bad loans have fallen a lot, so Kuwait's banks are safer than before."),
    ("f2", "slide:10", "slideBody",
     "Finding two: bank shares do not simply follow oil. Local factors matter more."),
    ("f3", "slide:11", "slideBody",
     "Finding three is the news mood. And here, the class scans the code to play our game."),
    ("game", "nav:Market Buzz game", "head+:Market Buzz|[data-testid=stImage]",
     "This is Market Buzz, our class game. Each player hears a rumour about a fictional bank selling new shares, "
     "then says what price they would pay."),
    ("results", "", "head:Live class results",
     "The results compare good and bad rumours. They show if talk changes demand, just like the news mood on the dashboard."),
    ("bye", "nav:Live dashboard", "css:.hero",
     "That's the tour! Everything updates with the market every day. If you have a question, press Ask me. Thank you!"),
]


# "Present the slides" mode: the guide explains each slide quickly, then asks for questions.
PRESENT = [
    (1, "Hello everyone! This is the Kuwait Banking Monitor, by Sara and Dana. We asked one question: "
        "how healthy are Kuwait's banks, and what moves their share prices?"),
    (2, "First, how we built it. Claude helped write the code, live APIs bring in the data, "
        "GitHub stores the code, and Streamlit runs the website for free."),
    (3, "This is the economics of Kuwait's credit market. Demand comes from households, businesses and big projects. "
        "Supply depends on deposits and Central Bank rules. And the price of credit follows interest rates."),
    (4, "Our idea is one live website for Kuwait's banks. There are nine listed banks, and a few big ones lead, "
        "so the market is an oligopoly."),
    (5, "The dashboard has five parts: share prices and oil, the economy, the news mood, risk, and a class game."),
    (6, "An API lets one computer ask another for data, automatically. Banking apps, stock apps and maps all use them, "
        "and so does our website."),
    (7, "We use four free sources: Yahoo Finance, FRED, the World Bank, and NewsData."),
    (8, "Sentiment analysis turns news text into a number. VADER scores each headline from minus one to plus one. "
        "Above zero point zero five is positive, below minus zero point zero five is negative."),
    (9, "Finding one: bad loans have dropped a lot, so Kuwait's banks are safer than before."),
    (10, "Finding two: oil moved a lot, but bank shares moved much less. Local factors matter more."),
    (11, "Finding three: the news mood. Talk can move prices, and you will test that yourselves in our game at the end."),
    (12, "How does this help market analysis? Investors can pick a bank, managers and the Central Bank can watch the risks, "
         "and families can decide when to borrow."),
    (13, "Our limits: only recent news, yearly World Bank data, and free prices that are not official."),
    (14, "AI helped us write the code. But we chose the market, the data and the indicators, and we wrote the economics ourselves."),
    (15, "To conclude: Kuwait's banks look healthy, their shares do not simply follow oil, and the news mood matters. Thank you!"),
]
QUESTION_LINES = [
    ("q1", "Any questions about this slide?"),
    ("q2", "Does anyone have a question?"),
    ("q3", "Any questions before we move on?"),
    ("qend", "Now, does anyone have a question? Press Ask me, or ask me out loud."),
]

# After the slides: the class game, then the live results.
GAME_LINES = [
    ("g1", "Now it's your turn! Open your phone camera and scan this code to play Market Buzz."),
    ("g2", "You will get one piece of market talk about Gulf Horizon Bank, a made-up bank selling new shares at five hundred fils. "
           "Half of you hear good talk, and half hear bad talk. Then say what price you would pay, and if you would buy."),
    ("g3", "Take a minute to answer. When everyone is done, press Show the results."),
    ("rfew", "We need at least one answer from each group. Let's wait a little longer."),
    ("r1", "Here are the results. The left chart shows the average price each group would pay, and the right chart shows how many would buy."),
    ("rpos", "Players who heard good talk would pay more than players who heard bad talk."),
    ("rneg", "Interesting! This time the players who heard bad talk would pay more. With a small class, results can surprise us."),
    ("rsame", "Both groups would pay about the same, so this time the talk did not change much."),
    ("rcurve", "These are the class's demand curves. When good talk pushes the curve to the right, people pay more for the same shares."),
    ("rmean", "So talk can move demand, even when the bank and the offer are exactly the same. That is why our dashboard tracks the news mood."),
]
