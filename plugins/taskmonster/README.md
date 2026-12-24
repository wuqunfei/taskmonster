# 👹 taskmonster

Seven agent skills that take work from an idea to a prioritised, dependency-aware
backlog on GitHub Issues: `/tm-prd` → `/tm-story` → `/tm-deps` → `/tm-analysis` →
`/tm-plan` → `/tm-next`, plus `/tm-list` any time.

📖 Full guide, flow diagrams and a worked example: see the
[repository README](../../README.md).

## 📦 Install

| Agent | Command | Invoke with |
|---|---|---|
| Claude Code | `/plugin marketplace add wuqunfei/taskmonster`, then `/plugin install taskmonster@taskmonster` | `/tm-prd` |
| Codex CLI | `./install.sh codex` (add `--project` for this repo only) | `$tm-prd` |
| Kimi Code | `./install.sh kimi` (add `--project` for this repo only) | `/skill:tm-prd` |

Requires the `gh` CLI with the `project` scope and Python 3.8+.

## 🔧 Maintaining

`shared/` is the single source of the conventions, the GitHub reference and the read
script. Each skill folder carries its own copy so it works when installed alone. After
editing `shared/`, run `scripts/sync-shared.sh`. Never edit the copies.
