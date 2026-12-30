#!/usr/bin/env python3
"""A minute of synthetic NMEA 2000 traffic, as a candump log.

The plugin test rig (scripts/plugin_rig.py) plays this onto its own can0. It is
a made-up boat sailing a small circle in Puget Sound, so it carries nobody's
track. It holds own-ship data only: no AIS targets, no GNSS clock.

    python3 scripts/plugin_rig_sample.py > boat.log
"""
import math
import struct

SECONDS = 60  # every value below repeats on this period, so a loop has no seam
LAT, LON = 47.66, -122.44


def can_id(pgn, source, priority=3):
    return f"{priority << 26 | pgn << 8 | source:08X}"


def frames_at(t):
    """Yield (pgn, source, 8 bytes) for the instant `t` seconds into the loop."""
    turn = 2 * math.pi * t / SECONDS
    wave = math.sin(turn)
    sid = int(t) % 250
    u16 = lambda value: int(value) & 0xFFFF  # noqa: E731
    heading = turn % (2 * math.pi)
    lat = LAT + 0.0003 * math.sin(turn)
    lon = LON - 0.00045 * math.cos(turn)
    yield 129025, 1, struct.pack("<ii", round(lat * 1e7), round(lon * 1e7))
    yield 129026, 1, struct.pack("<BBHHH", sid, 0xFC, u16(heading * 1e4), u16(320 + 20 * wave), 0xFFFF)
    yield 127250, 2, struct.pack("<BHhhB", sid, u16(heading * 1e4), 0x7FFF, 0x7FFF, 0xFD)
    yield 127245, 2, struct.pack("<BBhhH", 0, 0xF8, 0x7FFF, round(500 * wave), 0xFFFF)
    yield 130306, 3, struct.pack("<BHHBH", sid, u16(720 + 80 * wave), u16((0.8 + 0.1 * wave) * 1e4), 0xFA, 0xFFFF)
    if t % 1 == 0:
        yield 128259, 4, struct.pack("<BHHBH", sid, u16(310 + 20 * wave), 0xFFFF, 0, 0xFFFF)
        yield 128267, 4, struct.pack("<BIhB", sid, round(2500 + 300 * wave), 0, 0xFF)
        yield 130312, 4, struct.pack("<BBBHHB", sid, 0, 0, 28315, 0xFFFF, 0xFF)  # sea, 10.0 C
        yield 130312, 5, struct.pack("<BBBHHB", sid, 1, 1, 28815, 0xFFFF, 0xFF)  # outside, 15.0 C
        yield 130314, 5, struct.pack("<BBBIB", sid, 0, 0, 1013250, 0xFF)
        yield 127508, 6, struct.pack("<BhhHB", 0, 1280, -52, 0xFFFF, sid)


def log_lines(rate=4):
    """candump -l format, spread out so no two frames share a timestamp."""
    for step in range(SECONDS * rate):
        t = step / rate
        for n, (pgn, source, data) in enumerate(frames_at(t)):
            yield f"({t + n * 0.005:.6f}) can0 {can_id(pgn, source)}#{data.hex().upper()}"


if __name__ == "__main__":
    print("\n".join(log_lines()))
