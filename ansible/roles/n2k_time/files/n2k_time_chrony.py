#!/usr/bin/env python3
"""Feed GPS time from the NMEA 2000 bus into chrony.

Reads navigation.datetime from Signal K's delta stream, keeps only what PGN
126992 (System Time) wrote, and hands each one to chronyd as a sample on its
SOCK refclock (n2k.conf, beside this file).

  n2k-time-chrony           run the bridge; the systemd unit does this
  n2k-time-chrony --check   wait for one sample and print it, then chrony's
                            view of the N2K source; exit 1 if either is missing

Only PGN 126992 is trusted. signalk-path-mapper copies a plugin's
environment.time onto navigation.datetime, and that is this box's own clock:
fed back in, chrony would be steering by itself.

Each sample is stamped with the update's own timestamp, which Signal K sets
when the frame arrives on can0, so the hop from Signal K to here adds no error.
A sample older than MAX_AGE_S is dropped: it is cached, or the clock has been
stepped since it was stamped.

Needs python3-websockets (the role installs it) and root, to write to
chronyd's socket.
"""

import argparse
import json
import math
import shutil
import socket
import struct
import subprocess
import sys
import time
from datetime import datetime, timezone

SIGNALK_URL = ("ws://127.0.0.1:3000/signalk/v1/stream"
               "?subscribe=none&sendCachedValues=false")
SUBSCRIBE = {"context": "vessels.self",
             "subscribe": [{"path": "navigation.datetime", "policy": "instant"}]}
CHRONY_SOCK = "/run/chrony.n2k.sock"
REFID = "N2K"
PGN_SYSTEM_TIME = 126992
MAX_AGE_S = 2.0
# A GPS reporting a date before this is wrong (a week-number rollover, or no
# fix yet); the Pi's clock can be that wrong at boot, the GPS must not be.
EARLIEST_GPS = datetime(2025, 1, 1, tzinfo=timezone.utc).timestamp()
SOCK_MAGIC = 0x534F434B
# chrony's struct sock_sample: timeval (64-bit seconds and microseconds, on
# arm64 and on Debian's 64-bit time_t armhf alike), offset, pulse, leap, pad, magic.
SOCK_SAMPLE = struct.Struct("=qqdiiii")
SUMMARY_EVERY_S = 3600


def parse_iso(text):
    """Seconds since the epoch for an ISO 8601 UTC time, or None."""
    if not isinstance(text, str):
        return None
    try:
        dt = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.timestamp()


def samples_from_delta(delta, now):
    """(local_time, offset, source) for each PGN 126992 time in one delta.

    offset is GPS time minus this host's clock at local_time, the form
    chronyd's SOCK refclock takes.
    """
    found = []
    for update in delta.get("updates") or []:
        source = update.get("source") or {}
        if source.get("type") != "NMEA2000":
            continue
        try:
            if int(source.get("pgn")) != PGN_SYSTEM_TIME:
                continue
        except (TypeError, ValueError):
            continue
        local = parse_iso(update.get("timestamp"))
        if local is None or abs(now - local) > MAX_AGE_S:
            continue
        for value in update.get("values") or []:
            if value.get("path") != "navigation.datetime":
                continue
            gps = parse_iso(value.get("value"))
            if gps is None or gps < EARLIEST_GPS:
                continue
            label = update.get("$source") or f"{source.get('label', '')}.{source.get('src', '')}"
            found.append((local, gps - local, label))
    return found


def pack_sample(local, offset):
    """One datagram for chronyd's SOCK refclock."""
    sec = math.floor(local)
    usec = min(int(round((local - sec) * 1e6)), 999_999)
    return SOCK_SAMPLE.pack(sec, usec, offset, 0, 0, 0, SOCK_MAGIC)


