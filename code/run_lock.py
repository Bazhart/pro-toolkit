"""A lock file so two scheduled runs never work at the same time.

Why: a late Monday run and the next scheduled run can overlap. Two copies
rebuilding the same files at once is how files get corrupted.

Use it in code:

    from run_lock import RunLock, LockBusy
    with RunLock("state/run.lock"):
        ...  # only one copy of this block runs at a time

or from a terminal / a scheduled task:

    python run_lock.py acquire --mode WEEKLY   # exit 0 = go ahead, exit 3 = another run is going on
    python run_lock.py release                 # always at the end, even after an error
    python run_lock.py status

How it works (same on Windows and macOS): the lock is a small file created with
"create only if it does not exist", which the operating system does atomically.
It holds who took it and when. If a run crashed and left the file behind, the
lock is considered STALE after `stale_minutes` and the next run takes it over.
"""

from __future__ import annotations

import argparse
import json
import os
import socket
import time
from datetime import datetime
from pathlib import Path

BUSY_EXIT = 3  # exit code used by run_weekly.py when another run holds the lock


class LockBusy(RuntimeError):
    """Another run holds the lock."""


class RunLock:
    def __init__(self, path: str | Path, stale_minutes: float = 120, label: str = "run"):
        self.path = Path(path)
        self.stale_seconds = stale_minutes * 60
        self.label = label
        self.held = False

    def info(self) -> dict:
        try:
            return json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}

    def age_seconds(self) -> float:
        return time.time() - self.path.stat().st_mtime

    def acquire(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        for _attempt in range(2):
            try:
                fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            except FileExistsError:
                try:
                    age = self.age_seconds()
                except FileNotFoundError:
                    continue  # released between our two calls: try again
                if age < self.stale_seconds:
                    who = self.info()
                    raise LockBusy(f"Another {who.get('label', 'run')} started at {who.get('started', '?')} "
                                   f"on {who.get('host', '?')} ({age / 60:.0f} min ago) is still running.")
                # Left behind by a crashed run: take it over.
                self.path.unlink(missing_ok=True)
                continue
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                json.dump({"label": self.label, "pid": os.getpid(), "host": socket.gethostname(),
                           "started": datetime.now().isoformat(timespec="seconds")}, handle)
            self.held = True
            return
        raise LockBusy("Could not take the lock (another run took it at the same moment).")

    def release(self) -> None:
        if self.held:
            self.path.unlink(missing_ok=True)
            self.held = False

    def __enter__(self) -> "RunLock":
        self.acquire()
        return self

    def __exit__(self, *exc) -> None:
        self.release()  # always, even after a crash inside the block


def main(argv=None) -> int:
    from common import load_config, path_of

    parser = argparse.ArgumentParser(description="Inspect or clear the run lock.")
    parser.add_argument("action", choices=["acquire", "release", "status"])
    parser.add_argument("--mode", default="manual", help="a label saved in the lock, e.g. WEEKLY or DAILY")
    parser.add_argument("--stale-minutes", type=float, default=120)
    parser.add_argument("--config")
    args = parser.parse_args(argv)
    path = path_of(load_config(args.config), "state_dir") / "run.lock"
    lock = RunLock(path, args.stale_minutes, args.mode)
    if args.action == "acquire":
        try:
            lock.acquire()
        except LockBusy as busy:
            print(f"BUSY: {busy} Do nothing and report that this run was skipped.")
            return BUSY_EXIT
        print(f"Lock taken ({args.mode}). Run 'python run_lock.py release' at the end, even after an error.")
        return 0
    if not path.exists():
        print("Free: no run is going on.")
        return 0
    if args.action == "status":
        info = lock.info()
        print(f"Held by {info.get('label', '?')} since {info.get('started', '?')} on {info.get('host', '?')} "
              f"({lock.age_seconds() / 60:.0f} min).")
    else:
        path.unlink(missing_ok=True)
        print("Lock removed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
