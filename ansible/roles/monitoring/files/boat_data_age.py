#!/usr/bin/env python3
"""How old the boat's key data is, as one line for the heartbeat ping.

Every other check on this box asks whether the box is alive. This one asks
whether the data is: a healthy Pi with a dead GPS or a dead battery monitor
passes every liveness check there is, and signalk-fixed-position passed for a
real GPS for months that way. So the heartbeat carries the age of each value
below, and the source that last wrote it, so a stalled or substituted feed
shows up in the same ping as a stalled box.

Reports only; it never alarms. Reads SignalK's REST API on localhost, which
answers without a login because security.json sets allow_readonly. Stdlib
only, and every failure becomes a word in the line rather than an exit code:
the heartbeat must ping whatever this prints.

    $ boat-data-age
    position 4s via signalk-fixed-position, house battery 3h via n2k-can0.115
"""
import json
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone

BASE = "http://127.0.0.1:3000/signalk/v1/api/vessels/self/"
TIMEOUT_SEC = 3

# (label in the ping, SignalK path)
WATCHED = (
    ("position", "navigation.position"),
    ("house battery", "electrical.batteries.house.voltage"),
)


class SignalkFailed(Exception):
    """SignalK gave no data for any path; no point asking for the next one.
    The message reads after "signalk " and says which way it failed."""


def fetch(path, base=BASE, timeout=TIMEOUT_SEC):
    """The leaf object for one path, None when SignalK has no such path."""
    url = base + path.replace(".", "/")
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        e.close()
        if e.code == 404:
            return None
        # It answered and refused: a 401 here points at security.json, not
        # at the network.
        raise SignalkFailed(f"answered http {e.code}") from e
    except (urllib.error.URLError, OSError) as e:
        reason = getattr(e, "reason", e)
        if isinstance(reason, OSError) and reason.strerror:
            reason = reason.strerror
        raise SignalkFailed(f"unreachable ({reason})") from e


def parse_ts(ts):
    """SignalK's ISO 8601 UTC timestamp, any number of fractional digits."""
    ts = ts.strip().replace("Z", "+00:00")
    head, sep, rest = ts.partition(".")
    if sep:
        n = len(rest) - len(rest.lstrip("0123456789"))
        ts = f"{head}.{(rest[:n] + '000000')[:6]}{rest[n:]}"
    dt = datetime.fromisoformat(ts)
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def human(sec):
    """Coarse age: the reader wants the order of magnitude, not the second."""
    if sec < 120:
        return f"{sec}s"
    if sec < 120 * 60:
        return f"{sec // 60}m"
    if sec < 48 * 3600:
        return f"{sec // 3600}h"
    return f"{sec // 86400}d"


def describe(label, leaf, now):
    """One clause of the line, from a leaf object (or None) and the time now."""
    if leaf is None:
        return f"{label} absent"
    ts = leaf.get("timestamp") if isinstance(leaf, dict) else None
    if not isinstance(ts, str):
        return f"{label} unknown"
    try:
        age = int((now - parse_ts(ts)).total_seconds())
    except ValueError:
        return f"{label} unknown"
    # A future timestamp is a clock fault on one side or the other, and the
    # heartbeat's clock line is where to look; say so rather than print 0s.
    when = human(age) if age >= 0 else f"{human(-age)} in the future"
    src = leaf.get("$source")
    return f"{label} {when}" + (f" via {src}" if isinstance(src, str) and src else "")


def report(now=None, getter=fetch):
    parts = []
    for label, path in WATCHED:
        try:
            leaf = getter(path)
        except SignalkFailed as e:
            return f"signalk {e}"
        except ValueError:  # a body that is not JSON
            leaf = {}
        # The clock is read after the answer: a value stamped while a slow
        # request was in flight is fresh, not "in the future".
        parts.append(describe(label, leaf, now or datetime.now(timezone.utc)))
    return ", ".join(parts)


def main():
    try:
        print(report())
    except Exception as e:  # noqa: BLE001 -- the heartbeat prints whatever this says
        print(f"unknown ({type(e).__name__})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
