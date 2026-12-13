"""Live AI guide: a drawn presenter with a pointer stick who walks through the REAL dashboard.

No recorded video and no paid service. The guide's words are pre-recorded with a free voice
(media/tour/*.mp3). A small script runs in the page: it clicks the menu, scrolls to each part,
points the stick at it, turns the slides, and moves the guide's mouth with the voice.
It also answers questions from our prepared answers (qa_data.py), by typing or by voice.
"""
import base64
import html
import os
import re
import json
from pathlib import Path

import requests
import streamlit as st
import streamlit.components.v1 as components

from qa import FALLBACK, audio_path
from qa_data import QA
from guide_figures import CHOSEN, FIGURES
from tour_steps import GAME_LINES, PRESENT, QUESTION_LINES, STEPS

TOUR_DIR = Path(__file__).parent / "media" / "tour"
VERSION = "tour-v21"


def _b64(p):
    return "data:audio/mpeg;base64," + base64.b64encode(p.read_bytes()).decode() if p.exists() else ""


def _data():
    steps = [{"id": i, "act": a, "target": t, "text": w, "audio": _b64(TOUR_DIR / f"{i}.mp3")} for i, a, t, w in STEPS]
    qa = [{"k": k, "t": t, "a": a, "s": _b64(audio_path(n))} for n, (k, t, a) in enumerate(QA)]
    present = [{"n": n, "text": t, "audio": _b64(TOUR_DIR / f"p{n:02d}.mp3")} for n, t in PRESENT]
    qlines = {i: {"text": t, "audio": _b64(TOUR_DIR / f"{i}.mp3")} for i, t in QUESTION_LINES + GAME_LINES}
    return {"steps": steps, "qa": qa, "present": present, "qlines": qlines, "fb": {"a": FALLBACK, "s": _b64(audio_path(-1))}, "ai": bool(_ai_key())}


