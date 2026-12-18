#!/usr/bin/env bash
# Pro toolkit installer for macOS / Linux.
# Safe to run twice: it never overwrites a file you already have (use --force to update skills and playbooks).
set -euo pipefail

FORCE=0
[ "${1:-}" = "--force" ] && FORCE=1

HERE="$(cd "$(dirname "$0")" && pwd)"
CLAUDE="$HOME/.claude"
TK="$CLAUDE/toolkit"

copy_dir () {  # copy_dir <src> <dst>
  local src="$1" dst="$2"
  if [ -e "$dst" ] && [ $FORCE -eq 0 ]; then
    echo "  skip (exists): $dst"
  else
    rm -rf "$dst"; mkdir -p "$(dirname "$dst")"; cp -R "$src" "$dst"; echo "  ok: $dst"
  fi
}

echo "1/6 Folders"
mkdir -p "$CLAUDE/skills" "$CLAUDE/agents" "$TK"

echo "2/6 Company profile"
if [ -f "$TK/company-profile.md" ]; then
  echo "  skip (exists): $TK/company-profile.md"
else
  cp "$HERE/company-profile.template.md" "$TK/company-profile.md"; echo "  ok: $TK/company-profile.md (fill it with /new-company-setup)"
fi
cp "$HERE/company-profile.template.md" "$TK/company-profile.template.md"

echo "3/6 Playbooks, templates, code"
for d in playbooks code templates; do [ -d "$HERE/$d" ] && copy_dir "$HERE/$d" "$TK/$d"; done
for f in README.md LESSONS-LEARNED.md; do [ -f "$HERE/$f" ] && cp "$HERE/$f" "$TK/$f"; done

echo "4/6 Skills (mine + generic ones)"
for s in "$HERE"/skills/*/ "$HERE"/vendor-skills/*/; do
  [ -d "$s" ] || continue
  copy_dir "${s%/}" "$CLAUDE/skills/$(basename "$s")"
done

echo "5/6 Agents and hooks"
if [ -d "$HERE/claude/agents" ]; then
  for a in "$HERE"/claude/agents/*.md; do
    [ -f "$CLAUDE/agents/$(basename "$a")" ] && [ $FORCE -eq 0 ] && { echo "  skip: $(basename "$a")"; continue; }
    cp "$a" "$CLAUDE/agents/"; echo "  ok: agents/$(basename "$a")"
  done
fi
[ -d "$HERE/claude/hooks" ] && copy_dir "$HERE/claude/hooks" "$TK/hooks"
[ -d "$HERE/claude/scheduled-tasks" ] && copy_dir "$HERE/claude/scheduled-tasks" "$TK/scheduled-tasks"

echo "6/6 Tell Claude about the toolkit (~/.claude/CLAUDE.md)"
MARK="# pro-toolkit"
touch "$CLAUDE/CLAUDE.md"
if grep -q "^$MARK" "$CLAUDE/CLAUDE.md"; then
  echo "  skip (already there)"
else
  cat >> "$CLAUDE/CLAUDE.md" <<'EOF'

# pro-toolkit
- My work toolkit lives in ~/.claude/toolkit. Before any customer success, growth, data, content or outreach task, read ~/.claude/toolkit/company-profile.md. If it is still mostly `?`, suggest /new-company-setup first.
- Playbooks: ~/.claude/toolkit/playbooks (00-cross-workflows.md is the map). Lessons: ~/.claude/toolkit/LESSONS-LEARNED.md.
- Never send an email, post or publish anything without my explicit yes. Plain language, short sentences.
EOF
  echo "  ok"
fi

echo
echo "Done. Next:"
echo "  - Open Claude Code in your work folder and type: /new-company-setup"
echo "  - Optional session export hook: python3 \"$TK/hooks/add_hook.py\""
echo "  - Optional data scripts: cd \"$TK/code\" && python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt && python run_weekly.py --demo"
