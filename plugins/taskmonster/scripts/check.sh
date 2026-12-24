#!/usr/bin/env bash
# Repository consistency checks, shared by `scripts/dev.sh check` and CI.
#   - manifests are valid JSON and the plugin and marketplace versions agree
#   - every skill folder has a SKILL.md whose name matches its folder
#   - the copies of shared/ inside the skills are up to date
#   - install.sh installs every skill for every agent, and rejects a bad agent name
set -euo pipefail
root="$(cd "$(dirname "$0")/../../.." && pwd)"
plugin="$root/plugins/taskmonster"
fail() { echo "FAIL: $*" >&2; exit 1; }

echo "== manifests"
python3 - "$root" <<'PY'
import json, sys
root = sys.argv[1]
plugin = json.load(open(f"{root}/plugins/taskmonster/.claude-plugin/plugin.json"))
market = json.load(open(f"{root}/.claude-plugin/marketplace.json"))
versions = {plugin["version"], market["plugins"][0]["version"]}
if len(versions) != 1:
    sys.exit(f"FAIL: plugin.json and marketplace.json versions differ: {sorted(versions)}")
print("version", versions.pop())
PY

echo "== skills"
count=0
for dir in "$plugin"/skills/*/; do
  name=$(basename "$dir")
  [ -f "$dir/SKILL.md" ] || fail "$name has no SKILL.md"
  grep -q "^name: $name\$" "$dir/SKILL.md" || fail "$name/SKILL.md: 'name:' does not match the folder"
  grep -q "^description: " "$dir/SKILL.md" || fail "$name/SKILL.md has no description"
  count=$((count + 1))
done
echo "$count skills"

echo "== shared copies in sync"
snapshot=$(mktemp -d)
trap 'rm -rf "$snapshot"' EXIT
cp -R "$plugin/skills" "$snapshot/skills"
"$plugin/scripts/sync-shared.sh" >/dev/null
diff -r "$snapshot/skills" "$plugin/skills" >/dev/null \
  || fail "skill copies were out of date; scripts/sync-shared.sh has now updated them, commit the result"

echo "== install.sh"
for agent in codex kimi claude; do
  home=$(mktemp -d)
  HOME="$home" "$plugin/install.sh" "$agent" >/dev/null
  installed=$(find "$home" -name SKILL.md | wc -l | tr -d ' ')
  [ "$installed" = "$count" ] || fail "install.sh $agent installed $installed of $count skills"
  rm -rf "$home"
done
if "$plugin/install.sh" bogus >/dev/null 2>&1; then fail "install.sh accepted an unknown agent"; fi
echo "ok"
