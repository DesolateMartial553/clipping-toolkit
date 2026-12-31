#!/usr/bin/env bash
# Install the /clipper skill + command for OpenCode (always) and Claude Code (if you use it).
# Run from the toolkit folder:  ./install-skill.sh
set -euo pipefail
cd "$(dirname "$0")"

oc="${XDG_CONFIG_HOME:-$HOME/.config}/opencode"
mkdir -p "$oc/skills/clipper" "$oc/commands"
cp claude-skill/clipper/SKILL.md "$oc/skills/clipper/SKILL.md"
cp opencode/commands/clipper.md "$oc/commands/clipper.md"
echo "OpenCode: installed skill + /clipper command in $oc"

if [ -d "$HOME/.claude" ] || command -v claude >/dev/null 2>&1; then
  mkdir -p "$HOME/.claude/skills/clipper"
  cp claude-skill/clipper/SKILL.md "$HOME/.claude/skills/clipper/SKILL.md"
  echo "Claude Code: installed skill in $HOME/.claude/skills/clipper (type /clipper)"
fi

echo
echo "Next: edit the brand/handle lines at the top of the skill (or tell the assistant),"
echo "then start it from this folder:  cd $(pwd) && opencode   and type /clipper"
