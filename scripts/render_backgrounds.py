"""
Renders the "Najd Night" page artwork (2560x1440, shown at 1280x720) and the Regions map image.

Saudi identity elements, drawn in code:
  - eight-point star (khatam) logo and a faint geometric star lattice behind the panels
  - stepped Najdi crenellations (as on the mud walls of At-Turaif, Diriyah) along the header edge
  - an Al Sadu weave band above the chapter navigation
  - one header motif per chapter: Riyadh skyline, Najdi fort, palm grove, Hijazi roshan windows
  - Arabic titles set in Reem Kufi and Tajawal (OFL fonts, scripts/assets/fonts)
  - region boundaries from Natural Earth (public domain) for the bubble map

Icons: Lucide (ISC licence). Usage: python scripts/render_backgrounds.py <lucide-icons-folder>
"""
import io, json, math, os, random, sys
import cairo, cairosvg
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__))
from design import *

S = 2
HERE = os.path.dirname(os.path.abspath(__file__))
ICONS = sys.argv[1] if len(sys.argv) > 1 else "node_modules/lucide-static/icons"
OUT = os.path.join(HERE, "..", "SaudiPopulation.Report", "StaticResources", "RegisteredResources")
FONTS = {"kufi": "ReemKufi.ttf", "taj": "Tajawal-Regular.ttf", "taj_m": "Tajawal-Medium.ttf", "taj_b": "Tajawal-Bold.ttf"}
CHECK = []  # (label, overlap) collected for a layout sanity check

def rgb(h, a=1.0):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (a,)

def rrect(c, x, y, w, h, r):
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    c.close_path()

# ---------- text ----------
def text(c, s, x, y, size, color, weight="Regular", spacing=0.0, anchor="left", alpha=1.0, measure=False):
    fam = {"Regular": "Inter", "Medium": "Inter Medium", "SemiBold": "Inter SemiBold", "Bold": "Inter"}[weight]
    c.select_font_face(fam, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if weight == "Bold" else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)
    widths = [c.text_extents(ch).x_advance + spacing for ch in s] if spacing else [c.text_extents(s).x_advance]
    tw = sum(widths)
    if measure: return tw
    c.set_source_rgba(*rgb(color, alpha))
    cx = x - (tw / 2 if anchor == "center" else tw if anchor == "right" else 0)
    if not spacing:
        c.move_to(cx, y); c.show_text(s); return tw
    for ch, wd in zip(s, widths):
        c.move_to(cx, y); c.show_text(ch); cx += wd
    return tw

_fonts = {}
def _font(name, size):
    key = (name, size)
    if key not in _fonts:
        f = ImageFont.truetype(os.path.join(HERE, "assets", "fonts", FONTS[name]), int(round(size * S)), layout_engine=ImageFont.Layout.RAQM)
        if name == "kufi": f.set_variation_by_axes([700])
        _fonts[key] = f
    return _fonts[key]

def ar(c, s, x, y, size, color, font="taj_m", anchor="right", alpha=1.0, measure=False):
    """Arabic text, shaped with HarfBuzz (raqm) in Pillow and painted onto the cairo page. y is the baseline."""
    f = _font(font, size)
    l, t, r, b = f.getbbox(s, direction="rtl", language="ar", anchor="ls")
    wd = (r - l) / S
    if measure: return wd
    img = Image.new("RGBA", (r - l + 4, b - t + 4), (0, 0, 0, 0))
    rr, gg, bb, _ = (int(v * 255) for v in rgb(color))
    ImageDraw.Draw(img).text((-l + 2, -t + 2), s, font=f, fill=(rr, gg, bb, int(255 * alpha)), direction="rtl", language="ar", anchor="ls")
    buf = io.BytesIO(); img.save(buf, "PNG"); buf.seek(0)
    surf = cairo.ImageSurface.create_from_png(buf)
    xl = x - wd if anchor == "right" else x - wd / 2 if anchor == "center" else x
    c.save(); c.scale(1 / S, 1 / S); c.set_source_surface(surf, (xl - 2 / S) * S, (y + t / S - 2 / S) * S); c.paint(); c.restore()
    return wd

