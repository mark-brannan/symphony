# -*- coding: utf-8 -*-
"""Generates the bench hook-up pictures (SVG) for bench-test.md.

Run from anywhere: python3 research/dry-bilge/bench-pictures.py
Breadboard holes are named as printed on the board: column 1-30, row a-j.
"""
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
INK, MUTE = "#202124", "#5f6368"
RED, BLACK, BLUE, YELLOW, GREEN, ORANGE, WHITE = (
    "#d32f2f", "#2b2b2b", "#1e66d0", "#e0b000", "#2e8b57", "#ef7d1a", "#b9bec5")
FONT = "font-family='DejaVu Sans, Helvetica, Arial, sans-serif'"
P = 18  # px between breadboard holes

DEFS = """<defs>
<linearGradient id='steel' x1='0' x2='1'><stop offset='0' stop-color='#7d858e'/><stop offset='.45' stop-color='#eef1f4'/><stop offset='1' stop-color='#6f7780'/></linearGradient>
<linearGradient id='motor' x1='0' x2='0' y1='0' y2='1'><stop offset='0' stop-color='#6b7078'/><stop offset='.3' stop-color='#b9bfc7'/><stop offset='1' stop-color='#3f444b'/></linearGradient>
<linearGradient id='dark' x1='0' x2='0' y1='0' y2='1'><stop offset='0' stop-color='#4a4f57'/><stop offset='1' stop-color='#26292e'/></linearGradient>
<linearGradient id='water' x1='0' x2='0' y1='0' y2='1'><stop offset='0' stop-color='#a9d5f0'/><stop offset='1' stop-color='#6fb1dc'/></linearGradient>
<filter id='sh' x='-10%' y='-10%' width='125%' height='130%'><feDropShadow dx='3' dy='5' stdDeviation='4' flood-opacity='.3'/></filter>
</defs>"""


def rect(x, y, w, h, fill, stroke="none", sw=1.5, rx=0, extra=""):
    return ("<rect x='%.1f' y='%.1f' width='%.1f' height='%.1f' fill='%s' stroke='%s' "
            "stroke-width='%g' rx='%g' %s/>" % (x, y, w, h, fill, stroke, sw, rx, extra))


def circ(x, y, r, fill, stroke="none", sw=1.5):
    return ("<circle cx='%.1f' cy='%.1f' r='%g' fill='%s' stroke='%s' stroke-width='%g'/>"
            % (x, y, r, fill, stroke, sw))


def txt(x, y, s, size=14, anchor="start", fill=INK, weight="normal"):
    out = []
    for i, part in enumerate(s.split("\n")):
        part = part.replace("&", "&amp;").replace("<", "&lt;")
        out.append("<text x='%.1f' y='%.1f' font-size='%g' text-anchor='%s' fill='%s' "
                   "font-weight='%s' %s>%s</text>"
                   % (x, y + i * size * 1.3, size, anchor, fill, weight, FONT, part))
    return "".join(out)


def path(d, color, w, extra=""):
    return ("<path d='%s' fill='none' stroke='%s' stroke-width='%g' stroke-linecap='round' "
            "stroke-linejoin='round' %s/>" % (d, color, w, extra))


def wire(pts, color, w=5):
    """Insulated wire through the points, with rounded corners."""
    d = "M%.1f,%.1f" % pts[0]
    for i in range(1, len(pts) - 1):
        (x0, y0), (x1, y1), (x2, y2) = pts[i - 1], pts[i], pts[i + 1]
        a = max(((x1 - x0) ** 2 + (y1 - y0) ** 2) ** .5, 1)
        b = max(((x2 - x1) ** 2 + (y2 - y1) ** 2) ** .5, 1)
        r = min(16, a / 2, b / 2)
        d += " L%.1f,%.1f Q%.1f,%.1f %.1f,%.1f" % (
            x1 + (x0 - x1) * r / a, y1 + (y0 - y1) * r / a, x1, y1,
            x1 + (x2 - x1) * r / b, y1 + (y2 - y1) * r / b)
    d += " L%.1f,%.1f" % pts[-1]
    return (path(d, "#00000055", w + 2.5) + path(d, color, w)
            + path(d, "#ffffff", w * .22, "opacity='.45'"))


