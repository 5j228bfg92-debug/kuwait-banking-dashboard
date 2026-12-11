"""Free voice Q&A helper shown after the last slide.

No paid AI service: the audience speaks (browser speech recognition) or types a question,
the page matches it to our prepared answers by keywords, and plays the answer out loud
(pre-recorded with a free text-to-speech voice, files in media/qa/).
"""
import base64
import html
import json
from pathlib import Path

import streamlit.components.v1 as components

QA_DIR = Path(__file__).parent / "media" / "qa"

# (keywords that point to this answer, short title, answer). Keywords are matched as word starts.
QA = [
    (["project", "question", "about", "goal", "aim", "purpose", "topic", "what is this", "monitor"],
     "What is the project about?",
     "Our project asks two questions: how healthy are Kuwait's banks, and what moves their share prices? "
     "The dashboard puts share prices, the oil price, the economy and the news mood in one live view."),
    (["build", "built", "made", "make", "create", "claude", "github", "streamlit", "code", "website", "site", "host"],
     "How did you build the website?",
     "Claude helped us write the code in Python. APIs bring in live data. GitHub stores the code, "
     "and Streamlit Community Cloud runs the website for free. When we change the code on GitHub, the site updates by itself."),
    (["source", "data", "where", "come", "yahoo", "fred", "world bank", "newsdata"],
     "Where does the data come from?",
     "We use four free sources. Yahoo Finance for bank share prices and the Brent oil price, FRED for the US interest rate, "
     "the World Bank for Kuwait's economy and banking indicators, and NewsData dot I O for the news headlines."),
    (["update", "daily", "live", "refresh", "often", "real time"],
     "How often does it update?",
     "Share prices refresh every hour, the news every six hours, and World Bank data every day. "
     "The live data line at the top shows exactly when the data was last downloaded."),
    (["api"],
     "What is an API?",
     "An API is a way for one program to ask another program for data automatically. "
     "Our website uses APIs to download fresh data, so nobody has to copy numbers by hand."),
    (["news", "mood", "sentiment", "vader", "headline", "score", "positive", "negative"],
     "How do you measure the news mood?",
     "We score each headline with VADER, a free sentiment tool, from minus one for bad news to plus one for good news. "
     "We added finance words, like penalty, default or record profit, so it reads banking news better."),
    (["oil", "brent", "petrol", "crude"],
     "Do bank shares follow oil?",
     "Not simply. Oil prices moved a lot, but bank share prices moved much less, and the weekly correlation is weak. "
     "So local factors, like loans, interest rates and news about each bank, matter more."),
    (["bad loan", "npl", "non performing", "loan", "healthy", "health", "safe", "risk"],
     "Are Kuwait's banks healthy?",
     "Yes, they look healthy. Bad loans are low, well below the levels seen after the 2009 crisis, "
     "and banks hold solid capital. That makes them safer for depositors and investors."),
    (["market", "oligopoly", "how many", "competition", "structure", "big", "nbk", "kfh", "central bank", "cbk", "regulat"],
     "What does the banking market look like?",
     "Kuwait has nine listed banks, and a few big ones, like National Bank of Kuwait and Kuwait Finance House, lead the market. "
     "That is an oligopoly. The Central Bank of Kuwait sets the rules, for example on lending and capital."),
    (["game", "buzz", "qr", "phone", "play", "rumour", "rumor", "share issue", "talk"],
     "What is the Market Buzz game?",
     "In Market Buzz, classmates scan a QR code. Each player hears good or bad talk about a fictional bank that is selling new shares, "
     "then says what price they would pay. The results show whether talk shifts demand, just like the news mood on the dashboard."),
    (["fictional", "fake", "gulf horizon", "real bank", "why not real"],
     "Why is the game bank fictional?",
     "We used a made-up bank, Gulf Horizon Bank, so we never spread rumours about a real Kuwaiti bank. "
     "The economics is the same: information changes what people are willing to pay."),
    (["limit", "weak", "problem", "drawback", "accura", "reliab", "missing"],
     "What are the limits?",
     "Three main limits. The news covers recent headlines only. World Bank data is yearly and arrives late. "
     "And share prices come from Yahoo Finance, which is not an official Boursa Kuwait feed."),
    (["who", "use", "useful", "investor", "manager", "benefit", "audience"],
     "Who can use this dashboard?",
     "Investors can follow prices and risk, bank managers can compare themselves with rivals, "
     "the Central Bank can watch bad loans and mood, and families and businesses can follow the health of their banks."),
    (["ai ", "artificial", "chatgpt", "chat gpt", "gpt", "claude help"],
     "How did you use AI?",
     "AI helped us write and fix the code and design the pages. We chose the market, the data and the indicators, "
     "checked every chart, and wrote the economic meaning of each result ourselves."),
    (["volatil", "swing", "risky", "riskiest", "most risk"],
     "Which bank is the riskiest?",
     "Section five of the dashboard shows each bank's thirty-day volatility, which is how much its share price swings. "
     "Higher volatility means more uncertainty. The ranking changes with the market, so check the live chart."),
    (["interest", "rate", "fed", "dollar", "peg", "credit"],
     "How do interest rates matter?",
     "Interest rates are the price of credit. Kuwait's dinar is linked to a basket of currencies led by the dollar, "
     "so the Central Bank often follows US rate moves. Higher rates can raise bank margins but also make loans harder to repay."),
    (["invest", "buy", "sell", "advice", "should i", "recommend"],
     "Should I buy bank shares?",
     "We cannot give investment advice. This dashboard is a student project for learning. "
     "It shows data and trends, but any decision to buy or sell should come from your own research or a licensed adviser."),
    (["economic", "theory", "concept", "managerial", "course", "class", "demand", "supply", "information"],
     "Which economics ideas does it use?",
     "It uses ideas from managerial economics: market structure and oligopoly, demand and willingness to pay, "
     "the role of information and signals, and how interest rates and oil affect firms."),
    (["cost", "free", "money", "pay", "price of the"],
     "How much did it cost?",
     "Nothing. Every tool is free: Python, the free data sources, GitHub, and Streamlit Community Cloud."),
]
FALLBACK = ("Good question! I do not have a prepared answer for that one. "
            "Sara or Dana will answer it now. You can also ask about the data, the findings, the game or how we built the site.")


