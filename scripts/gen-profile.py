"""Generate the profile README's one image: a dark hero card in the BrightLoop dark look.

Identity: the studio's own (the BrightLoop design system, dark look approved 5 Dec 2026), so the
profile, the studio and the lab read as one person's work. Night paper, near-white ink, one "star"
used only as decoration, never for text. The mark is the BrightLoop ring with its bright point.
Names are set in Bricolage Grotesque, the line under them in Geist (both SIL OFL 1.1, see
assets/fonts/), embedded as tiny subsets so the image renders the same everywhere. The only motion
is the star, which drifts slowly round the ring and stays still for people who prefer reduced motion.

Usage:  python scripts/gen-profile.py <design-repo>/assets/fonts assets
Needs:  fonttools, brotli
"""
import base64
import io
import sys
from pathlib import Path
from xml.sax.saxutils import escape

from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.subset import Subsetter, Options

FONTS, OUT = Path(sys.argv[1]), Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)

# Tokens: ~/brightloop-design/tokens/themes/studio.json (dark only)
PAPER, INK, INK2, DECOR = "#07080a", "#f5f5f3", "#a3a5aa", "#fdbe45"
RULE = "rgba(255,255,255,0.1)"

NAME = "Erik Pahor"
LINES = ["Software engineer in Nova Gorica, Slovenia.",
         "I make apps as BrightLoopApps and run BrightLoop Lab."]
ALT = "Erik Pahor is a software engineer in Nova Gorica, Slovenia, working on mobile, front-end and AI."

W, H = 1280, 300


def face(src, family, weight, text, variable_axes=None):
    font = TTFont(src)
    if variable_axes:
        font = instantiateVariableFont(font, variable_axes)
    opts = Options()
    opts.flavor = "woff2"
    opts.layout_features = ["kern", "liga"]
    opts.name_IDs = ["*"]
    sub = Subsetter(opts)
    sub.populate(text="".join(sorted(set(text))))
    sub.subset(font)
    buf = io.BytesIO()
    font.flavor = "woff2"
    font.save(buf)
    data = base64.b64encode(buf.getvalue()).decode()
    return (f"@font-face {{ font-family: '{family}'; font-weight: {weight}; "
            f"src: url(data:font/woff2;base64,{data}) format('woff2'); }}")


def hero():
    bric = FONTS / "BricolageGrotesque-var.woff2"
    axes = [a.axisTag for a in TTFont(bric)["fvar"].axes]
    css = "\n".join([
        face(bric, "Bricolage", 800, NAME, {"wght": 800, "opsz": 96} if "opsz" in axes else {"wght": 800}),
        face(FONTS / "Geist-Regular.woff2", "Geist", 400, "".join(LINES)),
    ])
    # The mark, at 4.5x the 64-unit box: ring r16 stroke 6, point r5.6 at (43.3, 20.7)
    s, mx, my = 4.5, 150, H / 2
    r, sw, pr = 16 * s, 6 * s, 5.6 * s
    px, py = (43.3 - 32) * s, (20.7 - 32) * s
    text_x = 300
    lines = "\n".join(
        f'<text x="{text_x}" y="{178 + i * 38}" class="line">{escape(t)}</text>' for i, t in enumerate(LINES))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{escape(ALT)}">
<title>{escape(ALT)}</title>
<defs>
<style>
{css}
.name {{ font-family: 'Bricolage', 'Arial Narrow', system-ui, sans-serif; font-weight: 800; font-size: 76px; letter-spacing: -0.045em; fill: {INK}; }}
.line {{ font-family: 'Geist', system-ui, sans-serif; font-size: 26px; fill: {INK2}; }}
.orbit {{ transform-origin: {mx}px {my}px; animation: drift 90s linear infinite; }}
@keyframes drift {{ to {{ transform: rotate(360deg); }} }}
@media (prefers-reduced-motion: reduce) {{ .orbit {{ animation: none; }} }}
</style>
<radialGradient id="glow" cx="{mx}" cy="{my}" r="230" gradientUnits="userSpaceOnUse">
<stop offset="0" stop-color="{DECOR}" stop-opacity="0.16"/>
<stop offset="1" stop-color="{DECOR}" stop-opacity="0"/>
</radialGradient>
</defs>
<rect width="{W}" height="{H}" rx="28" fill="{PAPER}"/>
<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="27.5" fill="none" stroke="{RULE}"/>
<rect width="{W}" height="{H}" rx="28" fill="url(#glow)"/>
<circle cx="{mx}" cy="{my}" r="{r}" fill="none" stroke="{INK}" stroke-width="{sw}"/>
<g class="orbit"><circle cx="{mx + px:.1f}" cy="{my + py:.1f}" r="{pr:.1f}" fill="{DECOR}" stroke="{PAPER}" stroke-width="{2 * s:.1f}"/></g>
<text x="{text_x}" y="128" class="name">{escape(NAME)}</text>
{lines}
</svg>
"""


(OUT / "hero.svg").write_text(hero())
print("wrote", OUT / "hero.svg")
