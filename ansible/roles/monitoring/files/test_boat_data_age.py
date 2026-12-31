#!/usr/bin/env python3
"""boat_data_age.py: the data-age line the heartbeat carries. Stdlib unittest, no SignalK needed."""
import importlib.util
import io
import json
import os
import threading
import unittest
import urllib.error
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from unittest import mock

_spec = importlib.util.spec_from_file_location(
    "boat_data_age", os.path.join(os.path.dirname(os.path.abspath(__file__)), "boat_data_age.py"))
bda = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bda)

NOW = datetime(2026, 12, 1, 12, 0, 0, tzinfo=timezone.utc)


def leaf(ts, src="n2k-can0.115"):
    return {"value": 13.1, "$source": src, "timestamp": ts}


class Describe(unittest.TestCase):
    def test_fresh_value_in_seconds_with_its_source(self):
        self.assertEqual(bda.describe("position", leaf("2026-12-01T11:59:56.000Z", "gps.GP"), NOW),
                         "position 4s via gps.GP")

    def test_minutes_hours_days(self):
        self.assertEqual(bda.describe("x", leaf("2026-12-01T11:50:00Z"), NOW), "x 10m via n2k-can0.115")
        self.assertEqual(bda.describe("x", leaf("2026-12-01T09:00:00Z"), NOW), "x 3h via n2k-can0.115")
        self.assertEqual(bda.describe("x", leaf("2026-11-20T12:00:00Z"), NOW), "x 11d via n2k-can0.115")

    def test_absent_path(self):
        self.assertEqual(bda.describe("house battery", None, NOW), "house battery absent")

    def test_no_timestamp_or_bad_timestamp_is_unknown(self):
        self.assertEqual(bda.describe("x", {"value": 1}, NOW), "x unknown")
        self.assertEqual(bda.describe("x", leaf("yesterday"), NOW), "x unknown")
        self.assertEqual(bda.describe("x", [], NOW), "x unknown")

    def test_future_timestamp_is_named_not_zeroed(self):
        self.assertEqual(bda.describe("x", leaf("2026-12-01T12:05:00Z"), NOW), "x 5m in the future via n2k-can0.115")

    def test_missing_source_is_left_off(self):
        self.assertEqual(bda.describe("x", {"timestamp": "2026-12-01T11:59:00Z"}, NOW), "x 60s")


class ParseTs(unittest.TestCase):
    def test_fraction_lengths_and_offsets(self):
        want = datetime(2026, 12, 1, 11, 59, 56, 123000, tzinfo=timezone.utc)
        self.assertEqual(bda.parse_ts("2026-12-01T11:59:56.123Z"), want)
        self.assertEqual(bda.parse_ts("2026-12-01T11:59:56.1230000Z"), want)
        self.assertEqual(bda.parse_ts("2026-12-01T11:59:56.123+00:00"), want)
        self.assertEqual(bda.parse_ts("2026-12-01T11:59:56.123"), want)


class Report(unittest.TestCase):
    def test_both_paths_in_order(self):
        data = {"navigation.position": leaf("2026-12-01T11:59:58Z", "signalk-fixed-position"),
                "electrical.batteries.house.voltage": None}
        self.assertEqual(bda.report(NOW, data.get),
                         "position 2s via signalk-fixed-position, house battery absent")

    def test_failure_is_one_clause(self):
        def down(path):
            raise bda.SignalkFailed("unreachable (Connection refused)")
        self.assertEqual(bda.report(NOW, down), "signalk unreachable (Connection refused)")

    def test_body_that_is_not_json_is_unknown_and_the_rest_still_reports(self):
        def getter(path):
            if path == "navigation.position":
                raise ValueError("Expecting value")
            return None
        self.assertEqual(bda.report(NOW, getter), "position unknown, house battery absent")

    def test_main_prints_a_line_whatever_breaks(self):
        with mock.patch.object(bda, "report", side_effect=RuntimeError("boom")), \
             mock.patch("sys.stdout", new_callable=io.StringIO) as out:
            self.assertEqual(bda.main(), 0)
        self.assertEqual(out.getvalue(), "unknown (RuntimeError)\n")


