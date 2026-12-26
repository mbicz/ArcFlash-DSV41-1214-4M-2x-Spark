"""Trim inactive TensorFold identities from one rank's /sessions mount at startup."""

import fcntl
import os
import re
import stat
import sys
from contextlib import contextmanager
from typing import NamedTuple

GIB = 1 << 30
IDENTITY = re.compile(r"[0-9a-f]{16}")
SESSION_FILE = re.compile(r"[0-9a-f]{32}\.(?:tfs|tmp)")


class Identity(NamedTuple):
    stamp: int
    name: str
    active: bool
    inode: int


@contextmanager
def directory(name, parent=None):
    fd = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
    try:
        yield fd
    finally:
        os.close(fd)


def matches(parent, name, fd):
    item = os.stat(name, dir_fd=parent, follow_symlinks=False)
    return item.st_dev == os.fstat(parent).st_dev and os.path.samestat(item, os.fstat(fd))


def idle(fd):
    # Disk.open holds this same exclusive lock until Disk.close. Keep ours until the last rmdir.
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        return False
    return True


def contents(fd):
    files = os.listdir(fd)
    dev = os.fstat(fd).st_dev
    for name in files:
        if not SESSION_FILE.fullmatch(name):
            return None
        info = os.stat(name, dir_fd=fd, follow_symlinks=False)
        if not stat.S_ISREG(info.st_mode) or info.st_dev != dev or info.st_nlink != 1:
            return None
    return files


@contextmanager
def candidate(root, name, rank):
    with directory(name, root) as identity, directory(rank, identity) as folder:
        if (os.listdir(identity) != [rank] or not matches(root, name, identity)
                or not matches(identity, rank, folder)):
            raise ValueError("unexpected identity layout")
        yield identity, folder


def inventory(root, rank):
    entries = []
    for name in os.listdir(root):
        if not IDENTITY.fullmatch(name):
            continue
        try:
            with candidate(root, name, rank) as (identity, folder):
                active = not idle(folder)
                if not active and contents(folder) is None:
                    continue
                info = os.fstat(folder)
                stamp = max(os.fstat(identity).st_mtime_ns, info.st_mtime_ns)
                entries.append(Identity(stamp, name, active, info.st_ino))
        except (OSError, ValueError):
            continue  # Foreign, inaccessible or changed during inspection.
    return sorted(entries, reverse=True)


def remove_idle(root, rank, entry):
    stamp, name, active, inode = entry
    if active:
        return False
    with candidate(root, name, rank) as (identity, folder):
        if not idle(folder):
            return False
        info = os.fstat(folder)
        if info.st_ino != inode or max(os.fstat(identity).st_mtime_ns, info.st_mtime_ns) != stamp:
            return False
        files = contents(folder)
        if files is None:
            return False
        # Never traverse a child tree or follow a replacement link, even if the folder changed after the scan.
        for leaf in files:
            os.unlink(leaf, dir_fd=folder)
        if not matches(identity, rank, folder):
            return False
        os.rmdir(rank, dir_fd=identity)
        if not matches(root, name, identity):
            return False
        os.rmdir(name, dir_fd=root)
    return True


def free_bytes(fd):
    fs = os.fstatvfs(fd)
    return fs.f_bavail * fs.f_frsize


def trim(path, rank, keep, want):
    if keep == "all":
        return
    if rank not in ("rank0", "rank1") or not re.fullmatch(r"[1-9][0-9]{0,2}", keep):
        raise ValueError("invalid rank or SESSION_DISK_KEEP")
    limit = int(keep)
    with directory(path) as root:
        entries = inventory(root, rank)
        if not any(e.active for e in entries):
            print(f"{rank} session cleanup skipped, no locked session directory")
            return
        # Keep the newest identity and every active one, even under disk pressure.
        for i in range(len(entries) - 1, 0, -1):
            if i < limit and free_bytes(root) >= want:
                break
            entry = entries[i]
            try:
                if remove_idle(root, rank, entry):
                    print(f"{rank} removed old session cache {entry.name}")
            except (OSError, ValueError):
                print(f"{rank} could not safely trim session cache {entry.name}", file=sys.stderr)
        if free_bytes(root) < want:
            print(f"{rank} has less space than the session cap plus floor ({want / GIB:g} GiB)", file=sys.stderr)


if __name__ == "__main__":
    _, rank_id, retention, cap, floor = sys.argv
    trim("/sessions", "rank" + rank_id, retention, int((float(cap) + float(floor)) * GIB))
