# -*- coding: utf-8 -*-
"""Generates the start-battery sensing diagrams (SVG). Run from the repo root.

Three sheets: the five-wire HALMET install, the shunt added to it, and the
INA228 hookup close up. The design is research/start-battery/install.md.
"""
import os

RED, BLK, BLU, GRN, ORA = "#c62828", "#212121", "#1565c0", "#2e7d32", "#e07000"
INK, MUTE, PALE = "#1a1a1a", "#5f6368", "#b8bcc2"
FONT = "font-family='DejaVu Sans, Helvetica, Arial, sans-serif'"
OUT = "diagrams/electrical"


# Drawing helpers follow battery-fans-diagram.py; that script writes its sheet on import.
def esc(s):
    """Escape &, < and > for SVG text content."""
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def txt(x, y, s, size=13, anchor="start", fill=INK, weight="normal"):
    """SVG text element at (x, y)."""
    return ("<text x='%g' y='%g' %s font-size='%g' font-weight='%s' text-anchor='%s' fill='%s'>%s</text>"
            % (x, y, FONT, size, weight, anchor, fill, esc(s)))


def poly(pts, color, w=2.6, dash=None):
    """Open polyline through `pts`."""
    d = " stroke-dasharray='%s'" % dash if dash else ""
    return ("<polyline points='%s' fill='none' stroke='%s' stroke-width='%g' "
            "stroke-linecap='round' stroke-linejoin='round'%s/>"
            % (" ".join("%g,%g" % p for p in pts), color, w, d))


def box(x, y, w, h, fill="#ffffff", stroke=INK, sw=2, rx=5, dash=None):
    """Rounded rectangle."""
    d = " stroke-dasharray='%s'" % dash if dash else ""
    return ("<rect x='%g' y='%g' width='%g' height='%g' rx='%g' fill='%s' stroke='%s' stroke-width='%g'%s/>"
            % (x, y, w, h, rx, fill, stroke, sw, d))


def dot(x, y, color=INK):
    """Filled junction dot."""
    return "<circle cx='%g' cy='%g' r='4.5' fill='%s'/>" % (x, y, color)


def pin(x, y, color=INK):
    """Open terminal circle."""
    return "<circle cx='%g' cy='%g' r='5' fill='#ffffff' stroke='%s' stroke-width='2'/>" % (x, y, color)


def part(x, y, w, h, title, sub="", **kw):
    """Box with a centred bold title and an optional second line."""
    cy = y + h / 2 + (-3 if sub else 5)
    s = box(x, y, w, h, **kw) + txt(x + w / 2, cy, title, 13, "middle", weight="bold")
    return s + (txt(x + w / 2, cy + 17, sub, 11, "middle", MUTE) if sub else "")


def fuse(x, y, label, color=RED):
    """Fuse centred on (x, y)."""
    return box(x - 25, y - 12, 50, 24, stroke=color, rx=3) + txt(x, y + 4.5, label, 12, "middle", color, "bold")


def badge(x, y, n, color):
    """Wire number in a filled circle."""
    return ("<circle cx='%g' cy='%g' r='11' fill='%s' stroke='#ffffff' stroke-width='2'/>" % (x, y, color)
            + txt(x, y + 4.5, str(n), 12.5, "middle", "#ffffff", "bold"))


def sheet(name, w, h, title, sub, body):
    """Write one SVG sheet."""
    s = ("<?xml version='1.0' encoding='UTF-8'?>\n<svg xmlns='http://www.w3.org/2000/svg' width='%d' height='%d' "
         "viewBox='0 0 %d %d'>" % (w, h, w, h) + box(0, 0, w, h, stroke="#ffffff", sw=0, rx=0)
         + txt(30, 40, title, 21, weight="bold") + txt(30, 63, sub, 13.5, fill=MUTE) + "\n".join(body) + "</svg>\n")
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(s)