ENGINE_JS = r"""
(function () {
const W = window, D = document;
if (W.__guide && W.__guide.version === "%VERSION%") return;
if (W.__guide && W.__guide.destroy) W.__guide.destroy();
const DATA = JSON.parse(W.__guideData);
const G = W.__guide = {version: "%VERSION%"};

// ---------- styles ----------
const css = D.createElement("style"); css.id = "guide-css";
css.textContent = `
#g-root {position: fixed; right: 14px; bottom: 0; z-index: 2147483000; font-family: "Source Sans Pro", Arial, sans-serif; pointer-events: none;}
#g-fig {position: fixed; z-index: 3; right: 18px; bottom: 0; width: 170px; height: 230px; pointer-events: auto; cursor: pointer;
        transition: transform .9s cubic-bezier(.2,.9,.3,1.2); transform: translateX(260px); filter: drop-shadow(0 6px 14px rgba(0,0,0,.25));}
#g-fig.in {transform: translateX(0);}
#g-fig.mini {transform: translateX(0) scale(.62); transform-origin: bottom right;}
#g-fig svg {width: 100%; height: 100%; animation: g-bob 3.2s ease-in-out infinite;}
@keyframes g-bob {0%,100% {transform: translateY(0);} 50% {transform: translateY(-3px);}}
#g-eyes {animation: g-blink 4.5s infinite; transform-origin: 85px 78px;}
@keyframes g-blink {0%,94%,100% {transform: scaleY(1);} 96% {transform: scaleY(.1);}}
#g-bubble {position: fixed; z-index: 3; right: 196px; bottom: 26px; width: 360px; max-width: calc(100vw - 230px); background: #FFFDF8; color: #0B192C;
           border: 1px solid #C5A46D; border-left: 5px solid #C5A46D; border-radius: 14px; padding: 12px 14px 10px 14px;
           box-shadow: 0 10px 30px rgba(0,0,0,.22); pointer-events: auto; opacity: 0; transform: translateY(10px); transition: all .4s;}
#g-bubble.show {opacity: 1; transform: translateY(0);}
#g-bubble.mini {bottom: 14px; right: 130px; width: 300px;}
#g-bubble::after {content: ""; position: absolute; right: -11px; bottom: 34px; border: 10px solid transparent; border-left-color: #C5A46D; border-right: 0;}
#g-drag {height: 16px; margin: -8px -10px 4px -10px; cursor: move; display: flex; justify-content: center; align-items: center; touch-action: none;}
#g-drag span {width: 54px; height: 5px; border-radius: 5px; background: #CDBB94;}
#g-drag:hover span {background: #C5A46D;}
#g-min {position: absolute; top: 4px; right: 8px; width: 26px; height: 22px; border: 1px solid #D8C9A8; background: #FFFDF8; border-radius: 6px; cursor: pointer; font-weight: 700; color: #8C7245; line-height: 1;}
#g-min:hover {background: #F1EBDD;}
#g-bubble.hidden {display: none !important;}
#g-name {padding-right: 30px; font-family: "Playfair Display", Georgia, serif; font-weight: 700; color: #8C7245; font-size: .95rem; display: flex; justify-content: space-between; align-items: center;}
#g-step {font-family: "Source Sans Pro", Arial, sans-serif; font-weight: 600; color: #8A8F98; font-size: .75rem;}
#g-text {font-family: Lora, Georgia, serif; font-size: 1rem; line-height: 1.45; margin: 6px 0 8px 0; max-height: 40vh; overflow: auto;}
#g-bar {height: 4px; background: #ECE6D8; border-radius: 4px; overflow: hidden; margin-bottom: 8px;}
#g-bar div {height: 100%; width: 0; background: #C5A46D; transition: width .4s;}
.g-btns {display: flex; flex-wrap: wrap; gap: 6px;}
.g-btn {border: 1px solid #C5A46D; background: #FFFDF8; color: #0B192C; border-radius: 8px; padding: 5px 10px; font-size: .85rem; font-weight: 600; cursor: pointer;}
.g-btn.main {background: linear-gradient(180deg, #D6BC8A, #C5A46D); border-color: #A88A55;}
.g-btn:hover {background: #F1EBDD;}
#g-ask {display: none; margin-top: 8px; gap: 6px;}
#g-ask.show {display: flex;}
#g-ask input {flex: 1; min-width: 0; padding: 6px 8px; border: 1px solid #C5A46D; border-radius: 8px; font-size: .9rem;}
#g-status {font-size: .8rem; color: #8C7245; margin-top: 4px; min-height: 1em;}
#g-ring {position: fixed; z-index: 1; pointer-events: none; border: 3px solid #C5A46D; border-radius: 12px;
         box-shadow: 0 0 0 5px rgba(197,164,109,.28), 0 0 0 9999px rgba(11,25,44,.16); transition: all .45s ease; opacity: 0;}
#g-ring.show {opacity: 1;}
#g-stick {position: fixed; inset: 0; width: 100vw; height: 100vh; z-index: 2; pointer-events: none;}
#g-dock {position: fixed; right: 18px; bottom: 18px; z-index: 2147483001; width: 58px; height: 58px; border-radius: 50%; border: 2px solid #C5A46D;
         background: #0B192C; color: #EAD9B5; font-weight: 700; cursor: pointer; display: none; box-shadow: 0 6px 16px rgba(0,0,0,.25); font-size: .8rem;}
/* phones and small screens: a wide bubble along the bottom, a smaller presenter above it */
@media (max-width: 700px) {
  #g-fig {width: 92px; height: 124px; right: 6px; bottom: auto; top: auto; bottom: calc(min(46vh, 330px) + 6px);}
  #g-bubble, #g-bubble.mini {left: 8px !important; right: 8px !important; top: auto !important; bottom: 8px !important; width: auto; max-width: none; padding: 10px 12px 8px 12px;}
  #g-bubble::after {display: none;}
  #g-text {font-size: .95rem; max-height: 22vh;}
  .g-btns {gap: 5px;}
  .g-btn {padding: 7px 9px; font-size: .82rem;}
  #g-ask input {font-size: 16px;}
  #g-name {font-size: .9rem;}
  #g-dock {right: 10px; bottom: 10px;}
}
`;
D.head.appendChild(css);

// ---------- the presenter (drawn in SVG) ----------
const FIG = %FIG%;
const root = D.createElement("div"); root.id = "g-root";
root.innerHTML = `
<svg id="g-stick"><line id="g-line" stroke="#7A6238" stroke-width="5" stroke-linecap="round" x1="0" y1="0" x2="0" y2="0"/>
  <circle id="g-tip" r="6" fill="#C5A46D" stroke="#FFFDF8" stroke-width="2" cx="-50" cy="-50"/>
  <circle id="g-pulse" r="10" fill="none" stroke="#C5A46D" stroke-width="2" cx="-50" cy="-50"><animate attributeName="r" values="8;22;8" dur="1.6s" repeatCount="indefinite"/>
  <animate attributeName="opacity" values=".9;0;.9" dur="1.6s" repeatCount="indefinite"/></circle></svg>
<div id="g-ring"></div>
<div id="g-fig" title="AI guide">${FIG}</div>
<div id="g-bubble">
  <div id="g-drag" title="Drag to move"><span></span></div>
  <button id="g-min" title="Hide this box (click the guide to open it again)">–</button>
  <div id="g-name"><span>AI Guide</span><span id="g-step"></span></div>
  <div id="g-text"></div>
  <div id="g-bar"><div></div></div>
  <div class="g-btns" id="g-btns"></div>
  <div id="g-ask"><input id="g-q" placeholder="Type a question in English"><button class="g-btn" id="g-mic">🎙</button><button class="g-btn main" id="g-go">Ask</button></div>
  <div id="g-status"></div>
</div>
<button id="g-dock" title="Open the AI guide">AI<br>guide</button>`;
D.body.appendChild(root);
const $ = id => D.getElementById(id);
const fig = $("g-fig"), bubble = $("g-bubble"), ring = $("g-ring"), line = $("g-line"), tip = $("g-tip"), pulse = $("g-pulse");

// ---------- voice + mouth ----------
const audio = new Audio(); audio.preload = "auto";
let ctx = null, analyser = null, buf = null;
function setupAnalyser() {
  if (ctx) return;
  try {
    ctx = new (W.AudioContext || W.webkitAudioContext)();
    const src = ctx.createMediaElementSource(audio);
    analyser = ctx.createAnalyser(); analyser.fftSize = 512; buf = new Uint8Array(analyser.fftSize);
    src.connect(analyser); analyser.connect(ctx.destination);
  } catch (e) { ctx = null; analyser = null; }
}
// Phones (iPhone above all) only let sound play after a tap. The guide often waits a moment before
// it speaks, so on the first tap we play a tiny silent clip and wake the browser voice: after that it may talk.
const SILENT = "data:audio/wav;base64,UklGRkQDAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YSADAACAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgA==";
function unlock() {
  if (G.unlocked) return; G.unlocked = true;
  try { setupAnalyser(); if (ctx && ctx.state === "suspended") ctx.resume(); } catch (e) {}
  try { if (audio.paused) { audio.onended = null; audio.onerror = null; audio.src = SILENT; const p = audio.play(); if (p) p.catch(() => { G.unlocked = false; }); } } catch (e) {}
  try { const S = W.speechSynthesis; if (S) { const u = new W.SpeechSynthesisUtterance(" "); u.volume = 0; S.speak(u); } } catch (e) {}
}
["touchend", "pointerup", "click", "keydown"].forEach(t => D.addEventListener(t, unlock, {capture: true, passive: true}));
const SPEED = 1.15;
function play(src) {
  return new Promise(resolve => {
    if (!src) { setTimeout(resolve, 2500); return; }
    audio.onended = () => resolve("ended");
    audio.onerror = () => resolve("error");
    audio.src = src;
    audio.preservesPitch = true; audio.playbackRate = SPEED;  // talks faster, same voice
    if (ctx && ctx.state === "suspended") ctx.resume();
    audio.play().then(() => {}).catch(() => waitForTap(resolve));
  });
}

// iPhones can still block a clip. Then ask for one tap and start the same clip inside that tap,
// so the guide carries on by itself instead of sitting paused.
function waitForTap(resolve) {
  G.unlocked = false;
  status("👆 Tap anywhere on the page so I can keep talking.");
  const go = () => {
    ["touchend", "pointerup", "click"].forEach(t => D.removeEventListener(t, go, true));
    status(""); G.unlocked = true;
    if (ctx && ctx.state === "suspended") ctx.resume();
    audio.play().catch(() => resolve("blocked"));
  };
  ["touchend", "pointerup", "click"].forEach(t => D.addEventListener(t, go, true));
}

// ---------- finding things on the page ----------
const vis = e => e && e.getBoundingClientRect().height > 2;
const all = (sel, root) => [...(root || D).querySelectorAll(sel)].filter(vis);
const main = () => D.querySelector(".block-container") || D.body;
function heading(text) {
  return all('[data-testid="stHeading"], h1, h2, h3').find(h => h.innerText.trim().startsWith(text));
}
function after(text, sel) {
  const h = heading(text); if (!h) return null;
  const top = h.getBoundingClientRect().top;
  return all(sel, main()).find(e => e.getBoundingClientRect().top > top) || null;
}
function resolve(t) {
  if (!t) return [];
  if (t.startsWith("css:")) return all(t.slice(4)).slice(0, 1);
  if (t.startsWith("head:")) { const h = heading(t.slice(5)); return h ? [h] : []; }
  if (t.startsWith("head+:")) { const [h, s] = t.slice(6).split("|"); const a = heading(h); const b = after(h, s); return [a, b].filter(Boolean); }
  if (t.startsWith("after:")) { const [h, s] = t.slice(6).split("|"); const b = after(h, s); return b ? [b] : []; }
  if (t === "menu" || t === "sideControls") openSidebar(); else closeSidebarIfSmall();
  if (t === "menu") return all('[data-testid="stSidebar"] [data-testid="stRadio"]').slice(0, 1);
  if (t === "metrics") return all('[data-testid="stMetric"]');
  if (t === "sideControls") return [...all('[data-testid="stSidebar"] [data-testid="stSelectbox"]').slice(0, 1), ...all('[data-testid="stSidebar"] [data-testid="stMultiSelect"]').slice(0, 1)];
  if (t === "notes") return [...all(".chart-note").slice(0, 1), ...all(".src-link").slice(0, 1)];
  if (t === "slideCtrl") { const n = nextBtn(); const row = n && n.closest('[data-testid="stHorizontalBlock"]'); return row ? [row] : []; }
  if (t === "slideBody") return all(".slide-card, .slide-title-page, .slide-table, .note-box, .stPlotlyChart, [data-testid='stImage']", main());
  return [];
}
function closeSidebarIfSmall() {
  // on a phone the open menu covers the page, so close it again after the menu steps
  if (W.innerWidth > 700) return;
  const sb = D.querySelector('[data-testid="stSidebar"]');
  const shown = sb && sb.getAttribute("aria-expanded") !== "false" && sb.getBoundingClientRect().width > 80 && sb.getBoundingClientRect().right > 40;
  if (!shown) return;
  const btn = D.querySelector('[data-testid="stSidebarCollapseButton"] button, [data-testid="stSidebarHeader"] button, [data-testid="stSidebar"] button[kind="header"]');
  if (btn) btn.click();
}
function openSidebar() {
  if (D.body.classList.contains("present")) return;
  const sb = D.querySelector('[data-testid="stSidebar"]');
  const shown = sb && sb.getAttribute("aria-expanded") !== "false" && sb.getBoundingClientRect().width > 80 && sb.getBoundingClientRect().right > 40;
  if (shown) return;
  const btn = D.querySelector('[data-testid="stExpandSidebarButton"], [data-testid="stSidebarCollapsedControl"] button, [data-testid="stSidebarCollapseButton"] button');
  if (btn) btn.click();
}
function union(els) {
  if (!els.length) return null;
  let l = 1e9, tp = 1e9, r = -1e9, b = -1e9;
  els.forEach(e => { const q = e.getBoundingClientRect(); l = Math.min(l, q.left); tp = Math.min(tp, q.top); r = Math.max(r, q.right); b = Math.max(b, q.bottom); });
  return {left: l, top: tp, right: r, bottom: b, width: r - l, height: b - tp};
}
const sleep = ms => new Promise(r => setTimeout(r, ms));
async function waitFor(fn, ms) { const end = Date.now() + (ms || 15000); while (Date.now() < end) { const v = fn(); if (v && (!Array.isArray(v) || v.length)) return v; await sleep(250); } return null; }
const nextBtn = () => [...D.querySelectorAll("button")].find(b => b.innerText.trim() === "Next ▶");
const prevBtn = () => [...D.querySelectorAll("button")].find(b => b.innerText.trim() === "◀ Previous");
function curSlide() { const m = (D.querySelector('[data-testid="stMain"]') || D.body).innerText.match(/Slide (\d+) of (\d+)/); return m ? +m[1] : 0; }
function currentView() {
  const r = D.querySelector('[data-testid="stSidebar"] [data-testid="stRadio"]'); if (!r) return "";
  const sel = r.querySelector('[data-selected="true"]'); if (sel) return sel.innerText.trim();
  const o = r.querySelector("input:checked"); const lab = o && (o.closest('[data-testid="stRadioOption"]') || o.closest("label")); return lab ? lab.innerText.trim() : "";
}
async function nav(label) {
  if (currentView() === label) return;
  const r = D.querySelector('[data-testid="stSidebar"] [data-testid="stRadio"]');
  const lab = r && [...r.querySelectorAll('[data-testid="stRadioOption"], label')].find(l => l.innerText.trim() === label);
  if (lab) lab.click();
  await waitFor(() => currentView() === label, 15000);
  await sleep(900);
  if (label === "Presentation slides") {
    await waitFor(() => curSlide() > 0, 20000);
    const stop = [...D.querySelectorAll("button")].find(b => b.innerText.includes("Stop auto-play"));
    if (stop) { stop.click(); await sleep(1500); }
  }
}
async function gotoSlide(n) {
  await waitFor(() => curSlide() > 0, 20000);
  let guard = 30;
  while (curSlide() !== n && guard-- > 0 && !G.stopped) {
    const c = curSlide(); const b = c < n ? nextBtn() : prevBtn(); if (!b) break;
    b.click(); await waitFor(() => curSlide() !== c, 8000); await sleep(250);
  }
  await sleep(500);
}

// ---------- pointing ----------
let target = null, tipX = -50, tipY = -50, showStick = false;
function point(els) {
  target = els && els.length ? els : null;
  ring.classList.toggle("show", !!target);
}
function shoulder() { const r = fig.getBoundingClientRect(); const s = r.width / 170; return {x: r.left + 52 * s, y: r.top + 160 * s, s}; }
function frame() {
  // keep silent any other sound on the page while the guide talks (e.g. the slides' own voice)
  if (G.running) D.querySelectorAll("audio, video").forEach(a => { if (!a.paused) a.pause(); });
  // mouth
  let open = 1.6;
  if (!audio.paused && analyser) { analyser.getByteTimeDomainData(buf); let s = 0; for (let i = 0; i < buf.length; i++) { const v = (buf[i] - 128) / 128; s += v * v; } open = 1.6 + Math.min(9, Math.sqrt(s / buf.length) * 55); }
  else if (!audio.paused || G.tts) open = 1.6 + Math.abs(Math.sin(Date.now() / 90)) * 6;
  const m = $("g-mouth"); if (m) m.setAttribute("ry", open.toFixed(1));
  // ring + stick
  const sh = shoulder(); let ang = 200, len = 46;
  const u = target ? union(target) : null;
  if (u && u.width > 0) {
    ring.style.left = (u.left - 8) + "px"; ring.style.top = (u.top - 8) + "px"; ring.style.width = (u.width + 16) + "px"; ring.style.height = (u.height + 16) + "px";
    const vw = W.innerWidth, vh = W.innerHeight;
    let tx = Math.min(Math.max(sh.x - 40, u.left + 24), u.right - 24), ty = Math.min(Math.max(sh.y - 40, u.top + 24), u.bottom - 24);
    tx = (tx + (u.left + u.right) / 2) / 2; ty = Math.min(Math.max((ty + (u.top + u.bottom) / 2) / 2, 20), vh - 20); tx = Math.min(Math.max(tx, 20), vw - 20);
    tipX += (tx - tipX) * 0.12; tipY += (ty - tipY) * 0.12; showStick = true;
    ang = Math.atan2(tipY - sh.y, tipX - sh.x) * 180 / Math.PI;
  } else { showStick = false; }
  const arm = $("g-arm");
  if (arm) arm.setAttribute("transform", `translate(52 160) rotate(${showStick ? ang : 150})`);
  const hand = {x: sh.x + Math.cos((showStick ? ang : 150) * Math.PI / 180) * 50 * sh.s, y: sh.y + Math.sin((showStick ? ang : 150) * Math.PI / 180) * 50 * sh.s};
  if (showStick && fig.classList.contains("in") && !fig.classList.contains("mini")) {
    line.setAttribute("x1", hand.x); line.setAttribute("y1", hand.y); line.setAttribute("x2", tipX); line.setAttribute("y2", tipY);
    tip.setAttribute("cx", tipX); tip.setAttribute("cy", tipY); pulse.setAttribute("cx", tipX); pulse.setAttribute("cy", tipY);
    line.style.opacity = tip.style.opacity = pulse.style.opacity = 1;
  } else {
    const ex = hand.x + Math.cos(150 * Math.PI / 180) * 70, ey = hand.y + Math.sin(150 * Math.PI / 180) * 70;
    line.setAttribute("x1", hand.x); line.setAttribute("y1", hand.y); line.setAttribute("x2", ex); line.setAttribute("y2", ey);
    line.style.opacity = fig.classList.contains("in") && !fig.classList.contains("mini") ? 1 : 0; tip.style.opacity = pulse.style.opacity = 0;
    tipX = hand.x; tipY = hand.y;
  }
  G.raf = requestAnimationFrame(frame);
}
G.raf = requestAnimationFrame(frame);

// ---------- bubble ----------
function say(text, step) {
  $("g-text").textContent = text;
  $("g-step").textContent = step || "";
  bubble.classList.add("show");
}
function buttons(list) {
  const box = $("g-btns"); box.innerHTML = "";
  list.forEach(([label, fn, main]) => { const b = D.createElement("button"); b.className = "g-btn" + (main ? " main" : ""); b.textContent = label; b.onclick = fn; box.appendChild(b); });
}
function status(t) { $("g-status").textContent = t || ""; }
function bar(p) { $("g-bar").firstElementChild.style.width = (p * 100) + "%"; $("g-bar").style.display = p === null ? "none" : "block"; }

// ---------- the tour ----------
G.i = 0; G.running = false; G.paused = false; G.stopped = false;
function runButtons() {
  buttons([[G.paused ? "▶ Resume" : "⏸ Pause", togglePause, true], ["⏭ Skip", skip], ["💬 Ask me", openAsk], ["✕ Stop", stop]]);
}
function idleButtons() {
  buttons([["▶ Start the tour", () => start(0), true], ["🎤 Present the slides", () => present(1)], ["💬 Ask me", openAsk], ["Hide", hide]]);
}
async function waitWhilePaused() { while (G.paused && !G.stopped) await sleep(200); }
async function runStep(i, tok) {
  const s = DATA.steps[i];
  say(s.text, `Step ${i + 1} of ${DATA.steps.length}`); bar(i / DATA.steps.length);
  point(null);
  if (s.act.startsWith("nav:")) await nav(s.act.slice(4));
  if (s.act.startsWith("slide:")) { if (currentView() !== "Presentation slides") await nav("Presentation slides"); await gotoSlide(+s.act.slice(6)); }
  if (G.stopped || tok !== G.token) return;
  const els = s.target ? await waitFor(() => resolve(s.target), 12000) : null;
  if (els && els.length) {
    const u = union(els); const big = u.height > W.innerHeight * 0.6;
    els[0].scrollIntoView({behavior: "smooth", block: big ? "start" : "center"});
    await sleep(600);
    point(els);
  } else if (i === 0 || s.target === "") { const m = D.querySelector('[data-testid="stMain"]'); if (m) m.scrollTo({top: 0, behavior: "smooth"}); }
  if (G.stopped || tok !== G.token) return;
  const r = await play(s.audio);
  if (r === "blocked") { G.paused = true; status("Your browser needs one click before I can talk. Press ▶ Resume."); runButtons(); await waitWhilePaused(); if (!G.stopped) { status(""); await play(s.audio); } }
  await waitWhilePaused();
  await sleep(400);
}
async function start(from, auto) {
  const tok = G.token = (G.token || 0) + 1;
  audio.pause(); audio.dispatchEvent(new Event("ended"));
  if (!auto) unlock();
  if (!auto) { setupAnalyser(); if (ctx && ctx.state === "suspended") ctx.resume(); }
  enter(); G.running = true; G.paused = false; G.stopped = false; G.i = from || 0; G.skip = false; G.mode = "tour";
  try { sessionStorage.setItem("guideSeen", "1"); } catch (e) {}
  closeAsk(); status(""); runButtons();
  while (G.i < DATA.steps.length && !G.stopped && tok === G.token) {
    await runStep(G.i, tok);
    if (G.stopped || tok !== G.token) break;
    G.i++;
  }
  if (!G.stopped && tok === G.token) present(1, true);
}
function finish() {
  G.running = false; point(null); bar(1);
  say("That's the tour. Press Ask me if you have a question, or start the tour again.", "");
  buttons([["▶ Tour again", () => start(0), true], ["💬 Ask me", openAsk], ["Hide", hide]]);
}
function togglePause() {
  G.paused = !G.paused;
  if (G.paused) audio.pause(); else { status(""); if (audio.src && !audio.ended && audio.currentTime > 0) audio.play().catch(() => {}); }
  runButtons();
}
function skip() { if (G.mode === "present") G.advance = true; audio.pause(); audio.dispatchEvent(new Event("ended")); }
function stop() {
  G.stopped = true; G.running = false; G.paused = false; audio.pause(); audio.dispatchEvent(new Event("ended"));
  point(null); bar(null);
  say("Okay, I stopped. You can start again or ask me a question.", "");
  buttons([["▶ Start again", () => start(0), true], ["▶ Continue", () => G.mode === "present" ? present(DATA.present[Math.min((G.pi || 0) + 1, DATA.present.length - 1)].n) : start(G.i + 1)], ["💬 Ask me", openAsk], ["Hide", hide]]);
}
function enter() { fig.style.display = ""; bubble.style.display = ""; $("g-dock").style.display = "none"; fig.classList.add("in"); fig.classList.remove("mini"); bubble.classList.remove("mini"); }
function hide() { if (G.running) stop(); fig.classList.remove("in"); bubble.classList.remove("show"); point(null); setTimeout(() => { fig.style.display = "none"; bubble.style.display = "none"; $("g-dock").style.display = "block"; }, 600); }
$("g-dock").onclick = () => { enter(); say("Hi again! Shall I show you around, or do you have a question?", ""); idleButtons(); };
fig.onclick = () => { if (bubble.classList.contains("hidden")) { bubble.classList.remove("hidden"); return; } if (G.running) togglePause(); };
$("g-min").onclick = () => bubble.classList.add("hidden");
// drag the box (the guide moves with it)
(function () {
  let sx = 0, sy = 0, br = 0, bb = 0, fr = 0, fb = 0, on = false;
  const px = v => parseFloat(v) || 0;
  $("g-drag").addEventListener("pointerdown", ev => {
    on = true; sx = ev.clientX; sy = ev.clientY;
    const bs = getComputedStyle(bubble), fs = getComputedStyle(fig);
    br = px(bs.right); bb = px(bs.bottom); fr = px(fs.right); fb = px(fs.bottom);
    bubble.style.transition = "none"; $("g-drag").setPointerCapture(ev.pointerId); ev.preventDefault();
  });
  $("g-drag").addEventListener("pointermove", ev => {
    if (!on) return;
    const dx = ev.clientX - sx, dy = ev.clientY - sy;
    const nr = Math.min(Math.max(br - dx, 0), W.innerWidth - 120), nb = Math.min(Math.max(bb - dy, 0), W.innerHeight - 60);
    bubble.style.right = nr + "px"; bubble.style.bottom = nb + "px";
    fig.style.right = (fr + (nr - br)) + "px"; fig.style.bottom = Math.max(0, fb + (nb - bb)) + "px";
  });
  $("g-drag").addEventListener("pointerup", () => { on = false; bubble.style.transition = ""; });
})();

// ---------- questions ----------
const norm = s => (" " + s.toLowerCase().replace(/[^a-z0-9 ]+/g, " ").replace(/\s+/g, " ") + " ");
function best(q) {
  const t = norm(q); let bi = -1, bs = 0;
  DATA.qa.forEach((e, i) => { let s = 0;
    e.k.forEach(k => { if (t.includes(" " + k)) s += k.includes(" ") ? 2 : 1; });
    norm(e.t).split(" ").forEach(w => { if (w.length > 4 && t.includes(" " + w)) s += 0.5; });
    if (s > bs) { bs = s; bi = i; } });
  G.lastScore = bs;
  return bs >= 1 ? bi : -1;
}
function openAsk() {
  enter(); G.hold = true; if (G.running && !G.paused && !G.waitingQ) togglePause();
  $("g-ask").classList.add("show"); bubble.classList.add("show"); $("g-q").focus();
  if (!G.running) say("Ask me anything about the website, the data, the findings or the game.", "");
}
function closeAsk() { $("g-ask").classList.remove("show"); }
// "I finished the slides" / "let's go to the game" typed or said in the Ask box: a command, not a question
const GAME_CMD = [
  /\b(finish|finished|done|over|end|ended|complete|completed)\b.*\b(slides?|present|presentation|presenting)\b/,
  /\b(slides?|presentation)\b.*\b(finish|finished|done|over|end|ended|complete)\b/,
  /\b(go|move|take|switch|jump|skip|bring|open|show|start|begin|lets|let s|let us|time)\b.*\b(game|market buzz|play)\b/,
  /\b(game time|play the game|play a game|to the game|the game now|lets play|let s play)\b/,
  /\b(i m|im|i am|we re|we are|were) (done|finished)\b/,
  /(خلصت|خلصنا|انتهيت|انتهينا|اللعبة|اللعبه|القيم|نلعب)/
];
function isGameCommand(q) { const t = " " + (q || "").toLowerCase().replace(/[^a-z\u0600-\u06ff ]/g, " ").replace(/\s+/g, " ") + " "; return GAME_CMD.some(r => r.test(t)); }
async function goGame() {
  const tok = G.token = (G.token || 0) + 1;
  audio.pause(); audio.dispatchEvent(new Event("ended"));
  setupAnalyser(); if (ctx && ctx.state === "suspended") ctx.resume();
  enter(); closeAsk(); status(""); point(null);
  G.running = true; G.paused = false; G.stopped = false; G.hold = false; G.advance = false; G.waitingQ = false; G.cycling = false;
  const alive = () => !G.stopped && tok === G.token;
  await game(alive); if (!alive()) return;
  G.running = false; G.mode = ""; point(null);
  buttons([["💬 Ask me", openAsk, true], ["🎤 Present again", () => present(1)], ["▶ Website tour", () => start(0)], ["Hide", hide]]);
}

// how much of the question the prepared answer really covers (0 to 1)
const STOPW = new Set("what is are the a an of in on to and or how why who does do did you your me i we can could would should this that it its about for with explain tell please mean means use used there be was were from by at as which when where our us my give some any".split(" "));
function coverage(q, e) {
  const toks = new Set((e.k.join(" ") + " " + norm(e.t)).split(" ").filter(t => t.length >= 3));
  const words = norm(q).split(" ").filter(w => w.length >= 3 && !STOPW.has(w));
  if (!words.length) return 1;
  let c = 0; words.forEach(w => { for (const t of toks) { if (w.startsWith(t) || t.startsWith(w)) { c++; break; } } });
  return c / words.length;
}
// open questions go to the free AI helper (Gemini) through a hidden box on the page
async function askAI(q) {
  say("Let me think about that…", "You asked: " + q); point(null); status("");
  const box = D.querySelector('.st-key-ai_q input');
  if (!box) { say(DATA.fb.a, "You asked: " + q); await play(DATA.fb.s); return; }
  const val = q + "\u241e" + Date.now();
  const setter = Object.getOwnPropertyDescriptor(W.HTMLInputElement.prototype, "value").set;
  setter.call(box, val); box.dispatchEvent(new Event("input", {bubbles: true}));
  box.dispatchEvent(new KeyboardEvent("keydown", {key: "Enter", code: "Enter", keyCode: 13, which: 13, bubbles: true}));
  const slow = setTimeout(() => status("Still thinking…"), 8000);
  const el = await waitFor(() => { const a = D.getElementById("ai-answer"); return a && a.dataset.q === val ? a : null; }, 90000);
  clearTimeout(slow); status("");
  const text = el ? el.textContent.trim() : "Sorry, I could not reach my AI helper just now. Please try again.";
  say(text, "You asked: " + q);
  await speakText(text);
}
async function ask(q) {
  if (currentView() === "Market Buzz game" && isResultsCommand(q)) { say("Great, let's look at the results!", "You said: " + q); await sleep(600); goResults(); return; }
  if (isGameCommand(q)) { say("Great, let's go to the game!", "You said: " + q); await sleep(600); goGame(); return; }
  setupAnalyser();
  const i = best(q);
  if (DATA.ai && (i < 0 || coverage(q, DATA.qa[i]) < 0.6)) { await askAI(q); return; }  // weak match: let the AI answer
  const e = i >= 0 ? DATA.qa[i] : DATA.fb;
  say(e.a, "You asked: " + q); point(null); status("");
  await play(e.s);
}
$("g-go").onclick = () => { const q = $("g-q").value.trim(); if (q) { $("g-q").value = ""; ask(q); } };
$("g-q").addEventListener("keydown", ev => { if (ev.key === "Enter") $("g-go").click(); });
const SR = W.SpeechRecognition || W.webkitSpeechRecognition;
if (!SR) { $("g-mic").title = "Voice questions need Google Chrome"; $("g-mic").onclick = () => status("Voice questions need Google Chrome. Please type your question."); }
else {
  const rec = new SR(); rec.lang = "en-US"; rec.interimResults = true; let heard = "";
  rec.onresult = ev => { heard = [...ev.results].map(r => r[0].transcript).join(" "); $("g-q").value = heard; };
  rec.onend = () => { $("g-mic").textContent = "🎙"; if (heard.trim()) { $("g-q").value = ""; ask(heard.trim()); } else if ($("g-status").textContent.startsWith("Listening")) status("I did not hear a question. Try again or type it."); };
  rec.onerror = ev => status(ev.error === "not-allowed" || ev.error === "service-not-allowed"
      ? "The microphone is blocked. Click the lock icon next to the address, allow the Microphone, then reload." : "Voice did not work (" + ev.error + "). Please type your question.");
  $("g-mic").onclick = () => { audio.pause(); heard = ""; status("Listening… ask in English."); $("g-mic").textContent = "…"; try { rec.start(); } catch (e) {} };
}

// ---------- open the guide ----------
// ---------- "Present the slides": explain each slide quickly, questions only after the last slide ----------
async function present(from, intro) {
  const tok = G.token = (G.token || 0) + 1;
  audio.pause(); audio.dispatchEvent(new Event("ended"));
  unlock();
  setupAnalyser(); if (ctx && ctx.state === "suspended") ctx.resume();
  enter(); G.running = true; G.paused = false; G.stopped = false; G.hold = false; G.mode = "present";
  closeAsk(); status("");
  const alive = () => !G.stopped && tok === G.token;
  if (currentView() !== "Presentation slides") await nav("Presentation slides");
  else { const stopB = [...D.querySelectorAll("button")].find(b => b.innerText.includes("Stop auto-play")); if (stopB) { stopB.click(); await sleep(1500); } }
  if (intro && DATA.qlines.pstart) {  // coming from the website tour: announce the presentation
    say(DATA.qlines.pstart.text, "Presentation"); point(null);
    buttons([[G.paused ? "▶ Resume" : "⏸ Pause", togglePause, true], ["💬 Ask me", openAsk], ["✕ Stop", stop]]);
    await play(DATA.qlines.pstart.audio); if (!alive()) return; await sleep(300);
  }
  const list = DATA.present;
  for (let k = list.findIndex(p => p.n === (from || 1)); k >= 0 && k < list.length && alive(); k++) {
    const p = list[k]; G.pi = k;
    G.waitingQ = false; G.hold = false; G.advance = false;
    buttons([[G.paused ? "▶ Resume" : "⏸ Pause", togglePause, true], ["⏭ Next slide", skip], ["💬 Ask me", openAsk], ["✕ Stop", stop]]);
    say(p.text, `Slide ${p.n} of ${list.length}`); bar((k + 1) / list.length); point(null);
    await gotoSlide(p.n); if (!alive()) return;
    const els = resolve("slideBody");
    if (els.length) { els[0].scrollIntoView({behavior: "smooth", block: "start"}); await sleep(400); point(els); }
    G.cycling = true; cyclePoint(alive);
    let r = await play(p.audio);
    G.cycling = false;
    if (r === "blocked") { G.paused = true; status("Your browser needs one click before I can talk. Press ▶ Resume."); await waitWhilePaused(); status(""); if (alive()) await play(p.audio); }
    await waitWhilePaused(); if (!alive()) return;
    if (G.advance && k < list.length - 1) continue;
    G.advance = false;
    // no questions between slides: only after the last slide
    if (k < list.length - 1) { await sleep(600); continue; }
    G.waitingQ = true; point(null);
    say(DATA.qlines.qend.text, `Slide ${p.n} of ${list.length}`); bar(1);
    G.hold = false;
    const endButtons = () => buttons([["💬 Ask a question", () => { G.hold = true; endButtons(); openAsk(); }, true], ["▶ Go to the game now", () => { G.advance = true; G.hold = false; }], [G.hold ? "Waiting…" : "⏸ Wait", () => { G.hold = true; endButtons(); }], ["✕ Stop", stop]]);
    endButtons();
    await play(DATA.qlines.qend.audio); if (!alive()) return;
    // then he moves to the game by himself (a question or Wait holds the countdown)
    let left = 15;
    while (alive() && !G.advance) {
      if (!G.hold) { status(`Moving to the game in ${left} s`); if (left-- <= 0) break; }
      else status("Questions time. Press ▶ Go to the game now when you are ready.");
      await sleep(1000);
    }
    status("");
  }
  if (!alive()) return;
  G.waitingQ = false; G.advance = false;
  await game(alive); if (!alive()) return;
  G.running = false; G.waitingQ = false; G.mode = ""; point(null);
  buttons([["💬 Ask me", openAsk, true], ["🎤 Present again", () => present(1)], ["▶ Website tour", () => start(0)], ["Hide", hide]]);
}

function slideParts() {
  const parts = all(".slide-card h2, .slide-list li, .slide-table tr, .stPlotlyChart, [data-testid='stImage'], .note-box, .slide-title-page .big, .slide-title-page .sub, .slide-title-page .who, .flow-step, .code, .thanks", main())
    .filter(e => !(e.tagName === "TR" && e.querySelector("th")));
  return parts.sort((a, b) => { const x = a.getBoundingClientRect(), y = b.getBoundingClientRect(); return (x.top - y.top) || (x.left - y.left); });
}
async function cyclePoint(alive) {
  await sleep(400);
  const parts = slideParts(); if (!parts.length) return;
  let i = 0;
  while (G.cycling && alive()) {
    if (!G.paused) {
      const el = parts[i % parts.length]; point([el]);
      const r = el.getBoundingClientRect(); if (r.top < 60 || r.bottom > W.innerHeight - 40) el.scrollIntoView({behavior: "smooth", block: "center"});
      i++;
    }
    const d = isFinite(audio.duration) && audio.duration > 0 ? audio.duration : 9;
    await sleep(Math.min(4000, Math.max(1800, d * 1000 / parts.length)));
  }
}

// ---------- the class game and its live results ----------
const gl = id => DATA.qlines[id];
async function talk(id, target, extra, alive) {
  const l = gl(id); say((extra ? extra + "  " : "") + l.text, "Market Buzz game");
  if (target) { const els = await waitFor(() => resolve(target), 8000); if (els && els.length) { els[0].scrollIntoView({behavior: "smooth", block: "center"}); await sleep(700); point(els); } }
  if (!alive()) return;
  const r = await play(l.audio);
  if (r === "blocked") { G.paused = true; status("Press ▶ Resume so I can talk."); await waitWhilePaused(); status(""); if (alive()) await play(l.audio); }
  await waitWhilePaused();
}
function answersCount() { const h = heading("Live class results"); const m = h && h.innerText.match(/\((\d+) answers?\)/); return m ? +m[1] : 0; }
function metricVal(label) {
  const m = [...D.querySelectorAll('[data-testid="stMetric"]')].find(e => e.textContent.toLowerCase().includes(label.toLowerCase()));
  if (!m) return null; const v = m.querySelector('[data-testid="stMetricValue"]'); const t = (v ? v.innerText : m.innerText).replace(/,/g, "");
  const n = t.match(/-?\d+(\.\d+)?/); return n ? +n[0] : null;
}
async function refreshResults() { const b = [...D.querySelectorAll("button")].find(x => x.innerText.includes("Update results")); if (b) { b.click(); await sleep(2500); } }
async function game(alive) {
  G.mode = "game"; G.hold = false;
  await nav("Market Buzz game"); if (!alive()) return;
  buttons([[G.paused ? "▶ Resume" : "⏸ Pause", togglePause, true], ["💬 Ask me", openAsk], ["✕ Stop", stop]]);
  await talk("g1", "head+:Market Buzz|[data-testid=stImage]", "", alive); if (!alive()) return;
  await talk("g2", "after:Market Buzz|.note-box", "", alive); if (!alive()) return;
  await talk("g3", "head:Live class results", "", alive); if (!alive()) return;
  while (alive()) {
    // wait for answers; the host presses "Show the results"
    G.showResults = false;
    buttons([["📊 Show the results", () => { G.showResults = true; }, true], ["💬 Ask me", openAsk], ["✕ Stop", stop]]);
    // he explains the results by himself once answers stop coming in (45 s with no new answer)
    let tick = 0, lastN = answersCount(), quiet = 0;
    while (alive() && !G.showResults) {
      if (tick % 6 === 0) await refreshResults();
      const n = answersCount();
      if (n !== lastN) { lastN = n; quiet = 0; } else if (audio.paused) quiet++;
      if (n >= 1 && quiet >= 45) break;
      status(n >= 1 ? `Answers so far: ${n}. I'll explain the results when answers stop coming in, or press 📊 Show the results.`
                    : `Answers so far: ${n}. Waiting for the class to play…`);
      tick++; await sleep(1000);
    }
    if (!alive()) return;
    const ok = await explainResults(alive);
    if (ok === "few") continue;
    return;
  }
}

// read the real numbers out loud (browser voice) while the bubble shows them
function speakText(text) {
  return new Promise(resolve => {
    const S = W.speechSynthesis; if (!S || !W.SpeechSynthesisUtterance) { setTimeout(resolve, 3500); return; }
    const u = new W.SpeechSynthesisUtterance(text); u.lang = "en-US"; u.rate = 1.05;
    const vs = S.getVoices().filter(v => /^en/i.test(v.lang));
    u.voice = vs.find(v => /David|Guy|Alex|Daniel|Fred|Aaron|Male|Ryan|Christopher|Eric/i.test(v.name)) || vs.find(v => /en-US/i.test(v.lang)) || vs[0] || null;
    G.tts = true; const done = () => { G.tts = false; resolve(); };
    u.onend = done; u.onerror = done; S.cancel(); S.speak(u);
    setTimeout(() => { if (G.tts) { S.cancel(); done(); } }, 25000);
  });
}
async function sayLive(text, step, alive) { if (!alive()) return; say(text, step); await Promise.all([speakText(text), sleep(Math.min(16000, text.length * 45))]); }

async function explainResults(alive) {
  G.mode = "game"; closeAsk();
  status(""); await refreshResults(); await sleep(1500);
  const pos = metricVal("Avg price, positive talk"), neg = metricVal("Avg price, negative talk");
  const bp = metricVal("Would buy, positive talk"), bn = metricVal("Would buy, negative talk");
  const n = answersCount();
  if (pos === null && neg === null) { await talk("rfew", "head:Live class results", "", alive); return "few"; }
  if (pos === null || neg === null) {
    // only one group has answered: explain that group, compare nothing
    const good = pos !== null, price = Math.round(good ? pos : neg), buy = good ? bp : bn;
    buttons([[G.paused ? "▶ Resume" : "⏸ Pause", togglePause, true], ["💬 Ask me", openAsk], ["✕ Stop", stop]]);
    const h0 = heading("Live class results"); if (h0) { h0.scrollIntoView({behavior: "smooth", block: "start"}); await sleep(500); }
    point(resolve("metrics"));
    await sayLive(`Here are the results. ${n === 1 ? "One person" : n + " people"} played, and all of them heard ${good ? "good" : "bad"} talk. `
      + `They would pay ${price} fils on average${buy !== null ? `, and ${Math.round(buy)} percent would buy the shares` : ""}. `
      + `The offer price is 500 fils, so ${price > 500 ? "they valued the shares above the offer" : price < 500 ? "they valued the shares below the offer" : "they valued the shares at the offer price"}.`, "The live numbers", alive);
    if (!alive()) return;
    await sayLive(`Nobody heard ${good ? "bad" : "good"} talk yet, so we cannot compare the two groups this time. With more players, we would see if talk moves the demand curve.`, "What we can say", alive);
    return "done";
  }
  const gap = Math.round(pos - neg);
  const nums = `Good talk: ${Math.round(pos)} fils, bad talk: ${Math.round(neg)} fils (${gap >= 0 ? "+" : ""}${gap} fils). Would buy: ${bp}% vs ${bn}%.`;
  buttons([[G.paused ? "▶ Resume" : "⏸ Pause", togglePause, true], ["💬 Ask me", openAsk], ["✕ Stop", stop]]);
  await talk("r1", "metrics", nums, alive); if (!alive()) return;
  point(resolve("metrics"));
  await sayLive(`${n} of you played. Players who heard good talk would pay ${Math.round(pos)} fils on average, and players who heard bad talk would pay ${Math.round(neg)} fils. `
    + (Math.abs(gap) < 1 ? "That is the same price." : `That is a gap of ${Math.abs(gap)} fils.`)
    + (bp !== null && bn !== null ? ` ${Math.round(bp)} percent of the good talk group would buy the shares, against ${Math.round(bn)} percent of the bad talk group.` : ""), "The live numbers", alive);
  if (!alive()) return;
  await talk(Math.abs(gap) < 15 ? "rsame" : gap > 0 ? "rpos" : "rneg", "after:Live class results|.stPlotlyChart", nums, alive); if (!alive()) return;
  const charts = all(".stPlotlyChart", main()); const h = heading("Live class results"); const top = h ? h.getBoundingClientRect().top : 0;
  const after3 = charts.filter(c => c.getBoundingClientRect().top > top)[2];
  if (after3) { after3.scrollIntoView({behavior: "smooth", block: "center"}); await sleep(600); }
  G.tmpTarget = after3;
  await talk("rcurve", null, nums, alive); if (after3) point([after3]);
  if (!alive()) return;
  await sayLive(gap >= 15 ? "In our chart, the good talk curve sits to the right of the bad talk curve: at every price, more of the good talk group would still buy. Good talk shifted demand to the right."
    : gap <= -15 ? "In our chart, the bad talk curve sits to the right this time: at the same prices, more of the bad talk group would still buy. With a small class, a few answers can flip the result."
    : "In our chart, the two curves are close together, so this time the talk did not shift demand much.", "What the demand chart shows", alive);
  if (!alive()) return;
  await talk("rmean", "after:Live class results|.note-box", nums, alive);
  return "done";
}

// "we're done" / "show the results" on the game page: explain the results now
const RESULTS_CMD = [/\b(done|finished|finish|ready|submitted|answered|over|complete)\b/, /\bresults?\b/, /\b(everyone|everybody|all of us|we all)\b.*\b(played|answered|submitted|voted)\b/, /(خلصنا|خلصت|النتائج|النتيجة|انتهينا)/];
function isResultsCommand(q) { const t = " " + (q || "").toLowerCase().replace(/[^a-z\u0600-\u06ff ]/g, " ").replace(/\s+/g, " ") + " "; return RESULTS_CMD.some(r => r.test(t)) && !/\b(what|how|why|who|which|when|where)\b/.test(t); }
async function goResults() {
  if (G.mode === "game" && G.running && G.showResults === false) { G.showResults = true; closeAsk(); return; }
  const tok = G.token = (G.token || 0) + 1;
  audio.pause(); audio.dispatchEvent(new Event("ended"));
  setupAnalyser(); if (ctx && ctx.state === "suspended") ctx.resume();
  enter(); closeAsk(); point(null);
  G.running = true; G.paused = false; G.stopped = false; G.hold = false;
  const alive = () => !G.stopped && tok === G.token;
  if (currentView() !== "Market Buzz game") { await nav("Market Buzz game"); if (!alive()) return; }
  const r = await explainResults(alive); if (!alive()) return;
  if (r === "few") { await game(alive); if (!alive()) return; }
  G.running = false; G.mode = ""; point(null);
  buttons([["💬 Ask me", openAsk, true], ["🎤 Present again", () => present(1)], ["▶ Website tour", () => start(0)], ["Hide", hide]]);
}


G.start = start; G.ask = openAsk; G.present = present; G.game = () => { const tok = G.token = (G.token || 0) + 1; setupAnalyser(); enter(); G.running = true; G.stopped = false; G.paused = false;
  game(() => !G.stopped && tok === G.token).then(() => { if (tok === G.token) { G.running = false; buttons([["💬 Ask me", openAsk, true], ["Hide", hide]]); } }); };
G.destroy = () => { cancelAnimationFrame(G.raf); audio.pause(); root.remove(); css.remove(); };
let seen = false; try { seen = sessionStorage.getItem("guideSeen") === "1"; } catch (e) {}
setTimeout(() => {
  if (seen) { fig.style.display = "none"; bubble.style.display = "none"; $("g-dock").style.display = "block"; return; }
  enter();
  setTimeout(async () => {
    say(DATA.steps[0].text, "");
    idleButtons();
    // try to start talking straight away; browsers allow sound only after one click, so otherwise wait for "Start"
    const probe = new Audio(DATA.steps[0].audio); probe.muted = false; probe.volume = 0.001;
    let ok = false;
    try { await probe.play(); ok = true; probe.pause(); } catch (e) { ok = false; }
    if (ok && !G.running) start(0, true);
    else status("Press ▶ Start the tour and I will show you around.");
  }, 900);
}, 1500);
})();
"""


