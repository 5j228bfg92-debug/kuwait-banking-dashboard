"""Looks for the AI guide (drawn in SVG). Every look keeps the same parts the tour engine moves:
#g-eyes (blinks), #g-mouth (talks) and #g-arm (holds the pointer, shoulder at 52,160)."""

_SHADOW = '<ellipse cx="92" cy="226" rx="62" ry="6" fill="rgba(0,0,0,.15)"/>'
_EYES = ('<g id="g-eyes"><ellipse cx="80" cy="{y}" rx="4" ry="4.6" fill="#1D1D1B"/><ellipse cx="105" cy="{y}" rx="4" ry="4.6" fill="#1D1D1B"/>'
         '<circle cx="81.5" cy="{y2}" r="1.3" fill="#fff"/><circle cx="106.5" cy="{y2}" r="1.3" fill="#fff"/></g>')


def _eyes(y=80):
    return _EYES.format(y=y, y2=y - 1.5)


def _arm(sleeve, hand):
    return (f'<g id="g-arm"><line x1="0" y1="0" x2="46" y2="0" stroke="{sleeve}" stroke-width="15" stroke-linecap="round"/>'
            f'<circle cx="50" cy="0" r="8" fill="{hand}"/></g>')


def _label(color="#C5A46D"):
    return f'<text x="92" y="222" text-anchor="middle" font-family="Source Sans Pro, Arial" font-size="11" font-weight="700" fill="{color}">AI GUIDE</text>'


