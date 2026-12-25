"""Publish an initial registry from agent-reviewed entries. Never replace a file."""
import argparse
import json
import os
from pathlib import Path
import re
import secrets
import stat
import sys

NAME = "SKILL-REGISTRY.md"
TEMPLATE = Path(__file__).resolve().parents[1] / "templates" / NAME
MARKER = "<!-- skill-index:entries -->"
FIELDS = {"name", "category", "scope", "status", "purpose", "when"}


def render(rows):
    if not isinstance(rows, list) or not rows:
        raise ValueError("A complete, reviewed inventory is required")
    groups, seen = {}, set()
    for row in rows:
        if not isinstance(row, dict) or set(row) != FIELDS:
            raise ValueError("Provide only the six reviewed fields")
        for value in row.values():
            if (not isinstance(value, str) or not value.isprintable()
                    or not value.strip() or value != value.strip() or len(value) > 400
                    or any(char in value for char in "[]<>")):
                raise ValueError("Use short, single-line plain text")
        name, category = row["name"], row["category"]
        if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9.:_-]{0,127}", name) or name.casefold() in seen:
            raise ValueError("Resolve ambiguous names before setup")
        seen.add(name.casefold())
        if len(category) > 80 or not category[0].isalnum():
            raise ValueError("Use a short plain category title")
        if row["scope"] not in {"user", "project", "system", "plugin", "admin"}:
            raise ValueError("Unrecognized scope")
        if row["status"] not in {"enabled", "explicit-only", "disabled", "unknown"}:
            raise ValueError("Unrecognized status")
        line = f"- `{name}` ({row['scope']}, {row['status']}) {row['purpose']} {row['when']}"
        groups.setdefault(category, []).append(line)

    sections = ["## " + category + "\n\n" + "\n".join(sorted(groups[category], key=str.casefold))
                for category in sorted(groups, key=str.casefold)]
    if TEMPLATE.is_symlink() or TEMPLATE.resolve() != TEMPLATE:
        raise ValueError("Check the bundled template path")
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
    with os.fdopen(os.open(TEMPLATE, flags), "rb") as stream:
        info = os.fstat(stream.fileno())
        if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1
                or info.st_uid not in (0, os.getuid()) or info.st_mode & 0o022):
            raise ValueError("Untrusted template")
        template = stream.read(2_000_001).decode("utf-8")
    if template.count(MARKER) != 1:
        raise ValueError("Check the registry template")
    data = template.replace(MARKER, "\n\n".join(sections)).encode("utf-8")
    if len(data) > 2_000_000:
        raise ValueError("Registry exceeds the inventory reader limit")
    return data


def publish(profile, data):
    if os.name != "posix" or not profile.is_absolute() or profile.resolve(strict=True) != profile:
        raise ValueError("Use the existing absolute physical profile directory")
    flags = os.O_DIRECTORY | os.O_RDONLY | os.O_NOFOLLOW
    directory = os.open(profile.anchor, flags)
    try:
        for part in profile.parts[1:]:
            child = os.open(part, flags, dir_fd=directory)
            os.close(directory)
            directory = child
        info = os.fstat(directory)
        if info.st_uid != os.getuid() or info.st_mode & 0o022:
            raise ValueError("Check profile ownership and permissions")

        # Link a completed private file without ever replacing the destination.
        tmp = ".registry-" + secrets.token_hex(16)
        fd = os.open(tmp, os.O_CREAT | os.O_EXCL | os.O_RDWR | os.O_NOFOLLOW, 0o600, dir_fd=directory)
        try:
            with os.fdopen(fd, "w+b") as stream:
                stream.write(data)
                stream.flush()
                os.fsync(stream.fileno())
                os.link(tmp, NAME, src_dir_fd=directory, dst_dir_fd=directory, follow_symlinks=False)
                # Read our own descriptor and confirm the published name still points to it.
                stream.seek(0)
                saved = stream.read(len(data) + 1)
                target = os.stat(NAME, dir_fd=directory, follow_symlinks=False)
                if saved != data or not os.path.samestat(target, os.fstat(fd)):
                    raise ValueError("Registry changed during creation. Check the saved file.")
        finally:
            os.unlink(tmp, dir_fd=directory)
    finally:
        os.close(directory)


def unique_fields(pairs):
    record = dict(pairs)
    if len(record) != len(pairs):
        raise ValueError("Duplicate inventory field")
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", required=True, type=Path)
    args = parser.parse_args()
    payload = sys.stdin.buffer.read(4_000_001)
    if len(payload) > 4_000_000:
        raise ValueError("Inventory too large")
    rows = json.loads(payload, object_pairs_hook=unique_fields)
    publish(args.profile, render(rows))
    print(f"Created and verified {NAME} with {len(rows)} reviewed entries")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, TypeError, RecursionError) as error:
        sys.exit(f"Setup stopped. Check the registry and preserve existing files. {error}")
