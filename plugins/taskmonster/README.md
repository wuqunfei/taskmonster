# taskmonster

Project-management skills that take work from an idea to a prioritised,
dependency-aware backlog on GitHub Issues.

| Command | What it does | Writes to |
|---|---|---|
| `/tm-prd` | Idea → 1-page PRD ending in a Story Index | `docs/PRD.md` |
| `/tm-story` | Story Index → detailed user stories with Given/When/Then | GitHub issues, PRD index |
| `/tm-deps` | Dependencies between stories, Mermaid graph coloured by status | GitHub blocked-by, PRD backup |
| `/tm-analysis` | Priority first, then Effort | GitHub fields or labels, PRD backup |
| `/tm-plan` | Implementation plan with design, API and mock artifacts | Issue artifacts, status → Todo |
| `/tm-list` | All stories in every status, with filters | nothing (read-only) |
| `/tm-next` | What can start now, and what can run in parallel | nothing (read-only) |

## How it is organised

- Work starts from a GitHub Project tied to one repository. `/tm-prd` records the
  project in the PRD and links it to the repository; `/tm-story` creates every story
  issue in that repository and puts it into the project straight away.
- The repository holds one file: `docs/PRD.md`. Stories, plans and artifacts live on
  GitHub. **GitHub is the source of truth**; the PRD keeps a backup copy of priority,
  effort and the dependency graph.
- A story is an issue titled `VIEW-001: Title` with the `user-story` label and a type
  (`Feature` by default; `Task` and `Bug` are possible). Issues without that label are
  never touched. The ID prefix (`VIEW`) is chosen by the AI from the product's topic.
- Every answer shows story IDs as clickable links; the PRD Story Index links each ID and
  carries `Blocked by` and `Blocking` columns, and `/tm-deps` keeps a compact status-coloured
  graph in the PRD.
- `/tm-prd`, `/tm-story` and `/tm-plan` run in plan mode and research on the web first,
  keeping their sources as links (PRD `References`, story `## References`, plan `References`).
- Priority is `Urgent / High / Medium / Low`; Effort is `High / Medium / Low`.
- Status: `/tm-story` sets `Backlog`, `/tm-plan` sets `Todo`, GitHub does the rest.

## Requirements

- `gh` CLI, authenticated, with access to the repository and the `project` scope
  (`gh auth refresh -s project`), or a GitHub MCP server. Python 3.8+ for the bundled read script.
- On the repository: issues enabled, native issue status, issue artifacts (for
  `/tm-plan`) and issue dependencies (for `/tm-deps`). Native Priority and Effort
  fields are used when the account has them; otherwise the skills fall back to
  `priority:*` and `effort:*` labels.

## Install

**Claude Code**: `/plugin marketplace add wuqunfei/taskmonster`, then `/plugin install taskmonster@taskmonster`. Commands: `/tm-prd`, `/tm-story`, …

**Codex CLI**: `./install.sh codex` (all projects) or `./install.sh codex --project`.
Skills are copied to `~/.agents/skills` or `./.agents/skills`. Invoke with `$tm-prd`.

**Kimi Code**: `./install.sh kimi` or `./install.sh kimi --project`. Skills are copied
to `~/.kimi/skills` or `./.kimi/skills`. Invoke with `/skill:tm-prd`.

The skills are plain Agent Skills (`SKILL.md` folders), so the same folders work in
any agent that reads that format.

## Maintaining

`shared/` holds the conventions, the GitHub reference and the read script that all
skills use. Each skill folder carries its own copy so it works when installed alone.
Edit the files in `shared/` and run `scripts/sync-shared.sh`; never edit the copies.

`tests/test-cases.md` lists two test prompts per skill.
