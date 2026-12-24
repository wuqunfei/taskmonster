#!/usr/bin/env bash
# Developer commands, run through uv (https://docs.astral.sh/uv/). Same checks as CI.
#
#   scripts/dev.sh setup    install the dev tools (ruff) and the pre-commit hook
#   scripts/dev.sh lint     ruff check + ruff format --check
#   scripts/dev.sh format   fix lint findings and format the code
#   scripts/dev.sh test     unit tests
#   scripts/dev.sh check    manifests, skill names, shared copies in sync, install.sh
#   scripts/dev.sh all      lint + test + check (what CI runs)
set -euo pipefail
cd "$(dirname "$0")/.."

command -v uv >/dev/null || {
  echo "uv is not installed. See https://docs.astral.sh/uv/getting-started/installation/" >&2
  exit 1
}

case "${1:-help}" in
  setup)
    uv sync
    uv run pre-commit --version >/dev/null 2>&1 \
      && uv run pre-commit install \
      || echo "pre-commit not installed; skipping the git hook (uv tool install pre-commit)"
    ;;
  lint)
    uv run ruff check .
    uv run ruff format --check .
    ;;
  format)
    uv run ruff check --fix .
    uv run ruff format .
    ;;
  test)
    uv run --no-dev python -m unittest discover -s plugins/taskmonster/tests -v
    ;;
  check)
    plugins/taskmonster/scripts/check.sh
    ;;
  all)
    "$0" lint
    "$0" test
    "$0" check
    ;;
  help | -h | --help)
    sed -n '2,9p' "$0" | sed 's/^# \{0,1\}//'
    ;;
  *)
    echo "Unknown command: $1 (try: scripts/dev.sh help)" >&2
    exit 2
    ;;
esac