UIFX_JS = r"""
(function () {
  // count the key numbers up when they first appear (visual only: the final text is exactly the original)
  const W = window, D = document;
  if (W.__uifx) return; W.__uifx = true;
  function animate(el) {
    if (el.dataset.anim === "1") return;
    const final = el.textContent; const m = final.match(/-?[\d,]*\.?\d+/);
    if (!m || el.dataset.counted === final) return;
    el.dataset.counted = final; el.dataset.anim = "1";
    const numTxt = m[0], target = parseFloat(numTxt.replace(/,/g, "")); if (!isFinite(target)) return;
    const dec = (numTxt.split(".")[1] || "").length, comma = numTxt.includes(","), pre = final.slice(0, m.index), post = final.slice(m.index + numTxt.length);
    const fmt = v => { let t = v.toFixed(dec); if (comma) { const p = t.split("."); p[0] = p[0].replace(/\B(?=(\d{3})+(?!\d))/g, ","); t = p.join("."); } return pre + t + post; };
    const t0 = performance.now(), dur = 900;
    function step(t) { const k = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - k, 3); el.textContent = k < 1 ? fmt(target * e) : final; if (k < 1) requestAnimationFrame(step); else el.dataset.anim = ""; }
    requestAnimationFrame(step);
  }
  setInterval(() => {
    D.querySelectorAll('[data-testid="stMetricValue"] div, [data-testid="stMetricValue"] > p').forEach(el => { if (!el.children.length) animate(el); });
  }, 700);
})();
"""