FIGURES = {
    # 1. Business presenter in a navy suit with a champagne tie
    "suit": (
        '<svg viewBox="0 0 170 230" xmlns="http://www.w3.org/2000/svg">' + _SHADOW +
        '<path d="M30 230 C30 175 52 150 92 148 C132 150 154 175 154 230 Z" fill="#0B192C"/>'
        '<path d="M74 150 L92 182 L110 150 Z" fill="#FFFFFF"/>'
        '<path d="M88 156 L96 156 L99 196 L92 206 L85 196 Z" fill="#C5A46D"/>'
        '<path d="M74 150 L86 176 L68 168 Z M110 150 L98 176 L116 168 Z" fill="#132A45"/>'
        '<rect x="80" y="122" width="24" height="30" rx="8" fill="#D9A47E"/>'
        '<ellipse cx="92" cy="86" rx="34" ry="40" fill="#E6B48F"/>'
        '<ellipse cx="58" cy="90" rx="6" ry="10" fill="#D9A47E"/><ellipse cx="126" cy="90" rx="6" ry="10" fill="#D9A47E"/>'
        '<path d="M58 78 C54 44 74 34 94 36 C118 36 132 50 127 80 C122 64 112 56 96 56 C80 58 66 60 58 78 Z" fill="#2B2118"/>'
        '<path d="M72 72 Q80 67 87 71 M98 71 Q105 67 113 72" stroke="#2B2118" stroke-width="3" fill="none" stroke-linecap="round"/>'
        + _eyes() +
        '<path d="M92 84 Q89 96 92 98 Q95 99 96 97" stroke="#B98463" stroke-width="2" fill="none" stroke-linecap="round"/>'
        '<ellipse id="g-mouth" cx="92" cy="108" rx="9" ry="1.6" fill="#8E3B2E"/>'
        '<path d="M83 106 Q92 110 101 106" stroke="#8E3B2E" stroke-width="1.6" fill="none" stroke-linecap="round"/>'
        + _arm("#0B192C", "#E6B48F") + _label() + '</svg>'
    ),
    # 2. Kuwaiti presenter in a white dishdasha and ghutra with a black agal
    "dishdasha": (
        '<svg viewBox="0 0 170 230" xmlns="http://www.w3.org/2000/svg">' + _SHADOW +
        '<path d="M28 230 C30 176 52 152 92 150 C132 152 154 176 156 230 Z" fill="#F4F3EF" stroke="#D8D5CC" stroke-width="1.5"/>'
        '<path d="M92 156 V206" stroke="#D8D5CC" stroke-width="1.5"/><circle cx="92" cy="166" r="2" fill="#C5A46D"/><circle cx="92" cy="178" r="2" fill="#C5A46D"/>'
        '<rect x="80" y="124" width="24" height="28" rx="8" fill="#C9936B"/>'
        # ghutra (head cloth) behind the face, falling to the shoulders
        '<path d="M50 70 C50 36 70 26 92 26 C114 26 134 36 134 70 L142 150 C128 156 118 150 114 140 L112 96 L72 96 L70 140 C66 150 56 156 42 150 Z" fill="#FFFFFF" stroke="#DAD7CF" stroke-width="1.5"/>'
        '<ellipse cx="92" cy="88" rx="28" ry="36" fill="#D9A27A"/>'
        '<path d="M60 58 C70 44 114 44 124 58 L122 66 C110 56 74 56 62 66 Z" fill="#FFFFFF" stroke="#DAD7CF" stroke-width="1.2"/>'
        # agal (black double cord)
        '<ellipse cx="92" cy="50" rx="36" ry="8" fill="none" stroke="#1D1D1B" stroke-width="5"/>'
        '<ellipse cx="92" cy="57" rx="37" ry="8" fill="none" stroke="#1D1D1B" stroke-width="4"/>'
        '<path d="M74 74 Q81 70 87 73 M98 73 Q104 70 111 74" stroke="#2B2118" stroke-width="3" fill="none" stroke-linecap="round"/>'
        + _eyes(82) +
        '<path d="M92 86 Q89 97 92 99 Q95 100 96 98" stroke="#A9714F" stroke-width="2" fill="none" stroke-linecap="round"/>'
        # short beard and moustache
        '<path d="M68 100 C70 122 82 126 92 126 C102 126 114 122 116 100 C112 112 104 118 92 118 C80 118 72 112 68 100 Z" fill="#2B2118"/>'
        '<path d="M80 104 Q92 99 104 104" stroke="#2B2118" stroke-width="3.5" fill="none" stroke-linecap="round"/>'
        '<ellipse id="g-mouth" cx="92" cy="110" rx="8" ry="1.6" fill="#7A2E24"/>'
        + _arm("#F4F3EF", "#D9A27A") + _label("#8C7245") + '</svg>'
    ),
    # 3. Presenter in a navy blazer and an emerald hijab
    "hijab": (
        '<svg viewBox="0 0 170 230" xmlns="http://www.w3.org/2000/svg">' + _SHADOW +
        '<path d="M30 230 C30 176 52 152 92 150 C132 152 154 176 154 230 Z" fill="#0B192C"/>'
        '<path d="M70 152 L92 196 L114 152 Z" fill="#F7F5EF"/>'
        # hijab around the face and over the shoulders
        '<path d="M48 86 C48 42 70 30 92 30 C114 30 136 42 136 86 C136 120 128 140 118 156 C108 164 76 164 66 156 C56 140 48 120 48 86 Z" fill="#168578"/>'
        '<path d="M66 156 C80 168 104 168 118 156 L112 178 C100 186 84 186 72 178 Z" fill="#12705F"/>'
        '<ellipse cx="92" cy="90" rx="27" ry="34" fill="#E8B996"/>'
        '<path d="M64 74 C70 52 114 52 120 74 C112 62 72 62 64 74 Z" fill="#12705F"/>'
        '<path d="M73 76 Q80 72 87 75 M98 75 Q104 72 111 76" stroke="#3A2A1E" stroke-width="2.6" fill="none" stroke-linecap="round"/>'
        + _eyes(84) +
        '<path d="M75 81 L72 79 M110 81 L113 79" stroke="#1D1D1B" stroke-width="1.5" stroke-linecap="round"/>'
        '<path d="M92 88 Q90 97 92 99 Q94 100 95 98" stroke="#BE8A66" stroke-width="1.8" fill="none" stroke-linecap="round"/>'
        '<ellipse id="g-mouth" cx="92" cy="110" rx="8" ry="1.6" fill="#B04A44"/>'
        '<path d="M84 108 Q92 112 100 108" stroke="#B04A44" stroke-width="1.6" fill="none" stroke-linecap="round"/>'
        '<circle cx="116" cy="170" r="4" fill="#C5A46D"/>'
        + _arm("#0B192C", "#E8B996") + _label() + '</svg>'
    ),
    # 4. Friendly AI robot in navy and champagne gold
    "robot": (
        '<svg viewBox="0 0 170 230" xmlns="http://www.w3.org/2000/svg">' + _SHADOW +
        '<rect x="40" y="150" width="104" height="80" rx="22" fill="#0B192C"/>'
        '<rect x="74" y="168" width="36" height="22" rx="6" fill="#132A45" stroke="#C5A46D" stroke-width="2"/>'
        '<circle cx="84" cy="179" r="3.5" fill="#168578"/><circle cx="96" cy="179" r="3.5" fill="#C5A46D"/>'
        '<rect x="82" y="132" width="20" height="20" rx="4" fill="#132A45"/>'
        '<line x1="92" y1="40" x2="92" y2="24" stroke="#C5A46D" stroke-width="3"/><circle cx="92" cy="20" r="6" fill="#C5A46D"/>'
        '<rect x="50" y="40" width="84" height="94" rx="26" fill="#0B192C" stroke="#C5A46D" stroke-width="2.5"/>'
        '<rect x="44" y="76" width="8" height="24" rx="3" fill="#C5A46D"/><rect x="132" y="76" width="8" height="24" rx="3" fill="#C5A46D"/>'
        '<rect x="60" y="56" width="64" height="64" rx="18" fill="#F7F5EF"/>'
        '<g id="g-eyes"><ellipse cx="80" cy="80" rx="6" ry="7" fill="#168578"/><ellipse cx="104" cy="80" rx="6" ry="7" fill="#168578"/>'
        '<circle cx="82" cy="77" r="2" fill="#fff"/><circle cx="106" cy="77" r="2" fill="#fff"/></g>'
        '<ellipse id="g-mouth" cx="92" cy="104" rx="11" ry="1.6" fill="#168578"/>'
        + _arm("#0B192C", "#C5A46D") + _label() + '</svg>'
    ),
}

