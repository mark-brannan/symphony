#!/usr/bin/env python3
"""Tests for scripts/check_vuln_shape.py.

Every fixture is invented: made-up names under an internal suffix, private
addresses nobody owns in public, and RFC 5737 documentation addresses for
the cases that must pass. The fixtures that must be blocked are written with
a `~` inside the words the check looks for and unmasked at run time, so this
file does not itself read as the text the check blocks and needs no
allow-list entry.
"""
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SCRIPT = os.path.join(HERE, "check_vuln_shape.py")

import check_vuln_shape as vs  # noqa: E402


def unmask(text):
    return text.replace("~", "")


# Should be blocked: an exposure claim next to a specific (fake) machine.
FINDINGS = [unmask(t) for t in (
    "The admin API on fakebox-07.lan:8081 is reachable un~authenticated.",
    "curl http://10.250.3~.4:9000/api/config returns the config, no a~uth required",
    "Fire~wall is disabled on zz-test-node.internal, every port is open.",
    "nas-fixture.local still has the def~ault password set on its web UI.",
    "CV~E-2099-00001 applies to the router at 172.31.250.9",
)]

# Should pass: posture prose, RFC 5737 placeholders, or unrelated text.
CLEAN = [unmask(t) for t in (
    "The API is un~authenticated on the LAN by design; see the threat model.",
    "Example: curl http://192.0.2.10:8080/ answers with~out auth if misconfigured.",
    "e.g. host.example.com:8080 would be un~authenticated in that setup",
    "Bind to 127.0.0.1:8080, never 0.0.0.0~:8080.",
    "Deploy target is fakebox-07.lan:8081; restart with systemctl.",
    "the server closes the un~authenticated socket; see handshake.js:67",
)]


def hits(text, added=None):
    return vs.scan_text(text.splitlines(), added)


class ScanTest(unittest.TestCase):
    def test_exposure_plus_host_blocks(self):
        for text in FINDINGS:
            with self.subTest(text=text):
                self.assertTrue(hits(text), "missed")

    def test_placeholder_passes(self):
        for text in CLEAN:
            with self.subTest(text=text):
                self.assertEqual(hits(text), [], "false positive")

    def test_only_added_lines_count(self):
        lines = [FINDINGS[0], "a typo fix"]
        self.assertEqual(vs.scan_text(lines, added={2}), [])
        self.assertTrue(vs.scan_text(lines, added={1}))


def _clean_env():
    """The environment minus git's own: a commit hook inherits GIT_INDEX_FILE
    and friends, which would point the throwaway repo at the real one."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    for k in ("CI", "GITHUB_ACTIONS", "SECRETGUARD_MODE"):
        env.pop(k, None)
    return env


def _git(cwd, *args):
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True,
                   env=_clean_env())


class HookTest(unittest.TestCase):
    """The script end to end, in a throwaway repo."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = self.tmp.name
        _git(self.repo, "init", "-q")
        # An escape (an inherited GIT_* variable) would write into the real
        # checkout; fail before anything is written.
        top = subprocess.run(["git", "rev-parse", "--show-toplevel"],
                             cwd=self.repo, env=_clean_env(), check=True,
                             capture_output=True, text=True).stdout.strip()
        self.assertEqual(os.path.realpath(top), os.path.realpath(self.repo))
        _git(self.repo, "config", "user.email", "t@example.com")
        _git(self.repo, "config", "user.name", "t")
        self.write("README.md", "hello\n")
        _git(self.repo, "add", "README.md")
        _git(self.repo, "commit", "-qm", "init")

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, name, text):
        with open(os.path.join(self.repo, name), "w", encoding="utf-8") as fh:
            fh.write(text)

    def run_hook(self, *args):
        return subprocess.run([sys.executable, SCRIPT, *args], cwd=self.repo,
                              env=_clean_env(), capture_output=True, text=True,
                              start_new_session=True)

    def test_staged_finding_blocks_without_echoing_it(self):
        self.write("notes.md", FINDINGS[0] + "\n")
        _git(self.repo, "add", "notes.md")
        r = self.run_hook()
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("notes.md:1", r.stderr)
        self.assertNotIn("fakebox-07", r.stderr)

    def test_placeholder_commit_passes(self):
        # spaced past the window, so lines are judged one at a time
        self.write("notes.md", ("\n" * 5).join(CLEAN) + "\n")
        _git(self.repo, "add", "notes.md")
        r = self.run_hook()
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_existing_content_does_not_block_unrelated_edit(self):
        self.write("old.md", FINDINGS[0] + "\nline two\n")
        _git(self.repo, "add", "old.md")
        _git(self.repo, "commit", "-qm", "old", "--no-verify")
        self.write("old.md", FINDINGS[0] + "\nline two, fixed\n")
        _git(self.repo, "add", "old.md")
        self.assertEqual(self.run_hook().returncode, 0)


if __name__ == "__main__":
    unittest.main()