_icons = {}
def icon(c, name, x, y, size, color, stroke=2.0):
    key = (name, size, color, stroke)
    if key not in _icons:
        svg = open(os.path.join(ICONS, name + ".svg")).read().replace("currentColor", color).replace('stroke-width="2"', f'stroke-width="{stroke}"')
        _icons[key] = cairo.ImageSurface.create_from_png(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(), output_width=int(size * S), output_height=int(size * S))))
    c.save(); c.scale(1 / S, 1 / S); c.set_source_surface(_icons[key], x * S, y * S); c.paint(); c.restore()

def no_overlap(label, left_end, right_start, pad=8):
    if left_end + pad > right_start: CHECK.append((label, round(left_end + pad - right_start, 1)))

# ---------- ornaments ----------
def star8_path(c, cx, cy, r, rot=0.0):
    ri = r * math.cos(math.pi / 4) / math.cos(math.pi / 8)
    for k in range(16):
        a = rot + k * math.pi / 8 - math.pi / 2
        rad = r if k % 2 == 0 else ri
        (c.move_to if k == 0 else c.line_to)(cx + rad * math.cos(a), cy + rad * math.sin(a))
    c.close_path()

def lattice(c, alpha=0.035):
    """Faint eight-point-star lattice across the canvas."""
    c.save(); c.set_line_width(0.8)
    for gy in range(-20, H + 60, 72):
        for gx in range(-20, W + 60, 72):
            ox = 36 if (gy // 72) % 2 else 0
            star8_path(c, gx + ox, gy, 20, math.pi / 8); c.set_source_rgba(*rgb(C["gold"], alpha)); c.stroke()
            c.arc(gx + ox, gy, 4, 0, 2 * math.pi); c.set_source_rgba(*rgb(C["gold"], alpha * 0.8)); c.stroke()
    c.restore()

def crenellations(c, y, x0=0, x1=W, color=None, alpha=0.30, step=22):
    """Stepped Najdi merlons sitting on a line at y."""
    col = color or C["gold"]
    c.rectangle(x0, y, x1 - x0, 1.2); c.set_source_rgba(*rgb(col, 0.55)); c.fill()
    x = x0 + 4
    while x + 12 < x1:
        c.move_to(x, y)
        for dx, dy in ((0, -2.5), (2, -2.5), (2, -5), (4, -5), (4, -7.5), (8, -7.5), (8, -5), (10, -5), (10, -2.5), (12, -2.5), (12, 0)):
            c.line_to(x + dx, y + dy)
        c.close_path(); c.set_source_rgba(*rgb(col, alpha)); c.fill()
        x += step

def sadu_band(c, y, h):
    """Al Sadu weave: red ground, cream triangles, dark diamonds, gold dots."""
    c.rectangle(0, y, W, h); c.set_source_rgba(*rgb(C["sadu_red"], 0.9)); c.fill()
    u = h * 2
    k = 0; x = 0
    while x < W:
        c.move_to(x, y + h); c.line_to(x + u / 2, y + 1.5); c.line_to(x + u, y + h); c.close_path()
        c.set_source_rgba(*rgb(C["sadu_cream"], 0.85)); c.fill()
        cx = x + u; cy = y + h / 2
        c.move_to(cx, y + 1.5); c.line_to(cx + 2.6, cy); c.line_to(cx, y + h - 1.5); c.line_to(cx - 2.6, cy); c.close_path()
        c.set_source_rgba(*rgb("#141414", 0.95)); c.fill()
        if k % 2 == 0:
            c.arc(x + u / 2, y + h - 2.6, 1.0, 0, 2 * math.pi); c.set_source_rgba(*rgb(C["sadu_red"])); c.fill()
        x += u; k += 1
    for yy in (y, y + h - 1):
        c.rectangle(0, yy, W, 1); c.set_source_rgba(*rgb("#141414", 0.9)); c.fill()

def logo(c, cx, cy):
    star8_path(c, cx, cy, 19); c.set_source_rgba(*rgb(C["gold"])); c.set_line_width(1.6); c.stroke()
    star8_path(c, cx, cy, 12, math.pi / 8); c.set_source_rgba(*rgb(C["green"], 0.9)); c.fill()
    c.arc(cx, cy, 3.2, 0, 2 * math.pi); c.set_source_rgba(*rgb(C["gold_l"])); c.fill()

def stars(c, seed, x0, y0, x1, y1, n):
    rnd = random.Random(seed)
    for _ in range(n):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1); r = rnd.choice((0.4, 0.5, 0.6, 0.8, 1.1))
        if x < 330 and 14 < y < 70: continue
        c.arc(x, y, r, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, rnd.uniform(0.15, 0.65) if r < 1 else 0.85); c.fill()