def audio_path(i):
    """i = 0..len(QA)-1, or -1 for the fallback answer."""
    return QA_DIR / ("qa_fallback.mp3" if i < 0 else f"qa_{i + 1:02d}.mp3")


def _b64(p):
    return "data:audio/mpeg;base64," + base64.b64encode(p.read_bytes()).decode() if p.exists() else ""


def render_qa():
    items = [{"k": k, "t": t, "a": a, "s": _b64(audio_path(i))} for i, (k, t, a) in enumerate(QA)]
    fb = {"a": FALLBACK, "s": _b64(audio_path(-1))}
    chips = "".join(f"<button class='chip' data-i='{i}'>{html.escape(t)}</button>" for i, (_, t, _) in enumerate(QA[:8]))
    components.html(
        f"""
<style>
  body {{font-family: "Source Sans Pro", Arial, sans-serif; margin: 0; color: #1D1D1B;}}
  .wrap {{background: linear-gradient(135deg, #F1E4C9 0%, #E6D3AE 100%); border: 1px solid #D9C39A; border-bottom: 4px solid #C5944B; border-radius: 14px; padding: 18px 22px; color: #1D1D1B;}}
  .head {{display: flex; align-items: center; gap: 12px;}}
  .orb {{width: 44px; height: 44px; border-radius: 50%; background: radial-gradient(circle at 35% 35%, #F1D29B, #C5944B 60%, #8A6A35); box-shadow: 0 0 0 0 rgba(197,148,75,.7);}}
  .orb.live {{animation: pulse 1.2s infinite;}}
  @keyframes pulse {{0% {{box-shadow: 0 0 0 0 rgba(197,148,75,.7);}} 70% {{box-shadow: 0 0 0 16px rgba(197,148,75,0);}} 100% {{box-shadow: 0 0 0 0 rgba(197,148,75,0);}}}}
  h3 {{margin: 0; font-family: "Playfair Display", Georgia, serif; font-size: 1.35rem; color: #1D1D1B;}}
  .sub {{color: #5B4A2C; font-size: .9rem; margin-top: 2px;}}
  .row {{display: flex; gap: 8px; margin-top: 14px;}}
  input {{flex: 1; padding: 10px 12px; border-radius: 8px; border: 1px solid #C5944B; font-size: 1rem;}}
  .btn {{background: linear-gradient(180deg, #D4A55E, #C5944B); color: #1D1D1B; font-weight: 700; border: 1px solid #A8823F; border-radius: 8px; padding: 10px 14px; cursor: pointer; font-size: 1rem;}}
  .mic {{min-width: 150px;}}
  .chips {{margin-top: 10px; display: flex; flex-wrap: wrap; gap: 6px;}}
  .chip {{background: #FBF3E4; color: #5B4A2C; border: 1px solid #C5944B; border-radius: 999px; padding: 4px 10px; cursor: pointer; font-size: .82rem;}}
  .ans {{margin-top: 14px; background: #FFFDF8; color: #1D1D1B; border-left: 5px solid #C5944B; border-radius: 10px; padding: 12px 16px; display: none; line-height: 1.5;}}
  .q {{font-weight: 700; margin-bottom: 4px; color: #8A6A35;}}
</style>
<div class="wrap">
  <div class="head"><div class="orb" id="orb"></div>
    <div><h3>Ask our assistant</h3><div class="sub">Press the mic and ask out loud, or type a question. It answers from our prepared project notes.</div></div></div>
  <div class="row">
    <button class="btn mic" id="mic">🎙 Ask out loud</button>
    <input id="q" placeholder="e.g. Where does the data come from?">
    <button class="btn" id="go">Ask</button>
  </div>
  <div class="chips">{chips}</div>
  <div class="ans" id="ans"><div class="q" id="qq"></div><div id="aa"></div></div>
</div>
<audio id="player"></audio>
<script>
const QA = {json.dumps(items)};
const FB = {json.dumps(fb)};
const norm = s => (" " + s.toLowerCase().replace(/[^a-z0-9 ]+/g, " ").replace(/\\s+/g, " ") + " ");
function best(q) {{
  const t = norm(q); let bi = -1, bs = 0;
  QA.forEach((e, i) => {{
    let s = 0;
    e.k.forEach(k => {{ if (t.includes(" " + k)) s += k.includes(" ") ? 2 : 1; }});
    norm(e.t).split(" ").forEach(w => {{ if (w.length > 4 && t.includes(" " + w)) s += 0.5; }});
    if (s > bs) {{ bs = s; bi = i; }}
  }});
  return bs >= 1 ? bi : -1;
}}
const player = document.getElementById("player"), orb = document.getElementById("orb");
player.onplay = () => orb.classList.add("live");
player.onended = player.onpause = () => orb.classList.remove("live");
function answer(q, forced) {{
  const i = forced !== undefined ? forced : best(q);
  const e = i >= 0 ? QA[i] : FB;
  document.getElementById("qq").textContent = "You asked: " + q;
  document.getElementById("aa").textContent = e.a;
  document.getElementById("ans").style.display = "block";
  if (e.s) {{ player.src = e.s; player.play().catch(() => {{}}); }}
}}
document.getElementById("go").onclick = () => {{ const q = document.getElementById("q").value.trim(); if (q) answer(q); }};
document.getElementById("q").addEventListener("keydown", ev => {{ if (ev.key === "Enter") document.getElementById("go").click(); }});
document.querySelectorAll(".chip").forEach(c => c.onclick = () => answer(c.textContent, +c.dataset.i));
const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
const mic = document.getElementById("mic");
if (!SR) {{ mic.textContent = "🎙 Use Chrome for voice"; mic.disabled = true; mic.style.opacity = .6; }}
else {{
  const rec = new SR(); rec.lang = "en-US"; rec.interimResults = true; rec.maxAlternatives = 1;
  let finalText = "";
  rec.onresult = ev => {{ finalText = [...ev.results].map(r => r[0].transcript).join(" "); document.getElementById("q").value = finalText; }};
  rec.onend = () => {{ mic.textContent = "🎙 Ask out loud"; orb.classList.remove("live"); if (finalText.trim()) answer(finalText.trim()); }};
  rec.onerror = ev => {{ mic.textContent = ev.error === "not-allowed" ? "🎙 Allow the microphone" : "🎙 Try again"; }};
  mic.onclick = () => {{ player.pause(); finalText = ""; mic.textContent = "Listening…"; orb.classList.add("live"); try {{ rec.start(); }} catch (e) {{}} }};
}}
</script>
""",
        height=330,
        scrolling=False,
    )