# ---------- optional free AI answers (Google Gemini) for questions with no prepared answer ----------
AI_SYSTEM = (
    "You are the friendly AI guide of the Kuwait Banking Monitor, an MBA 551 Managerial Economics project by Sara Alkanderi and Dana Almusallam. "
    "The live dashboard covers Kuwait's listed banks: share prices (Yahoo Finance), the Brent oil price, the US interest rate (FRED), "
    "World Bank indicators (bad loans, capital, lending rate, spread, credit, broad money, GDP growth, inflation) and a news mood score "
    "from NewsData.io headlines scored with VADER plus finance words. Findings: Kuwait's banks look healthy (low bad loans, strong capital), "
    "bank shares do not simply follow oil, and talk can move prices. A class game, Market Buzz, tests if good or bad talk changes what people would pay "
    "for new shares of a fictional bank at 500 fils. "
    "Answer the question in 2 to 4 short spoken sentences in plain English, no lists, no markdown, no emojis. "
    "You may answer general economics and business questions and link them to the project when it fits. "
    "Never invent statistics or numbers about the project or Kuwait; if you are not sure, say so. Do not give personal investment advice."
)


def _ai_key():
    try:
        return st.secrets.get("GEMINI_API_KEY", "") or os.environ.get("GEMINI_API_KEY", "")
    except Exception:
        return os.environ.get("GEMINI_API_KEY", "")