# --- header motifs (silhouettes, drawn between the title and the filters) ---
def m_skyline(c, x0, x1, base):
    col = C["gold"]; rnd = random.Random(7)
    def box(x, w, h, a=0.30):
        c.rectangle(x, base - h, w, h); c.set_source_rgba(*rgb(col, a)); c.fill()
    x = x0
    while x < x1 - 8:
        w = rnd.choice((7, 9, 11, 13)); h = rnd.uniform(10, 30); box(x, w, h, 0.16); x += w + rnd.choice((1, 2, 3))
    # Kingdom Centre: tapering tower with the inverted-arch opening at the top
    kx = x0 + (x1 - x0) * 0.58
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    c.move_to(kx - 12, base); c.line_to(kx - 6.5, base - 62); c.line_to(kx + 6.5, base - 62); c.line_to(kx + 12, base); c.close_path()
    c.move_to(kx - 5.2, base - 61); c.curve_to(kx - 4.5, base - 46, kx + 4.5, base - 46, kx + 5.2, base - 61); c.close_path()
    c.set_source_rgba(*rgb(col, 0.55)); c.fill()
    c.rectangle(kx - 5.4, base - 48.5, 10.8, 1.4); c.set_source_rgba(*rgb(col, 0.55)); c.fill()
    c.set_fill_rule(cairo.FILL_RULE_WINDING)
    # Al Faisaliah: four-sided taper with the golden globe and spire
    fx = x0 + (x1 - x0) * 0.33
    c.move_to(fx - 11, base); c.line_to(fx, base - 50); c.line_to(fx + 11, base); c.close_path(); c.set_source_rgba(*rgb(col, 0.45)); c.fill()
    c.arc(fx, base - 38, 3.6, 0, 2 * math.pi); c.set_source_rgba(*rgb(C["gold_l"], 0.85)); c.fill()
    c.rectangle(fx - 0.5, base - 58, 1, 9); c.set_source_rgba(*rgb(col, 0.5)); c.fill()
    for bx, bw, bh in ((0.47, 9, 36), (0.70, 12, 42), (0.80, 8, 28), (0.20, 10, 30)):
        box(x0 + (x1 - x0) * bx, bw, bh, 0.32)

