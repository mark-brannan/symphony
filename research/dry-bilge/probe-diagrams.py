# -*- coding: utf-8 -*-
"""Generates the dry-bilge probe drawings (SVG): cutaway, build steps, install, wiring.

Run from anywhere: python3 research/dry-bilge/probe-diagrams.py
Probe geometry is millimetres from the bottom end of the PEX, up positive.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
INK, MUTE = "#202124", "#5f6368"
PIPE, EPOXY, METAL = "#dfe9f7", "#f6d58a", "#8d99a6"
CRIMP, WATER, HULL, WOOD = "#d08a5b", "#9cc9ea", "#d8c9a8", "#c69c6d"
WIRE_A, WIRE_B = "#c62828", "#212121"
FONT = "font-family='DejaVu Sans, Helvetica, Arial, sans-serif'"

OD_R, BORE_R = 7.95, 6.05          # 1/2 in PEX: 0.625 in outside, about 0.476 in inside
ROD_X, ROD_R = 3.5, 0.8            # 1/16 in rod, 7 mm apart
TIP, BARE = -30, 6
CRIMP_A, CRIMP_B = (14, 29), (33, 48)
JACKET, HOLE_LO, HOLE_HI = 64, 8, 75


def rect(x, y, w, h, fill, stroke=INK, sw=1.5, rx=0, extra=""):
    return ("<rect x='%.1f' y='%.1f' width='%.1f' height='%.1f' fill='%s' stroke='%s' "
            "stroke-width='%g' rx='%g' %s/>" % (x, y, w, h, fill, stroke, sw, rx, extra))


def line(pts, color=INK, w=2, dash=""):
    return ("<polyline points='%s' fill='none' stroke='%s' stroke-width='%g' "
            "stroke-linejoin='round' %s/>"
            % (" ".join("%.1f,%.1f" % p for p in pts), color, w,
               "stroke-dasharray='%s'" % dash if dash else ""))


def txt(x, y, s, size=14, anchor="start", fill=INK, weight="normal"):
    out = []
    for i, part in enumerate(s.split("\n")):
        part = part.replace("&", "&amp;").replace("<", "&lt;")
        out.append("<text x='%.1f' y='%.1f' font-size='%g' text-anchor='%s' fill='%s' "
                   "font-weight='%s' %s>%s</text>"
                   % (x, y + i * size * 1.3, size, anchor, fill, weight, FONT, part))
    return "".join(out)


def dot(x, y, r=4, color=INK):
    return "<circle cx='%.1f' cy='%.1f' r='%g' fill='%s'/>" % (x, y, r, color)


def save(name, w, h, body):
    with open(os.path.join(HERE, name), "w") as f:
        f.write("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 %d %d' width='%d' "
                "height='%d'><rect width='100%%' height='100%%' fill='#ffffff'/>%s</svg>\n"
                % (w, h, w, h, "".join(body)))


def guts(cx, y0, s, top=100, coat=True, rods=True):
    """Rods, crimps, resistor and cable, without the pipe."""
    def r(x0, z1, x1, z0, fill, **k):
        return rect(cx + x0 * s, y0 - z1 * s, (x1 - x0) * s, (z1 - z0) * s, fill, **k)
    o = [r(-3.4, top, 3.4, JACKET, "#4a4d52")]
    for a, (lo, hi), wire in ((-1, CRIMP_A, WIRE_A), (1, CRIMP_B, WIRE_B)):
        x = a * ROD_X
        o.append(line([(cx + x * s, y0 - hi * s), (cx + x * s, y0 - (JACKET - 5) * s),
                       (cx + a * 1.6 * s, y0 - JACKET * s)], wire, 1.9 * s))
        o.append(r(x - ROD_R, lo + 7, x + ROD_R, TIP, METAL, sw=1))
        if coat:
            o.append(r(x - ROD_R - .7, 0, x + ROD_R + .7, TIP + BARE, EPOXY, sw=1))
        o.append(r(x - 2, hi, x + 2, lo, CRIMP, sw=1))
    o.append(line([(cx - 2.0 * s, y0 - CRIMP_A[1] * s), (cx - .9 * s, y0 - 34 * s),
                   (cx - .9 * s, y0 - 58.5 * s), (cx, y0 - 58.5 * s), (cx, y0 - 57 * s)], INK, 1.5))
    o.append(line([(cx, y0 - 50 * s), (cx, y0 - 49 * s), (cx + 2.2 * s, y0 - 49 * s),
                   (cx + 2.2 * s, y0 - 48 * s)], INK, 1.5))
    o.append(r(-1.1, 57.5, 1.1, 50.5, "#e8c9a0", rx=.8 * s, sw=1.2))
    return "".join(o)


def probe(cx, y0, s, top=100, epoxy=True, coat=True, inside=True, holes=True):
    """Cutaway probe; (cx, y0) is the centre of the PEX's bottom end, s is px per mm."""
    def r(x0, z1, x1, z0, fill, **k):
        return rect(cx + x0 * s, y0 - z1 * s, (x1 - x0) * s, (z1 - z0) * s, fill, **k)
    o = [r(-BORE_R, top, BORE_R, 0, "#ffffff", stroke="none")]
    if epoxy:
        o.append(r(-BORE_R, HOLE_HI + 1, BORE_R, 0, EPOXY, stroke="none"))
    for a, b in ((-OD_R, -BORE_R), (BORE_R, OD_R)):
        o.append(r(a, top, b, 0, PIPE))
        if holes:
            for z in (HOLE_LO, HOLE_HI - 3):
                o.append(r(a, z + 2, b, z - 2, EPOXY if epoxy else "#ffffff", sw=1))
    if inside:
        o.append(guts(cx, y0, s, top, coat))
    return "".join(o)


