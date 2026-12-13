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

from patterns import BOX_BG
from qa_data import QA  # 70 prepared answers

CHIPS = ["How did you build the website?", "Where does the data come from?", "Are Kuwait's banks healthy?", "Do bank shares follow oil?", "What is the Market Buzz game?", "Whose voice is this?", "What are the limits?", "How would you improve it?"]
FALLBACK = ("Good question! I do not have a prepared answer for that one. "
            "Sara or Dana will answer it now. You can also ask about the data, the findings, the game or how we built the site.")


def audio_path(i):
    """i = 0..len(QA)-1, or -1 for the fallback answer."""
    return QA_DIR / ("qa_fallback.mp3" if i < 0 else f"qa_{i + 1:02d}.mp3")


def _b64(p):
    return "data:audio/mpeg;base64," + base64.b64encode(p.read_bytes()).decode() if p.exists() else ""


def render_qa(box_bg=BOX_BG):
    items = [{"k": k, "t": t, "a": a, "s": _b64(audio_path(i))} for i, (k, t, a) in enumerate(QA)]
    fb = {"a": FALLBACK, "s": _b64(audio_path(-1))}
    titles = [t for _, t, _ in QA]
    chips = "".join(f"<button class='chip' data-i='{titles.index(c)}'>{html.escape(c)}</button>" for c in CHIPS if c in titles)
    components.html(
        f"""
<style>
  body {{font-family: "Source Sans Pro", Arial, sans-serif; margin: 0; color: #0B192C;}}
  .wrap {{background: linear-gradient(135deg, #0B192C 0%, #1B3556 100%); border-bottom: 4px solid #C5A46D; border-radius: 14px; padding: 18px 22px; color: #fff;}}
  .head {{display: flex; align-items: center; gap: 12px;}}
  .orb {{width: 44px; height: 44px; border-radius: 50%; background: radial-gradient(circle at 35% 35%, #EAD9B5, #C5A46D 60%, #8C7245); box-shadow: 0 0 0 0 rgba(197,164,109,.7);}}
  .orb.live {{animation: pulse 1.2s infinite;}}
  @keyframes pulse {{0% {{box-shadow: 0 0 0 0 rgba(197,164,109,.7);}} 70% {{box-shadow: 0 0 0 16px rgba(197,164,109,0);}} 100% {{box-shadow: 0 0 0 0 rgba(197,164,109,0);}}}}
  h3 {{margin: 0; font-family: "Playfair Display", Georgia, serif; font-size: 1.35rem; color: #fff;}}
  .sub {{color: #E6E6E3; font-size: .9rem; margin-top: 2px;}}
  .row {{display: flex; gap: 8px; margin-top: 14px;}}
  input {{flex: 1; padding: 10px 12px; border-radius: 8px; border: 1px solid #C5A46D; font-size: 1rem;}}
  .btn {{background: linear-gradient(180deg, #D6BC8A, #C5A46D); color: #0B192C; font-weight: 700; border: 1px solid #A88A55; border-radius: 8px; padding: 10px 14px; cursor: pointer; font-size: 1rem;}}
  .mic {{min-width: 150px;}}
  .chips {{margin-top: 10px; display: flex; flex-wrap: wrap; gap: 6px;}}
  .chip {{background: transparent; color: #E2CB9C; border: 1px solid #8C7245; border-radius: 999px; padding: 4px 10px; cursor: pointer; font-size: .82rem;}}
  .ans {{margin-top: 14px; background: #FFFDF8; color: #0B192C; border-left: 5px solid #C5A46D; border-radius: 10px; padding: 12px 16px; display: none; line-height: 1.5;}}
  .status {{margin-top: 8px; color: #EAD9B5; font-size: .9rem; min-height: 1em;}}
  .q {{font-weight: 700; margin-bottom: 4px; color: #8C7245;}}
</style>
<div class="wrap">
  <div class="head"><div class="orb" id="orb"></div>
    <div><h3>Ask our assistant</h3><div class="sub">Press the mic and ask out loud, or type a question. It answers from our prepared project notes.</div></div></div>
  <div class="row">
    <button class="btn mic" id="mic">🎙 Ask out loud</button>
    <input id="q" placeholder="e.g. Where does the data come from?">
    <button class="btn" id="go">Ask</button>
  </div>
  <div class="status" id="st"></div>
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
const stat = m => {{ document.getElementById("st").textContent = m; }};
function answer(q, forced) {{
  stat("");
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
if (!SR) {{ mic.textContent = "🎙 Voice needs Chrome"; mic.disabled = true; mic.style.opacity = .6; stat("Voice questions work in Google Chrome on a laptop. Here you can type your question and press Ask."); }}
else {{
  const rec = new SR(); rec.lang = "en-US"; rec.interimResults = true; rec.maxAlternatives = 1;
  let finalText = "";
  rec.onresult = ev => {{ finalText = [...ev.results].map(r => r[0].transcript).join(" "); document.getElementById("q").value = finalText; }};
  rec.onend = () => {{ mic.textContent = "🎙 Ask out loud"; orb.classList.remove("live"); if (finalText.trim()) answer(finalText.trim()); else if (document.getElementById("st").textContent.startsWith("Listening")) stat("I did not hear a question. Press the mic and speak, or type it and press Ask."); }};
  rec.onerror = ev => {{
    mic.textContent = "🎙 Ask out loud"; orb.classList.remove("live");
    if (ev.error === "not-allowed" || ev.error === "service-not-allowed") stat("The microphone is blocked. Click the lock icon next to the website address, allow the Microphone, then reload the page. Or type your question.");
    else if (ev.error === "network") stat("Voice needs an internet connection to Google. Please type your question and press Ask.");
    else if (ev.error === "no-speech") stat("I did not hear anything. Press the mic and speak, or type your question.");
    else stat("Voice did not work (" + ev.error + "). Please type your question and press Ask.");
  }};
  mic.onclick = () => {{ player.pause(); finalText = ""; stat("Listening… ask your question in English."); mic.textContent = "Listening…"; orb.classList.add("live"); try {{ rec.start(); }} catch (e) {{}} }};
}}
</script>
""",
        height=330,
        scrolling=False,
    )