def install(shunt_stage):
    """The boat wiring: stage 1 in full colour, or stage 1 greyed with the shunt's wires added."""
    def c(color):
        """A stage 1 colour, greyed on the stage 2 sheet."""
        return PALE if shunt_stage else color

    heavy = 7
    s = [box(900, 105, 270, 395, fill="#f1f3f4", stroke="#9aa0a6"),
         txt(1035, 130, "Engine block", 13, "middle", MUTE, "bold"),
         # existing heavy cables
         poly([(190, 190), (860, 190), (930, 190)], RED, heavy), poly([(840, 190), (840, 265), (930, 265)], RED, heavy),
         poly([(190, 310), (900, 310)], BLK, heavy), dot(840, 190, RED),
         part(40, 150, 150, 200, "Start battery", "AGM"),
         txt(178, 196, "+", 20, "end", RED, "bold"), txt(178, 316, "–", 20, "end", BLK, "bold"),
         pin(190, 190, RED), pin(190, 310, BLK),
         part(262, 168, 90, 44, "Main fuse", stroke=RED),
         part(380, 162, 130, 56, "Shunt", "existing", fill="#f3dfb0", stroke="#8d6e2f"),
         part(930, 162, 210, 52, "Starter"), part(930, 240, 210, 52, "Alternator"),
         part(930, 414, 210, 52, "Oil-pressure switch"), pin(900, 310, BLK),
         # 1, 2: supply
         poly([(190, 620), (420, 620)], c(RED)), poly([(190, 660), (420, 660)], c(BLK)),
         part(40, 595, 150, 90, "House 12 V"),
         txt(180, 625, "+", 15, "end", RED, "bold"), txt(180, 665, "–", 15, "end", BLK, "bold"),
         fuse(270, 620, "1 A", c(RED)),
         # 3: input ground
         poly([(600, 540), (600, 360), (900, 360)], c(GRN)), pin(900, 360, c(GRN)),
         # 4: start battery volts
         poly([(226, 190), (226, 570), (420, 570)], c(ORA)), fuse(226, 240, "1 A", c(ORA)), dot(226, 190, c(ORA)),
         # 5: oil switch, teed off the lamp wire
         poly([(690, 540), (690, 440), (930, 440)], c(BLU)), dot(800, 440, c(BLU)),
         poly([(800, 440), (800, 545)], MUTE, 2, "5 4"),
         part(765, 545, 120, 46, "Panel lamp", "existing", stroke=MUTE),
         # HALMET
         box(420, 540, 320, 160, fill="#e8f0fe", stroke=BLU, sw=2.4),
         txt(615, 640, "HALMET", 17, "middle", BLU, "bold"), txt(615, 660, "WiFi to Signal K", 12, "middle", MUTE),
         txt(432, 574.5, "A1", 12), txt(432, 624.5, "12 V +", 12), txt(432, 664.5, "12 V –", 12),
         txt(600, 563, "A/D ground", 12, "middle"), txt(690, 563, "D2", 12, "middle")]
    s += [pin(x, y) for x, y in ((420, 570), (420, 620), (420, 660), (600, 540), (690, 540))]
    if not shunt_stage:
        s += [badge(345, 620, 1, RED), badge(345, 660, 2, BLK), badge(700, 360, 3, GRN), badge(320, 570, 4, ORA),
              badge(745, 440, 5, BLU),
              txt(770, 640, "Unused inputs", 12, weight="bold"),
              txt(770, 659, "D3: jumper to its ground, or it reads “coolant hot”.", 12, fill=MUTE),
              txt(770, 677, "Flame: keep the in-case sensor plugged in.", 12, fill=MUTE)]
        sheet("start-battery-five-wires.svg", 1200, 730, "Stage 1: the HALMET on five wires",
              "Thick lines are the cables already aboard. The numbered wires are new. Fuses go at the battery end.", s)
        return
    s += [poly([(400, 218), (400, 370)], ORA, 3), poly([(490, 218), (490, 370)], ORA, 3),
          fuse(400, 252, "0.5 A", ORA), fuse(490, 252, "0.5 A", ORA),
          box(350, 370, 190, 90, fill="#e8f5e9", stroke=GRN, sw=2.4),
          txt(445, 405, "INA228 board", 14, "middle", weight="bold"),
          txt(445, 424, "in a small box beside", 11, "middle", MUTE), txt(445, 439, "the HALMET's", 11, "middle", MUTE),
          poly([(470, 460), (470, 540)], BLU, 6), pin(470, 540, BLU), txt(470, 563, "I2C", 12, "middle"),
          txt(482, 492, "3.3 V, ground,", 11.5, fill=BLU), txt(482, 507, "SDA, SCL", 11.5, fill=BLU),
          badge(400, 340, 6, ORA), badge(490, 340, 7, ORA), badge(470, 520, 8, BLU),
          txt(770, 640, "Read the shunt's stamp before the first start.", 12, weight="bold"),
          txt(770, 659, "Until then 500 A / 50 mV is a guess, and only", 12, fill=MUTE),
          txt(770, 677, "the scale is wrong, not the wiring.", 12, fill=MUTE)]
    sheet("start-battery-shunt.svg", 1200, 730, "Stage 2: add the shunt that is already aboard",
          "Grey is stage 1, unchanged. Two sense wires, 6 and 7, run as a twisted pair, each fused at the shunt.", s)


