"""Read-only local Codex inventory, comparison leads and registry previews."""
import argparse
from collections import Counter, defaultdict
from difflib import unified_diff
import json
import os
from pathlib import Path
import re
import signal
import stat
import subprocess
import sys
import unicodedata

HOME = Path.home()
REGISTRY = Path(os.environ.get("CODEX_HOME") or HOME / ".codex") / "SKILL-REGISTRY.md"
ENTRY = re.compile(r"^- (?:Select )?\x60([^\x60\n]+)\x60(.*)$", re.M)
STOP = set("the for with and from use when this that skill codex skills only skip user into work guide".split())


def read_registry(path):
    if not path.is_absolute() or path.resolve() != path:
        raise ValueError("Check registry path and links")
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    directory = os.open(path.anchor, flags)
    try:
        for part in path.parts[1:-1]:
            child = os.open(part, flags, dir_fd=directory)
            os.close(directory)
            directory = child
        folder = os.fstat(directory)
        if folder.st_uid != os.getuid() or folder.st_mode & 0o022:
            raise ValueError("Check registry directory ownership and permissions")
        fd = os.open(path.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
    finally:
        os.close(directory)
    with os.fdopen(fd, "rb") as file:
        meta = os.fstat(file.fileno())
        if (not stat.S_ISREG(meta.st_mode) or meta.st_uid != os.getuid()
                or meta.st_nlink != 1 or meta.st_mode & 0o022):
            raise ValueError("Check registry type, ownership and permissions")
        data = file.read(2_000_001)
        try:
            current = path.lstat()
        except FileNotFoundError as error:
            raise ValueError("Registry disappeared during inventory") from error
        if (not os.path.samestat(meta, current) or current.st_ctime_ns != meta.st_ctime_ns
                or path.resolve(strict=True) != path):
            raise ValueError("Registry changed during inventory")
    if not data or len(data) > 2_000_000:
        raise ValueError("Review empty or oversized registry")
    return data.decode("utf-8")


def inventory_registry(path):
    """Only an inventory may start before a registry exists."""
    try:
        return read_registry(path)
    except FileNotFoundError:
        return ""


def check_groups(groups, dirs):
    result = {}
    for group in groups:
        wd = group["cwd"]
        if wd in result or group.get("errors"):
            raise ValueError("Partial or ambiguous skills/list reply")
        for r in group["skills"]:
            if (not all(isinstance(r[k], str) and r[k] for k in ("name", "path", "scope"))
                    or not isinstance(r["enabled"], bool)):
                raise ValueError("Unrecognized skill metadata")
        result[wd] = group["skills"]
    if set(result) != set(dirs):
        raise ValueError("Some requested contexts are missing")
    return result


def inventory(dirs, codex):
    # Start the installed client from home, never from a candidate tree.
    if (not codex or not codex.is_absolute() or codex.resolve() != codex
            or not codex.is_file() or not os.access(codex, os.X_OK)
            or codex.stat().st_uid not in (0, os.getuid()) or codex.stat().st_mode & 0o022):
        raise ValueError("Review location of the installed Codex app")
    with subprocess.Popen([str(codex), "app-server"], cwd=HOME, stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                          text=True, encoding="utf-8") as p:
        def rpc(num, method, params):
            req = dict(jsonrpc="2.0", method=method, params=params)
            if num:
                req["id"] = num
            p.stdin.write(json.dumps(req) + "\n")
            p.stdin.flush()
            if num:
                for line in p.stdout:
                    reply = json.loads(line)
                    if reply.get("id") == num:
                        if "result" not in reply:
                            raise ValueError("Codex refused inventory request")
                        return reply["result"]
                raise ValueError("Missing Codex reply")

        def timeout(*_):
            raise TimeoutError("Codex inventory timed out")

        previous = signal.signal(signal.SIGALRM, timeout)
        signal.alarm(40)
        try:
            rpc(1, "initialize", {"clientInfo": {"name": "skill_index", "title": "Skill Index", "version": "1.0"}})
            rpc(None, "initialized", {})
            data = rpc(2, "skills/list", {"cwds": dirs, "forceReload": True})
            return check_groups(data["data"], dirs)
        finally:
            signal.alarm(0)
            signal.signal(signal.SIGALRM, previous)
            p.stdin.close()
            try:
                p.wait(timeout=3)
            except subprocess.TimeoutExpired:
                p.kill()


def terms(text):
    return set(re.findall(r"[a-z0-9]{3,}", text.casefold())) - STOP


def report(rows, text, name="", purpose=""):
    entries = ENTRY.findall(text)
    counts = Counter(k for k, _ in entries)
    descriptions = dict(entries)
    paths = defaultdict(set)
    scores = Counter()
    seen, disabled, exact = set(), set(), set()
    query = terms(name + " " + purpose)
    for row in rows:
        key = row["name"]
        seen.add(key)
        paths[key.casefold()].add(row["path"])
        if not row["enabled"]:
            disabled.add(key)
        if name and key.casefold() == name.casefold():
            exact.add(key)
        elif query:
            body = (row.get("description") or "") + " " + descriptions.get(key, "")
            score = len(query & terms(body)) + 2 * len(query & terms(key))
            if score:
                scores[key] = max(score, scores[key])
    return dict(unindexed=sorted(seen - counts.keys()), not_seen=sorted(counts.keys() - seen),
                disabled=sorted(disabled), duplicate_entries=sorted(k for k in counts if counts[k] > 1),
                collisions={k: sorted(v) for k, v in paths.items() if len(v) > 1},
                name_matches=sorted(exact), related=sorted(scores, key=lambda k: (-scores[k], k)))


def plan(registry, section, name, text):
    """Produce only a proposed insertion. No writes or automatic imports of skill text."""
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9.:_-]{0,127}", name):
        raise ValueError("Check exact name")
    if any(n.casefold() == name.casefold() for n, _ in ENTRY.findall(registry)):
        raise ValueError("Review existing entry instead of appending")
    if (not text.strip() or len(text) > 1000 or not text.isprintable()
            or any(c in "[]<>" or unicodedata.category(c).startswith("C") for c in text)):
        raise ValueError("Supply one reviewed plain-text summary")
    lines = registry.splitlines(keepends=True)
    offsets = [i for i,line in enumerate(lines) if line.rstrip() == "## " + section]
    if len(offsets) != 1:
        raise ValueError("Select exactly one existing category")
    i = offsets[0] + 1
    entry = f"- `{name}` {text.strip()}\n"
    if not lines[i-1].endswith("\n"):
        entry = "\n" + entry
    updated = lines[:i] + [entry] + lines[i:]
    return "".join(unified_diff(lines, updated, "registry", "proposed"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--codex", type=Path, required=True,
                        help="Absolute, verified path to a trusted Codex executable")
    parser.add_argument("--cwd", type=Path, action="append", help="Additional trusted working directory")
    parser.add_argument("--list", action="store_true", help="Include names, paths, scope, plugin and enabled state")
    parser.add_argument("--candidate", default="", help="Proposed skill name, never a package command")
    parser.add_argument("--purpose", default="", help="Short sanitized capability keywords")
    parser.add_argument("--preview", nargs=3, metavar=("CATEGORY", "NAME", "SUMMARY"))
    args = parser.parse_args()
    if os.name != "posix":
        parser.error("Use the host inventory on this platform")
    text = read_registry(REGISTRY) if args.preview else inventory_registry(REGISTRY)
    dirs = list(dict.fromkeys(str(d.resolve(strict=True)) for d in [HOME, *(args.cwd or [])]))
    if any(not Path(d).is_dir() for d in dirs):
        raise ValueError("Use trusted directories only")
    groups = inventory(dirs, args.codex)
    rows = [r for group in groups.values() for r in group]
    result = report(rows, text, args.candidate, args.purpose)
    result["counts"] = {k: len(v) for k,v in groups.items()}
    if args.list:
        result["inventory"] = {wd: [{k:r.get(k) for k in ("name","scope","path","enabled","pluginId")}
                                    for r in group] for wd,group in groups.items()}
    if args.preview:
        section, name, summary = args.preview
        if name not in result["unindexed"] or name.casefold() in result["collisions"]:
            raise ValueError("Only preview a single discovered, missing entry")
        result["proposal"] = plan(text, section, name, summary)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError, subprocess.SubprocessError) as exc:
        sys.exit(f"Inventory incomplete. Do not remove entries. {exc}")
