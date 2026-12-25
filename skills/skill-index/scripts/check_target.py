"""Read-only preflight for one direct child of an independently verified skills root."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import stat
import sys


def require_owned(info):
    if info.st_uid != os.getuid() or info.st_mode & 0o022:
        raise ValueError("Check owner and write permissions")


def identity(info):
    return (info.st_dev, info.st_ino, info.st_mode, info.st_size,
            info.st_mtime_ns, info.st_ctime_ns, info.st_nlink)


def inspect_entry(parent, name, digest, depth=0):
    """Walk relative to open directories. Never open a known special file."""
    if depth > 64 or not name.isprintable():
        raise ValueError("Review nesting or unusual names")
    before = os.stat(name, dir_fd=parent, follow_symlinks=False)
    require_owned(before)
    is_dir = stat.S_ISDIR(before.st_mode)
    if not is_dir and (not stat.S_ISREG(before.st_mode) or before.st_nlink != 1):
        raise ValueError("Unexpected link or file type")
    if depth == 0 and not is_dir:
        raise ValueError("Expected a skill directory")
    if before.st_dev != os.fstat(parent).st_dev:
        raise ValueError("Unexpected mounted content")
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
    fd = os.open(name, flags | (os.O_DIRECTORY if is_dir else 0), dir_fd=parent)
    try:
        if identity(before) != identity(os.fstat(fd)):
            raise ValueError("Entry changed while opening")
        digest.update(os.fsencode(name) + b"\0" + repr(identity(before)).encode() + b"\0")
        if is_dir:
            children = sorted(os.listdir(fd))
            if depth == 0 and ("SKILL.md" not in children or
                               not stat.S_ISREG(os.stat("SKILL.md", dir_fd=fd,
                                                       follow_symlinks=False).st_mode)):
                raise ValueError("Missing skill entry point")
            for child in children:
                inspect_entry(fd, child, digest, depth + 1)
            digest.update(b"\0")
        else:
            while chunk := os.read(fd, 65536):
                digest.update(chunk)
        if (identity(before) != identity(os.fstat(fd)) or
                identity(before) != identity(os.stat(name, dir_fd=parent, follow_symlinks=False))):
            raise ValueError("Entry changed during inspection")
    finally:
        os.close(fd)


def check(root, name, state, expect):
    if (os.name != "posix" or not root.is_absolute() or root.name != "skills"
            or root.resolve(strict=True) != root
            or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}", name)):
        raise ValueError("Use a verified physical skills directory and one folder name")
    flags = os.O_DIRECTORY | os.O_RDONLY | os.O_NOFOLLOW
    directory = os.open(root.anchor, flags)
    try:
        for part in root.parts[1:]:
            child = os.open(part, flags, dir_fd=directory)
            os.close(directory)
            directory = child
        require_owned(os.fstat(directory))
        if state == "absent":
            try:
                os.stat(name, dir_fd=directory, follow_symlinks=False)
            except FileNotFoundError:
                result = "absent"
            else:
                raise ValueError("Destination already exists")
        else:
            if name not in os.listdir(directory):
                raise ValueError("Exact folder name missing")
            info = os.fstat(directory)
            digest = hashlib.sha256(os.fsencode(root) + b"\0")
            digest.update(repr((info.st_dev, info.st_ino)).encode() + b"\0")
            inspect_entry(directory, name, digest)
            result = digest.hexdigest()
        if root.resolve(strict=True) != root or not os.path.samestat(root.stat(), os.fstat(directory)):
            raise ValueError("Root changed during inspection")
        if expect is not None and result != expect:
            raise ValueError("Target no longer matches review")
        return result
    finally:
        os.close(directory)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--name", required=True)
    parser.add_argument("--state", choices=("present", "absent"), required=True)
    parser.add_argument("--expect")
    args = parser.parse_args()
    print(check(args.root, args.name, args.state, args.expect))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, RuntimeError) as error:
        sys.exit(f"Preflight stopped. Preserve the current installation. {error}")