class Chrony:
    """Sends samples to chronyd, reporting a missing socket once, not per sample."""

    def __init__(self, path=CHRONY_SOCK, log=print):
        self.path = path
        self.log = log
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM)
        self.failing = None

    def send(self, local, offset):
        try:
            # sendto by path each time, so a chronyd restart (a new socket) needs nothing here.
            self.sock.sendto(pack_sample(local, offset), self.path)
        except OSError as err:
            if self.failing != err.errno:
                self.log(f"chronyd socket {self.path}: {err.strerror}; "
                         f"is chrony running with n2k.conf?")
                self.failing = err.errno
            return False
        if self.failing is not None:
            self.log(f"chronyd socket {self.path}: reachable again")
            self.failing = None
        return True


def stream(on_delta, url=SIGNALK_URL, tick_s=5.0):
    """Call on_delta(dict) for each delta, and with {} every tick_s of silence.

    Returns when on_delta returns False; raises when the connection drops.
    """
    from websockets.sync.client import connect  # the role installs python3-websockets

    with connect(url, open_timeout=10) as ws:
        ws.send(json.dumps(SUBSCRIBE))
        while True:
            try:
                delta = json.loads(ws.recv(timeout=tick_s))
            except TimeoutError:
                delta = {}
            except ValueError:
                continue
            if on_delta(delta) is False:
                return


def run(log=print):
    chrony = Chrony(log=log)
    sent, last_offset, since = 0, None, time.monotonic()
    first = True

    def on_delta(delta):
        nonlocal sent, last_offset, since, first
        for local, offset, label in samples_from_delta(delta, time.time()):
            if chrony.send(local, offset):
                sent += 1
                last_offset = offset
                if first:
                    log(f"first sample from {label}: GPS minus clock {offset:+.3f} s")
                    first = False
        if time.monotonic() - since >= SUMMARY_EVERY_S:
            log(f"{sent} samples to chrony in the last hour"
                + (f", last offset {last_offset:+.3f} s" if last_offset is not None else
                   "; no PGN 126992 seen: is the GPS on the bus and Signal K on can0?"))
            sent, since = 0, time.monotonic()

    backoff = 5
    while True:
        try:
            log(f"connecting to {SIGNALK_URL}")
            stream(on_delta)
            log("Signal K closed the stream")
            backoff = 5
        except Exception as err:  # Signal K down at boot or restarting
            log(f"Signal K stream: {err!r}; retry in {backoff} s")
        first = True
        time.sleep(backoff)
        backoff = min(backoff * 2, 60)


def chrony_line():
    """chrony's sources line for the N2K refclock, or None."""
    if not shutil.which("chronyc"):
        return None
    out = subprocess.run(["chronyc", "-n", "sources"], capture_output=True,
                         text=True, timeout=10, check=False).stdout
    return next((line for line in out.splitlines() if f" {REFID} " in f" {line} "), None)


def check(wait_s):
    got = []
    deadline = time.monotonic() + wait_s

    def on_delta(delta):
        got.extend(samples_from_delta(delta, time.time()))
        return not got and time.monotonic() < deadline

    try:
        stream(on_delta, tick_s=1.0)
    except Exception as err:
        print(f"FAIL Signal K stream: {err!r}")
        return 1
    ok = True
    if got:
        local, offset, label = got[0]
        print(f"ok   PGN 126992 from {label}: GPS minus clock {offset:+.3f} s")
    else:
        print(f"FAIL no PGN 126992 navigation.datetime within {wait_s:g} s:"
              " is the GPS on the bus and Signal K on can0?")
        ok = False
    line = chrony_line()
    if line:
        print(f"ok   chronyc sources: {line.strip()}")
    else:
        print(f"FAIL chronyc sources has no {REFID}: is /etc/chrony/conf.d/n2k.conf in place?")
        ok = False
    return 0 if ok else 1


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true",
                        help="print one sample and chrony's N2K source, then exit")
    parser.add_argument("--wait", type=float, default=20.0,
                        help="seconds --check waits for a sample (default 20)")
    args = parser.parse_args(argv)
    if args.check:
        return check(args.wait)
    run(log=lambda msg: print(msg, flush=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