class _Handler(BaseHTTPRequestHandler):
    routes = {}
    status = 404  # what a path missing from routes gets

    def do_GET(self):
        body = self.routes.get(self.path)
        if body is None:
            self.send_response(self.status)
            self.end_headers()
            return
        self.send_response(200)
        self.end_headers()
        self.wfile.write(body.encode())

    def log_message(self, *a):
        pass


class Fetch(unittest.TestCase):
    """The real HTTP path against a throwaway local server shaped like SignalK's REST API."""

    @classmethod
    def setUpClass(cls):
        cls.srv = HTTPServer(("127.0.0.1", 0), _Handler)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.base = f"http://127.0.0.1:{cls.srv.server_port}/signalk/v1/api/vessels/self/"

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()

    def test_non_json_answer_still_yields_a_line(self):
        _Handler.routes = {"/signalk/v1/api/vessels/self/navigation/position": "not json"}
        self.assertEqual(bda.report(NOW, lambda p: bda.fetch(p, self.base)),
                         "position unknown, house battery absent")

    def test_path_maps_to_url_and_404_is_absent(self):
        _Handler.routes = {"/signalk/v1/api/vessels/self/navigation/position":
                           json.dumps(leaf("2026-12-01T11:59:00Z", "gps.GP"))}
        self.assertEqual(bda.fetch("navigation.position", self.base)["$source"], "gps.GP")
        self.assertIsNone(bda.fetch("electrical.batteries.house.voltage", self.base))

    def test_refusal_by_http_says_it_answered(self):
        _Handler.routes = {}
        _Handler.status = 401
        try:
            with self.assertRaises(bda.SignalkFailed) as cm:
                bda.fetch("navigation.position", self.base)
        finally:
            _Handler.status = 404
        self.assertEqual(str(cm.exception), "answered http 401")

    def test_refused_connection_is_unreachable_in_plain_words(self):
        refused = urllib.error.URLError(ConnectionRefusedError(111, "Connection refused"))
        with mock.patch.object(bda.urllib.request, "urlopen", side_effect=refused):
            with self.assertRaises(bda.SignalkFailed) as cm:
                bda.fetch("navigation.position")
        self.assertEqual(str(cm.exception), "unreachable (Connection refused)")



class Electrical(unittest.TestCase):
    TREE = {"batteries": {"house": {"voltage": {"value": 12.71, "timestamp": "2026-12-01T11:59:52Z"},
                                    "current": {"value": -4.2}, "capacity": {"stateOfCharge": {"value": 0.81}}}}}

    def lines(self, tree):
        return bda.electrical(NOW, lambda _path: tree).splitlines()

    def test_house_bank_and_shore_volts(self):
        tree = {**self.TREE, "inverters": {"276": {"acin": {"voltage": {
            "value": 121.2, "timestamp": "2026-12-01T11:59:52Z"}}}}}
        self.assertEqual(self.lines(tree), ["house: 12.7 V, -4.2 A, 81%, 8s old", "shore: 121 V, 8s old"])

    def test_a_dead_shore_input_reads_zero_not_absent(self):
        tree = {"chargers": {"x": {"acin": {"voltage": {"value": 0, "timestamp": "2026-12-01T11:59:52Z"}}}}}
        self.assertEqual(self.lines(tree), ["house: absent", "shore: 0 V, 8s old"])

    def test_charger_state_stands_in_for_ac_volts(self):
        tree = {"chargers": {"VictronACCharger": {"state": {"value": "float", "timestamp": "2026-12-01T09:00:00Z"}}}}
        self.assertEqual(self.lines(tree)[1], "shore: no AC volts, charger float, 3h old")

    def test_nothing_known(self):
        self.assertEqual(self.lines(None), ["house: absent", "shore: absent"])

    def test_signalk_down_says_so_on_both_lines(self):
        def down(_path):
            raise bda.SignalkFailed("unreachable (x)")
        self.assertEqual(bda.electrical(NOW, down),
                         "house: signalk unreachable (x)\nshore: signalk unreachable (x)")


if __name__ == "__main__":
    unittest.main()
