#!/usr/bin/env python3
"""n2k-time-chrony: which deltas become chrony samples, and what chronyd receives.

The deltas are in the shape signalk-server streams for N2K: the update built by
@signalk/n2k-signalk 4.7.0's toDelta, with the `$source` and label the server
adds. Stdlib unittest; websockets is faked.
"""
import importlib.util
import json
import os
import socket
import sys
import tempfile
import types
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
BRIDGE = os.path.join(HERE, "..", "ansible", "roles", "n2k_time", "files", "n2k_time_chrony.py")
spec = importlib.util.spec_from_file_location("n2k_time_chrony", BRIDGE)
bridge = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bridge)

RECEIVED = "2026-08-13T19:22:41.307Z"
NOW = bridge.parse_iso(RECEIVED) + 0.05


def n2k_delta(pgn, value, timestamp=RECEIVED, src="2"):
    return {
        "context": "vessels.urn:mrn:imo:mmsi:000000000",
        "updates": [{
            "source": {"label": "can0", "type": "NMEA2000", "pgn": pgn, "src": src},
            "$source": f"can0.{src}",
            "timestamp": timestamp,
            "values": [{"path": "navigation.datetime", "value": value}],
        }],
    }


# PGN 126992 from the GNSS at address 2: canboat's "19:22:41.25000" time of day,
# joined to the date by n2k-signalk 4.7.0.
SYSTEM_TIME = n2k_delta(126992, "2026-08-13T19:22:41.25000Z")
# The same GNSS's 129029 also writes navigation.datetime.
POSITION_DATA = n2k_delta(129029, "2026-08-13T19:22:41.40000Z")
# signalk-path-mapper's copy of a plugin's environment.time: this box's own clock.
PATH_MAPPER = {
    "updates": [{
        "source": {"label": "signalk-path-mapper"},
        "$source": "signalk-path-mapper",
        "timestamp": RECEIVED,
        "values": [{"path": "navigation.datetime", "value": RECEIVED}],
    }],
}


class Samples(unittest.TestCase):
    def test_system_time_becomes_a_sample_stamped_at_arrival(self):
        [(local, offset, label)] = bridge.samples_from_delta(SYSTEM_TIME, NOW)
        self.assertEqual(local, bridge.parse_iso(RECEIVED))
        self.assertAlmostEqual(offset, -0.057, places=6)
        self.assertEqual(label, "can0.2")

    def test_pgn_given_as_a_string_still_counts(self):
        self.assertEqual(len(bridge.samples_from_delta(n2k_delta("126992", "2026-08-13T19:22:41.250Z"), NOW)), 1)

    def test_position_data_time_is_not_used(self):
        self.assertEqual(bridge.samples_from_delta(POSITION_DATA, NOW), [])

    def test_the_boxs_own_clock_is_never_fed_back(self):
        self.assertEqual(bridge.samples_from_delta(PATH_MAPPER, NOW), [])

    def test_a_stale_update_is_dropped(self):
        self.assertEqual(bridge.samples_from_delta(SYSTEM_TIME, NOW + bridge.MAX_AGE_S + 1), [])

    def test_an_update_from_the_future_is_dropped(self):
        self.assertEqual(bridge.samples_from_delta(SYSTEM_TIME, NOW - bridge.MAX_AGE_S - 1), [])

    def test_a_gps_before_its_floor_is_dropped(self):
        # A week-number rollover reads as 1999.
        self.assertEqual(bridge.samples_from_delta(n2k_delta(126992, "2006-12-28T19:22:41.250Z"), NOW), [])

    def test_a_clock_years_off_still_gets_corrected(self):
        # The Pi at boot with no RTC: Signal K stamps arrival in its 1970 clock.
        stamp = "1970-01-01T00:01:00.000Z"
        delta = n2k_delta(126992, "2026-08-13T19:22:41.250Z", timestamp=stamp)
        [(_, offset, _)] = bridge.samples_from_delta(delta, bridge.parse_iso(stamp))
        self.assertGreater(offset, 50 * 365 * 86400)

    def test_garbage_is_dropped_not_raised(self):
        for value in ("2026-08-13T69761.25Z", None, 1755112961, ""):
            self.assertEqual(bridge.samples_from_delta(n2k_delta(126992, value), NOW), [], value)
        self.assertEqual(bridge.samples_from_delta({}, NOW), [])
        self.assertEqual(bridge.samples_from_delta(n2k_delta(None, RECEIVED), NOW), [])


