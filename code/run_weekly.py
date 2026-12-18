"""The whole weekly routine in one command.

    python run_weekly.py --demo          # try it with fictional data (nothing to set up)
    python run_weekly.py                 # your real data, with config.toml
    python run_weekly.py --as-of 2026-12-14
    python run_weekly.py --no-lock       # only if you already ran: python run_lock.py acquire

Steps, in order:
    lock -> warehouse -> health -> feedback -> outreach (DRY RUN) -> dashboards -> check_team_build

Nothing is ever sent from here: outreach only writes drafts. To send, read the
drafts, then run `python outreach.py --send` yourself.

Exit codes: 0 = all good, 1 = something failed (read logs/), 3 = another run was going on.
A log of every run is written to logs/run_<date>_<time>.log.
"""

from __future__ import annotations

import argparse
import contextlib
import traceback

import check_team_build
import dashboard
import feedback
import health
import outreach
import warehouse
from common import as_of_date, close_logger, get_logger, load_config, path_of
from run_lock import BUSY_EXIT, LockBusy, RunLock

DEMO_PATHS = {"paths": {"data_dir": "demo/data", "output_dir": "demo/output", "state_dir": "demo/state"},
              "adapters": {"usage": "csv", "directory": "csv", "crm": "csv", "feedback": "csv", "email": "csv"}}


def run(cfg: dict, as_of=None, demo: bool = False, use_lock: bool = True) -> int:
    log = get_logger(cfg)
    lock = RunLock(path_of(cfg, "state_dir") / "run.lock", label="weekly run") if use_lock else contextlib.nullcontext()
    try:
        with lock:
            log.info("=== Weekly run for %s%s ===", cfg["company"]["name"], " (DEMO, fictional data)" if demo else "")
            if demo:
                from demo.make_demo_data import write_demo_data
                write_demo_data(path_of(cfg, "data_dir"), as_of)
                log.info("Demo data written to %s", path_of(cfg, "data_dir"))
            warehouse.build(cfg, as_of, log)
            health.run(cfg, log)
            feedback.run(cfg, log)
            outreach.run(cfg, send=False, log=log)
            team = dashboard.build(cfg, team=True, log=log)
            dashboard.build(cfg, team=False, log=log)
            code = check_team_build.check(team, cfg)
            if code:
                log.error("The team dashboard leaks sensitive data: do NOT share it. Fix [team_build] in the config.")
                return 1
            log.info("=== Done. Open %s ===", team)
            return 0
    except LockBusy as busy:
        log.warning("Skipped: %s", busy)
        return BUSY_EXIT
    except Exception as exc:  # log everything, so a scheduled run leaves a trace
        log.error("FAILED: %s\n%s", exc, traceback.format_exc())
        return 1
    finally:
        close_logger()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Run the whole weekly routine.")
    parser.add_argument("--config", help="config file (default: config.toml, else config.example.toml)")
    parser.add_argument("--demo", action="store_true", help="use fictional demo data (demo/data, demo/output)")
    parser.add_argument("--as-of", help="pretend today is this date (YYYY-MM-DD)")
    parser.add_argument("--no-lock", action="store_true",
                        help="do not take the run lock (the scheduled task already took it with run_lock.py acquire)")
    args = parser.parse_args(argv)
    cfg = load_config(args.config, DEMO_PATHS if args.demo else None)
    return run(cfg, as_of_date(args.as_of), demo=args.demo, use_lock=not args.no_lock)


if __name__ == "__main__":
    raise SystemExit(main())
