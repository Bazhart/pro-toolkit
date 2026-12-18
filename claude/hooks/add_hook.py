"""Add (or remove) the session-export hook in Claude Code's settings.json. Windows and macOS.

Usage (all options have defaults):
  python add_hook.py
  python add_hook.py --out-dir "~/Claude-conversations/work" \
                     --personal-dir "~/Claude-conversations/personal" \
                     --personal-words "cover letter" "job application" \
                     --private-words "health" \
                     --flag-dir "~/graphify-out"
  python add_hook.py --remove

Options:
  --settings   Claude Code settings file (default ~/.claude/settings.json)
  --python     Python to run the hook with (default: the Python running this script)
  --script     export_sessions.py to hook (default: the one next to this file,
               e.g. ~/.claude/toolkit/hooks/export_sessions.py after install)

What it does:
- Backs up settings.json first (settings.json.bak-<date>). Stops if settings.json is not valid JSON.
- Adds ONE SessionEnd hook entry. Does nothing if this script is already hooked.
- Writes export_sessions.config.json next to export_sessions.py (keeps existing routes and words
  unless you pass new ones).
"""
import argparse
import json
import shutil
import sys
from datetime import datetime
from pathlib import Path

HOME = Path.home()


def expand(p):
    return str(Path(p).expanduser())


def read_json(path):
    if not path.exists():
        return {}
    raw = path.read_text(encoding="utf-8-sig").strip()  # utf-8-sig: also reads a file saved with a BOM
    return json.loads(raw) if raw else {}


def backup(path):
    if path.exists():
        shutil.copy2(path, path.with_name(f"{path.name}.bak-{datetime.now():%Y%m%d-%H%M%S}"))


def is_our_hook(h, script):
    return script in str(h.get("command", "")) or script in (h.get("args") or [])


def write_config(script, args):
    cfg_path = Path(script).with_name("export_sessions.config.json")
    try:
        cfg = read_json(cfg_path)
    except ValueError:
        cfg = {}
    if args.out_dir:
        cfg["out_dir"] = args.out_dir
    cfg.setdefault("out_dir", "~/Claude-conversations/work")
    if args.personal_dir and args.personal_words:
        cfg["routes"] = [{"folder": args.personal_dir, "words": args.personal_words}]
    cfg.setdefault("routes", [])
    if args.private_words is not None:
        cfg["private_words"] = args.private_words
    cfg.setdefault("private_words", [])
    if args.flag_dir:
        cfg["flag_dir"] = args.flag_dir
    cfg_path.parent.mkdir(parents=True, exist_ok=True)
    cfg_path.write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8")
    return cfg


def main():
    ap = argparse.ArgumentParser(description="Install the Claude Code session-export hook.")
    ap.add_argument("--settings", default=str(HOME / ".claude" / "settings.json"))
    ap.add_argument("--python", default=sys.executable)
    ap.add_argument("--script", default=str(Path(__file__).resolve().with_name("export_sessions.py")))
    ap.add_argument("--out-dir")
    ap.add_argument("--personal-dir")
    ap.add_argument("--personal-words", nargs="*")
    ap.add_argument("--private-words", nargs="*")
    ap.add_argument("--flag-dir")
    ap.add_argument("--remove", action="store_true", help="take the hook out of settings.json")
    args = ap.parse_args()

    settings = Path(expand(args.settings))
    script = str(Path(expand(args.script)).resolve())
    if not args.remove and not Path(script).exists():
        sys.exit(f"export_sessions.py not found at {script}. Copy it there first.")

    data = read_json(settings)  # raises if settings.json is broken: we never overwrite it then
    hooks = data.setdefault("hooks", {})
    groups = hooks.setdefault("SessionEnd", [])

    if args.remove:
        kept = []
        for g in groups:
            g["hooks"] = [h for h in g.get("hooks", []) if not is_our_hook(h, script)]
            if g["hooks"]:
                kept.append(g)
        hooks["SessionEnd"] = kept
        if not kept:
            del hooks["SessionEnd"]
        backup(settings)
        settings.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        print("hook removed (exported files were kept)")
        return

    cfg = write_config(script, args)
    for g in groups:
        for h in g.get("hooks", []):
            if is_our_hook(h, script):
                print(f"hook already installed; config updated, sessions go to {cfg['out_dir']}")
                return

    command = f'"{args.python}" -I "{script}"'
    groups.append({"hooks": [{"type": "command", "command": command, "timeout": 30}]})
    backup(settings)
    settings.parent.mkdir(parents=True, exist_ok=True)
    settings.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"hook added; sessions will be saved in {cfg['out_dir']}")
    print("Start a new Claude Code session for the hook to load.")


if __name__ == "__main__":
    main()