FIGURE_NAMES = {"suit": "Business suit", "dishdasha": "Kuwaiti dishdasha", "hijab": "Blazer and hijab", "robot": "AI robot"}

FIGURES.update({
    # 5. Professor: grey hair, glasses, short beard, navy suit
    "professor": (
        '<svg viewBox="0 0 170 230" xmlns="http://www.w3.org/2000/svg">' + _SHADOW +
        '<path d="M30 230 C30 175 52 150 92 148 C132 150 154 175 154 230 Z" fill="#1B3556"/>'
        '<path d="M74 150 L92 182 L110 150 Z" fill="#FFFFFF"/>'
        '<path d="M84 156 L92 164 L100 156 L100 170 L92 164 L84 170 Z" fill="#C5A46D"/>'
        '<path d="M74 150 L86 176 L68 168 Z M110 150 L98 176 L116 168 Z" fill="#0B192C"/>'
        '<rect x="80" y="122" width="24" height="30" rx="8" fill="#D9A47E"/>'
        '<ellipse cx="92" cy="86" rx="34" ry="40" fill="#E6B48F"/>'
        '<ellipse cx="58" cy="90" rx="6" ry="10" fill="#D9A47E"/><ellipse cx="126" cy="90" rx="6" ry="10" fill="#D9A47E"/>'
        '<path d="M58 80 C54 50 70 38 92 38 C114 38 130 50 126 80 C124 66 118 58 112 56 C104 62 80 62 72 56 C66 58 60 66 58 80 Z" fill="#B9B9B4"/>'
        '<path d="M70 104 C72 124 82 128 92 128 C102 128 112 124 114 104 C110 114 102 120 92 120 C82 120 74 114 70 104 Z" fill="#B9B9B4"/>'
        '<path d="M72 71 Q80 67 87 70 M98 70 Q105 67 113 71" stroke="#8D8D88" stroke-width="3" fill="none" stroke-linecap="round"/>'
        + _eyes() +
        '<circle cx="80" cy="80" r="9" fill="none" stroke="#0B192C" stroke-width="2.2"/><circle cx="105" cy="80" r="9" fill="none" stroke="#0B192C" stroke-width="2.2"/>'
        '<path d="M89 80 H96 M71 79 L62 77 M114 79 L123 77" stroke="#0B192C" stroke-width="2.2"/>'
        '<path d="M92 86 Q89 96 92 98 Q95 99 96 97" stroke="#B98463" stroke-width="2" fill="none" stroke-linecap="round"/>'
        '<ellipse id="g-mouth" cx="92" cy="109" rx="8" ry="1.6" fill="#8E3B2E"/>'
        + _arm("#1B3556", "#E6B48F") + _label() + '</svg>'
    ),
    # 6. Black abaya and shayla with champagne-gold trim
    "abaya": (
        '<svg viewBox="0 0 170 230" xmlns="http://www.w3.org/2000/svg">' + _SHADOW +
        '<path d="M28 230 C30 176 52 152 92 150 C132 152 154 176 156 230 Z" fill="#14161A"/>'
        '<path d="M92 160 V230" stroke="#C5A46D" stroke-width="3"/><path d="M60 230 C62 196 70 176 80 166 M124 230 C122 196 114 176 104 166" stroke="#C5A46D" stroke-width="2" fill="none"/>'
        '<path d="M48 86 C48 42 70 30 92 30 C114 30 136 42 136 86 C136 120 128 140 118 156 C108 164 76 164 66 156 C56 140 48 120 48 86 Z" fill="#14161A"/>'
        '<path d="M50 80 C52 44 72 33 92 33 C112 33 132 44 134 80" stroke="#C5A46D" stroke-width="2.5" fill="none"/>'
        '<ellipse cx="92" cy="90" rx="27" ry="34" fill="#E2AE88"/>'
        '<path d="M64 74 C70 52 114 52 120 74 C112 62 72 62 64 74 Z" fill="#14161A"/>'
        '<path d="M73 76 Q80 72 87 75 M98 75 Q104 72 111 76" stroke="#2A1D14" stroke-width="2.6" fill="none" stroke-linecap="round"/>'
        + _eyes(84) +
        '<path d="M75 81 L72 79 M110 81 L113 79" stroke="#1D1D1B" stroke-width="1.5" stroke-linecap="round"/>'
        '<path d="M92 88 Q90 97 92 99 Q94 100 95 98" stroke="#B57E5A" stroke-width="1.8" fill="none" stroke-linecap="round"/>'
        '<ellipse id="g-mouth" cx="92" cy="110" rx="8" ry="1.6" fill="#A8443E"/>'
        '<path d="M84 108 Q92 112 100 108" stroke="#A8443E" stroke-width="1.6" fill="none" stroke-linecap="round"/>'
        + _arm("#14161A", "#E2AE88") + _label() + '</svg>'
    ),
    # 7. Businesswoman: hair in a bun, emerald blazer, pearl earrings
    "blazer": (
        '<svg viewBox="0 0 170 230" xmlns="http://www.w3.org/2000/svg">' + _SHADOW +
        '<path d="M30 230 C30 176 52 152 92 150 C132 152 154 176 154 230 Z" fill="#168578"/>'
        '<path d="M76 152 L92 186 L108 152 Z" fill="#F7F5EF"/>'
        '<path d="M76 152 L88 180 L70 172 Z M108 152 L96 180 L114 172 Z" fill="#12705F"/>'
        '<rect x="81" y="122" width="22" height="30" rx="8" fill="#E0AA84"/>'
        '<circle cx="92" cy="34" r="16" fill="#3A2416"/>'
        '<ellipse cx="92" cy="86" rx="31" ry="38" fill="#EBBB98"/>'
        '<path d="M60 84 C56 50 72 44 92 44 C112 44 128 50 124 84 C120 66 108 58 92 60 C76 58 64 66 60 84 Z" fill="#3A2416"/>'
        '<circle cx="61" cy="100" r="3.2" fill="#FFFFFF" stroke="#D8C9A8"/><circle cx="123" cy="100" r="3.2" fill="#FFFFFF" stroke="#D8C9A8"/>'
        '<path d="M73 74 Q80 70 87 73 M98 73 Q104 70 111 74" stroke="#3A2416" stroke-width="2.6" fill="none" stroke-linecap="round"/>'
        + _eyes(82) +
        '<path d="M75 79 L72 77 M110 79 L113 77" stroke="#1D1D1B" stroke-width="1.5" stroke-linecap="round"/>'
        '<path d="M92 86 Q90 96 92 98 Q94 99 95 97" stroke="#C08B67" stroke-width="1.8" fill="none" stroke-linecap="round"/>'
        '<ellipse id="g-mouth" cx="92" cy="108" rx="8" ry="1.6" fill="#B04A44"/>'
        '<path d="M84 106 Q92 110 100 106" stroke="#B04A44" stroke-width="1.6" fill="none" stroke-linecap="round"/>'
        + _arm("#168578", "#EBBB98") + _label("#F7F5EF") + '</svg>'
    ),
    # 8. Falcon mascot (Kuwait's national bird) with a navy vest and gold tie
    "falcon": (
        '<svg viewBox="0 0 170 230" xmlns="http://www.w3.org/2000/svg">' + _SHADOW +
        '<path d="M36 230 C36 170 56 140 92 138 C128 140 148 170 148 230 Z" fill="#8A6A48"/>'
        '<path d="M60 230 C60 186 72 168 92 166 C112 168 124 186 124 230 Z" fill="#F1E6D2"/>'
        '<path d="M70 196 Q78 190 86 196 M98 196 Q106 190 114 196 M76 212 Q84 206 92 212 M92 212 Q100 206 108 212" stroke="#8A6A48" stroke-width="2" fill="none"/>'
        '<path d="M40 230 C42 196 52 176 66 166 L80 230 Z M144 230 C142 196 132 176 118 166 L104 230 Z" fill="#0B192C"/>'
        '<path d="M88 168 L96 168 L99 200 L92 210 L85 200 Z" fill="#C5A46D"/>'
        '<ellipse cx="92" cy="86" rx="40" ry="44" fill="#8A6A48"/>'
        '<path d="M60 96 C64 124 78 132 92 132 C106 132 120 124 124 96 C114 108 104 112 92 112 C80 112 70 108 60 96 Z" fill="#F1E6D2"/>'
        '<path d="M64 70 C70 62 82 62 88 72 M96 72 C102 62 114 62 120 70" stroke="#3B2A1A" stroke-width="3" fill="none" stroke-linecap="round"/>'
        '<g id="g-eyes"><circle cx="78" cy="80" r="8" fill="#F7E7B0"/><circle cx="106" cy="80" r="8" fill="#F7E7B0"/>'
        '<circle cx="79" cy="80" r="4.5" fill="#1D1D1B"/><circle cx="107" cy="80" r="4.5" fill="#1D1D1B"/><circle cx="80.5" cy="78.5" r="1.4" fill="#fff"/><circle cx="108.5" cy="78.5" r="1.4" fill="#fff"/></g>'
        '<path d="M84 90 C88 86 96 86 100 90 L94 104 Q92 107 90 104 Z" fill="#E0B23E" stroke="#9C7A22" stroke-width="1.2"/>'
        '<ellipse id="g-mouth" cx="92" cy="98" rx="5" ry="1.4" fill="#5A3A12"/>'
        + _arm("#8A6A48", "#E0B23E") + _label("#C5A46D") + '</svg>'
    ),
})
FIGURE_NAMES.update({"professor": "Professor", "abaya": "Abaya and shayla", "blazer": "Businesswoman", "falcon": "Falcon mascot"})

