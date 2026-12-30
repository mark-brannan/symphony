#!/usr/bin/env python3
"""Test one Signal K plugin PR against everything Symphony runs.

Starts Symphony's full plugin set twice in a throwaway server, once with the
released plugin and once with the PR in its place, and prints what changed.
The PR run stays up so a person can look at it.

    python3 scripts/plugin_rig.py test owner/repo 42
    python3 scripts/plugin_rig.py test ~/path/to/plugin
    python3 scripts/plugin_rig.py down            # every rig; or name one

Exit 0: nothing got worse. 1: something did. 2: the rig itself failed, so there
is no verdict. The verdict is advice to the PR's author and reviewer.

Dev box only. Design: reference/signalk_plugin_test_rig.md.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plugin_rig_sample  # noqa: E402
import signalk_plugin_census as census_lib  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RIG = os.path.join(REPO, "dev", "plugin-rig")
DEV_OVERRIDES = os.path.join(REPO, "dev", "plugin-config-overrides")
CACHE = os.path.join(os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache"), "signalk-rig")
PORTS = range(3410, 3430)  # clear of everything docker-compose.yml publishes
CONFIG_DIR = "plugin-config-data"


class RigError(Exception):
    """The rig could not produce a verdict."""


def run(cmd, **kw):
    done = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if done.returncode:
        tail = "\n".join((done.stderr or done.stdout).strip().splitlines()[-25:])
        raise RigError(f"{' '.join(cmd[:4])} ... exited {done.returncode}\n{tail}")
    return done.stdout


# --- the build context --------------------------------------------------------

def git_tree(repo, ref, prefix=""):
    """{path: bytes} of a tree, straight from git objects.

    Never `git archive` or a checkout: both run smudge filters, which in this
    repo decrypt secrets.
    """
    listing = run(["git", "-C", repo, "ls-tree", "-r", "-z", ref, "--", prefix or "."])
    entries = []
    for line in filter(None, listing.split("\0")):
        meta, path = line.split("\t", 1)
        mode, kind, sha = meta.split()
        if kind == "blob" and mode != "120000":  # no submodules, no symlinks
            entries.append((path, sha))
    batch = subprocess.run(["git", "-C", repo, "cat-file", "--batch"], capture_output=True, check=True,
                           input="".join(f"{sha}\n" for _, sha in entries).encode()).stdout
    tree, at = {}, 0
    for path, _ in entries:
        end = batch.index(b"\n", at)
        size = int(batch[at:end].split()[2])
        tree[path] = batch[end + 1:end + 1 + size]
        at = end + 1 + size + 1
    return tree


def blank_fields(node, pattern):
    """Empty every field whose name sops would encrypt."""
    if isinstance(node, dict):
        return {k: "" if re.search(pattern, k) else blank_fields(v, pattern)
                for k, v in node.items() if k != "sops"}
    if isinstance(node, list):
        return [blank_fields(v, pattern) for v in node]
    return node


def seed_tree(tree, secret_fields, overlays):
    """Symphony's signalk/ as the rig runs it: secrets blanked, overlay applied."""
    seed = {path[len("signalk/"):]: data for path, data in tree.items()}
    for path, pattern in secret_fields.items():
        name = path[len("signalk/"):] if path.startswith("signalk/") else None
        if name in seed:
            seed[name] = json.dumps(blank_fields(json.loads(seed[name]), pattern), indent=2).encode()
    seed.update(overlays)
    leaked = sorted(path for path, data in seed.items() if b"ENC[" in data)
    if leaked:
        raise RigError(f"still encrypted after blanking, so .sops.yaml has no rule for: {', '.join(leaked)}")
    return seed


def overlay_files():
    """The dev stack's plugin overrides, then the rig's own."""
    files = {}
    for root, into in ((DEV_OVERRIDES, CONFIG_DIR), (os.path.join(RIG, "overlay"), "")):
        for folder, _, names in os.walk(root):
            for name in (n for n in names if n.endswith(".json")):
                path = os.path.join(folder, name)
                with open(path, "rb") as f:
                    files[os.path.normpath(os.path.join(into, os.path.relpath(path, root)))] = f.read()
    return files


def held_plugins(overlays):
    """Ids of the plugins the overlay keeps off, even when one is under test."""
    return sorted(os.path.basename(path)[:-len(".json")] for path, data in overlays.items()
                  if os.path.dirname(path) == CONFIG_DIR and json.loads(data).get("enabled") is False)


def write_tree(files, dest):
    for path, data in files.items():
        full = os.path.join(dest, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "wb") as f:
            f.write(data)


