"""
Renders the branded page backgrounds (2560x1440, shown at 1280x720).
Icons: Lucide (ISC licence). Usage: python scripts/render_backgrounds.py <lucide-icons-folder>
"""
import io, math, os, sys
import cairo, cairosvg
sys.path.insert(0, os.path.dirname(__file__))
from design import *

S = 2
ICONS = sys.argv[1] if len(sys.argv) > 1 else "node_modules/lucide-static/icons"
OUT = os.path.join(os.path.dirname(__file__), "..", "SaudiPopulation.Report", "StaticResources", "RegisteredResources")

def rgb(h, a=1.0):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (a,)

def rrect(c, x, y, w, h, r):
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    c.close_path()

def card(c, x, y, w, h, r=12):
    for i in range(6, 0, -1):
        rrect(c, x - i * 0.5, y - i * 0.5 + 2, w + i, h + i, r + i * 0.5)
        c.set_source_rgba(*rgb("#3B3A2A", 0.007 * (7 - i))); c.fill()
    rrect(c, x, y, w, h, r); c.set_source_rgba(*rgb(C["panel"])); c.fill_preserve()
    c.set_source_rgba(*rgb(C["line"])); c.set_line_width(1); c.stroke()

_cache = {}
def icon(c, name, x, y, size, color, stroke=2.0):
    key = (name, size, color, stroke)
    if key not in _cache:
        svg = open(os.path.join(ICONS, name + ".svg")).read().replace("currentColor", color).replace('stroke-width="2"', f'stroke-width="{stroke}"')
        _cache[key] = cairo.ImageSurface.create_from_png(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(), output_width=int(size * S), output_height=int(size * S))))
    c.save(); c.scale(1 / S, 1 / S); c.set_source_surface(_cache[key], x * S, y * S); c.paint(); c.restore()

def text(c, s, x, y, size, color, weight="Regular", spacing=0.0, anchor="left", alpha=1.0):
    bold = weight == "Bold"
    fam = {"Regular": "Inter", "Medium": "Inter Medium", "SemiBold": "Inter SemiBold", "Bold": "Inter"}[weight]
    c.select_font_face(fam, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size); c.set_source_rgba(*rgb(color, alpha))
    widths = [c.text_extents(ch).x_advance + spacing for ch in s] if spacing else [c.text_extents(s).x_advance]
    tw = sum(widths)
    cx = x - (tw / 2 if anchor == "center" else tw if anchor == "right" else 0)
    if not spacing:
        c.move_to(cx, y); c.show_text(s); return tw
    for ch, wd in zip(s, widths):
        c.move_to(cx, y); c.show_text(ch); cx += wd
    return tw

def dunes(c, x, y, w, h, color, alpha, n=7, amp=7):
    """Contour lines that read as wind-shaped dunes."""
    c.save(); c.rectangle(x, y, w, h); c.clip(); c.set_line_width(1.1)
    for i in range(n):
        yy = y + h * (i + 1) / (n + 1); ph = i * 0.9
        c.move_to(x, yy)
        for k in range(0, int(w) + 8, 8):
            c.line_to(x + k, yy + amp * math.sin(k / 46 + ph) + amp * 0.5 * math.sin(k / 17 + ph * 2))
        c.set_source_rgba(*rgb(color, alpha)); c.stroke()
    c.restore()

def logo(c, x, y):
    """Three dune arcs over a sun - the 'Atlas' mark."""
    c.save(); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.arc(x + 16, y + 14, 6.5, 0, 2 * math.pi); c.set_source_rgba(*rgb(C["sand"])); c.fill()
    for i, (dy, col) in enumerate(((22, C["sand"]), (28, "#E9DDB8"), (34, "#FFFFFF"))):
        c.move_to(x, y + dy); c.curve_to(x + 10, y + dy - 7, x + 22, y + dy - 7, x + 32, y + dy)
        c.set_line_width(2.6); c.set_source_rgba(*rgb(col)); c.stroke()
    c.restore()