FIGURES.update({
    # 9. Winter dishdasha (navy) with a red-and-white shemagh and agal
    "winter": (
        '<svg viewBox="0 0 170 230" xmlns="http://www.w3.org/2000/svg"><defs><pattern id="shm" width="8" height="8" patternUnits="userSpaceOnUse">'
        '<rect width="8" height="8" fill="#FFFFFF"/><path d="M0 4 H8 M4 0 V8" stroke="#C0392B" stroke-width="1.6"/></pattern></defs>' + _SHADOW +
        '<path d="M28 230 C30 176 52 152 92 150 C132 152 154 176 156 230 Z" fill="#1B3556"/>'
        '<path d="M92 156 V206" stroke="#0B192C" stroke-width="1.5"/><circle cx="92" cy="166" r="2" fill="#C5A46D"/><circle cx="92" cy="178" r="2" fill="#C5A46D"/>'
        '<rect x="80" y="124" width="24" height="28" rx="8" fill="#C9936B"/>'
        '<path d="M50 70 C50 36 70 26 92 26 C114 26 134 36 134 70 L142 150 C128 156 118 150 114 140 L112 96 L72 96 L70 140 C66 150 56 156 42 150 Z" fill="url(#shm)" stroke="#B03A2E" stroke-width="1.2"/>'
        '<ellipse cx="92" cy="88" rx="28" ry="36" fill="#D9A27A"/>'
        '<path d="M60 58 C70 44 114 44 124 58 L122 66 C110 56 74 56 62 66 Z" fill="url(#shm)" stroke="#B03A2E" stroke-width="1"/>'
        '<ellipse cx="92" cy="50" rx="36" ry="8" fill="none" stroke="#1D1D1B" stroke-width="5"/><ellipse cx="92" cy="57" rx="37" ry="8" fill="none" stroke="#1D1D1B" stroke-width="4"/>'
        '<path d="M74 74 Q81 70 87 73 M98 73 Q104 70 111 74" stroke="#2B2118" stroke-width="3" fill="none" stroke-linecap="round"/>'
        + _eyes(82) +
        '<path d="M92 86 Q89 97 92 99 Q95 100 96 98" stroke="#A9714F" stroke-width="2" fill="none" stroke-linecap="round"/>'
        '<path d="M80 104 Q92 99 104 104" stroke="#2B2118" stroke-width="3.5" fill="none" stroke-linecap="round"/>'
        '<ellipse id="g-mouth" cx="92" cy="110" rx="8" ry="1.6" fill="#7A2E24"/>'
        + _arm("#1B3556", "#D9A27A") + _label() + '</svg>'
    ),
    # 10. Hologram AI: a glowing emerald figure made of light
    "hologram": (
        '<svg viewBox="0 0 170 230" xmlns="http://www.w3.org/2000/svg"><defs><linearGradient id="hg" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#3FD1B0" stop-opacity=".85"/><stop offset="1" stop-color="#168578" stop-opacity=".35"/></linearGradient></defs>'
        '<ellipse cx="92" cy="224" rx="58" ry="7" fill="#3FD1B0" fill-opacity=".35"/>'
        '<path d="M30 230 C30 175 52 150 92 148 C132 150 154 175 154 230 Z" fill="url(#hg)" stroke="#3FD1B0" stroke-width="1.5"/>'
        '<path d="M40 180 H144 M36 196 H148 M34 212 H150" stroke="#E6FFF8" stroke-opacity=".35"/>'
        '<rect x="80" y="122" width="24" height="30" rx="8" fill="url(#hg)"/>'
        '<ellipse cx="92" cy="86" rx="34" ry="40" fill="url(#hg)" stroke="#3FD1B0" stroke-width="1.5"/>'
        '<path d="M62 66 H122 M60 98 H124 M66 114 H118" stroke="#E6FFF8" stroke-opacity=".35"/>'
        '<g id="g-eyes"><ellipse cx="80" cy="82" rx="5" ry="5.5" fill="#E6FFF8"/><ellipse cx="105" cy="82" rx="5" ry="5.5" fill="#E6FFF8"/></g>'
        '<ellipse id="g-mouth" cx="92" cy="106" rx="9" ry="1.6" fill="#E6FFF8"/>'
        + _arm("#2BA88C", "#3FD1B0") + _label("#0B192C") + '</svg>'
    ),
    # 11. Pearl-diving captain (nokhada): white kufi cap, dark vest over a white dishdasha, grey beard
    "nokhada": (
        '<svg viewBox="0 0 170 230" xmlns="http://www.w3.org/2000/svg">' + _SHADOW +
        '<path d="M28 230 C30 176 52 152 92 150 C132 152 154 176 156 230 Z" fill="#F4F3EF" stroke="#D8D5CC" stroke-width="1.5"/>'
        '<path d="M34 230 C36 182 54 160 76 154 L84 230 Z M150 230 C148 182 130 160 108 154 L100 230 Z" fill="#5A3E2B"/>'
        '<path d="M76 154 L84 230 M108 154 L100 230" stroke="#C5A46D" stroke-width="2"/>'
        '<rect x="80" y="122" width="24" height="30" rx="8" fill="#B9845E"/>'
        '<ellipse cx="92" cy="86" rx="33" ry="39" fill="#C9936B"/>'
        '<ellipse cx="59" cy="90" rx="6" ry="10" fill="#B9845E"/><ellipse cx="125" cy="90" rx="6" ry="10" fill="#B9845E"/>'
        '<path d="M60 62 C62 40 76 32 92 32 C108 32 122 40 124 62 Z" fill="#FFFFFF" stroke="#D8D5CC" stroke-width="1.5"/>'
        '<path d="M66 50 H118 M64 56 H120" stroke="#D8D5CC" stroke-dasharray="3 3"/>'
        '<path d="M66 100 C66 128 80 136 92 136 C104 136 118 128 118 100 C112 114 102 120 92 120 C82 120 72 114 66 100 Z" fill="#9C9C96"/>'
        '<path d="M80 104 Q92 98 104 104" stroke="#8A8A84" stroke-width="4" fill="none" stroke-linecap="round"/>'
        '<path d="M74 74 Q81 70 87 73 M98 73 Q104 70 111 74" stroke="#7A7A74" stroke-width="3" fill="none" stroke-linecap="round"/>'
        + _eyes(82) +
        '<path d="M92 86 Q89 97 92 99 Q95 100 96 98" stroke="#9A6A48" stroke-width="2" fill="none" stroke-linecap="round"/>'
        '<ellipse id="g-mouth" cx="92" cy="110" rx="7" ry="1.6" fill="#6E2A22"/>'
        '<circle cx="118" cy="176" r="5" fill="#FFFFFF" stroke="#D8C9A8"/>'
        + _arm("#F4F3EF", "#C9936B") + _label("#8C7245") + '</svg>'
    ),
    # 12. Analyst: short dark hair, glasses, navy suit, champagne scarf
    "analyst": (
        '<svg viewBox="0 0 170 230" xmlns="http://www.w3.org/2000/svg">' + _SHADOW +
        '<path d="M30 230 C30 176 52 152 92 150 C132 152 154 176 154 230 Z" fill="#0B192C"/>'
        '<path d="M74 152 C80 170 104 170 110 152 L104 176 C96 182 88 182 80 176 Z" fill="#C5A46D"/>'
        '<rect x="81" y="122" width="22" height="30" rx="8" fill="#D7A07A"/>'
        '<path d="M56 92 C50 50 70 40 92 40 C114 40 134 50 128 92 C130 112 124 124 118 128 L66 128 C60 124 54 112 56 92 Z" fill="#1F1712"/>'
        '<ellipse cx="92" cy="88" rx="29" ry="36" fill="#E2AE88"/>'
        '<path d="M62 78 C64 54 82 48 96 50 C112 52 124 60 122 80 C116 66 104 62 92 64 C80 66 68 68 62 78 Z" fill="#1F1712"/>'
        '<path d="M73 74 Q80 70 87 73 M98 73 Q104 70 111 74" stroke="#1F1712" stroke-width="2.6" fill="none" stroke-linecap="round"/>'
        + _eyes(82) +
        '<rect x="70" y="74" width="20" height="15" rx="5" fill="none" stroke="#C5A46D" stroke-width="2"/><rect x="95" y="74" width="20" height="15" rx="5" fill="none" stroke="#C5A46D" stroke-width="2"/>'
        '<path d="M90 80 H95" stroke="#C5A46D" stroke-width="2"/>'
        '<path d="M92 88 Q90 97 92 99 Q94 100 95 98" stroke="#B57E5A" stroke-width="1.8" fill="none" stroke-linecap="round"/>'
        '<ellipse id="g-mouth" cx="92" cy="110" rx="8" ry="1.6" fill="#A8443E"/>'
        '<path d="M84 108 Q92 112 100 108" stroke="#A8443E" stroke-width="1.6" fill="none" stroke-linecap="round"/>'
        + _arm("#0B192C", "#E2AE88") + _label() + '</svg>'
    ),
})
FIGURE_NAMES.update({"winter": "Winter dishdasha", "hologram": "Hologram AI", "nokhada": "Pearl-diving captain", "analyst": "Analyst with glasses"})

CHOSEN = "suit"  # which look the guide uses