def fetch_plugin(source, pr, dest):
    """Put the plugin's source in `dest`; return (slug, what was tested)."""
    if pr is None:
        path = os.path.abspath(os.path.expanduser(source))
        if not os.path.isfile(os.path.join(path, "package.json")):
            raise RigError(f"{path} has no package.json; for a pull request give owner/repo and a number")
        shutil.copytree(path, dest, symlinks=True, ignore=shutil.ignore_patterns("node_modules", ".git"))
        return f"{os.path.basename(path)}-local", path
    with tempfile.TemporaryDirectory() as clone:
        run(["git", "init", "-q", clone])
        run(["git", "-C", clone, "fetch", "-q", "--depth", "1", f"https://github.com/{source}.git", f"refs/pull/{pr}/head"])
        sha = run(["git", "-C", clone, "rev-parse", "FETCH_HEAD"]).strip()
        write_tree(git_tree(clone, "FETCH_HEAD"), dest)
    return f"{source.split('/')[-1]}-{pr}", f"PR #{pr} ({sha[:7]})"


def image_id(name):
    try:
        return run(["docker", "image", "inspect", name, "--format", "{{.Id}}"]).strip()
    except RigError:
        run(["docker", "pull", "-q", name])
        return run(["docker", "image", "inspect", name, "--format", "{{.Id}}"]).strip()


def build(context, target, server_image, tag):
    run(["docker", "buildx", "build", "--load", "--target", target, "-t", tag,
         "--build-arg", f"SERVER_IMAGE={server_image}", context])