def cutaway():
    s, cx, y0 = 6.4, 250, 740
    b = [txt(30, 38, "Bilge probe, cut in half", 22, weight="bold"),
         txt(30, 62, "Leftover 1/2 in PEX, two short rods, one cable. Everything electrical is buried in epoxy.",
             14, fill=MUTE), probe(cx, y0, s, 100)]

    def call(x, z, ty, title, sub):
        px, py = cx + x * s, y0 - z * s
        return (dot(px, py) + line([(px, py), (430, ty - 5), (445, ty - 5)], MUTE, 1.2)
                + txt(452, ty, title, 15, weight="bold") + txt(452, ty + 19, sub, 13, fill=MUTE))
    b += [call(7, 94, 120, "1/2 in PEX", "the mould and the handle; cut it long enough to stay above water"),
          call(1, 85, 180, "2-wire cable, one unbroken run", "18 AWG tinned, jacketed; the jacket's end sits inside the epoxy"),
          call(7, 72, 240, "Upper holes, 3/16 in", "epoxy oozes out here when it is full"),
          call(0, 54, 300, "470 kΩ resistor, joining the two wires", "lets the ESP32 tell \"dry\" from \"cable broken\""),
          call(4, 40, 360, "Butt connector B, crimped", "wire and resistor leg in the top, rod in the bottom"),
          call(-3, 22, 420, "Butt connector A, crimped", "set lower than B, so the two can never touch"),
          call(5, 14, 480, "Epoxy fill, 75 mm", "about 10 mL"),
          call(7, 8, 540, "Lower holes, 3/16 in", "inject here; the hardened plugs lock the epoxy in"),
          call(4.3, -10, 720, "Thin coat of epoxy", "on both rods, down to the tips"),
          call(4, -27, 800, "Bare tips, 6 mm", "1/16 in titanium rod: the only metal in the bilge")]
    yb = y0 - TIP * s
    for a in (-1, 1):
        b.append(line([(cx + a * ROD_X * s, yb + 8), (cx + a * ROD_X * s, yb + 20)], INK, 1.2))
    b += [line([(cx - ROD_X * s, yb + 14), (cx + ROD_X * s, yb + 14)], INK, 1.2),
          txt(cx, yb + 37, "7 mm", 13, "middle")]
    xl = cx - 12 * s
    for lo, hi, n in ((0, TIP, "30 mm"), (HOLE_HI, 0, "75 mm")):
        ya, yc = y0 - lo * s, y0 - hi * s
        b += [line([(xl, ya), (xl, yc)], INK, 1.2), line([(xl - 6, ya), (xl + 6, ya)], INK, 1.2),
              line([(xl - 6, yc), (xl + 6, yc)], INK, 1.2), txt(xl - 10, (ya + yc) / 2 + 5, n, 13, "end")]
    save("probe-cutaway.svg", 960, 990, b)


