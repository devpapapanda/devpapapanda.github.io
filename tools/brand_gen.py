"""Generate Papa Panda brand assets (SVG with outlined text) into assets/brand/.

Usage:  pip install fonttools brotli && python tools/brand_gen.py .
Then export PNGs with rsvg-convert (see assets/brand/README.md).
Note: social SVGs are written with a leading underscore; move them into assets/brand/social/.
"""
import os, sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.varLib import instancer

ROOT = sys.argv[1]
OUT = os.path.join(ROOT, "assets", "brand")
os.makedirs(OUT, exist_ok=True)
FONTS = os.path.join(ROOT, "assets", "fonts")

INK, PAPER, LIME, BLUE, ORANGE = "#111111", "#f2eee6", "#c8f03c", "#2b2bff", "#ff5b1f"


def load(name, wght=None):
    f = TTFont(os.path.join(FONTS, name))
    if wght and "fvar" in f:
        f = instancer.instantiateVariableFont(f, {"wght": wght})
    return f


ANTON = load("anton-latin.woff2")
MONO = load("jetbrains-mono-latin.woff2", 600)


def text_path(font, text, size, x=0, y=0, tracking=0.0):
    """Outline `text` at baseline (x, y). Returns (svg path d, advance width)."""
    gs = font.getGlyphSet()
    cmap = font.getBestCmap()
    upm = font["head"].unitsPerEm
    s = size / upm
    pen = SVGPathPen(gs)
    cx = 0.0
    for ch in text:
        gname = cmap.get(ord(ch))
        if gname is None:
            continue
        # flip Y (font units are y-up)
        tp = TransformPen(pen, (s, 0, 0, -s, x + cx, y))
        gs[gname].draw(tp)
        cx += gs[gname].width * s + tracking * size
    return pen.getCommands(), cx - tracking * size


def cap_height(font, size):
    os2 = font["OS/2"]
    ch = getattr(os2, "sCapHeight", 0) or font["head"].unitsPerEm * 0.7
    return ch * size / font["head"].unitsPerEm


# ---------------------------------------------------------------- mark
def mark(x=0, y=0, size=512, ears=INK, face=PAPER, line=INK, patches=INK, eyes=PAPER, nose=INK, outline=True, cls=""):
    """Panda mark drawn in a 512 box, placed at (x, y) scaled to `size`."""
    k = size / 512
    stroke = f' stroke="{line}" stroke-width="16"' if outline else ""
    c = f' class="{cls}"' if cls else ""
    return f'''<g transform="translate({x} {y}) scale({k})"{c}>
  <circle cx="148" cy="156" r="68" fill="{ears}"/>
  <circle cx="364" cy="156" r="68" fill="{ears}"/>
  <circle cx="256" cy="286" r="160" fill="{face}"{stroke}/>
  <ellipse cx="192" cy="280" rx="40" ry="54" transform="rotate(-14 192 280)" fill="{patches}"/>
  <ellipse cx="320" cy="280" rx="40" ry="54" transform="rotate(14 320 280)" fill="{patches}"/>
  <circle cx="202" cy="262" r="13" fill="{eyes}"/>
  <circle cx="330" cy="262" r="13" fill="{eyes}"/>
  <path class="pp-nose" d="M232 352h48c8 0 12 9 7 15l-21 22c-5 5-15 5-20 0l-21-22c-5-6-1-15 7-15z" fill="{nose}"/>
</g>'''


