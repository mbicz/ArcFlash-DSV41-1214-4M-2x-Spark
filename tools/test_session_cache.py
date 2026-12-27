"""Offline startup retention checks with real rank-directory locks and temporary session files."""
import contextlib
import fcntl
import io
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import session_cache as cache  # noqa: E402


class Retention(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.root = self.base / "sessions-model"
        self.root.mkdir()

    def create(self, num, rank="rank0"):
        directory = self.root / f"{num:016x}" / rank
        directory.mkdir(parents=True)
        for suffix in ("tfs", "tmp"):
            (directory / ("a" * 32 + "." + suffix)).write_bytes(b"state")
        for folder in (directory, directory.parent):
            os.utime(folder, (1000 + num, 1000 + num))
        return directory

    def lock(self, folder):
        fd = os.open(folder, os.O_RDONLY | os.O_DIRECTORY)
        self.addCleanup(os.close, fd)
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)

    def trim(self, keep="2", rank="rank0", want=0):
        log = io.StringIO()
        with contextlib.redirect_stdout(log), contextlib.redirect_stderr(log):
            cache.trim(self.root, rank, keep, want)
        return log.getvalue()

    def test_newest_and_locked_survive_on_both_ranks(self):
        for rank in ("rank0", "rank1"):
            with self.subTest(rank=rank):
                dirs = [self.create(i, rank) for i in range(1, 6)]
                self.lock(dirs[0])  # The active identity can be the oldest on a rollback.
                self.assertIn("removed", self.trim("2", rank))
                self.assertEqual([d.parent.exists() for d in dirs], [True, False, False, True, True])
                self.assertEqual(len(list(dirs[0].iterdir())), 2)
            self.root = self.base / "worker"
            self.root.mkdir(exist_ok=True)

    def test_default_all_no_active_lock_and_invalid_values_do_not_delete(self):
        first, last = self.create(1), self.create(2)
        self.assertIn("no locked", self.trim("1"))
        self.lock(last)
        self.trim("all", want=10**25)
        for bad in ("0", "01", "1000", "1e2", "1+1", "1\n", "9" * 100):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.trim(bad)
        self.assertTrue(first.exists())
        self.assertTrue(last.exists())

    def test_pressure_stops_when_space_recovers_and_never_drops_the_newest(self):
        dirs = [self.create(i) for i in range(4)]
        self.lock(dirs[0])
        with patch.object(cache, "free_bytes", side_effect=lambda _: 0 if dirs[1].exists() else 90):
            self.trim("999", want=72)
        self.assertEqual([d.exists() for d in dirs], [True, False, True, True])
        with patch.object(cache, "free_bytes", return_value=0):
            self.assertIn("less space", self.trim("999", want=72))
        self.assertEqual([d.exists() for d in dirs], [True, False, False, True])

    def test_unknown_layouts_symlinks_and_unexpected_files_survive(self):
        regular = self.create(1)
        self.lock(self.create(100))
        outside = self.base / "elsewhere"
        outside.mkdir()
        precious = outside / ("a" * 32 + ".tfs")
        precious.write_bytes(b"untouched")
        (self.root / ("a" * 16)).symlink_to(outside, target_is_directory=True)
        linked_rank = self.root / ("b" * 16)
        linked_rank.mkdir()
        (linked_rank / "rank0").symlink_to(outside, target_is_directory=True)
        (self.create(2) / "notes.txt").write_bytes(b"mine")
        (self.create(3) / ("b" * 32 + ".tmp")).mkdir()
        (self.create(4) / ("b" * 32 + ".tfs")).symlink_to(precious)
        (self.create(5).parent / "extra").mkdir()
        self.create(6, "rank1")
        (self.create(7) / ("b" * 32 + ".tfs")).hardlink_to(precious)
        (self.root / "notes").mkdir()
        before = set(self.root.iterdir())
        self.trim("1")
        self.assertEqual(set(self.root.iterdir()), before - {regular.parent})
        self.assertEqual(precious.read_bytes(), b"untouched")
        self.assertTrue((self.root / ("a" * 16)).is_symlink())
        self.assertTrue((linked_rank / "rank0").is_symlink())

    def test_new_lock_or_folder_replacement_between_scan_and_removal(self):
        old, swapped = self.create(1), self.create(2)
        with cache.directory(self.root) as fd:
            entries = cache.inventory(fd, "rank0")
            self.lock(old)
            swapped.rename(self.base / "original")
            swapped.symlink_to(self.base / "original", target_is_directory=True)
            self.assertFalse(cache.remove_idle(fd, "rank0", entries[1]))
            with self.assertRaises(OSError):
                cache.remove_idle(fd, "rank0", entries[0])
        self.assertEqual(len(list(old.iterdir())), 2)
        self.assertEqual(len(list(swapped.iterdir())), 2)


class Startup(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / "scripts").mkdir()
        for item in ("nodes.sh", "config.sh", "memavail.sh", "session_cache.py"):
            shutil.copy2(ROOT / "scripts" / item, self.root / "scripts")

    def commands(self, **values):
        # Replace both transports with argument recorders before calling the real launch helper.
        script = """
            source scripts/config.sh
            source scripts/nodes.sh
            check_session_disk_knobs
            _docker_bounded() {
                cmp - scripts/session_cache.py || return 1
                [[ -z "${FAIL_LOCAL:-}" ]] || return 1
                echo "local $*"
            }
            worker() { cmp - scripts/session_cache.py || return 1; echo "peer $*"; }
            echo "$SESSION_DISK_KEEP $SESSION_ASYNC"
            session_cache_check
        """
        env = dict(HOME=str(self.root), PATH=os.environ["PATH"], IMAGE="fixture", CONTAINER_NAME="test")
        result = subprocess.run(["bash", "-euc", script], env={**env, **values}, cwd=self.root,
                                capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        if values.get("FAIL_LOCAL"):
            self.assertIn("could not finish session cache cleanup on rank 0", result.stderr)
        return result.stdout.splitlines()

    def test_safe_default_disabled_and_dry_runs(self):
        self.assertEqual(self.commands(SESSION_DISK_KEEP="all"), ["all 1"])
        self.assertEqual(self.commands(SESSION_DISK_KEEP="", SESSION_DISK="0"), ["2 0"])
        self.assertEqual(len(self.commands()), 3)
        for setting in (dict(DRY_RUN="1"), dict(SESSIONS="0"), dict(SESSION_DISK="0"), dict(PROFILE="sprint"),
                        dict(PROFILE="rb-quality")):
            self.assertEqual(len(self.commands(SESSION_DISK_KEEP="1", **setting)), 1)

    def test_one_rank_failure_warns_and_the_other_rank_still_runs(self):
        lines = self.commands(SESSION_DISK_KEEP="1", FAIL_LOCAL="1")
        self.assertEqual(lines, ["1 1", "peer 1 docker exec -i test python3 -I -S - 1 1 64 8"])

    def test_both_existing_mounts_get_the_numeric_limit_and_actual_floor(self):
        for keep in ("1", "999"):
            lines = self.commands(SESSION_DISK_KEEP=keep, SESSION_DISK_GIB="32.5", TF_DSV41_SESSION_DISK_FLOOR_GIB="0")
            self.assertEqual(lines[1:], [
                f"local exec -i test python3 -I -S - 0 {keep} 32.5 0",
                f"peer 1 docker exec -i test python3 -I -S - 1 {keep} 32.5 0"])
        self.assertTrue(self.commands(SESSION_DISK_KEEP="2")[-1].endswith("1 2 64 8"))


if __name__ == "__main__":
    unittest.main()