def label(x, y, n, title, sub="", size=15):
    """Numbered callout."""
    return (circ(x, y - 5, 13, "#1a56c4") + txt(x, y, str(n), 14, "middle", "#ffffff", "bold")
            + txt(x + 21, y, title, size, weight="bold") + (txt(x + 21, y + 19, sub, 13, fill=MUTE) if sub else ""))


def save(name, w, h, body):
    with open(os.path.join(HERE, name), "w", encoding="utf-8") as f:
        f.write("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 %d %d' width='%d' height='%d'>"
                "%s<rect width='100%%' height='100%%' fill='#f6f3ee'/>%s</svg>\n"
                % (w, h, w, h, DEFS, "".join(body)))


# ---- the breadboard and what is plugged into it ----------------------------

class Breadboard:
    """Half-size (400-point) breadboard, column 1 at the left, row j at the top."""

    def __init__(self, x, y):
        self.x, self.y = x, y

    def at(self, name):
        """'g9' is a hole; '-t9' and '-b9' are the top and bottom blue rails."""
        if name[0] in "+-":
            col = int(name[2:])
            dy = {"+t": 16, "-t": 34, "+b": 308, "-b": 326}[name[:2]]
        else:
            col, dy = int(name[1:]), {"j": 70, "i": 88, "h": 106, "g": 124, "f": 142,
                                      "e": 196, "d": 214, "c": 232, "b": 250, "a": 268}[name[0]]
        return self.x + 38 + (col - 1) * P, self.y + dy

    def draw(self):
        x, y, w = self.x, self.y, 38 * 2 + 29 * P
        o = [rect(x, y, w, 342, "#fbfaf6", "#c9c5ba", 1.5, 6, "filter='url(#sh)'"),
             rect(x + 8, y + 160, w - 16, 18, "#dedad0", rx=3)]
        for rail, col in (("+t", RED), ("-t", BLUE), ("+b", RED), ("-b", BLUE)):
            yy = self.at(rail + "1")[1] + (-8 if rail[0] == "+" else 8)
            o.append(path("M%g,%g H%g" % (x + 28, yy, x + w - 28), col, 1.5))
            o.append(txt(x + 14, self.at(rail + "1")[1] + 5, rail[0].replace("-", "–"), 15, "middle", col, "bold"))
        for c in range(1, 31):
            for r in ("+t", "-t", "+b", "-b", "j", "i", "h", "g", "f", "e", "d", "c", "b", "a"):
                hx, hy = self.at("%s%d" % (r, c))
                o.append(rect(hx - 3, hy - 3, 6, 6, "#4d4a44", rx=1))
            if c == 1 or c % 3 == 0:
                o.append(txt(self.at("j%d" % c)[0], y + 56, str(c), 10, "middle", MUTE))
                o.append(txt(self.at("a%d" % c)[0], y + 288, str(c), 10, "middle", MUTE))
        for r in "abcdefghij":
            o.append(txt(x + 18, self.at(r + "1")[1] + 4, r, 11, "middle", MUTE))
        return "".join(o)

    def resistor(self, a, b, bands, text, tx, ty, anchor="middle"):
        (x0, y0), (x1, y1) = self.at(a), self.at(b)
        halo = txt(tx, ty, text, 13, anchor, "#fbfaf6", "bold").replace(
            "<text ", "<text stroke='#fbfaf6' stroke-width='6' stroke-linejoin='round' ")
        return resistor(x0, y0, x1, y1, bands) + halo + txt(tx, ty, text, 13, anchor, weight="bold")

    def cap(self, a, b, text, fill="#d9a441", up=20):
        (x0, y0), (x1, y1) = self.at(a), self.at(b)
        cx, cy = (x0 + x1) / 2, y0 - up
        return (path("M%g,%g L%g,%g M%g,%g L%g,%g" % (x0, y0, cx - 6, cy, x1, y1, cx + 6, cy), "#8a9097", 2.5)
                + "<ellipse cx='%g' cy='%g' rx='15' ry='11' fill='%s' stroke='#8a6420' stroke-width='1.2'/>" % (cx, cy, fill)
                + txt(cx, cy + 4, text, 11, "middle", "#3b2a08", "bold"))

    def plug(self, name, color):
        x, y = self.at(name)
        return rect(x - 5, y - 5, 10, 10, color, "#00000066", 1, 2)


