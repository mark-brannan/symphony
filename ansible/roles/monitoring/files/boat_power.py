#!/usr/bin/env python3
"""The power half of the heartbeat: what feeds this box, and how its last run ended.

    boat-power report   the ping's `power:` and `last run:` lines
    boat-power sample   append one voltage reading (boat-power-sample.timer)
    boat-power start    at boot: note which run came before this one
    boat-power stop     at shutdown: record why, then tell the off-boat check

Silence says the box is gone, not why. Power readings only exist on a HALPI2,
whose daemon (halpid) measures the boat's voltage at the box's own input, with
SignalK and the Cerbo out of the path. Stdlib only; every failure is a word in
the output, never an exit code, because the heartbeat must ping regardless.
"""
import http.client
import json
import os
import re
import socket
import subprocess
import sys
import time
import urllib.request

HALPID_SOCK = "/run/halpid/halpid.sock"
STATE_DIR = "/var/lib/boat-power"
LAST_PING = "/run/boat-heartbeat.last-ok"  # boat-heartbeat touches it after each ping that got out
CONFIG = "/etc/boat-heartbeat.json"
# halpid's own default blackout-voltage-limit: below this it powers the box off.
BLACKOUT_V = 9.0
MAX_LOG_BYTES = 512 * 1024


class UnixHTTP(http.client.HTTPConnection):
    def __init__(self, path, timeout):
        super().__init__("localhost", timeout=timeout)
        self.path = path

    def connect(self):
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.settimeout(self.timeout)
        self.sock.connect(self.path)


def halpid_values(path=None, timeout=2):
    """halpid's readings, or {} when it is absent or unwell."""
    c = UnixHTTP(path or HALPID_SOCK, timeout)
    try:
        c.request("GET", "/values")
        r = c.getresponse()
        v = json.loads(r.read()) if r.status == 200 else {}
        return v if isinstance(v, dict) else {}
    except (OSError, ValueError, http.client.HTTPException):
        return {}
    finally:
        c.close()


def number(v):
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def run(*cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=3).stdout
    except (OSError, subprocess.SubprocessError):
        return ""


def rail_5v():
    m = re.search(r"EXT5V_V\s+volt\(\d+\)=([\d.]+)V", run("vcgencmd", "pmic_read_adc", "EXT5V_V"))
    return float(m.group(1)) if m else None


def read(path):
    try:
        with open(path) as f:
            return f.read()
    except OSError:
        return ""


def boot_id():
    return read("/proc/sys/kernel/random/boot_id").strip()


