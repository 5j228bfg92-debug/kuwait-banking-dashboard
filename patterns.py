"""Background prints shared by the app and the assistant box."""
import urllib.parse

# Share-market print for the grey boxes: candlesticks, a rising price line and a ticker arrow
_SHARE_TILE = (
    "<svg xmlns='http://www.w3.org/2000/svg' width='220' height='120' viewBox='0 0 220 120' fill='none' "
    "stroke='#9AA0A6' stroke-opacity='0.22' stroke-width='1.6' stroke-linecap='round' stroke-linejoin='round'>"
    # candlesticks (wick + body)
    "<path d='M18 30 V84 M38 22 V70 M58 40 V96 M78 18 V60'/>"
    "<rect x='13' y='44' width='10' height='26' fill='#9AA0A6' fill-opacity='0.12'/><rect x='33' y='30' width='10' height='28'/>"
    "<rect x='53' y='52' width='10' height='30' fill='#9AA0A6' fill-opacity='0.12'/><rect x='73' y='26' width='10' height='22'/>"
    # rising price line with an arrow
    "<path d='M110 92 L130 76 L146 82 L168 58 L186 64 L206 34'/><path d='M194 34 H206 V46'/>"
    # baseline grid
    "<path d='M104 104 H214' stroke-dasharray='3 5'/>"
    "</svg>"
)
BOX_BG = "data:image/svg+xml;utf8," + urllib.parse.quote(_SHARE_TILE)