BANDS = {"10k": ("#6b3e1f", "#111111", "#ee7a1a"), "220k": ("#cc2b2b", "#cc2b2b", "#e8c41c"),
         "470k": ("#e8c41c", "#7a3fa0", "#e8c41c")}


def resistor(x0, y0, x1, y1, bands):
    dx, dy = x1 - x0, y1 - y0
    n = (dx * dx + dy * dy) ** .5
    ang = math.degrees(math.atan2(dy, dx))
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    o = ["<g transform='translate(%.1f %.1f) rotate(%.1f)'>" % (cx, cy, ang),
         path("M%.1f,0 H%.1f" % (-n / 2, n / 2), "#8a9097", 2.5),
         rect(-25, -7, 50, 14, "#e3c99a", "#9a7f4c", 1.2, 6)]
    for bx, col in zip((-17, -8, 1, 14), BANDS[bands] + ("#c9a227",)):
        o.append(rect(bx - 2, -7, 4.5, 14, col))
    return "".join(o) + "</g>"


def probe_circuit(bb):
    """R1-R4 and C1-C3; every hole here is repeated in bench-test.md."""
    o = [bb.resistor("h3", "h9", "220k", "R1 220 kΩ", bb.at("h6")[0], bb.at("h6")[1] - 12),
         bb.resistor("g9", "g15", "10k", "R2 10 kΩ", bb.at("g12")[0], bb.at("g12")[1] + 22),
         bb.cap("h15", "h18", "C2"),
         bb.resistor("f9", "c9", "10k", "R4 10 kΩ", bb.at("f8")[0] - 4, bb.at("e8")[1] + 5, "end"),
         bb.cap("b9", "b12", "C1", "#e58f4d", 22),
         bb.cap("c18", "c21", "C3"),
         bb.resistor("d21", "d27", "10k", "R3 10 kΩ", bb.at("d24")[0], bb.at("d24")[1] - 12)]
    for a, b in (("a12", "-b12"), ("a27", "-b27")):
        o += [wire([bb.at(a), bb.at(b)], BLACK, 4), bb.plug(a, BLACK), bb.plug(b, BLACK)]
    return "".join(o)


# ---- things on the bench ---------------------------------------------------

def esp32(x, y, pins, w=150, step=34):
    """Dev board; returns its drawing and where each named pin is."""
    h = 120 + step * len(pins)
    o = [rect(x, y, w, h, "#20242b", "#000000", 1, 7, "filter='url(#sh)'"),
         rect(x + 22, y + 10, 84, 72, "#c4c9cf", "#8b9198", 1.2, 3),
         txt(x + 64, y + 44, "ESP32", 16, "middle", "#30343a", "bold"),
         txt(x + 64, y + 62, "WROOM-32", 11, "middle", "#30343a"),
         rect(x + w / 2 - 19, y + h - 20, 38, 28, "url(#steel)", "#666666", 1, 3)]
    where = {}
    for i, p in enumerate(pins):
        yy = y + 104 + i * step
        o += [rect(x + w - 17, yy - 6, 12, 12, "#d9b44a", "#7a6320", 1, 2),
              txt(x + w - 24, yy + 5, p, 13, "end", "#ffffff", "bold")]
        where[p] = (x + w - 11, yy)
    return "".join(o), where, (x + w / 2, y + h + 8)


def laptop(x, y):
    return (rect(x, y, 190, 116, "#3a3f47", "#1f2226", 1.5, 8, "filter='url(#sh)'") + rect(x + 9, y + 9, 172, 94, "#101820", rx=3)
            + txt(x + 17, y + 32, "probe 0.42 V  wet", 12, fill="#8ee08e")
            + txt(x + 17, y + 50, "probe 0.42 V  wet", 12, fill="#8ee08e")
            + txt(x + 17, y + 68, "probe 0.43 V  wet", 12, fill="#8ee08e")
            + "<path d='M%g,%g h226 l10,16 h-246 Z' fill='#8d949d' stroke='#555b63'/>" % (x - 18, y + 118))


