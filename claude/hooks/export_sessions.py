"""Save Claude Code sessions as readable markdown files. Works on Windows and macOS.

Installed as a SessionEnd hook by add_hook.py (optional). Nothing is sent anywhere:
it only reads ~/.claude/projects/*/*.jsonl and writes .md files on this computer.

Settings (first one found wins):
  1. env var CLAUDE_EXPORT_CONFIG = path to a JSON config file
  2. export_sessions.config.json next to this script
  3. ~/.claude/toolkit/export_sessions.config.json
Env var CLAUDE_EXPORT_DIR, if set, overrides "out_dir".

Config file (all keys optional):
{
  "out_dir": "~/Claude-conversations/work",       # default folder for sessions
  "routes": [                                      # send some sessions to another folder
    {"folder": "~/Claude-conversations/personal",  #   e.g. job search, private projects
     "words": ["cover letter", "job application"]}
  ],
  "private_words": ["divorce", "medical"],        # sessions with these words are NOT exported
  "flag_dir": "~/graphify-out"                    # where to drop the .needs_update flag (default: out_dir)
}
Words are matched case-insensitively against the session title and the user's prompts.

Usage:
  python export_sessions.py --all            # export every past session
  python export_sessions.py <file.jsonl>...  # specific transcripts
  (no args, JSON on stdin)                   # SessionEnd hook mode

Keeps user prompts and Claude replies, shows tool calls as one-liners,
drops thinking and raw tool output, and masks secrets (keys, tokens, passwords).
A failure never blocks the session: errors go to _skipped.txt.
"""
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

HOME = Path.home()
PROJECTS = HOME / ".claude" / "projects"
SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_OUT = HOME / "Claude-conversations"


def _path(value):
    return Path(os.path.expandvars(str(value))).expanduser()


def _words_regex(words):
    words = [str(w).strip() for w in (words or []) if str(w).strip()]
    return re.compile("|".join(re.escape(w) for w in words), re.I) if words else None


def find_config():
    candidates = []
    if os.environ.get("CLAUDE_EXPORT_CONFIG"):
        candidates.append(_path(os.environ["CLAUDE_EXPORT_CONFIG"]))
    candidates += [SCRIPT_DIR / "export_sessions.config.json",
                   HOME / ".claude" / "toolkit" / "export_sessions.config.json"]
    for c in candidates:
        if c.exists():
            try:
                return json.loads(c.read_text(encoding="utf-8-sig"))
            except ValueError:
                return {}
    return {}


def load_config():
    cfg = find_config()
    out = _path(os.environ.get("CLAUDE_EXPORT_DIR") or cfg.get("out_dir") or DEFAULT_OUT)
    routes = []
    for r in cfg.get("routes", []) or []:
        rx = _words_regex(r.get("words"))
        if rx and r.get("folder"):
            routes.append((rx, _path(r["folder"])))
    private = _words_regex(cfg.get("private_words"))
    flag_dir = _path(cfg["flag_dir"]) if cfg.get("flag_dir") else out
    return out, routes, private, flag_dir


OUT, ROUTES, PRIVATE_RE, FLAG_DIR = load_config()
SKIP_LOG = OUT / "_skipped.txt"
ALL_FOLDERS = [OUT] + [folder for _, folder in ROUTES]

SECRET_PATTERNS = [
    (re.compile(r"sk-[A-Za-z0-9_\-]{16,}"), "[REDACTED_KEY]"),                  # AI provider keys
    (re.compile(r"\b(sk|pk|rk)_(live|test)_[A-Za-z0-9]{16,}"), "[REDACTED_KEY]"),  # payment keys
    (re.compile(r"\bsk_[A-Za-z0-9]{20,}"), "[REDACTED_KEY]"),
    (re.compile(r"\bgsk_[A-Za-z0-9]{20,}"), "[REDACTED_KEY]"),
    (re.compile(r"\bxkeysib-[A-Za-z0-9\-]{20,}"), "[REDACTED_KEY]"),          # email-service keys
    (re.compile(r"\bSG\.[A-Za-z0-9_\-]{16,}\.[A-Za-z0-9_\-]{16,}"), "[REDACTED_KEY]"),
    (re.compile(r"\b(ghp|gho|ghs|ghu|github_pat)_[A-Za-z0-9_]{20,}"), "[REDACTED_TOKEN]"),
    (re.compile(r"\bglpat-[A-Za-z0-9_\-]{20,}"), "[REDACTED_TOKEN]"),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "[REDACTED_AWS_KEY]"),
    (re.compile(r"\bAIza[0-9A-Za-z_\-]{30,}"), "[REDACTED_KEY]"),
    (re.compile(r"\bxox[abprs]-[A-Za-z0-9\-]{10,}"), "[REDACTED_TOKEN]"),
    (re.compile(r"\bntn_[A-Za-z0-9]{30,}"), "[REDACTED_TOKEN]"),
    (re.compile(r"eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{5,}"), "[REDACTED_JWT]"),
    (re.compile(r"(?i)(bearer\s+)[A-Za-z0-9._\-]{16,}"), r"\1[REDACTED]"),
    (re.compile(r"(?i)\b(password|passwd|pwd|secret|api[_-]?key|token|client[_-]?secret)(\s*[:=]\s*)(\S{4,})"),
     r"\1\2[REDACTED]"),
    (re.compile(r"(?i)(https?://)[^\s:/@]+:[^\s@/]+@"), r"\1[REDACTED]@"),     # user:password@host
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z ]*PRIVATE KEY-----"),
     "[REDACTED_PRIVATE_KEY]"),
]