def svg(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-label="{title}"><title>{title}</title>\n{body}\n</svg>\n')


def write(name, content):
    with open(os.path.join(OUT, name), "w") as f:
        f.write(content)
    print("wrote", name)


def burst(cx, cy, r, color, rot=0):
    import math
    pts = []
    for i in range(16):
        a = math.radians(rot + i * 22.5)
        rr = r if i % 2 == 0 else r * 0.3
        pts.append(f"{cx + rr * math.sin(a):.1f},{cy - rr * math.cos(a):.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="{color}"/>'


# ---------------------------------------------------------------- icons
tile = lambda bg, inner: f'<rect width="512" height="512" rx="112" fill="{bg}"/>\n' + inner
# icon content scaled slightly to sit inside circular crops (FB/LinkedIn avatars)
icon_inner = mark(52, 44, 408)
write("papa-panda-icon.svg", svg(512, 512, tile(LIME, icon_inner), "Papa Panda"))
write("papa-panda-icon-dark.svg", svg(512, 512, tile(INK, mark(52, 44, 408, ears=LIME, line=PAPER, patches=INK, nose=INK)), "Papa Panda"))
# square (no rounded corners) versions for platform upload: platforms apply their own mask
write("_avatar-lime.svg", svg(512, 512, f'<rect width="512" height="512" fill="{LIME}"/>' + mark(52, 44, 408), "Papa Panda"))
write("_avatar-ink.svg", svg(512, 512, f'<rect width="512" height="512" fill="{INK}"/>' + mark(52, 44, 408, ears=LIME, line=PAPER), "Papa Panda"))
# transparent mark
write("papa-panda-mark.svg", svg(512, 512, mark(), "Papa Panda"))

# ---------------------------------------------------------------- horizontal lockup
def lockup(text_color, mark_kwargs=None, height=200):
    mark_kwargs = mark_kwargs or {}
    m = mark(0, 0, height, **mark_kwargs)
    size = height * 0.62
    ch = cap_height(ANTON, size)
    base = height / 2 + ch / 2 + height * 0.02
    d, w = text_path(ANTON, "PAPA PANDA", size, x=height * 0.98, y=base, tracking=0.01)
    total_w = height * 0.98 + w
    return m + f'\n<path d="{d}" fill="{text_color}"/>', total_w, height


body, w, h = lockup(INK)
write("papa-panda-logo.svg", svg(round(w + 4), h, body, "Papa Panda"))
body, w, h = lockup(PAPER, dict(ears=LIME, line=PAPER))
write("papa-panda-logo-light.svg", svg(round(w + 4), h, body, "Papa Panda"))

# ---------------------------------------------------------------- social: OG image 1200x630
def og():
    W, H = 1200, 630
    parts = [f'<rect width="{W}" height="{H}" fill="{INK}"/>', burst(1080, 600, 230, BLUE, 8)]
    lk, lw, lh = lockup(PAPER, dict(ears=LIME, line=PAPER), height=84)
    parts.append(f'<g transform="translate(72 64)">{lk}</g>')
    d1, _ = text_path(ANTON, "FROM IDEA", 150, 68, 360)
    d2, w2 = text_path(ANTON, "TO IMPACT.", 150, 68, 510)
    parts.append(f'<path d="{d1}" fill="{PAPER}"/><path d="{d2}" fill="{LIME}"/>')
    dm, _ = text_path(MONO, "WEB · iOS & ANDROID · CLOUD · AI · GROWTH", 22, 72, 576, tracking=0.06)
    parts.append(f'<path d="{dm}" fill="{PAPER}" fill-opacity=".7"/>')
    return svg(W, H, "\n".join(parts), "Papa Panda — from idea to impact")


write("_og-image.svg", og())

# ---------------------------------------------------------------- LinkedIn cover 1128x191
def li_cover():
    W, H = 1128, 191
    parts = [f'<rect width="{W}" height="{H}" fill="{INK}"/>', burst(1100, 200, 150, BLUE, 12)]
    # LinkedIn overlays the logo bottom-left, keep the left ~300px calm.
    d1, w1 = text_path(ANTON, "WE BUILD.", 68, 330, 105)
    d2, w2 = text_path(ANTON, "YOU GROW.", 68, 330 + w1 + 22, 105)
    parts.append(f'<path d="{d1}" fill="{PAPER}"/><path d="{d2}" fill="{LIME}"/>')
    dm, _ = text_path(MONO, "PRODUCT STRATEGY · WEB · iOS & ANDROID · CLOUD · AI · 24/7", 15, 334, 146, tracking=0.06)
    parts.append(f'<path d="{dm}" fill="{PAPER}" fill-opacity=".72"/>')
    return svg(W, H, "\n".join(parts), "Papa Panda cover")


write("_linkedin-cover.svg", li_cover())

# ---------------------------------------------------------------- Facebook cover 1640x856 (key content in centre safe area)
def fb_cover():
    W, H = 1640, 856
    parts = [f'<rect width="{W}" height="{H}" fill="{INK}"/>',
             burst(1500, 820, 330, BLUE, 6), burst(140, 90, 120, ORANGE, 20)]
    size = 190
    d1, w1 = text_path(ANTON, "WE BUILD", size)
    d2, w2 = text_path(ANTON, "PRODUCTS.", size)
    d3, w3 = text_path(ANTON, "YOU GROW.", size)
    y0 = 352
    for d, w, yy, col in [(d1, w1, y0, PAPER), (d2, w2, y0 + 175, LIME), (d3, w3, y0 + 350, PAPER)]:
        parts.append(f'<path d="{d}" fill="{col}" transform="translate({(W - w) / 2:.1f} {yy})"/>')
    dm, wm = text_path(MONO, "DIGITAL PRODUCT STUDIO · IDEA TO IMPACT", 24, tracking=0.08)
    parts.append(f'<path d="{dm}" fill="{PAPER}" fill-opacity=".72" transform="translate({(W - wm) / 2:.1f} 168)"/>')
    return svg(W, H, "\n".join(parts), "Papa Panda cover")


write("_facebook-cover.svg", fb_cover())
