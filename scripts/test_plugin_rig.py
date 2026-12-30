#!/usr/bin/env python3
"""plugin_rig: secret blanking, the overlay, the verdict. Stdlib unittest, no docker."""
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plugin_rig as rig  # noqa: E402
import plugin_rig_sample as sample  # noqa: E402

CIPHER = "ENC[AES256_GCM,data:x,iv:y,tag:z,type:str]"


def census(plugins, statuses=(), sources=(), held=False, was=True):
    """One pass. plugins: {package: enabled}; a plugin's id is its package name."""
    model = {"self": "vessels.me", "vessels": {"me": {
        f"path{n}": {"value": 1, "$source": s} for n, s in enumerate(sources)}}}
    return {
        "enabled": {"id": "x", "was": was, "held": held},
        "plugins": [{"id": p, "packageName": p, "version": "1.0.0", "enabled": on} for p, on in plugins.items()],
        "statuses": list(statuses),
        "model": model,
    }


def verdict(released, pr, package="mine"):
    return rig.report(released, pr, package, ["header"])


class Seed(unittest.TestCase):
    def test_secret_fields_are_blanked_and_the_rest_kept(self):
        tree = {"signalk/plugin-config-data/a.json": json.dumps(
            {"configuration": {"token": CIPHER, "deep": [{"token": CIPHER}], "host": "h"}, "sops": {"mac": CIPHER}}).encode()}
        seed = rig.seed_tree(tree, {"signalk/plugin-config-data/a.json": "^token$"}, {})
        self.assertEqual(json.loads(seed["plugin-config-data/a.json"]),
                         {"configuration": {"token": "", "deep": [{"token": ""}], "host": "h"}})

    def test_ciphertext_with_no_rule_stops_the_rig(self):
        tree = {"signalk/new.json": json.dumps({"key": CIPHER}).encode()}
        with self.assertRaisesRegex(rig.RigError, "new.json"):
            rig.seed_tree(tree, {}, {})

    def test_overlay_replaces_the_committed_file(self):
        seed = rig.seed_tree({"signalk/a.json": b"{}"}, {}, {"a.json": b'{"enabled": false}'})
        self.assertEqual(seed, {"a.json": b'{"enabled": false}'})


class Overlay(unittest.TestCase):
    def test_no_plugin_is_in_both_lists(self):
        ours = os.listdir(os.path.join(rig.RIG, "overlay", rig.CONFIG_DIR))
        self.assertEqual(set(ours) & set(os.listdir(rig.DEV_OVERRIDES)), set())

    def test_dev_overrides_are_applied(self):
        self.assertIn("plugin-config-data/signalk-pushover-notification-relay.json", rig.overlay_files())

    def test_held_means_disabled_by_the_overlay(self):
        held = rig.held_plugins(rig.overlay_files())
        self.assertIn("signalk-windy-plugin", held)
        self.assertNotIn("signalk-dsc", held)  # runs, with its outside reporting off
        self.assertNotIn("security", held)


class Verdict(unittest.TestCase):
    def test_same_passes(self):
        one = census({"mine": True, "other": True}, sources=["mine", "other"])
        text, code = verdict(one, one)
        self.assertEqual(code, 0)
        self.assertIn("... 1 unchanged", text)

    def test_neighbour_breaks(self):
        text, code = verdict(
            census({"mine": True, "other": True}),
            census({"mine": True, "other": True}, [{"id": "other", "type": "error", "message": "reading 'kp'"}]))
        self.assertEqual(code, 1)
        self.assertRegex(text, r"other +started +error +NEW ERROR\n  \"reading 'kp'\"")

    def test_plugin_that_does_not_load(self):
        text, code = verdict(
            census({"mine": True}),
            census({}, [{"id": "mine", "type": "error", "message": "Failed to start: boom"}]))
        self.assertEqual(code, 1)
        self.assertIn("NOT LOADED", text)

    def test_plugin_that_vanishes(self):
        self.assertEqual(verdict(census({"mine": True, "other": True}), census({"mine": True}))[1], 1)

    def test_plugin_under_test_missing_from_both(self):
        self.assertEqual(verdict(census({"other": True}), census({"other": True}))[1], 1)

    def test_plugin_new_to_symphony(self):
        self.assertEqual(verdict(census({}), census({"mine": True}))[1], 0)

    def test_stops_publishing(self):
        text, code = verdict(census({"mine": True}, sources=["mine"]), census({"mine": True}))
        self.assertEqual(code, 1)
        self.assertIn("STOPPED PUBLISHING", text)

    def test_a_longer_id_does_not_count_as_publishing(self):
        plugins = {"mine": True, "tides": True, "signalk-tides": True}
        text, code = verdict(census(plugins, sources=["tides.1", "signalk-tides"]), census(plugins, sources=["signalk-tides"]))
        self.assertEqual(code, 1)
        self.assertRegex(text, r"\ntides .*STOPPED PUBLISHING")
        self.assertNotRegex(text, r"\nsignalk-tides ")

    def test_thrown_error_hidden_by_a_later_status(self):
        status = {"id": "mine", "type": "status", "message": "Running", "lastError": "Uncaught error: boom"}
        text, code = verdict(census({"mine": True}), census({"mine": True}, [status]))
        self.assertEqual(code, 1)
        self.assertIn("Uncaught error: boom", text)

    def test_recovered_ordinary_error_is_not_a_failure(self):
        status = {"id": "mine", "type": "status", "message": "Running", "lastError": "no fix yet"}
        self.assertEqual(verdict(census({"mine": True}), census({"mine": True}, [status]))[1], 0)

    def test_server_death_fails(self):
        self.assertEqual(verdict(census({"mine": True}), None)[1], 1)

    def test_error_in_both_runs_says_so(self):
        both = census({"mine": True}, [{"id": "mine", "type": "error", "message": "no bus"}])
        text, code = verdict(both, both)
        self.assertEqual(code, 0)
        self.assertIn("in error in both runs", text)

    def test_held_plugin_says_so(self):
        both = census({"mine": False}, held=True)
        self.assertIn("loaded only", verdict(both, both)[0])


class Source(unittest.TestCase):
    def test_local_copy_leaves_out_node_modules(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = os.path.join(tmp, "My_Plugin")
            os.makedirs(os.path.join(src, "node_modules", "dep"))
            with open(os.path.join(src, "package.json"), "w", encoding="utf-8") as f:
                f.write('{"name": "p"}')
            slug, _ = rig.fetch_plugin(src, None, os.path.join(tmp, "out"))
            self.assertEqual(slug, "My_Plugin-local")
            self.assertEqual(os.listdir(os.path.join(tmp, "out")), ["package.json"])


class Sample(unittest.TestCase):
    def test_timestamps_rise_and_frames_are_whole(self):
        lines = list(sample.log_lines())
        stamps = [float(line[1:line.index(")")]) for line in lines]
        self.assertEqual(stamps, sorted(set(stamps)))
        self.assertTrue(all(len(line.split("#")[1]) == 16 for line in lines))


if __name__ == "__main__":
    unittest.main()