class Chrony(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.dir.name, "chrony.n2k.sock")
        self.logged = []

    def tearDown(self):
        self.dir.cleanup()

    def chronyd(self):
        server = socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM)
        server.bind(self.path)
        server.settimeout(2)
        self.addCleanup(server.close)
        return server

    def bridge_chrony(self):
        chrony = bridge.Chrony(self.path, self.logged.append)
        self.addCleanup(chrony.sock.close)
        return chrony

    def test_chronyd_receives_its_sock_sample(self):
        server = self.chronyd()
        self.assertTrue(self.bridge_chrony().send(1755112961.307, -0.057))
        data = server.recv(1024)
        self.assertEqual(len(data), 40)  # sizeof(struct sock_sample) on a 64-bit time_t
        sec, usec, offset, pulse, leap, _pad, magic = bridge.SOCK_SAMPLE.unpack(data)
        self.assertEqual((sec, usec, pulse, leap, magic), (1755112961, 307000, 0, 0, 0x534F434B))
        self.assertAlmostEqual(offset, -0.057)

    def test_microseconds_never_round_up_to_a_full_second(self):
        sec, usec, *_ = bridge.SOCK_SAMPLE.unpack(bridge.pack_sample(10.9999999, 0.0))
        self.assertEqual((sec, usec), (10, 999999))

    def test_a_missing_socket_is_reported_once_then_its_return(self):
        chrony = self.bridge_chrony()
        self.assertFalse(chrony.send(1.0, 0.0))
        self.assertFalse(chrony.send(2.0, 0.0))
        self.assertEqual(len(self.logged), 1)
        self.chronyd()
        self.assertTrue(chrony.send(3.0, 0.0))
        self.assertEqual(len(self.logged), 2)


class FakeWebSocket:
    def __init__(self, messages):
        self.messages = list(messages)
        self.sent = []

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def send(self, text):
        self.sent.append(json.loads(text))

    def recv(self, timeout=None):
        if not self.messages:
            raise ConnectionError("closed")
        message = self.messages.pop(0)
        if message is TimeoutError:
            raise TimeoutError
        return message


def fake_websockets(ws):
    client = types.ModuleType("websockets.sync.client")
    client.connect = lambda url, open_timeout=None: ws
    return {"websockets": types.ModuleType("websockets"),
            "websockets.sync": types.ModuleType("websockets.sync"),
            "websockets.sync.client": client}


class Stream(unittest.TestCase):
    def test_subscribes_to_datetime_and_ticks_through_silence(self):
        ws = FakeWebSocket([TimeoutError, json.dumps(SYSTEM_TIME), "not json", json.dumps(PATH_MAPPER)])
        seen = []
        with mock.patch.dict(sys.modules, fake_websockets(ws)):
            bridge.stream(lambda d: seen.append(d) or len(seen) < 3)
        self.assertEqual(ws.sent, [bridge.SUBSCRIBE])
        self.assertEqual(seen, [{}, SYSTEM_TIME, PATH_MAPPER])


class Check(unittest.TestCase):
    def run_check(self, messages, chrony_line):
        ws = FakeWebSocket(messages)
        with mock.patch.dict(sys.modules, fake_websockets(ws)), \
                mock.patch.object(bridge.time, "time", return_value=NOW), \
                mock.patch.object(bridge, "chrony_line", return_value=chrony_line), \
                mock.patch("builtins.print") as printed:
            code = bridge.check(0.0)
        return code, [c.args[0] for c in printed.call_args_list]

    def test_a_sample_and_a_chrony_source_pass(self):
        code, lines = self.run_check([json.dumps(SYSTEM_TIME)], "#* N2K  0  4  377  12  -57ms[-57ms] +/- 100ms")
        self.assertEqual(code, 0)
        self.assertTrue(all(line.startswith("ok") for line in lines), lines)

    def test_no_system_time_fails(self):
        code, lines = self.run_check([json.dumps(PATH_MAPPER)], "#* N2K  0  4  377")
        self.assertEqual(code, 1)
        self.assertTrue(lines[0].startswith("FAIL"), lines)

    def test_chrony_without_the_refclock_fails(self):
        code, lines = self.run_check([json.dumps(SYSTEM_TIME)], None)
        self.assertEqual(code, 1)
        self.assertTrue(lines[-1].startswith("FAIL"), lines)


if __name__ == "__main__":
    unittest.main()