def m_fort(c, x0, x1, base):
    col = C["gold"]; a = 0.36
    def merlons(xa, xb, y):
        x = xa
        while x + 5 <= xb:
            c.move_to(x, y); c.line_to(x + 2.5, y - 4); c.line_to(x + 5, y); c.close_path(); x += 6.5
        c.set_source_rgba(*rgb(col, a)); c.fill()
    mid = (x0 + x1) / 2; ww = 190
    c.rectangle(mid - ww / 2, base - 20, ww, 20); c.set_source_rgba(*rgb(col, a)); c.fill()
    merlons(mid - ww / 2, mid + ww / 2, base - 20)
    for tx in (mid - ww / 2 - 4, mid - 26, mid + 26, mid + ww / 2 + 4):
        c.move_to(tx - 10, base); c.line_to(tx - 7, base - 40); c.line_to(tx + 7, base - 40); c.line_to(tx + 10, base); c.close_path()
        c.set_source_rgba(*rgb(col, a + 0.1)); c.fill(); merlons(tx - 7, tx + 7, base - 40)
        for k in range(3):
            c.rectangle(tx - 1, base - 33 + k * 9, 2, 4); c.set_source_rgba(*rgb(C["night"], 0.9)); c.fill()
    c.move_to(mid - 7, base); c.line_to(mid - 7, base - 12); c.curve_to(mid - 7, base - 18, mid + 7, base - 18, mid + 7, base - 12)
    c.line_to(mid + 7, base); c.close_path(); c.set_source_rgba(*rgb(C["night"], 0.95)); c.fill()
    for px, h in ((x0 + 22, 34), (x0 + 46, 26), (x1 - 40, 36), (x1 - 18, 27)):
        palm(c, px, base, h, 0.32)

def palm(c, x, base, h, a=0.4, lean=4):
    col = C["gold"]
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(x, base); c.curve_to(x + lean * 0.3, base - h * 0.4, x + lean * 0.8, base - h * 0.8, x + lean, base - h)
    c.set_line_width(2.2); c.set_source_rgba(*rgb(col, a)); c.stroke()
    tx, ty = x + lean, base - h
    for ang, ln in ((-160, 15), (-130, 13), (-100, 9), (-70, 9), (-40, 13), (-15, 15), (-185, 12), (10, 12)):
        rad = math.radians(ang)
        ex, ey = tx + ln * math.cos(rad), ty + ln * math.sin(rad) + ln * 0.55
        mx, my = tx + ln * 0.55 * math.cos(rad), ty + ln * 0.55 * math.sin(rad) - 3
        c.move_to(tx, ty); c.curve_to(mx, my, mx, my, ex, ey); c.set_line_width(1.6); c.stroke()
    c.arc(tx, ty + 2.5, 1.8, 0, 2 * math.pi); c.set_source_rgba(*rgb(C["gold_l"], a + 0.15)); c.fill()

def m_palms(c, x0, x1, base):
    rnd = random.Random(3)
    c.move_to(x0, base)
    for k in range(0, int(x1 - x0) + 6, 6):
        c.line_to(x0 + k, base - 4 - 3 * math.sin(k / 30) - 2 * math.sin(k / 11))
    c.line_to(x1, base); c.close_path(); c.set_source_rgba(*rgb(C["gold"], 0.18)); c.fill()
    x = x0 + 14
    while x < x1 - 10:
        palm(c, x, base - 3, rnd.uniform(22, 46), rnd.uniform(0.25, 0.45), rnd.uniform(-6, 6)); x += rnd.uniform(18, 34)

def roshan(c, x, y, w, h, a=0.42):
    col = C["gold"]
    c.set_line_width(1.1)
    c.move_to(x, y + h); c.line_to(x, y + w / 2); c.arc(x + w / 2, y + w / 2, w / 2, math.pi, 2 * math.pi); c.line_to(x + w, y + h); c.close_path()
    c.set_source_rgba(*rgb(col, a)); c.stroke_preserve(); c.save(); c.clip()
    c.set_line_width(0.6)
    for k in range(-int(h), int(w + h), 5):
        c.move_to(x + k, y + h); c.line_to(x + k + h, y); c.move_to(x + k, y); c.line_to(x + k + h, y + h)
    c.set_source_rgba(*rgb(col, a * 0.55)); c.stroke(); c.restore()
    c.rectangle(x - 2, y + h * 0.55, w + 4, 2); c.set_source_rgba(*rgb(col, a + 0.1)); c.fill()
    c.rectangle(x - 3, y + h, w + 6, 2.5); c.set_source_rgba(*rgb(col, a + 0.1)); c.fill()

