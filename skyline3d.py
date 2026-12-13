"""Kuwait City skyline in 3D (SVG): extruded city blocks with lit windows, Kuwait Towers with shaded spheres,
Liberation Tower and Al Hamra Tower, in navy and champagne gold. Visual only."""
import random
import urllib.parse

W, H, D = 900, 190, 9          # canvas, and depth of the 3D side faces
BASE = 178                     # ground line


def _block(x, w, h, rnd):
    top = BASE - h
    s = []
    # side face (darker), top face (lit), front face (gradient)
    s.append(f"<path d='M{x+w} {BASE} V{top} l{D} {-D*0.6:.1f} V{BASE-D*0.6:.1f} Z' fill='url(#side)'/>")
    s.append(f"<path d='M{x} {top} l{D} {-D*0.6:.1f} H{x+w+D} l{-D} {D*0.6:.1f} Z' fill='url(#roof)'/>")
    s.append(f"<rect x='{x}' y='{top}' width='{w}' height='{h}' fill='url(#front)' stroke='#C5A46D' stroke-opacity='.45' stroke-width='.8'/>")
    # windows
    for wy in range(int(top) + 7, BASE - 6, 9):
        for wx in range(x + 4, x + w - 4, 7):
            if rnd.random() < 0.38:
                s.append(f"<rect x='{wx}' y='{wy}' width='3' height='4' fill='#E2CB9C' fill-opacity='{rnd.choice([.35,.55,.8])}'/>")
    return "".join(s)


def _svg():
    rnd = random.Random(7)
    p = [f"<svg xmlns='http://www.w3.org/2000/svg' width='{W}' height='{H}' viewBox='0 0 {W} {H}'>",
         "<defs>"
         "<linearGradient id='front' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#24466F'/><stop offset='1' stop-color='#0E2036'/></linearGradient>"
         "<linearGradient id='side' x1='0' y1='0' x2='1' y2='0'><stop offset='0' stop-color='#0B1A2C'/><stop offset='1' stop-color='#13284A'/></linearGradient>"
         "<linearGradient id='roof' x1='0' y1='0' x2='1' y2='0'><stop offset='0' stop-color='#D6BC8A'/><stop offset='1' stop-color='#8C7245'/></linearGradient>"
         "<linearGradient id='shaft' x1='0' y1='0' x2='1' y2='0'><stop offset='0' stop-color='#0E2036'/><stop offset='.45' stop-color='#3A6194'/><stop offset='1' stop-color='#0B1A2C'/></linearGradient>"
         "<radialGradient id='ball' cx='.35' cy='.3' r='.75'><stop offset='0' stop-color='#F3E3C0'/><stop offset='.35' stop-color='#C5A46D'/><stop offset='.75' stop-color='#1E4A6E'/><stop offset='1' stop-color='#0B1A2C'/></radialGradient>"
         "<linearGradient id='hamra' x1='0' y1='0' x2='1' y2='0'><stop offset='0' stop-color='#0E2036'/><stop offset='.5' stop-color='#4A73A6'/><stop offset='.62' stop-color='#E2CB9C' stop-opacity='.8'/><stop offset='1' stop-color='#13284A'/></linearGradient>"
         "<linearGradient id='sea' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#C5A46D' stop-opacity='.5'/><stop offset='1' stop-color='#C5A46D' stop-opacity='0'/></linearGradient>"
         "</defs>"]
    # back row (smaller, faded) then front row
    p.append("<g opacity='.55' transform='translate(14,-10)'>")
    for x, w, h in [(20, 34, 40), (70, 28, 52), (300, 30, 46), (470, 26, 58), (600, 34, 44), (800, 30, 50)]:
        p.append(_block(x, w, h, rnd))
    p.append("</g>")
    for x, w, h in [(0, 40, 34), (44, 30, 48), (78, 36, 30), (118, 28, 62), (150, 40, 40), (196, 30, 70), (230, 34, 44),
                    (330, 30, 56), (366, 42, 38), (412, 30, 74), (520, 34, 50), (558, 28, 36), (650, 40, 60), (694, 30, 42),
                    (760, 34, 66), (840, 40, 46)]:
        p.append(_block(x, w, h, rnd))
    # Liberation Tower (x ~ 280)
    p.append("<path d='M276 178 L279 70 H289 L292 178 Z' fill='url(#shaft)' stroke='#C5A46D' stroke-opacity='.6' stroke-width='.8'/>"
             "<ellipse cx='284' cy='66' rx='11' ry='5' fill='url(#ball)'/><path d='M284 61 V18' stroke='#E2CB9C' stroke-width='1.6'/>")
    # Al Hamra Tower (x ~ 470): twisted, curved face
    p.append("<path d='M458 178 V40 Q470 12 486 20 Q478 70 492 178 Z' fill='url(#hamra)' stroke='#C5A46D' stroke-opacity='.6' stroke-width='.8'/>")
    # Kuwait Towers (x ~ 590): three shafts with shaded spheres
    p.append("<path d='M598 178 L601 30 L604 178 Z' fill='url(#shaft)'/><path d='M601 30 V6' stroke='#E2CB9C' stroke-width='1.4'/>"
             "<circle cx='601' cy='92' r='19' fill='url(#ball)'/><circle cx='601' cy='58' r='10' fill='url(#ball)'/>"
             "<path d='M622 178 L624 92 L626 178 Z' fill='url(#shaft)'/><circle cx='624' cy='112' r='13' fill='url(#ball)'/>"
             "<path d='M578 178 L580 120 L582 178 Z' fill='url(#shaft)'/>")
    # sea line with reflection glow
    p.append(f"<rect x='0' y='{BASE}' width='{W}' height='12' fill='url(#sea)'/><path d='M0 {BASE} H{W}' stroke='#C5A46D' stroke-opacity='.8' stroke-width='1.5'/>")
    p.append("</svg>")
    return "".join(p)


