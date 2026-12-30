#!/usr/bin/env python3
"""boat_power.py: the power and last-run lines, and the ping sent at shutdown. No HALPI2 needed."""
import importlib.util
import json
import os
import socketserver
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler
from unittest import mock

_spec = importlib.util.spec_from_file_location(
    "boat_power", os.path.join(os.path.dirname(os.path.abspath(__file__)), "boat_power.py"))
bp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bp)

HOUR = 3600
T = 1798365120  # 2026-12-27 09:52Z


class Dir(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.dir = d.name
        for name, value in (("STATE_DIR", d.name), ("CONFIG", os.path.join(d.name, "config.json")),
                            ("HALPID_SOCK", os.path.join(d.name, "sock")),
                            ("LAST_PING", os.path.join(d.name, "last-ok"))):
            p = mock.patch.object(bp, name, value)
            p.start()
            self.addCleanup(p.stop)

    def serve(self, server):
        threading.Thread(target=server.serve_forever, args=(0.01,), daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)


class Halpid(Dir):
    def test_reads_the_socket(self):
        class H(BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b'{"V_in": 12.61, "V_cap": 10.9}')

            def address_string(self):
                return "unix"

            def log_message(self, *a):
                pass
        self.serve(socketserver.UnixStreamServer(bp.HALPID_SOCK, H))
        self.assertEqual(bp.halpid_values()["V_in"], 12.61)

    def test_no_halpid_is_empty_not_an_error(self):
        self.assertEqual(bp.halpid_values(), {})


class Power(unittest.TestCase):
    def test_low_counts_only_this_boot_since_the_last_ping(self):
        rows = [(100, "a", 5.0), (200, "b", 6.0), (300, "b", 11.9), (310, "b", None)]
        self.assertEqual(bp.power_line({"V_in": 12.6, "V_cap": 10.9}, 5.08, rows, "b", 250),
                         "12.6 V in (low 11.9 since last ping), supercap 10.9 V, Pi 5V rail 5.08 V")

    def test_no_readings(self):
        self.assertEqual(bp.power_line({}, None, [], "b", 0), "not measured")


class LastRun(unittest.TestCase):
    def test_a_cut_reports_the_last_sample(self):
        self.assertEqual(bp.last_run_line([(T, "a", 12.6), (T + HOUR * 56, "b", 12.7)], None, "b", T + HOUR * 56),
                         "cut off with no shutdown at 12.6 V, 2026-12-27 09:52Z, off 2d")

    def test_a_recorded_stop_wins_over_the_sample(self):
        stop = {"boot": "a", "time": T, "why": "input power lost", "volts": 2.1}
        self.assertEqual(bp.last_run_line([(T - 30, "a", 12.6)], stop, "b", T + HOUR * 4),
                         "input power lost at 2.1 V, 2026-12-27 09:52Z, off 4h")

    def test_a_stop_from_an_older_run_does_not_explain_this_one(self):
        stop = {"boot": "a", "time": T - 9999, "why": "rebooted", "volts": 12.0}
        self.assertTrue(bp.last_run_line([(T - 9999, "a", 12.0), (T, "b", 12.6)], stop, "c", T + 60)
                        .startswith("cut off"))

    def test_with_no_samples_a_stop_from_two_runs_back_is_not_the_last_run(self):
        stop = {"boot": "a", "time": T, "why": "shut down normally", "volts": None}
        self.assertEqual(bp.last_run_line([], stop, "c", T + HOUR, "b"),
                         "cut off with no shutdown, time not recorded")
        self.assertEqual(bp.last_run_line([], stop, "c", T + HOUR), "no record")
        self.assertEqual(bp.last_run_line([], stop, "b", T + HOUR * 4, "a"),
                         "shut down normally, 2026-12-27 09:52Z, off 4h")

    def test_samples_that_ended_runs_ago_do_not_date_the_last_one(self):
        self.assertEqual(bp.last_run_line([(T, "a", 12.6)], None, "c", T + HOUR, "b"),
                         "cut off with no shutdown, time not recorded")

    def test_first_run_and_a_clock_that_went_backwards(self):
        self.assertEqual(bp.last_run_line([(T, "b", 1.0)], None, "b", T), "no record")
        self.assertNotIn("off ", bp.last_run_line([(T, "a", 12.6)], None, "b", T - 60).split("Z")[1])


class Samples(Dir):
    def test_torn_line_is_skipped_and_the_next_one_survives(self):
        with open(os.path.join(self.dir, "samples"), "w") as f:
            f.write("100 a 12.50\n160 a 1")
            f.seek(0, 2)
        with mock.patch.object(bp, "halpid_values", return_value={"V_in": 12.7}):
            bp.sample(now=220)
        with open(os.path.join(self.dir, "samples"), "a") as f:
            f.write("28")
        self.assertEqual([r[0] for r in bp.samples()], [100, 160, 220])

    def test_the_file_is_capped_and_keeps_the_newest(self):
        with open(os.path.join(self.dir, "samples"), "w") as f:
            f.writelines(f"{i} a 12.50\n" for i in range(40000, 90000))
        with mock.patch.object(bp, "halpid_values", return_value={}):
            bp.sample(now=99999)
        self.assertLess(os.path.getsize(os.path.join(self.dir, "samples")), bp.MAX_LOG_BYTES)
        self.assertEqual((bp.samples()[-1][0], bp.samples()[-2][0]), (99999, 89999))

    def test_a_long_uptime_keeps_the_last_sample_of_the_run_before(self):
        path = os.path.join(self.dir, "samples")
        with open(path, "w") as f:
            f.write(f"{T - 60} a 12.50\n{T} a 12.60\n")
        for _ in range(2):  # trimmed twice
            with open(path, "a") as f:
                f.writelines(f"{T + i} b 12.70\n" for i in range(60, 30000))
            with mock.patch.object(bp, "halpid_values", return_value={}), \
                    mock.patch.object(bp, "boot_id", return_value="b"):
                bp.sample(now=T + 30000)
            self.assertLess(os.path.getsize(path), bp.MAX_LOG_BYTES)
        self.assertEqual([r for r in bp.samples() if r[1] == "a"], [(T, "a", 12.6)])
        self.assertIn("at 12.6 V, 2026-12-27 09:52Z", bp.last_run_line(bp.samples(), None, "b", T + 120, "a"))


class Start(Dir):
    def start(self, boot):
        with mock.patch.object(bp, "boot_id", return_value=boot):
            self.assertEqual(bp.main(["start"]), 0)

    def last_run(self, boot):
        with mock.patch.object(bp, "boot_id", return_value=boot), \
                mock.patch.object(bp, "rail_5v", return_value=None):
            return bp.report().splitlines()[1]

    def test_a_cut_after_a_clean_shutdown_is_reported_as_a_cut(self):
        self.start("a")
        self.assertEqual(self.last_run("a"), "last run: no record")
        with open(os.path.join(self.dir, "stop.json"), "w") as f:
            json.dump({"boot": "a", "time": T, "why": "shut down normally", "volts": None}, f)
        self.start("b")
        self.assertIn("shut down normally", self.last_run("b"))
        self.start("b")  # the unit restarted
        self.assertIn("shut down normally", self.last_run("b"))
        self.start("c")  # b was cut
        self.assertIn("cut off with no shutdown", self.last_run("c"))


class Report(Dir):
    def power(self, values, *boots):
        with open(os.path.join(self.dir, "samples"), "w") as f:
            f.writelines(f"100 {b} 12.50\n" for b in boots)
        with mock.patch.object(bp, "halpid_values", return_value=values), \
                mock.patch.object(bp, "rail_5v", return_value=None), \
                mock.patch.object(bp, "boot_id", return_value="b"):
            return bp.report().splitlines()[0]

    def test_a_sampler_that_never_ran_this_boot_shows_in_the_ping(self):
        self.assertTrue(self.power({"V_in": 12.6}, "a").endswith(" (not sampling)"))
        self.assertNotIn("not sampling", self.power({"V_in": 12.6}, "a", "b"))

    def test_a_box_with_no_halpid_is_not_expected_to_sample(self):
        self.assertEqual(self.power({}), "power: not measured")


class Stop(Dir):
    def setUp(self):
        super().setUp()
        self.got = got = []

        class H(BaseHTTPRequestHandler):
            def do_POST(self):
                got.append((self.path, self.rfile.read(int(self.headers["Content-Length"])).decode()))
                self.send_response(200)
                self.end_headers()

            def log_message(self, *a):
                pass
        s = socketserver.TCPServer(("127.0.0.1", 0), H)
        self.serve(s)
        self.url = f"http://127.0.0.1:{s.server_address[1]}/uuid"

    def stop(self, jobs, volts, url=None):
        with open(bp.CONFIG, "w") as f:
            json.dump({"url": url or self.url}, f)
        with mock.patch.object(bp, "run", side_effect=lambda *c: jobs if c[0] == "systemctl" else ""), \
                mock.patch.object(bp, "halpid_values", return_value={"V_in": volts}):
            return bp.main(["stop"])

    def test_power_loss_goes_to_log_which_leaves_a_paused_check_paused(self):
        self.stop("1 shutdown.target start waiting\n2 poweroff.target start waiting", 2.1)
        self.assertEqual(self.got[0][0], "/uuid/log")
        self.assertIn("input power lost", self.got[0][1])

    def test_the_last_gasp_gives_the_low_since_the_last_ping(self):
        with open(os.path.join(self.dir, "samples"), "w") as f:
            f.write(f"{T} b 9.40\n")
        with mock.patch.object(bp, "boot_id", return_value="b"):
            self.stop("shutdown.target reboot.target", 12.6)
        self.assertIn("12.6 V in (low 9.4 since last ping)", self.got[0][1])

    def test_restarting_the_unit_sends_and_records_nothing(self):
        self.stop("1 boat-power-stop.service restart running", 12.6)
        self.assertEqual((self.got, bp.load('stop.json')), ([], {}))

    def test_reboot_and_poweroff_are_told_apart(self):
        self.assertEqual(bp.why_stopping("shutdown.target reboot.target", 12.6), "rebooted")
        self.assertEqual(bp.why_stopping("shutdown.target poweroff.target", None), "shut down normally")

    def test_a_dead_uplink_still_leaves_the_record_and_never_prints_the_url(self):
        dead = mock.patch.object(bp.urllib.request, "urlopen", side_effect=OSError("http://hc/secret"))
        with dead, mock.patch("builtins.print") as out:
            self.assertEqual(self.stop("shutdown.target", 2.1, "http://hc/secret"), 0)
        self.assertEqual(bp.load("stop.json")["why"], "input power lost")
        self.assertNotIn("secret", str(out.call_args_list))

    def test_an_undecrypted_url_is_not_pinged(self):
        self.stop("shutdown.target", 2.1, "ENC[AES256_GCM,data:x]")
        self.assertEqual(self.got, [])


if __name__ == "__main__":
    unittest.main()