def write_durably(path, text, mode):
    """fsync: the reading that matters is the one taken just before a cut."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, mode) as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())


def samples():
    """[(epoch, boot, volts or None)], oldest first. A line torn by a cut is skipped."""
    out = []
    for line in read(os.path.join(STATE_DIR, "samples")).splitlines():
        try:
            t, boot, v = line.split()
            out.append((int(t), boot, None if v == "-" else float(v)))
        except ValueError:
            continue
    return out


def trimmed(lines, boot):
    """The newer half, plus the last row of the run before this one: `last run:`
    reads it for as long as this boot lasts."""
    half = lines[len(lines) // 2:]
    last = next((x for x in reversed(lines) if len(f := x.split()) == 3 and f[1] != boot), None)
    return half if last is None or last in half else [last, *half]


def sample(now=None):
    v = number(halpid_values().get("V_in"))
    path = os.path.join(STATE_DIR, "samples")
    row = f"{int(now or time.time())} {boot_id()} {'-' if v is None else format(v, '.2f')}\n"
    try:
        if os.path.getsize(path) > MAX_LOG_BYTES:
            keep = read(path).splitlines(keepends=True)
            write_durably(path + ".new", "".join(trimmed(keep, boot_id())), "w")
            os.replace(path + ".new", path)
    except OSError:
        pass
    # A cut can leave a line with no newline; start the next one cleanly.
    if (old := read(path)) and not old.endswith("\n"):
        row = "\n" + row
    write_durably(path, row, "a")


def power_line(values, rail, rows, boot, since):
    parts = []
    v = number(values.get("V_in"))
    if v is not None:
        lows = [r[2] for r in rows if r[1] == boot and r[0] >= since and r[2] is not None]
        parts.append(f"{v:.1f} V in (low {min(lows + [v]):.1f} since last ping)")
    if (a := number(values.get("I_in"))) is not None:
        parts.append(f"{a:.1f} A")
    if (cap := number(values.get("V_cap"))) is not None:
        parts.append(f"supercap {cap:.1f} V")
    if rail is not None:
        parts.append(f"Pi 5V rail {rail:.2f} V")
    return ", ".join(parts) or "not measured"


def span(sec):
    if sec < 120 * 60:
        return f"{int(sec // 60)}m"
    return f"{int(sec // 3600)}h" if sec < 48 * 3600 else f"{int(sec // 86400)}d"


def last_run_line(rows, stop, boot, booted, previous=None):
    """previous: the boot id start() noted. Without it, the newest sampled one."""
    earlier = [r for r in rows if r[1] != boot]
    previous = previous or (earlier[-1][1] if earlier else None)
    if previous is None:
        return "no record"
    if isinstance(stop, dict) and stop.get("boot") == previous:
        end, how, v = stop.get("time"), str(stop.get("why")), number(stop.get("volts"))
    else:
        how = "cut off with no shutdown"
        end, _, v = next((r for r in reversed(earlier) if r[1] == previous), (None, None, None))
    if number(end) is None:
        return f"{how}, time not recorded"
    when = time.strftime("%Y-%m-%d %H:%MZ", time.gmtime(end))
    at = f" at {v:.1f} V" if v is not None else ""
    off = f", off {span(booted - end)}" if booted >= end else ""
    return f"{how}{at}, {when}{off}"


def load(name):
    """A record in STATE_DIR, or {} when it is missing or torn."""
    try:
        v = json.loads(read(os.path.join(STATE_DIR, name)))
    except ValueError:
        return {}
    return v if isinstance(v, dict) else {}


def start():
    """A cut leaves no stop record, so without this an older one would pass for it."""
    boot, seen = boot_id(), load("boots.json")
    if boot and seen.get("boot") != boot:  # restarting the unit changes nothing
        path = os.path.join(STATE_DIR, "boots.json")
        write_durably(path + ".new", json.dumps({"boot": boot, "previous": seen.get("boot")}), "w")
        os.replace(path + ".new", path)


def last_ping():
    try:
        return os.path.getmtime(LAST_PING)
    except OSError:
        return 0  # no ping yet this boot, so the low covers the whole boot


def report():
    rows, boot = samples(), boot_id()
    up = read("/proc/uptime").split()
    booted = time.time() - float(up[0]) if up else 0
    boots = load("boots.json")
    previous = boots.get("previous") if boots.get("boot") == boot else None
    values = halpid_values()
    power = power_line(values, rail_5v(), rows, boot, last_ping())
    # halpid answers but the sample timer has written nothing: without this, a
    # wrong binary path in its unit would show only after the next power cut.
    if values and not any(r[1] == boot for r in rows):
        power += " (not sampling)"
    return (f"power: {power}\n"
            f"last run: {last_run_line(rows, load('stop.json'), boot, booted, previous)}")


def why_stopping(jobs, volts):
    """None when the system is staying up and only this unit is being stopped."""
    if "shutdown.target" not in jobs:
        return None
    if volts is not None and volts < BLACKOUT_V:
        return "input power lost"
    return "rebooted" if "reboot.target" in jobs else "shut down normally"


def ping_url():
    try:
        url = json.loads(read(CONFIG)).get("url", "")
    except (ValueError, AttributeError):
        return ""
    return url if isinstance(url, str) and url.startswith("http") else ""


def stop():
    jobs = run("systemctl", "list-jobs", "--no-legend", "--plain")
    values = halpid_values()
    volts = number(values.get("V_in"))
    why = why_stopping(jobs, volts)
    if why is None:
        return
    # Record first: the supercaps give seconds, and the router may be dark already.
    write_durably(os.path.join(STATE_DIR, "stop.json"),
                  json.dumps({"boot": boot_id(), "time": int(time.time()), "why": why, "volts": volts}), "w")
    if url := ping_url():
        # /log, not /fail: a plain ping or a /fail lifts a paused check, so
        # pulling the power on purpose would page. The silence alarm follows.
        body = f"last gasp: {why}\npower: {power_line(values, rail_5v(), samples(), boot_id(), last_ping())}\n"
        urllib.request.urlopen(url.rstrip("/") + "/log", data=body.encode(), timeout=5).close()


def main(argv):
    try:
        if argv == ["report"]:
            print(report())
        elif argv == ["sample"]:
            sample()
        elif argv == ["start"]:
            start()
        elif argv == ["stop"]:
            stop()
        else:
            print("usage: boat-power report|sample|start|stop", file=sys.stderr)
            return 2
    except Exception as e:  # noqa: BLE001 -- the type only: a message could carry the ping URL
        print(f"power: unknown ({type(e).__name__})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