AI_ERRORS = []  # last problems talking to Gemini (model, status, short reason), shown hidden on the page for checking


@st.cache_data(ttl=3600, show_spinner=False)
def _ai_models(key):
    """Gemini models this key can use: quick "lite" models first, then the normal flash models."""
    names = []
    try:
        r = requests.get("https://generativelanguage.googleapis.com/v1beta/models", params={"pageSize": 200},
                         headers={"x-goog-api-key": key}, timeout=10)
        for m in r.json().get("models", []):
            n = m.get("name", "").split("/")[-1]
            if "generateContent" in m.get("supportedGenerationMethods", []) and "flash" in n and not any(x in n for x in ("image", "tts", "audio", "live", "exp", "native", "computer", "robotics")):
                names.append(n)
    except Exception:
        pass
    lite = sorted([n for n in names if "lite" in n and "preview" not in n], reverse=True)
    full = sorted([n for n in names if "lite" not in n and "preview" not in n], reverse=True)
    out = []
    for n in ["gemini-flash-lite-latest", "gemini-flash-latest"] + lite + full:
        if n not in out:
            out.append(n)
    return out


def ai_answer(question):
    """Gemini's answer, or "" if the key is missing or every try fails (failures are not cached)."""
    if not _ai_key():
        return ""
    try:
        return _ai_answer_cached(question)
    except Exception as e:
        AI_ERRORS.append(("all", "-", str(e)[:120]))
        return ""


