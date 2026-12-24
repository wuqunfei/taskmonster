#!/usr/bin/env bash
# Install the taskmonster skills for an agent that reads Agent Skills (SKILL.md) folders.
#
#   ./install.sh codex   [--project]   -> ~/.agents/skills   (or ./.agents/skills)
#   ./install.sh kimi    [--project]   -> ~/.kimi/skills     (or ./.kimi/skills)
#   ./install.sh claude  [--project]   -> ~/.claude/skills   (or ./.claude/skills)
#
# --project installs into the current directory's repository instead of your home.
# Claude Code users can instead run: /plugin marketplace add wuqunfei/taskmonster
set -euo pipefail
src="$(cd "$(dirname "$0")" && pwd)/skills"
agent="${1:-}"; scope="${2:-}"
case "$agent" in
  codex)  user_dir="$HOME/.agents/skills"; proj_dir=".agents/skills" ;;
  kimi)   user_dir="$HOME/.kimi/skills";   proj_dir=".kimi/skills" ;;
  claude) user_dir="$HOME/.claude/skills"; proj_dir=".claude/skills" ;;
  *) echo "Usage: $0 {codex|kimi|claude} [--project]" >&2; exit 2 ;;
esac
if [ "$scope" = "--project" ]; then dest="$proj_dir"; else dest="$user_dir"; fi
mkdir -p "$dest"
for skill in "$src"/*/; do
  name=$(basename "$skill")
  rm -rf "${dest:?}/$name"
  cp -R "$skill" "$dest/$name"
done
echo "Installed $(ls -d "$src"/*/ | wc -l | tr -d ' ') taskmonster skills into $dest"