def supply(x, y, amps="2.10"):
    """Bench supply; returns its drawing, + post, - post."""
    o = [rect(x, y, 230, 170, "#dfe3e8", "#8b9198", 1.5, 8, "filter='url(#sh)'"),
         rect(x + 16, y + 16, 134, 78, "#15191e", rx=4),
         txt(x + 142, y + 49, "12.90 V", 25, "end", "#ff5a4d", "bold"),
         txt(x + 142, y + 82, amps + " A", 25, "end", "#5fdc7a", "bold")]
    for i, n in enumerate(("volts", "limit")):
        o += [circ(x + 190, y + 34 + i * 48, 15, "#33383f", "#111111"),
              path("M%g,%g v-10" % (x + 190, y + 34 + i * 48), "#ffffff", 2),
              txt(x + 190, y + 62 + i * 48, n, 10, "middle", MUTE)]
    neg, pos = (x + 60, y + 134), (x + 130, y + 134)
    for (px, py), c, s in ((neg, BLACK, "–"), (pos, RED, "+")):
        o += [circ(px, py, 14, c, "#00000088"), circ(px, py, 5, "#c9ced4"), txt(px - 26, py + 6, s, 18, "middle", weight="bold")]
    return "".join(o), pos, neg


def fuse(x, y):
    return (rect(x, y, 74, 34, "#2f3339", "#111111", 1, 6) + rect(x + 22, y - 12, 30, 20, "#f29bb0", "#a24a62", 1, 3)
            + txt(x + 37, y + 4, "4", 14, "middle", "#5b1428", "bold")), (x, y + 18), (x + 74, y + 18)


def meter(x, y):
    """Multimeter; returns drawing, 10 A jack, COM jack."""
    o = [rect(x, y, 150, 236, "#f2b51d", "#a87a08", 2, 14, "filter='url(#sh)'"), rect(x + 11, y + 11, 128, 214, "#3a3e45", rx=9),
         rect(x + 22, y + 22, 106, 46, "#c8d6b9", "#7e8a70", 1.5, 3), txt(x + 118, y + 56, "2.10", 29, "end", "#1b2415", "bold"),
         txt(x + 28, y + 36, "A DC", 9), circ(x + 75, y + 120, 33, "#22252a", "#6d737b", 2),
         path("M%g,%g L%g,%g" % (x + 75, y + 120, x + 100, y + 102), "#ffffff", 4),
         txt(x + 107, y + 98, "10A", 11, fill="#ffffff", weight="bold")]
    ten, com = (x + 36, y + 190), (x + 75, y + 190)
    for (px, py), c, n in ((ten, RED, "10A"), (com, BLACK, "COM"), ((x + 114, y + 190), "#7c828a", "V Ω")):
        o += [circ(px, py, 11, "#0f1114", c, 4), txt(px, py - 18, n, 11, "middle", "#ffffff", "bold")]
    return "".join(o), ten, com


def pump(x, y):
    """Diaphragm pump; returns drawing, + tab, - tab, inlet, outlet."""
    o = [rect(x - 24, y + 34, 26, 18, "#2c3036", rx=3), rect(x + 82, y - 20, 18, 26, "#2c3036", rx=3),
         rect(x, y, 100, 88, "url(#dark)", "#111111", 1.5, 8, "filter='url(#sh)'"),
         rect(x + 100, y + 10, 132, 68, "url(#motor)", "#33373c", 1.5, 12, "filter='url(#sh)'"),
         rect(x + 10, y + 88, 208, 10, "#50555d", rx=4)]
    for bx, by in ((14, 14), (86, 14), (14, 74), (86, 74)):
        o.append(circ(x + bx, y + by, 5, "#c7ccd2", "#555555", 1))
    o += [txt(x + 50, y + 42, "12 V\npump", 14, "middle", "#ffffff", "bold")]
    pos, neg = (x + 232, y + 28), (x + 232, y + 60)
    o += [rect(pos[0] - 4, pos[1] - 5, 16, 10, RED, "#00000066", 1, 2), rect(neg[0] - 4, neg[1] - 5, 16, 10, BLACK, "#00000066", 1, 2)]
    return "".join(o), (pos[0] + 10, pos[1]), (neg[0] + 10, neg[1]), (x - 22, y + 43), (x + 91, y - 18)