def m_roshan(c, x0, x1, base):
    n = 9; gap = (x1 - x0) / n
    for k in range(n):
        hh = 50 if k % 2 == 0 else 40
        roshan(c, x0 + k * gap + 6, base - hh - 2, 26, hh, 0.40 if k % 2 == 0 else 0.28)

MOTIFS = {"skyline": m_skyline, "fort": m_fort, "palms": m_palms, "roshan": m_roshan}

# ---------- panels ----------
def panel(c, x, y, w, h, r=10):
    for i in range(5, 0, -1):
        rrect(c, x - i * 0.5, y - i * 0.5 + 2, w + i, h + i, r + i * 0.5); c.set_source_rgba(0, 0, 0, 0.05 * (6 - i)); c.fill()
    rrect(c, x, y, w, h, r)
    g = cairo.LinearGradient(0, y, 0, y + h); g.add_color_stop_rgba(0, *rgb(C["panel2"], 0.92)); g.add_color_stop_rgba(1, *rgb(C["panel"], 0.95))
    c.set_source(g); c.fill_preserve(); c.set_source_rgba(*rgb(C["line"])); c.set_line_width(1); c.stroke()
    g = cairo.LinearGradient(x, 0, x + w * 0.6, 0); g.add_color_stop_rgba(0, *rgb(C["gold"], 0.65)); g.add_color_stop_rgba(1, *rgb(C["gold"], 0))
    c.rectangle(x + r, y, w * 0.6 - r, 1.2); c.set_source(g); c.fill()

def panel_head(c, box, spec):
    x, y, w, h = box
    panel(c, x, y, w, h)
    icon(c, spec["icon"], x + 12, y + 12, 14, C["gold"], 2.1)
    ew = text(c, spec["title"], x + 34, y + 24.5, 12, C["text"], "SemiBold")
    aw = ar(c, spec["ar"], x + w - 12, y + 25, 12.5, C["gold_l"], "taj_m", alpha=0.9)
    no_overlap(spec["title"], x + 34 + ew, x + w - 12 - aw, 14)
    c.rectangle(x + 12, y + PANEL_HEAD - 4, w - 24, 0.8); c.set_source_rgba(*rgb(C["line"], 0.9)); c.fill()

# ---------- the Regions map image (used as the scatter chart's plot-area background) ----------
def render_map():
    lon0, lon1, lat0, lat1, iw, ih = map_extent()
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, iw * S, ih * S); c = cairo.Context(surf); c.scale(S, S)
    P = lambda lo, la: ((lo - lon0) / (lon1 - lon0) * iw, (lat1 - la) / (lat1 - lat0) * ih)
    feats = json.load(open(os.path.join(HERE, "assets", "geo", "sau_adm1.geojson")))["features"]
    def rings(f):
        g = f["geometry"]; polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for poly in polys:
            yield poly[0]
    def path(ring):
        for i, (lo, la) in enumerate(ring):
            (c.move_to if i == 0 else c.line_to)(*P(lo, la))
        c.close_path()
    # glow + fill of the whole Kingdom
    for f in feats:
        for r in rings(f): path(r)
    cx, cy = P(45.0, 24.0)
    g = cairo.RadialGradient(cx, cy, 10, cx, cy, iw * 0.65)
    g.add_color_stop_rgba(0, *rgb(C["green_d"], 0.55)); g.add_color_stop_rgba(1, *rgb(C["panel2"], 0.85))
    c.set_source(g); c.fill_preserve()
    for lw, a in ((7, 0.07), (4, 0.12)):
        c.set_line_width(lw); c.set_source_rgba(*rgb(C["gold"], a)); c.stroke_preserve()
    c.new_path()
    # region borders
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    for f in feats:
        for r in rings(f): path(r)
        c.set_line_width(0.8); c.set_source_rgba(*rgb(C["gold"], 0.38)); c.stroke()
    # sea names and a compass star
    x, y = P(37.0, 21.6); ar(c, "البحر الأحمر", x, y, 11, C["muted"], "taj", anchor="center", alpha=0.75)
    x, y = P(52.4, 27.9); ar(c, "الخليج العربي", x, y, 11, C["muted"], "taj", anchor="center", alpha=0.75)
    x, y = P(36.0, 15.0)
    star8_path(c, x, y, 15); c.set_source_rgba(*rgb(C["gold"], 0.55)); c.set_line_width(1); c.stroke()
    c.move_to(x, y - 15); c.line_to(x + 3, y); c.line_to(x, y + 15); c.line_to(x - 3, y); c.close_path(); c.set_source_rgba(*rgb(C["gold"], 0.7)); c.fill()
    text(c, "N", x, y - 20, 9, C["gold_l"], "SemiBold", anchor="center")
    os.makedirs(OUT, exist_ok=True)
    surf.write_to_png(os.path.join(OUT, "map_regions.png")); return "map_regions.png"