@st.cache_data(ttl=3600, show_spinner=False)
def _ai_answer_cached(question):
    import time
    key = _ai_key()
    body = {"systemInstruction": {"parts": [{"text": AI_SYSTEM}]},
            "contents": [{"role": "user", "parts": [{"text": question[:500]}]}],
            "generationConfig": {"maxOutputTokens": 600, "temperature": 0.4}}
    url = "https://generativelanguage.googleapis.com/v1beta/models/{}:generateContent"
    hdr = {"x-goog-api-key": key, "Content-Type": "application/json"}
    start = time.time()
    del AI_ERRORS[:]
    for model in _ai_models(key)[:6]:
        if time.time() - start > 45:
            break
        try:
            r = requests.post(url.format(model), headers=hdr, json=body, timeout=15)
            if r.status_code != 200:
                msg = ""
                try:
                    msg = r.json().get("error", {}).get("message", "")
                except Exception:
                    msg = r.text
                AI_ERRORS.append((model, r.status_code, msg[:120]))
                continue
            cand = r.json().get("candidates", [{}])[0]
            parts = cand.get("content", {}).get("parts", [])
            text = " ".join(p.get("text", "") for p in parts if not p.get("thought")).strip()
            text = re.sub(r"[*_#`]+", "", text)
            if text:
                return text
            AI_ERRORS.append((model, 200, "empty: " + str(cand.get("finishReason", ""))))
        except Exception as e:
            AI_ERRORS.append((model, "x", type(e).__name__))
    raise RuntimeError("no answer")