def block(cx, y0, s, front=False):
    """Drilled scrap of wood that holds the rods; its top is the PEX's bottom end."""
    o = [rect(cx - 24 * s, y0, 48 * s, 36 * s, WOOD)]
    for a in (-1, 1):
        o.append(rect(cx + a * ROD_X * s - 1.1 * s, y0, 2.2 * s, -TIP * s, "#ffffff", sw=1))
    o.append(rect(cx - 24 * s, y0 - .8 * s, 48 * s, .8 * s, "#7fb2e5", sw=.8))
    return "".join(o)


def steps():
    W, H, s = 400, 460, 2.5
    b = [txt(24, 36, "Building the probe, in six steps", 22, weight="bold")]
    info = [("1  Drill the PEX", "Four 3/16 in holes: two 8 mm up, two 72 mm up.\nThrough both walls. Roughen inside the end."),
            ("2  Crimp", "Rod in the bottom; wire and resistor leg in the\ntop. Tug hard. Meter reads about 470 kΩ."),
            ("3  Drill a scrap block", "Two 5/64 in holes, 7 mm apart, 30 mm deep.\nPacking tape on top. Stand the rods in it."),
            ("4  Slide the PEX down", "Over the cable, onto the block.\nSeal round the foot with modelling clay."),
            ("5  Inject the epoxy", "Into a lower hole until it oozes from the upper\nones. Tape the holes as you go. Let it harden."),
            ("6  Coat the rods", "Lift off. Turn it over. Tape the last 6 mm.\nBrush epoxy on the rods. Peel the tape.")]
    for i, (t, sub) in enumerate(info):
        x, y = 16 + (i % 3) * (W + 8), 56 + (i // 3) * (H + 8)
        cx, y0 = x + W / 2, y + 295
        b += [rect(x, y, W, H, "#ffffff", "#c4c7cc", 1.5, 8), txt(x + 18, y + 32, t, 17, weight="bold"),
              txt(x + 18, y + H - 38, sub, 14)]
        if i == 0:
            b.append(rect(cx - OD_R * s, y0 - 92 * s, 2 * OD_R * s, 92 * s, PIPE))
            for z in (HOLE_LO, HOLE_HI - 3):
                yy = y0 - z * s
                b += ["<circle cx='%g' cy='%g' r='%g' fill='#ffffff' stroke='%s' stroke-width='1.5'/>"
                      % (cx, yy, 2.4 * s, INK), line([(cx + 24, yy), (cx + 60, yy)], INK, 1.2),
                      txt(cx + 66, yy + 5, "%d mm" % z, 14)]
            b += [line([(cx + 24, y0), (cx + 60, y0)], INK, 1.2), txt(cx + 66, y0 + 5, "end", 14)]
        elif i == 1:
            b += [guts(cx, y0, s, 92, coat=False), txt(cx + 30, y0 - 38 * s, "B", 15, weight="bold"),
                  txt(cx - 30, y0 - 19 * s, "A", 15, "end", weight="bold"),
                  txt(cx + 30, y0 - 53 * s, "470 kΩ", 13), txt(cx + 30, y0 + 14 * s, "rods end level", 13, fill=MUTE)]
        elif i == 2:
            b += [block(cx, y0, s), guts(cx, y0, s, 88, coat=False),
                  txt(cx + 66, y0 + 16 * s, "wood", 13, fill=INK), txt(cx + 66, y0 - 8, "tape", 13, fill=MUTE)]
        elif i in (3, 4):
            b += [block(cx, y0, s), probe(cx, y0, s, 90, epoxy=i == 4, coat=False)]
            for a in (-1, 1):
                b.append("<path d='M%g,%g q%g,-14 %g,0 Z' fill='#8bbf7f' stroke='%s' stroke-width='1'/>"
                         % (cx + a * OD_R * s, y0 - .8 * s, a * 6, a * 22, INK))
            b.append(txt(cx + 46, y0 - 12, "clay", 13, fill=MUTE) if i == 3 else "")
            if i == 4:
                yy = y0 - HOLE_LO * s
                b += [rect(cx - 150, yy - 13, 84, 26, "#fff3cf", rx=3), rect(cx - 172, yy - 4, 22, 8, "#c4c7cc"),
                      line([(cx - 66, yy), (cx - OD_R * s, yy)], INK, 4), txt(cx - 108, yy - 22, "syringe", 13, "middle"),
                      txt(cx + 32, y0 - 72 * s + 5, "full when it oozes here", 13)]
        else:
            yy = y0 - 60
            b.append("<g transform='rotate(180 %g %g)'>%s</g>" % (cx, yy - 60, probe(cx, yy - 60, s, 88)))
            for a in (-1, 1):
                b.append(rect(cx + a * ROD_X * s - 5, yy - 60 + TIP * s, 10, BARE * s, "#7fb2e5"))
            b.append(txt(cx + 26, yy - 60 + TIP * s + 12, "tape", 13, fill=MUTE))
            b.append(txt(cx + 26, yy - 60 - 12 * s, "epoxy coat", 13, fill=MUTE))
    save("probe-build-steps.svg", 3 * (W + 8) + 24, 2 * (H + 8) + 64, b)


def install():
    b = [txt(30, 38, "Where the probe sits", 22, weight="bold"),
         txt(30, 62, "At the lowest point of the bilge, beside the sponge. Not to scale; the boat's shape here is a guess.",
             14, fill=MUTE)]
    b += ["<path d='M60,300 L430,640 Q470,668 510,640 L880,300 L880,345 L525,672 Q470,708 415,672 L60,345 Z' "
          "fill='%s' stroke='%s' stroke-width='2'/>" % (HULL, INK),
          "<path d='M398,611 L430,640 Q470,668 510,640 L542,611 Z' fill='%s' opacity='.75'/>" % WATER]
    b += [rect(120, 170, 700, 26, WOOD), txt(135, 188, "floorboard", 13)]
    s, cx, y0 = 2.2, 452, 576
    b += [line([(cx, y0 - 150 * s), (cx, 225), (330, 225), (300, 268), (200, 268), (150, 222), (60, 222)], "#4a4d52", 7),
          probe(cx, y0, s, 145), txt(62, 252, "cable to the\nmidship board", 13)]
    b += [rect(cx - 125, 395, 106, 50, WOOD), txt(cx - 84, 366, "something fixed:", 13, "middle"),
          txt(cx - 84, 384, "a floor or stringer", 13, "middle")]
    for yy in (406, 432):
        b.append(line([(cx - 115, yy), (cx + 21, yy)], INK, 5))
    b += [line([(523, 612), (560, 470), (700, 380), (820, 380)], "#7a7a7a", 9),
          rect(500, 606, 46, 34, "#f2e27a", rx=6), txt(620, 362, "to the dry-bilge pump", 13)]

    def call(px, py, tx, ty, t, sub):
        return (dot(px, py) + line([(px, py), (tx - 6, ty - 5)], MUTE, 1.2) + txt(tx, ty, t, 15, weight="bold")
                + txt(tx, ty + 19, sub, 13, fill=MUTE))
    b += [call(cx + 18, 419, 560, 290, "Two cable ties", "snip, slide the PEX to set the height, re-tie"),
          call(540, 622, 640, 600, "Sponge pickup", "50 to 100 mm from the probe, never touching it"),
          call(cx + 8, 641, 560, 742, "Tips 3 to 4 mm above the hull", "two stacked US quarters are the gauge"),
          call(cx, 250, 560, 235, "PEX ends above any normal water", "open at the top")]
    save("probe-install.svg", 960, 790, b)


def wiring():
    b = [txt(30, 38, "Probe to the midship ESP32", 22, weight="bold"),
         txt(30, 62, "Four resistors and one capacitor at the board; one resistor down in the probe.", 14, fill=MUTE)]

    def res(x, y, name, val):
        return rect(x - 34, y - 11, 68, 22, "#ffffff", sw=2) + txt(x, y - 18, name + "  " + val, 13, "middle", weight="bold")
    b += [rect(20, 90, 610, 370, "#fafbfc", "#9aa0a6", 1.5, 8, "stroke-dasharray='7 5'"),
          txt(34, 482, "on the midship board", 13, fill=MUTE),
          rect(40, 110, 130, 330, "#e8f0fe", sw=2, rx=6), txt(105, 138, "ESP32", 17, "middle", weight="bold")]
    ya, ys, yb, yg = 190, 270, 350, 420
    for y, p in ((ya, "GPIO 16"), (ys, "GPIO 34"), (yb, "GPIO 17"), (yg, "GND")):
        b.append(txt(160, y + 5, p, 14, "end"))
    xn = 380
    blue = "#1a56c4"
    b += [line([(170, ya), (xn, ya)], blue, 2.5), line([(170, ys), (xn, ys)], blue, 2.5),
          line([(xn, ya), (xn, ys)], blue, 2.5), line([(xn, ya), (600, ya)], WIRE_A, 2.5),
          line([(170, yb), (600, yb)], WIRE_B, 2.5), dot(xn, ya, 5, blue),
          res(265, ya, "R1", "100 kΩ"), res(265, ys, "R4", "10 kΩ"), res(490, ya, "R2", "10 kΩ"),
          res(490, yb, "R3", "10 kΩ")]
    xc = 335
    b += [dot(xc, ys, 5, blue), line([(xc, ys), (xc, 300)], blue, 2.5),
          line([(xc - 15, 300), (xc + 15, 300)], INK, 3), line([(xc - 15, 308), (xc + 15, 308)], INK, 3),
          line([(xc, 308), (xc, 342)], INK, 2.5),
          "<path d='M%g,342 a8,8 0 0 1 0,16' fill='none' stroke='%s' stroke-width='2.5'/>" % (xc, INK),
          line([(xc, 358), (xc, yg), (170, yg)], INK, 2.5), txt(xc + 24, 310, "C1  10 nF", 13, weight="bold")]
    for y, n in ((ya, "A"), (yb, "B")):
        b += [rect(600, y - 14, 28, 28, "#ffffff", sw=2), txt(614, y + 5, n, 14, "middle", weight="bold")]
    b += [txt(614, 128, "screw or lever\nterminals", 13, "middle", MUTE)]
    b += [line([(628, ya), (850, ya), (850, 300)], WIRE_A, 3), line([(628, yb), (790, yb), (790, 300)], WIRE_B, 3),
          txt(690, 176, "2-wire cable", 13, fill=MUTE)]
    b = b[:-3] + [line([(628, ya), (900, ya), (900, 400)], WIRE_A, 3), line([(628, yb), (800, yb), (800, 400)], WIRE_B, 3),
                  txt(700, 176, "2-wire cable", 13, fill=MUTE)]
    b += [rect(770, 235, 160, 165, "#fdf6e3", "#b8860b", 1.5, 8), line([(900, 235), (900, 400)], WIRE_A, 3),
          line([(800, 350), (800, 400)], WIRE_B, 3), line([(770, yb), (800, yb)], WIRE_B, 3),
          line([(800, yb), (800, 290), (816, 290)], WIRE_B, 2), line([(900, 290), (884, 290)], WIRE_A, 2),
          rect(816, 279, 68, 22, "#d9b38c", sw=2), txt(850, 268, "R5  470 kΩ", 13, "middle", weight="bold"),
          dot(900, 290, 5, WIRE_A), dot(800, yb, 5, WIRE_B), txt(850, 330, "in the epoxy", 13, "middle", MUTE)]
    for x in (800, 900):
        b.append(rect(x - 6, 400, 12, 46, METAL))
    b += ["<path d='M745,432 q25,-10 50,0 t50,0 t50,0 t60,0 L955,470 L745,470 Z' fill='%s' opacity='.7'/>" % WATER,
          txt(850, 490, "bilge water joins A to B", 13, "middle")]
    b += [txt(30, 530, "What GPIO 34 reads  (calculated, GPIO 17 high and GPIO 16 low)", 15, weight="bold")]
    x0, sc, y = 60, 250, 575
    zones = [(0, .25, "#f3b8b5", "cable broken"), (.25, 1.1, "#e6e8eb", "dry"),
             (1.1, 1.5, "#f7e3a8", "damp"), (1.5, 3.3, WATER, "wet")]
    for a, c, col, n in zones:
        b += [rect(x0 + a * sc, y, (c - a) * sc, 34, col, "#ffffff", 1)]
        if n != "cable broken":
            b.append(txt(x0 + (a + c) / 2 * sc, y + 22, n, 14, "middle", weight="bold"))
    for v, n in ((0, "0 V\nbroken"), (.56, "0.56 V\nbone dry"), (1.5, "1.5 V\nwet line"), (2.71, "2.7 V\nsalt water")):
        b += [line([(x0 + v * sc, y - 6), (x0 + v * sc, y + 42)], INK, 2), txt(x0 + v * sc, y + 60, n, 13, "middle")]
    save("probe-wiring.svg", 960, 675, b)


if __name__ == "__main__":
    cutaway()
    steps()
    install()
    wiring()