def hose(pts):
    d = "M%g,%g " % pts[0] + " ".join("%s%g,%g" % (("C" if i % 3 == 0 else ""), px, py) for i, (px, py) in enumerate(pts[1:]))
    return path(d, "#7f9099", 18) + path(d, "#cfdde4", 13) + path(d, "#ffffff", 3, "opacity='.7'")


def tub(x, y, w=330, h=170, level=34, rods=True, spx=None):
    """See-through tub with the sponge, and the rods standing in it. Returns drawing, front wall, rod tops, sponge top."""
    sx = spx if spx is not None else x + w / 2 - 75
    fl = y + h - 9
    back = [rect(x, y, w, h, "#ffffff", "#9fb0bb", 2.5, 12, "opacity='.75'"),
            rect(x + 5, fl - level, w - 10, level + 3, "url(#water)", rx=7, extra="opacity='.85'")]
    sponge = [rect(sx, fl - 62, 150, 60, "#f0d264", "#b8962c", 1.5, 10)]
    for i in range(26):
        sponge.append("<ellipse cx='%g' cy='%g' rx='%g' ry='%g' fill='#cfa93b'/>"
                      % (sx + 9 + (i * 47) % 134, fl - 54 + (i * 29) % 46, 2 + i % 3, 1.6 + i % 2))
    tops, rd = [], []
    if rods:
        for rx in (sx + 92, sx + 120):
            rd += [rect(rx - 3, fl - 142, 6, 100, "url(#steel)", "#5f6770", .8, 2),
                   path("M%g,%g V%g" % (rx, fl - 42, fl - 8), "#5f6770", 6, "stroke-dasharray='5 9' opacity='.75'")]
            tops.append((rx, fl - 134))
    front = path("M%g,%g h%g" % (x + 12, y + 5, w - 24), "#ffffff", 3, "opacity='.8'")
    return "".join(back + sponge + rd), front, tops, (sx + 36, fl - 58)


def clip(x, y, color, side):
    """Alligator clip gripping a rod at (x, y), lead leaving to side -1 or 1; returns drawing and lead end."""
    s = side
    return ("<path d='M%g,%g l%g,-6 l%g,-5 v22 l%g,-5 Z' fill='url(#steel)' stroke='#555b63'/>"
            % (x - s * 5, y, s * 22, s * 14, -s * 14) + rect(min(x + s * 30, x + s * 74), y - 8, 44, 16, color, "#00000066", 1, 5)), (x + s * 72, y)


# ---- the three pictures ----------------------------------------------------

def picture_pump():
    b = [txt(40, 48, "Test 1: pump current, by hand", 26, weight="bold"),
         txt(40, 76, "No ESP32 yet. The meter sits in the red lead, so all the pump's current goes through it.", 15, fill=MUTE)]
    sup, pos, neg = supply(50, 130)
    fu, f1, f2 = fuse(330, 246)
    mt, ten, com = meter(490, 130)
    pu, pp, pn, pin, pout = pump(850, 220)
    tb, front, _, sp = tub(740, 480, rods=False)
    # bucket
    bucket = ("<path d='M1170,470 h180 l-20,190 h-140 Z' fill='#dfe5ea' stroke='#8b98a2' stroke-width='2.5'/>"
              "<path d='M1183,590 h154 l-8,66 h-138 Z' fill='url(#water)'/>")
    b += [bucket, hose([pout, (941, 110), (1260, 60), (1260, 560)]), tb,
          hose([pin, (740, 263), (sp[0], 330), (sp[0], sp[1] + 14)]), front, sup, fu, mt, pu,
          wire([pos, f1], RED, 6), wire([f2, (440, f2[1]), (440, 400), (ten[0], 400), ten], RED, 6),
          wire([com, (com[0], 430), (690, 430), (690, 160), (1130, 160), (1130, pp[1]), pp], RED, 6),
          wire([pn, (1150, pn[1]), (1150, 452), (neg[0], 452), neg], BLACK, 6)]
    b += [label(60, 118, 1, "Bench supply: 12.9 V, limit 5 A"),
          label(300, 316, 2, "4 A fuse", ""),
          label(500, 118, 3, "Meter, 10 A range", ""),
          label(880, 352, 4, "Dry-bilge pump", "check its own + and – marks"),
          label(790, 690, 5, "Sponge on the inlet hose", "in a tub of mooring water"),
          label(1180, 690, 6, "Outlet hose to a bucket", "as high as it is on the boat"),
          txt(60, 520, "Red lead: supply +, fuse, meter 10A jack, meter COM jack, pump +", 15),
          txt(60, 546, "Black lead: pump –, straight back to supply –", 15),
          txt(60, 586, "Move the red probe back to the V jack afterwards. Left in 10A,\nthe meter is a short circuit across anything it touches.", 15, fill="#a02020", weight="bold")]
    save("bench-1-pump.svg", 1450, 740, b)