# ---------- pages ----------
def render_page(pi, page):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W * S, H * S); c = cairo.Context(surf); c.scale(S, S)
    c.set_source_rgba(*rgb(C["night"])); c.paint()
    g = cairo.RadialGradient(W * 0.62, H * 0.45, 40, W * 0.62, H * 0.45, W * 0.75)
    g.add_color_stop_rgba(0, *rgb(C["green_d"], 0.20)); g.add_color_stop_rgba(1, *rgb(C["night"], 0))
    c.rectangle(0, 0, W, H); c.set_source(g); c.fill()
    lattice(c)

    # header: night sky, logo, Arabic title, chapter motif, crenellated edge
    g = cairo.LinearGradient(0, 0, 0, HEADER_H); g.add_color_stop_rgba(0, *rgb("#03070B")); g.add_color_stop_rgba(1, *rgb(C["night2"]))
    c.rectangle(0, 0, W, HEADER_H); c.set_source(g); c.fill()
    stars(c, pi + 1, 0, 2, W, HEADER_H - 12, 140)
    c.arc(960 if page["slicers"] == 0 else 560, 20, 7, 0, 2 * math.pi); c.set_source_rgba(*rgb(C["gold_l"], 0.9)); c.fill()   # crescent
    c.arc(963 if page["slicers"] == 0 else 563, 18, 6.2, 0, 2 * math.pi); c.set_source_rgba(*rgb("#04080C")); c.fill()
    logo(c, X0 + 20, 39)
    tw = ar(c, "أطلس سكان المملكة", X0 + 52, 41, 23, C["gold_l"], "kufi", anchor="left")
    ew = text(c, "SAUDI POPULATION ATLAS  ·  2010–2022", X0 + 53, 60, 8.5, C["muted"], "SemiBold", spacing=1.3)
    mx0 = X0 + 52 + max(tw, ew) + 24
    mx1 = (slicer_boxes(page["slicers"])[0][0] - 20) if page["slicers"] else 860
    MOTIFS[page["motif"]](c, mx0, mx1, HEADER_H - 1)
    if not page["slicers"]:
        text(c, "Census reference date  ·  10 May 2022", X1, 34, 11, C["soft"], "SemiBold", anchor="right")
        ar(c, "التركيبة العمرية متاحة لسنة التعداد فقط", X1, 56, 11.5, C["gold"], "taj_m")
    crenellations(c, HEADER_H)

    # header filters
    for (x, y, w, h), (_k, en, arab, ic, *_r) in zip(slicer_boxes(page["slicers"]), SLICERS):
        rrect(c, x, y, w, h, 8); c.set_source_rgba(*rgb(C["panel2"])); c.fill_preserve()
        c.set_source_rgba(*rgb(C["line"])); c.set_line_width(1); c.stroke()
        icon(c, ic, x + 9, y + 6, 11, C["gold"], 2.2)
        text(c, en, x + 24, y + 15, 7, C["muted"], "SemiBold", spacing=0.8)
        ar(c, arab, x + w - 9, y + 15.5, 10, C["gold_l"], "taj_m", alpha=0.85)

    # chapter heading
    num, en, arab = NAV[pi]
    c.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(48)
    c.move_to(X0 - 2, CHAP_Y + 50); c.text_path(num); c.set_source_rgba(*rgb(C["gold"], 0.85)); c.set_line_width(1.1); c.stroke()
    ar(c, page["title_ar"], X0 + LEFT_W, CHAP_Y + 26, 21, C["gold_l"], "kufi")
    text(c, page["title"], X0 + LEFT_W, CHAP_Y + 48, 11.5, C["soft"], "SemiBold", anchor="right")

    # KPI tiles: English label on top, value (card visual) in the middle, Arabic label underneath
    for (x, y, w, h), (_m, en_l, ar_l, ic, tone) in zip(kpi_boxes(), page["kpis"]):
        panel(c, x, y, w, h, r=9)
        icon(c, ic, x + 10, y + 8, 12, TONES[tone], 2.2)
        lw = text(c, en_l, x + 27, y + 17.5, 7.2, C["muted"], "SemiBold", spacing=0.7)
        no_overlap("kpi " + en_l, x + 27 + lw, x + w - 4, 0)
        ar(c, ar_l, x + w - 10, y + h - 9, 10.5, TONES[tone], "taj_m", alpha=0.95)

    panel_head(c, LEFT_PANEL, page["left"])
    for box, spec in zip(right_boxes(page["layout"]), page["right"]):
        panel_head(c, box, spec)

    # footer: Sadu band, source, chapter navigation
    sadu_band(c, SADU_Y, SADU_H)
    w1 = text(c, "Source: GASTAT · Saudi Census 2022 · 2010–2022 series revised on the census", X0, 703, 9, C["muted"])
    ar(c, "المصدر: الهيئة العامة للإحصاء", X0, 716, 9.5, C["gold"], "taj", anchor="left", alpha=0.85)
    for i, ((x, y, w, h), (n, e, a)) in enumerate(zip(nav_boxes(), NAV)):
        act = i == pi
        rrect(c, x, y, w, h, h / 2)
        if act:
            c.set_source_rgba(*rgb(C["gold"])); c.fill()
        else:
            c.set_source_rgba(*rgb(C["panel2"], 0.8)); c.fill_preserve(); c.set_source_rgba(*rgb(C["line"])); c.set_line_width(1); c.stroke()
        fg = C["night"] if act else C["soft"]
        text(c, n, x + 12, y + 18.5, 9, C["night"] if act else C["gold"], "Bold")
        ew = text(c, e, x + 32, y + 18.5, 10.5, fg, "SemiBold")
        aw = ar(c, a, x + w - 12, y + 19, 11, fg if act else C["gold_l"], "taj_m")
        no_overlap("nav " + e, x + 32 + ew, x + w - 12 - aw, 8)
    no_overlap("footer source", X0 + w1, nav_boxes()[0][0], 10)

    os.makedirs(OUT, exist_ok=True)
    fn = f"bg_{pi + 1}_{page['key']}.png"; surf.write_to_png(os.path.join(OUT, fn)); return fn

if __name__ == "__main__":
    for f in os.listdir(OUT) if os.path.isdir(OUT) else []:
        if f.startswith("bg_") or f.startswith("map_"): os.remove(os.path.join(OUT, f))
    print("rendered:", [render_page(i, p) for i, p in enumerate(PAGES)], render_map())
    if CHECK:
        print("TEXT OVERLAPS:", CHECK); sys.exit(1)
