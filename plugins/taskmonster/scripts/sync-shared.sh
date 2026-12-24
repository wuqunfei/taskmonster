#!/usr/bin/env bash
# Copy the shared references and script into every skill folder.
# Each skill must be self-contained, because agents install skills one folder at a time.
# Edit the files in shared/ and re-run this; never edit the copies.
set -euo pipefail
cd "$(dirname "$0")/.."
for skill in skills/*/; do
  name=$(basename "$skill")
  mkdir -p "$skill/references"
  cp shared/conventions.md "$skill/references/conventions.md"
  if [ "$name" != "tm-prd" ]; then
    cp shared/github.md "$skill/references/github.md"
    mkdir -p "$skill/scripts"
    cp shared/tm_stories.py "$skill/scripts/tm_stories.py"
    chmod +x "$skill/scripts/tm_stories.py"
  fi
done
echo "Shared files synced into $(ls -d skills/*/ | wc -l | tr -d ' ') skills."