NOISE_PREFIXES = ("<task-notification", "<local-command", "<command-name", "<command-message",
                  "<bash-", "<system-reminder", "[SYSTEM NOTIFICATION", "Caveat:")


def mask(text):
    for rx, repl in SECRET_PATTERNS:
        text = rx.sub(repl, text)
    return text


def clean_user_text(text):
    text = re.sub(r"<system-reminder[^>]*>[\s\S]*?</system-reminder[^>]*>", "", text)
    text = re.sub(r"<(local-command-\w+|command-\w+)>[\s\S]*?</\1>", "", text)
    text = text.strip()
    if not text or text.startswith(NOISE_PREFIXES):
        return ""
    return text


def tool_line(block):
    name = block.get("name", "tool")
    inp = block.get("input") or {}
    hint = inp.get("description") or inp.get("file_path") or inp.get("path") or inp.get("url") \
        or inp.get("pattern") or inp.get("query") or inp.get("skill") or ""
    hint = str(hint).replace("\n", " ")[:160]
    return f"- _[{name}{': ' + hint if hint else ''}]_"


def convert(path):
    title, cwd, first_ts = None, None, None
    turns = []
    with path.open(encoding="utf-8", errors="replace") as fh:
        for line in fh:
            try:
                o = json.loads(line)
            except ValueError:
                continue
            t = o.get("type")
            if t == "custom-title" and o.get("customTitle"):
                title = o["customTitle"]
            if o.get("cwd") and not cwd:
                cwd = o["cwd"]
            if o.get("timestamp") and not first_ts:
                first_ts = o["timestamp"]
            if t not in ("user", "assistant") or o.get("isMeta") or o.get("isSidechain"):
                continue
            content = (o.get("message") or {}).get("content")
            if t == "user":
                if isinstance(content, list):
                    content = "\n".join(b.get("text", "") for b in content if b.get("type") == "text")
                if isinstance(content, str):
                    txt = clean_user_text(content)
                    if txt:
                        turns.append(("user", txt))
            else:
                if not isinstance(content, list):
                    continue
                parts = []
                for b in content:
                    if b.get("type") == "text" and b.get("text", "").strip():
                        parts.append(b["text"].strip())
                    elif b.get("type") == "tool_use":
                        parts.append(tool_line(b))
                if parts:
                    if turns and turns[-1][0] == "assistant":
                        turns[-1] = ("assistant", turns[-1][1] + "\n" + "\n".join(parts))
                    else:
                        turns.append(("assistant", "\n".join(parts)))
    return title, cwd, first_ts, turns


def remove_old_copies(sid):
    """A session is saved once: delete older copies in every export folder."""
    for folder in ALL_FOLDERS:
        if folder.exists():
            for old in folder.glob(f"*_{sid[:8]}.md"):
                old.unlink()


def export(path, log):
    title, cwd, ts, turns = convert(path)
    user_text = "\n".join(t for r, t in turns if r == "user")
    if not user_text.strip():
        return None
    sid = path.stem
    haystack = user_text + " " + (title or "")
    if PRIVATE_RE and PRIVATE_RE.search(haystack):
        log.append(f"{sid}\tprivate word found, not exported")
        remove_old_copies(sid)  # never keep an older copy of a private session
        return None
    out_dir = OUT
    for rx, folder in ROUTES:
        if rx.search(haystack):
            out_dir = folder
            break
    date = (ts or "")[:10] or datetime.fromtimestamp(path.stat().st_mtime).strftime("%Y-%m-%d")
    if not title:
        first = next(t for r, t in turns if r == "user")
        title = mask(first.splitlines()[0])[:70]  # mask BEFORE cutting, so no half key survives
    title = mask(title)
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:60] or "session"
    lines = [f"# Claude Code session: {title}", "",
             f"- Date: {date}", f"- Working directory: {mask(cwd or 'unknown')}", f"- Session id: {sid}", ""]
    for role, text in turns:
        lines += [f"## {'User' if role == 'user' else 'Claude'}", "", mask(text), ""]
    remove_old_copies(sid)
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"{date}_{slug}_{sid[:8]}.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    return out


def main():
    log = []
    if len(sys.argv) > 1 and sys.argv[1] == "--all":
        paths = [p for d in PROJECTS.iterdir() if d.is_dir() for p in d.glob("*.jsonl")] \
            if PROJECTS.exists() else []
    elif len(sys.argv) > 1:
        paths = [Path(a) for a in sys.argv[1:]]
    else:
        try:
            hook = json.load(sys.stdin)
        except ValueError:
            hook = {}
        paths = [Path(hook["transcript_path"])] if hook.get("transcript_path") else []
    written = []
    for p in paths:
        try:
            r = export(p, log)
            if r:
                written.append(r)
        except Exception as e:  # never break the session on export failure
            log.append(f"{p.stem}\terror: {e!r}")
    try:
        if log:
            OUT.mkdir(parents=True, exist_ok=True)
            with SKIP_LOG.open("a", encoding="utf-8") as f:
                f.write("\n".join(f"{datetime.now():%Y-%m-%d %H:%M}\t{l}" for l in log) + "\n")
        if written:
            FLAG_DIR.mkdir(parents=True, exist_ok=True)
            (FLAG_DIR / ".needs_update").touch()  # tells the graph tool that new sessions exist
    except OSError:
        pass
    if len(sys.argv) > 1:
        print(f"exported {len(written)}, skipped/errors {len(log)} -> {OUT}")


if __name__ == "__main__":
    main()