def render_page(pi, page):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W * S, H * S); c = cairo.Context(surf); c.scale(S, S)
    c.set_source_rgba(*rgb(C["canvas"])); c.paint()
    dunes(c, 0, H - 120, W, 120, C["sand"], 0.10, n=5, amp=9)

    # header band
    g = cairo.LinearGradient(0, 0, W, 0); g.add_color_stop_rgba(0, *rgb(C["green2"])); g.add_color_stop_rgba(1, *rgb(C["green"]))
    c.rectangle(0, 0, W, HEADER_H); c.set_source(g); c.fill()
    dunes(c, 300, 0, 520, HEADER_H, "#FFFFFF", 0.07, n=5, amp=5)
    c.rectangle(0, HEADER_H - 3, W, 3); c.set_source_rgba(*rgb(C["sand"])); c.fill()
    logo(c, X0, 14)
    text(c, "Saudi Population Atlas", X0 + 46, 31, 19, "#FFFFFF", "Bold")
    text(c, "2010 – 2022  ·  13 regions  ·  official GASTAT data", X0 + 46, 48, 10, "#BFD8CB")
    for i, ((x, y, w, h), (name, ic)) in enumerate(zip(nav_boxes(), NAV)):
        active = i == pi
        rrect(c, x, y, w, h, h / 2)
        if active:
            c.set_source_rgba(*rgb("#FFFFFF")); c.fill()
        else:
            c.set_source_rgba(1, 1, 1, 0.08); c.fill_preserve(); c.set_source_rgba(1, 1, 1, 0.25); c.set_line_width(1); c.stroke()
        col = C["green"] if active else "#DCEBE2"
        icon(c, ic, x + 12, y + 9, 14, col, 2.2)
        text(c, name, x + 32, y + 20.5, 11.5, col, "SemiBold")

    # filter strip
    n = page["slicers"]
    if n:
        for (x, y, w, h), (label, ic, *_r) in zip(slicer_boxes(n), SLICERS):
            card(c, x, y, w, h, r=10)
            icon(c, ic, x + 10, y + 7, 12, C["sand"], 2.2)
            text(c, label, x + 27, y + 16.5, 7, C["muted"], "SemiBold", spacing=0.8)
    else:
        text(c, "Census 2022 reference date: 10 May 2022", X0, STRIP_Y + 24, 13, C["ink"], "SemiBold")
        text(c, "Age structure is published for the census year only, so this page has no year or region filter.", X0, STRIP_Y + 42, 10.5, C["muted"])
    text(c, page["title"], X1, STRIP_Y + 26, 20, C["green"], "Bold", anchor="right")
    text(c, "Source: GASTAT, Saudi Census 2022 (2010–2022 series revised on the census)", X1, STRIP_Y + 44, 9.5, C["muted"], anchor="right")

    # KPI tiles
    for (x, y, w, h), (_m, label, ic, tone) in zip(kpi_boxes(), page["kpis"]):
        fg, tint = TONES[tone]
        card(c, x, y, w, h, r=12)
        cx, cy = x + 30, y + h / 2
        c.arc(cx, cy, 19, 0, 2 * math.pi); c.set_source_rgba(*rgb(tint)); c.fill()
        icon(c, ic, cx - 10, cy - 10, 20, fg, 2.0)

    # panels
    for (ry, rh, weights, specs) in page["rows"]:
        for (x, y, w, h), v in zip(row(weights, ry, rh), specs):
            card(c, x, y, w, h, r=14)
            c.arc(x + 24, y + 19, 11, 0, 2 * math.pi); c.set_source_rgba(*rgb(C["green_l"])); c.fill()
            icon(c, v["icon"], x + 16.5, y + 11.5, 15, C["green"], 2.2)
            text(c, v["title"], x + 42, y + 23.5, 12, C["ink"], "SemiBold")
    os.makedirs(OUT, exist_ok=True)
    fn = f"bg_{pi + 1}_{page['key']}.png"; surf.write_to_png(os.path.join(OUT, fn)); return fn

if __name__ == "__main__":
    print("rendered:", [render_page(i, p) for i, p in enumerate(PAGES)])