SKYLINE3D_SVG = _svg()
SKYLINE3D_URI = "data:image/svg+xml;utf8," + urllib.parse.quote(SKYLINE3D_SVG)
_FADED = SKYLINE3D_SVG.replace("viewBox='0 0 900 190'>", "viewBox='0 0 900 190'><g opacity='.42'>", 1).replace("</svg>", "</g></svg>")
SKYLINE3D_FADED_URI = "data:image/svg+xml;utf8," + urllib.parse.quote(_FADED)

# Page background: "دولة الكويت" (State of Kuwait) in 3D gold letters above the 3D skyline, kept faint behind the content
def _page_svg():
    t = "دولة الكويت"
    font = "font-family='Amiri, Noto Naskh Arabic, Geeza Pro, Segoe UI, Tahoma, Arial, serif' font-size='58' font-weight='700' text-anchor='middle'"
    layers = "".join(f"<text x='{450+i}' y='{64+i}' {font} fill='#5A4628'>{t}</text>" for i in range(6, 0, -1))
    face = (f"<defs><linearGradient id='gold' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#F3E3C0'/>"
            f"<stop offset='.55' stop-color='#C5A46D'/><stop offset='1' stop-color='#8C7245'/></linearGradient></defs>"
            f"<text x='450' y='64' {font} fill='url(#gold)'>{t}</text>")
    inner = SKYLINE3D_SVG.split(">", 1)[1].rsplit("</svg>", 1)[0]
    return ("<svg xmlns='http://www.w3.org/2000/svg' width='900' height='290' viewBox='0 0 900 290'><g opacity='.42'>"
            + layers + face + "<g transform='translate(0,100)'>" + inner + "</g></g></svg>")


PAGE_BG_URI = "data:image/svg+xml;utf8," + urllib.parse.quote(_page_svg())


def _text_svg(op=1.0):
    t = "دولة الكويت"
    font = "font-family='Amiri, Noto Naskh Arabic, Geeza Pro, Segoe UI, Tahoma, Arial, serif' font-size='58' font-weight='700' text-anchor='middle'"
    layers = "".join(f"<text x='{200+i}' y='{66+i}' {font} fill='#4A3A20'>{t}</text>" for i in range(6, 0, -1))
    return ("<svg xmlns='http://www.w3.org/2000/svg' width='420' height='90' viewBox='0 0 420 90'>"
            "<defs><linearGradient id='g' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#F3E3C0'/>"
            "<stop offset='.55' stop-color='#C5A46D'/><stop offset='1' stop-color='#8C7245'/></linearGradient></defs>"
            f"<g opacity='{op}'>" + layers + f"<text x='200' y='66' {font} fill='url(#g)'>{t}</text></g></svg>")


KUWAIT3D_TEXT_URI = "data:image/svg+xml;utf8," + urllib.parse.quote(_text_svg(0.9))