def lockfile(context, server_image, refresh):
    """The cached lockfile for this plugin list and server, made on first use.

    package.json is all caret ranges, so without this every run would resolve
    a different plugin set and rebuild the slow layer.
    """
    with open(os.path.join(context, "package.json"), "rb") as f:
        key = hashlib.sha256(f.read() + image_id(server_image).encode()).hexdigest()[:16]
    cached = os.path.join(CACHE, "locks", key, "package-lock.json")
    if refresh or not os.path.exists(cached):
        os.makedirs(os.path.dirname(cached), exist_ok=True)
        run(["docker", "buildx", "build", "--target", "lockfile", "--no-cache-filter", "lock",
             "--build-arg", f"SERVER_IMAGE={server_image}",
             "--output", f"type=local,dest={os.path.dirname(cached)}", context])
    shutil.copy(cached, os.path.join(context, "package-lock.json"))
    with open(cached, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()[:12]


# --- running it ---------------------------------------------------------------

def main_checkout():
    common = run(["git", "-C", REPO, "rev-parse", "--path-format=absolute", "--git-common-dir"]).strip()
    return os.path.dirname(common)


def compose(project, *args, env=None):
    base = {"RIG_IMAGE": "unused", "RIG_CAN_IMAGE": "unused", "RIG_PORT": "0"}
    return run(["docker", "compose", "-p", project, "--project-directory", main_checkout(),
                "-f", os.path.join(RIG, "compose.yml"), *args], env={**os.environ, **base, **(env or {})})


def free_port():
    for port in PORTS:
        with socket.socket() as s:
            if s.connect_ex(("127.0.0.1", port)):
                return port
    raise RigError(f"ports {PORTS.start}-{PORTS.stop - 1} are all taken; run `plugin_rig.py down`")


def probe(project, *args):
    return json.loads(compose(project, "exec", "-T", "signalk", "node", "/opt/rig/probe.js", *args))


def one_pass(project, image, package, held, settle, env, log_path):
    """Start a server, let it settle, return its census. None: the server died."""
    compose(project, "down", "-v")
    compose(project, "up", "-d", env={**env, "RIG_IMAGE": image})
    enabled, deadline = None, time.time() + 300
    try:
        while enabled is None:
            if not compose(project, "ps", "-q", "--status", "running", "signalk").strip():
                return None
            try:
                enabled = probe(project, "enable", package, *held)
            except RigError as err:
                if time.time() > deadline:
                    raise RigError(f"server not answering after 5 minutes; log: {log_path}\n{err}") from err
                time.sleep(3)
        time.sleep(settle)
        if not compose(project, "ps", "-q", "--status", "running", "signalk").strip():
            return None
        return {"enabled": enabled, **probe(project, "census")}
    finally:
        with open(log_path, "w", encoding="utf-8") as f:
            f.write(compose(project, "logs", "--no-color", "signalk"))


# --- the verdict --------------------------------------------------------------

THROWN = re.compile(r"^(Uncaught error|Unhandled rejection|Runtime error)")


def rows(census):
    """{package: {id, version, state, paths, message}} from one pass."""
    status = {s["id"]: s for s in census["statuses"]}
    sources = [s for _, s, _ in census_lib.leaves(census_lib.self_vessel(census["model"]))]
    out = {}
    for p in census["plugins"]:
        s = status.get(p["id"], {})
        # A plugin can throw and then overwrite the error with a happy status.
        thrown = s.get("lastError") if THROWN.match(s.get("lastError") or "") else None
        failed = s.get("type") == "error" or thrown
        out[p["packageName"]] = {
            "id": p["id"],
            "version": p.get("version"),
            "state": "off" if not p["enabled"] else "error" if failed else "started",
            "paths": sum(1 for source in sources if source == p["id"] or source.startswith(p["id"] + ".")),
            "message": thrown or s.get("message") or "",
        }
    for name, s in status.items():
        if (s.get("message") or "").startswith("Failed to start") and name not in out \
                and not any(name == p["id"] for p in census["plugins"]):
            out[name] = {"id": name, "version": None, "state": "not loaded", "paths": 0, "message": s["message"]}
    return out


ABSENT = ("not loaded", "missing")
MISSING = {"id": "", "version": None, "state": "missing", "paths": 0, "message": ""}


def compare(released, pr, package):
    """[(package, released row, pr row, change, worse)] for every plugin that differs."""
    changed = []
    for name in sorted(set(released) | set(pr), key=lambda n: (n != package, n)):
        a, b = released.get(name, MISSING), pr.get(name, MISSING)
        before, after = a["state"], b["state"]
        if after == "not loaded" and before != "not loaded" or after == "missing" and before not in ABSENT:
            changed.append((name, a, b, "GONE" if after == "missing" else "NOT LOADED", True))
        elif after == "error" and before != "error":
            changed.append((name, a, b, "NEW ERROR", True))
        elif after == "off" and before != "off" and before != "missing":
            changed.append((name, a, b, "NOW OFF", True))
        elif a["paths"] and not b["paths"]:
            changed.append((name, a, b, "STOPPED PUBLISHING", True))
        elif before != after:
            changed.append((name, a, b, "new" if before == "missing" else "gone" if after == "missing" else "better", False))
        elif a["id"] != b["id"]:
            changed.append((name, a, b, "NEW ID, CONFIG LOST", True))
        elif b["paths"] and not a["paths"]:
            changed.append((name, a, b, "now publishes", False))
    return changed


def cell(row):
    return f"{row['state']}{'  pub' if row['paths'] else ''}"


def report(released, pr, package, header):
    """(text, exit code) for two passes. `pr` is None when that server died."""
    lines = list(header)
    if pr is None:
        return "\n".join([*lines, "", "FAIL: the server died in the PR run; it ran with the released plugin."]), 1
    before, after = rows(released), rows(pr)
    changed = compare(before, after, package)
    listed = {c[0] for c in changed}
    mine = after.get(package, MISSING)
    if package not in listed:
        changed.insert(0, (package, before.get(package, MISSING), mine, "-", False))
    width = max(len(c[0]) for c in changed)
    lines += ["", f"{'plugin':<{width}}  {'released':<15} {'PR':<15} change"]
    for name, a, b, change, _ in changed:
        lines.append(f"{name:<{width}}  {cell(a):<15} {cell(b):<15} {change}")
        if b["message"] and (change != "-" or b["state"] != "started"):
            lines.append(f"  \"{b['message'][:200]}\"")
    lines += [f"... {len(set(before) | set(after)) - len(changed)} unchanged", ""]
    worse = [c[0] for c in changed if c[4]]
    if mine["state"] in ("missing", "not loaded") and package not in worse:
        worse.append(package)
    if worse:
        lines.append(f"FAIL: {len(worse)} plugin(s) worse with the PR: {', '.join(worse)}")
    elif pr["enabled"]["held"]:
        lines.append(f"PASS, but {package} loaded only: the rig's overlay keeps it from running, "
                     "because it reaches outside the boat.")
    elif mine["state"] == "error":
        lines.append(f"PASS, but {package} is in error in both runs, so this shows little about it.")
    else:
        lines.append("PASS: nothing got worse.")
    return "\n".join(lines), 1 if worse else 0


# --- commands -----------------------------------------------------------------

def say(text):
    print(f"[{time.strftime('%H:%M:%S')}] {text}", file=sys.stderr, flush=True)


def test(args):
    from sops_paths import inplace_fields
    ref = args.ref
    head = run(["git", "-C", REPO, "rev-parse", "--short", ref]).strip()
    overlays = overlay_files()
    with tempfile.TemporaryDirectory(prefix="signalk-rig-") as context:
        slug, what = fetch_plugin(args.source, args.pr, os.path.join(context, "plugin"))
        project = "signalk-rig-" + re.sub(r"[^a-z0-9]+", "-", slug.lower()).strip("-")
        with open(os.path.join(context, "plugin", "package.json"), encoding="utf-8") as f:
            package = json.load(f)["name"]
        seed = seed_tree(git_tree(REPO, ref, "signalk"), inplace_fields(), overlays)
        write_tree(seed, os.path.join(context, "seed"))
        shutil.copy(os.path.join(context, "seed", "package.json"), context)
        for name in ("Dockerfile", "probe.js"):
            shutil.copy(os.path.join(RIG, name), context)
        if args.replay:
            shutil.copy(args.replay, os.path.join(context, "boat.log"))
        else:
            with open(os.path.join(context, "boat.log"), "w", encoding="utf-8") as f:
                f.write("\n".join(plugin_rig_sample.log_lines()) + "\n")

        say("resolving the plugin set")
        lock = lockfile(context, args.server_image, args.refresh_plugins)
        images = {t: f"{project}:{t}" for t in ("can", "released", "pr")}
        for target, tag in images.items():
            say(f"building {tag}" + ("  (minutes, the first time)" if target == "released" else ""))
            build(context, target, args.server_image, tag)

    out = os.path.join(CACHE, "runs", project)
    os.makedirs(out, exist_ok=True)
    port = args.port or free_port()
    env = {"RIG_CAN_IMAGE": images["can"], "RIG_PORT": str(port)}
    passes = {}
    for name in ("released", "pr"):
        say(f"running {name}: start, then settle {args.settle} s")
        passes[name] = one_pass(project, images[name], package, held_plugins(overlays), args.settle, env,
                                os.path.join(out, f"{name}.log"))
        with open(os.path.join(out, f"{name}.json"), "w", encoding="utf-8") as f:
            json.dump(passes[name], f)
    if passes["released"] is None:
        raise RigError(f"the server died with the released plugins; log: {out}/released.log")

    resolved = rows(passes["released"]).get(package, MISSING)["version"]
    header = [
        f"signalk-rig  {package}  {what}  vs  {resolved or 'not on Symphony'}",
        f"symphony {ref} @ {head}   plugins {len(passes['released']['plugins'])}   lockfile {lock}   "
        f"replay {os.path.basename(args.replay) if args.replay else 'synthetic'}   settle {args.settle}s",
    ]
    if passes["released"]["enabled"]["was"] is False and not passes["released"]["enabled"]["held"]:
        header.append(f"{package} is off on Symphony; switched on for both runs.")
    text, code = report(passes["released"], passes["pr"], package, header)
    print(text)
    if passes["pr"] is not None:
        print(f"Admin UI of the PR run (rig / rig): http://127.0.0.1:{port}/admin/")
    print(f"Logs: {out}\nTear down: scripts/plugin_rig.py down {project}")
    return code


def down(args):
    listed = json.loads(run(["docker", "compose", "ls", "-a", "--format", "json"]))
    tagged = run(["docker", "image", "ls", "--format", "{{.Repository}}", "--filter", "reference=signalk-rig-*"]).split()
    projects = sorted(p for p in {p["Name"] for p in listed} | set(tagged) if p.startswith("signalk-rig-"))
    if args.project:
        projects = [p for p in projects if p == args.project]
    for project in projects:
        compose(project, "down", "-v")
        tags = [f"{project}:{t}" for t in ("can", "released", "pr")]
        subprocess.run(["docker", "image", "rm", *tags], capture_output=True, check=False)
        print(f"removed {project}")
    if not projects:
        print("no such rig" if args.project else "no rigs")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    t = sub.add_parser("test", help="run a plugin PR, or a local plugin directory, against the full set")
    t.add_argument("source", help="owner/repo, or a path to a plugin")
    t.add_argument("pr", nargs="?", type=int, help="pull request number")
    t.add_argument("--ref", default="origin/main", help="symphony ref whose signalk/ is the baseline")
    t.add_argument("--settle", type=int, default=120, metavar="SECONDS")
    t.add_argument("--replay", metavar="FILE", help="a candump -l recording to play instead of the synthetic one")
    t.add_argument("--port", type=int, help=f"loopback port (default: first free from {PORTS.start})")
    t.add_argument("--server-image", default="signalk/signalk-server:latest")
    t.add_argument("--refresh-plugins", action="store_true", help="re-resolve the plugin set to today's releases")
    d = sub.add_parser("down", help="remove rigs: containers, volume and images")
    d.add_argument("project", nargs="?")
    args = parser.parse_args()
    try:
        return test(args) if args.command == "test" else down(args)
    except RigError as err:
        print(f"plugin_rig: {err}", file=sys.stderr)
        return 2
    except Exception:  # a crash is no verdict either; exit 1 would read as FAIL
        import traceback
        traceback.print_exc()
        return 2


if __name__ == "__main__":
    sys.exit(main())
