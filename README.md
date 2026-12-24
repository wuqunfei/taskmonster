# taskmonster

A super powerful task manager, monster style. Seven agent skills that take work from a
rough idea to a prioritised, dependency-aware backlog on **GitHub Issues**, and then to
a plan a coding agent can build from.

```
/tm-prd  →  /tm-story  →  /tm-deps  →  /tm-analysis  →  /tm-plan  →  /tm-next
 idea        issues        blocked-by    Priority+Effort   PLAN        what to start
                                                           /tm-list (any time)
```

## Install

Claude Code (2.1.275 or later):

```
/plugin marketplace add wuqunfei/taskmonster
/plugin install taskmonster@taskmonster
```

Then reload with `/reload-plugins`. The skills are plain Agent Skills (`SKILL.md`
folders), so they also work in Codex CLI and Kimi Code:

```bash
git clone https://github.com/wuqunfei/taskmonster && cd taskmonster/plugins/taskmonster
./install.sh codex     # or: kimi, claude   (add --project for the current repo only)
```

## What each skill does

| Command | What it does | Writes to |
|---|---|---|
| `/tm-prd` | Researches, interviews, and writes a 1-page PRD ending in a Story Index | `docs/PRD.md` |
| `/tm-story` | Turns the Story Index into detailed user stories with Given/When/Then | GitHub issues (type Feature), PRD index |
| `/tm-deps` | Finds dependencies between stories, previews them, draws a status-coloured graph | GitHub blocked-by, PRD backup |
| `/tm-analysis` | Priority first, then Effort | GitHub fields or labels, PRD backup |
| `/tm-plan` | Researches prior art, plans one story with design, API and mock artifacts | Issue artifacts, status → Todo |
| `/tm-list` | All stories in every status, with filters | nothing (read-only) |
| `/tm-next` | What can start now, and what can run in parallel | nothing (read-only) |

`/tm-prd`, `/tm-story` and `/tm-plan` run in plan mode and search the web first, and keep
their sources as links.

## How it works

- Work starts from a **GitHub Project** tied to one repository. The repository holds one
  file, `docs/PRD.md`; stories, plans and artifacts live on GitHub, which is the source of
  truth. The PRD keeps a backup copy of priority, effort and the dependency graph.
- A story is an issue titled `VIEW-001: Title` with the `user-story` label and a type
  (`Feature` by default). The ID prefix is chosen from the product's topic.
- Priority is `Urgent / High / Medium / Low`, Effort is `High / Medium / Low`. Status:
  `/tm-story` sets `Backlog`, `/tm-plan` sets `Todo`, GitHub does the rest.
- Every answer shows story IDs as clickable links.

## Requirements

- The [`gh` CLI](https://cli.github.com), authenticated, with access to the repository and
  the `project` scope (`gh auth refresh -s project`), or a GitHub MCP server. Python 3.8+
  for the bundled read script.
- On the repository: issues enabled, native issue status, issue artifacts (for `/tm-plan`)
  and issue dependencies (for `/tm-deps`). Native Priority, Effort and issue types are used
  when the account has them; otherwise the skills fall back to labels.

## Repository layout

```
.claude-plugin/marketplace.json     the marketplace (this repo)
plugins/taskmonster/                the plugin
  skills/tm-*/                      the seven skills
  shared/                           conventions, GitHub reference and script copied into each skill
  scripts/sync-shared.sh            run after editing shared/
  tests/test-cases.md               test prompts per skill
```

## Contributing

Issues and pull requests are welcome. Edit the files in `plugins/taskmonster/shared/`,
run `scripts/sync-shared.sh`, and never edit the copies inside the skill folders. See
`tests/test-cases.md` for the behaviour each skill is expected to show.

## Licence

[MIT](LICENSE) © Qunfei Wu