def picture_probe():
    b = [txt(40, 48, "Test 2: the probe on a breadboard", 26, weight="bold"),
         txt(40, 76, "Runs from the laptop's USB. No 12 V here. Match ESP32 pins by the name printed on your board, not by position.", 15, fill=MUTE)]
    lap = laptop(60, 120)
    es, pins, us = esp32(70, 330, ["GPIO 16", "GPIO 34", "GND"])
    bb = Breadboard(360, 270)
    tb, front, tops, _ = tub(1080, 480)
    (ax, ay), (bx, by) = tops
    ca, ea = clip(ax, ay, RED, -1)
    cb, eb = clip(bx, by + 26, BLACK, 1)
    g16, g34, g = pins["GPIO 16"], pins["GPIO 34"], pins["GND"]
    b += [lap, es, wire([(us[0], us[1]), (us[0], us[1] + 24), (36, us[1] + 24), (36, 280), (150, 280), (150, 252)], "#3b3f46", 7),
          bb.draw(), probe_circuit(bb)]
    j3, a9, bg = bb.at("j3"), bb.at("a9"), bb.at("-b2")
    b += [wire([g16, (300, g16[1]), (300, 236), (j3[0], 236), j3], YELLOW), bb.plug("j3", YELLOW),
          wire([g34, (318, g34[1]), (318, 650), (a9[0], 650), a9], GREEN), bb.plug("a9", GREEN),
          wire([g, (300, g[1]), (300, 676), (bg[0], 676), bg], BLACK), bb.plug("-b2", BLACK)]
    j18, a18 = bb.at("j18"), bb.at("a18")
    b += [tb, front, ca, cb,
          wire([j18, (j18[0], 224), (1050, 224), (1050, ea[1]), ea], RED), bb.plug("j18", RED),
          wire([a18, (a18[0], 700), (1450, 700), (1450, eb[1]), eb], BLACK), bb.plug("a18", BLACK),
          path("M%g,%g V%g M%g,%g V%g" % (ax, ay - 6, ay - 52, bx, by, ay - 52), "#8a9097", 2.5),
          resistor(ax - 24, ay - 52, bx + 24, ay - 52, "470k"), txt((ax + bx) / 2, ay - 70, "R5 470 kΩ", 13, "middle", weight="bold")]
    b += [label(1090, 250, 1, "R5 joins the two rods", "without it, dry reads as \"cable broken\""),
          label(1090, 316, 2, "Two rods, 7 mm apart", "pushed into the sponge, never touching"),
          label(1100, 684, 3, "Clips stay out of the water", ""),
          label(560, 212, 4, "Red clip lead: hole j18", ""),
          label(690, 734, 5, "Black clip lead: hole a18", ""),
          label(300, 734, 6, "Black jumpers go to the blue – rail", "")]
    save("bench-2-probe.svg", 1500, 770, b)