def _ai_bridge():
    with st.sidebar:
        _ai_fragment()


@st.fragment
def _ai_fragment():
    """Hidden box: the guide types an open question here, Python asks Gemini, and the answer is put on the page for the guide to read.
    It is a fragment, so asking a question re-runs only this little box, not the whole dashboard."""
    if True:
        st.markdown("<style>div.st-key-ai_q {position: absolute !important; left: -9999px !important; height: 1px; overflow: hidden;}</style>", unsafe_allow_html=True)
        q = st.text_input("ai question", key="ai_q", label_visibility="collapsed")
        if q:
            ans = ai_answer(q.split("\u241e")[0]) or "Sorry, I could not reach my AI helper just now. Please ask me in a different way, or try again in a moment."
            diag = " | ".join(f"{m} {c} {r}" for m, c, r in AI_ERRORS[-6:])
            st.markdown(f"<div id='ai-answer' data-q='{html.escape(q, quote=True)}' data-err='{html.escape(diag, quote=True)}' style='display:none'>{html.escape(ans)}</div>", unsafe_allow_html=True)


def render_guide():
    """Puts the guide into the page once per visit (sidebar, so it is on every view)."""
    first = not st.session_state.get("_guide_sent")
    if first:
        payload = json.dumps(_data())
        st.session_state["_guide_sent"] = True
    else:
        payload = ""
    engine = ENGINE_JS.replace("%VERSION%", VERSION + "-" + CHOSEN).replace("%FIG%", json.dumps(FIGURES[CHOSEN]))
    with st.sidebar:
        components.html(
            "<script>\n"
            "const P = window.parent;\n"
            f"const payload = {json.dumps(payload)};\n"
            f"const engine = {json.dumps(engine)};\n"
            f"if (!(P.__guide && P.__guide.version === {json.dumps(VERSION + '-' + CHOSEN)}) && payload) {{\n"
            "  P.__guideData = payload;\n"
            "  const s = P.document.createElement('script'); s.textContent = engine; P.document.body.appendChild(s);\n"
            "}\n"
            f"if (!P.__uifx) {{ const u = P.document.createElement('script'); u.textContent = {json.dumps(UIFX_JS)}; P.document.body.appendChild(u); }}\n"
            "</script>",
            height=0,
        )
    _ai_bridge()


def start_button(label="▶ Start the live AI tour", key="guide_start", mode="tour"):
    """A gold button in the page that starts the guide (sound is allowed because it is a click)."""
    components.html(
        f"""
<style>body {{margin: 0; font-family: "Source Sans Pro", Arial, sans-serif;}}
button {{width: 100%; padding: 10px 12px; border-radius: 10px; border: 1px solid #A88A55; cursor: pointer; font-weight: 700; font-size: 1rem;
         background: linear-gradient(180deg, #D6BC8A, #C5A46D); color: #0B192C;}} button:hover {{background: #B08F57;}}</style>
<button id="b">{label}</button>
<script>
document.getElementById("b").onclick = () => {{
  const g = window.parent.__guide;
  if (g && g.start) {{ if ("{mode}" === "present") g.present(1); else g.start(0); }} else document.getElementById("b").textContent = "The guide is still loading… try again in a moment";
}};
</script>""",
        height=78,
    )
