"""Kuwait City skyline (drawn in SVG, champagne gold): Kuwait Towers, Liberation Tower, Al Hamra Tower and the city."""
import urllib.parse

SKYLINE_SVG = (
    "<svg xmlns='http://www.w3.org/2000/svg' width='900' height='170' viewBox='0 0 900 170'>"
    "<g fill='#1B3556' fill-opacity='0.55' stroke='#C5A46D' stroke-opacity='0.55' stroke-width='1.2'>"
    # low city blocks
    "<path d='M0 170 V138 H40 V126 H70 V140 H96 V118 H130 V134 H160 V122 H186 V142 H210 V112 H240 V130 H262 V170 Z'/>"
    "<path d='M262 170 V124 H290 V104 H318 V128 H340 V116 H362 V170 Z'/>"
    # Liberation Tower: shaft, platform, spire
    "<path d='M384 170 L388 70 H384 L392 52 H400 L408 70 H404 L408 170 Z'/>"
    "<path d='M396 52 V14' stroke-width='2'/><ellipse cx='396' cy='64' rx='14' ry='5'/>"
    "<path d='M420 170 V120 H452 V96 H478 V170 Z M484 170 V130 H512 V112 H534 V170 Z'/>"
    # Al Hamra Tower: tall tapered tower with its curved cut
    "<path d='M548 170 L552 40 C560 30 574 24 586 22 L590 170 Z'/>"
    "<path d='M556 150 C572 110 576 70 586 30' fill='none' stroke-opacity='0.6'/>"
    "<path d='M600 170 V110 H630 V128 H654 V100 H676 V170 Z'/>"
    # Kuwait Towers: main tower (two spheres), second tower (one sphere), third needle
    "<path d='M742 170 L744 22 L746 170 Z' stroke-width='2'/><circle cx='744' cy='88' r='20'/><circle cx='744' cy='52' r='10'/>"
    "<path d='M770 170 L772 50 L774 170 Z' stroke-width='2'/><circle cx='772' cy='110' r='15'/>"
    "<path d='M716 170 L718 80 L720 170 Z' stroke-width='1.6'/>"
    "<path d='M700 170 V140 H806 V170 Z' fill-opacity='0.12'/>"
    "<path d='M812 170 V126 H840 V142 H866 V118 H900 V170 Z'/>"
    "</g>"
    # sea line
    "<path d='M0 168 H900' stroke='#C5A46D' stroke-opacity='0.5' stroke-width='1.5'/>"
    "</svg>"
)
SKYLINE_URI = "data:image/svg+xml;utf8," + urllib.parse.quote(SKYLINE_SVG)