def picture_both():
    b = [txt(40, 48, "Test 3: the probe starts the pump, the current stops it", 26, weight="bold"),
         txt(40, 76, "The breadboard is the same as test 2, plus R6. Pump current stays off the breadboard: use 16 AWG or thicker for the red and black power leads.", 15, fill=MUTE)]
    sup, pos, neg = supply(50, 120)
    fu, f1, f2 = fuse(320, 236)
    # INA226 module
    ix, iy = 500, 170
    ina = [rect(ix, iy, 120, 108, "#5b2a86", "#34154f", 1.5, 6, "filter='url(#sh)'"), rect(ix + 46, iy + 40, 28, 24, "#17191c", rx=2),
           txt(ix + 60, iy + 84, "INA226", 13, "middle", "#ffffff", "bold"), rect(ix + 42, iy + 12, 36, 15, "#2a2d31", rx=2),
           txt(ix + 60, iy + 24, "R010", 11, "middle", "#ffffff", "bold")]
    ip = {}
    for n, px in (("VCC", 18), ("GND", 46), ("SCL", 74), ("SDA", 102)):
        ip[n] = (ix + px, iy + 104)
        ina += [circ(ix + px, iy + 104, 5, "#d9b44a", "#7a6320"), txt(ix + px, iy + 97, n, 8.5, "middle", "#ffffff", "bold")]
    iin, iout = (ix + 4, iy + 30), (ix + 116, iy + 30)
    for (px, py), n, a in ((iin, "IN+", "start"), (iout, "IN–", "end")):
        ina += [rect(px - 9, py - 11, 18, 22, "#2f7d4f", "#174428", 1, 2), circ(px, py, 5, "#c9ced4"),
                txt(px + (13 if a == "start" else -13), py + 28, n, 10, a, "#ffffff", "bold")]
    # MOSFET module
    mx, my = 760, 150
    mos = [rect(mx, my, 150, 128, "#1f5fa8", "#123a68", 1.5, 6, "filter='url(#sh)'"), rect(mx + 48, my + 26, 24, 34, "#17191c", rx=2),
           rect(mx + 80, my + 26, 24, 34, "#17191c", rx=2), txt(mx + 75, my + 80, "MOSFET", 13, "middle", "#ffffff", "bold")]
    mt = {}
    for n, px, py, ax_, tx, ty in (("VIN+", 8, 28, "start", 21, 32), ("VIN–", 8, 58, "start", 21, 62), ("OUT+", 142, 28, "end", -13, 32),
                                   ("OUT–", 142, 58, "end", -13, 62)):
        mt[n] = (mx + px, my + py)
        mos += [rect(mx + px - 9, my + py - 12, 18, 24, "#2f7d4f", "#174428", 1, 2), circ(mx + px, my + py, 5, "#c9ced4")]
        mos.append(txt(mx + (px + 13 if ax_ == "start" else px - 13), my + py + 3, n, 9, ax_, "#ffffff", "bold"))
    for n, px in (("TRIG", 54), ("GND", 98)):
        mt[n] = (mx + px, my + 120)
        mos += [circ(mx + px, my + 120, 5, "#d9b44a", "#7a6320"), txt(mx + px, my + 110, n, 10, "middle", "#ffffff", "bold")]
    pu, pp, pn, pin, pout = pump(1130, 210)
    es, pins, us = esp32(70, 430, ["3V3", "GPIO 22", "GPIO 21", "GPIO 19", "GPIO 16", "GPIO 34", "GND"])
    bb = Breadboard(420, 460)
    tb, front, tops, sp = tub(1160, 690, 340)
    (ax, ay), (bx, by) = tops
    ca, ea = clip(ax, ay, RED, -1)
    cb, eb = clip(bx, by + 26, BLACK, 1)
    b += [hose([pout, (1221, 90), (1480, 70), (1560, 170)]), tb, hose([pin, (1040, 253), (1080, 560), (sp[0], sp[1] + 14)]), front,
          sup, fu, "".join(ina), "".join(mos), pu, es, bb.draw(), probe_circuit(bb)]
    # power
    b += [wire([pos, f1], RED, 7), wire([f2, (450, f2[1]), (450, iin[1]), iin], RED, 7), wire([iout, (680, iout[1]), (680, mt["VIN+"][1]), mt["VIN+"]], RED, 7),
          wire([neg, (neg[0], 324), (716, 324), (716, mt["VIN–"][1]), mt["VIN–"]], BLACK, 7),
          wire([mt["OUT+"], (1010, mt["OUT+"][1]), (1010, 130), (1420, 130), (1420, pp[1]), pp], RED, 7),
          wire([mt["OUT–"], (980, mt["OUT–"][1]), (980, 344), (1420, 344), (1420, pn[1]), pn], BLACK, 7)]
    # flyback diode across the pump's two tabs
    dx = 1400
    b += [path("M%g,%g V%g" % (dx, pp[1], pn[1]), "#8a9097", 3), rect(dx - 7, pp[1] + 6, 14, 21, "#17191c", rx=2), rect(dx - 7, pp[1] + 8, 14, 4, "#e6e6e6")]
    # logic
    j3, a9, bg = bb.at("j3"), bb.at("a9"), bb.at("-b2")
    j29, i29 = bb.at("j29"), bb.at("i29")
    rows = {"3V3": (RED, "VCC", 250, 352), "GPIO 22": (WHITE, "SCL", 268, 390), "GPIO 21": (BLUE, "SDA", 286, 408)}
    for p, (c, n, vx, vy) in rows.items():
        b.append(wire([pins[p], (vx, pins[p][1]), (vx, vy), (ip[n][0], vy), ip[n]], c, 4))
    tg = bb.at("-t8")
    b += [wire([ip["GND"], (ip["GND"][0], 371), (tg[0], 371), tg], BLACK, 4), bb.plug("-t8", BLACK),
          wire([pins["GPIO 19"], (304, pins["GPIO 19"][1]), (304, 426), (j29[0], 426), j29], ORANGE), bb.plug("j29", ORANGE),
          wire([i29, (1040, i29[1]), (1040, 380), (mt["TRIG"][0], 380), mt["TRIG"]], ORANGE), bb.plug("i29", ORANGE),
          wire([mt["GND"], (mt["GND"][0], 362), (944, 362), (944, bb.at("-t28")[1] - 30), (bb.at("-t28")[0], bb.at("-t28")[1] - 30), bb.at("-t28")], BLACK, 4), bb.plug("-t28", BLACK),
          bb.resistor("f29", "b29", "10k", "R6", bb.at("d28")[0] + 38, bb.at("e29")[1] - 18),
          wire([bb.at("a29"), bb.at("-b29")], BLACK, 4), bb.plug("a29", BLACK), bb.plug("-b29", BLACK),
          wire([bb.at("-t30"), (1006, bb.at("-t30")[1]), (1006, bb.at("-b30")[1]), bb.at("-b30")], BLACK, 4), bb.plug("-t30", BLACK), bb.plug("-b30", BLACK),
          wire([pins["GPIO 16"], (340, pins["GPIO 16"][1]), (340, 442), (j3[0], 442), j3], YELLOW), bb.plug("j3", YELLOW),
          wire([pins["GPIO 34"], (322, pins["GPIO 34"][1]), (322, 836), (a9[0], 836), a9], GREEN), bb.plug("a9", GREEN),
          wire([pins["GND"], (300, pins["GND"][1]), (300, 860), (bg[0], 860), bg], BLACK), bb.plug("-b2", BLACK)]
    j18, a18 = bb.at("j18"), bb.at("a18")
    b += [ca, cb, wire([j18, (j18[0], 444), (1070, 444), (1070, ea[1]), ea], RED), bb.plug("j18", RED),
          wire([a18, (a18[0], 900), (1540, 900), (1540, eb[1]), eb], BLACK), bb.plug("a18", BLACK),
          path("M%g,%g V%g M%g,%g V%g" % (ax, ay - 6, ay - 44, bx, by, ay - 44), "#8a9097", 2.5),
          resistor(ax - 24, ay - 44, bx + 24, ay - 44, "470k"), txt(bx + 34, ay - 40, "R5 470 kΩ", 13, weight="bold"),
          wire([us, (us[0], us[1] + 30), (30, us[1] + 30)], "#3b3f46", 7), txt(34, us[1] + 62, "USB to laptop", 13, fill=MUTE)]
    b += [label(480, 134, 1, "Current sensor", "", 14), label(740, 134, 2, "MOSFET module", "", 14),
          label(1190, 366, 3, "Diode across the pump, stripe to +", "", 14),
          label(1180, 884, 4, "Sponge and rods in the tub", "", 14),
          label(560, 934, 5, "– rails joined: one shared ground for ESP32, sensor and 12 V", "", 14),
          txt(1500, 200, "to bucket", 13, "end", MUTE)]
    save("bench-3-both.svg", 1600, 960, b)


if __name__ == "__main__":
    picture_pump()
    picture_probe()
    picture_both()