def hookup():
    """INA228 board, terminal by terminal."""
    s = [poly([(40, 150), (930, 150)], RED, 9),
         txt(40, 128, "to the main fuse and battery +", 12.5, fill=MUTE),
         txt(930, 128, "to the starter and alternator", 12.5, "end", MUTE),
         box(330, 115, 280, 70, fill="#f3dfb0", stroke="#8d6e2f", sw=2.4),
         txt(470, 155, "Shunt", 16, "middle", weight="bold"),
         poly([(370, 172), (370, 350)], ORA, 3), poly([(570, 172), (570, 350)], ORA, 3),
         pin(370, 172, ORA), pin(570, 172, ORA), fuse(370, 225, "0.5 A", ORA), fuse(570, 225, "0.5 A", ORA),
         txt(470, 222, "fuses at the", 12, "middle", MUTE), txt(470, 238, "shunt's screws", 12, "middle", MUTE),
         txt(470, 285, "twisted pair,", 12, "middle", MUTE), txt(470, 301, "16 AWG", 12, "middle", MUTE),
         box(290, 350, 360, 250, fill="#e8f5e9", stroke=GRN, sw=2.4),
         txt(470, 505, "Adafruit INA228 board (5832)", 14, "middle", weight="bold"),
         txt(370, 376, "VIN+", 13, "middle", weight="bold"), txt(570, 376, "VIN–", 13, "middle", weight="bold"),
         # onboard shunt, to remove
         box(420, 400, 100, 30, stroke=RED, dash="5 4"), txt(470, 419.5, "15 mΩ", 12, "middle", RED),
         poly([(412, 394), (528, 436)], RED, 2.6), poly([(412, 436), (528, 394)], RED, 2.6),
         txt(470, 454, "A: remove", 12.5, "middle", RED, "bold"),
         # VBUS jumper
         poly([(370, 384), (370, 428), (330, 428), (330, 446)], BLU, 2.4), txt(330, 463, "VBUS", 13, "middle", weight="bold"),
         txt(362, 415, "B", 12.5, "end", BLU, "bold")]
    rows = (("VIN", "2", "3.3 V", RED), ("GND", "1", "ground", BLK), ("SCL", "3", "clock", BLU), ("SDA", "4", "data", GRN))
    s.append(box(830, 350, 230, 250, fill="#e8f0fe", stroke=BLU, sw=2.4))
    s.append(txt(955, 380, "HALMET I2C socket", 14, "middle", BLU, "bold"))
    s.append(txt(955, 398, "J702, through its I2C tee", 11.5, "middle", MUTE))
    for i, (name, num, what, color) in enumerate(rows):
        y = 430 + i * 42
        s += [poly([(650, y), (830, y)], color, 2.6), pin(650, y, color), pin(830, y, color),
              txt(638, y + 4.5, name, 12.5, "end", weight="bold"), txt(740, y - 7, what, 12, "middle", MUTE),
              txt(846, y + 4.5, "pin " + num, 12.5)]
    s += [txt(40, 645, "A", 13, fill=RED, weight="bold"),
          txt(60, 645, "The board's own 15 mΩ resistor comes off. Left on, it sits across the shunt and pulls cranking current "
              "through the thin wires.", 12.5),
          txt(40, 667, "B", 13, fill=BLU, weight="bold"),
          txt(60, 667, "VBUS joins VIN+ through a solder jumper on the back, so one wire also reads battery volts. "
              "Check with a meter that it is closed.", 12.5),
          txt(40, 689, "No wire runs from this board to the battery's negative post or the engine block. "
              "Its only ground is the HALMET's.", 12.5, weight="bold")]
    sheet("start-battery-ina228.svg", 1100, 715, "The INA228 hookup, close up",
          "Six connections: two from the shunt, four to the HALMET.", s)


install(False)
install(True)
hookup()
