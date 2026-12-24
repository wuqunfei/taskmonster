<div align="center">

# 👹 taskmonster

**From a rough idea to a ready-to-build backlog, without leaving your coding agent.**

Seven agent skills that turn an idea into a PRD, user stories, dependencies, priorities
and implementation plans, all stored on **GitHub Issues**.

`Claude Code` · `Codex CLI` · `Kimi Code` · MIT licence

</div>

---

## ✨ Why taskmonster?

| 😩 Without it | 🚀 With taskmonster |
|---|---|
| Ideas live in chats and docs nobody updates | One 1-page PRD plus GitHub issues, always in sync |
| Stories say "user can log in" and nothing else | Given / When / Then stories with edge cases covered |
| Nobody knows what to build first | `/tm-next` tells you what is ready and what can run in parallel |
| Plans are guesses | Plans are researched, reviewed and stored on the issue |
| Two people start the same area at once | Conflicts are spotted from the plans before work begins |

## 🧭 The flow at a glance

```mermaid
flowchart LR
  A(["💡 Idea"]) --> B["📄 /tm-prd<br/>1-page PRD"]
  B --> C["📝 /tm-story<br/>GitHub issues"]
  C --> D["🔗 /tm-deps<br/>blocked-by"]
  D --> E["⚖️ /tm-analysis<br/>Priority + Effort"]
  E --> F["🛠️ /tm-plan<br/>PLAN, API, MOCK"]
  F --> G["🎯 /tm-next<br/>what to start"]
  G --> H(["👩‍💻 Build"])

  L["📋 /tm-list<br/>any time, read-only"] -.-> C
  F -. "new blocker found" .-> D
  F -. "more accurate effort" .-> E
  C -. "edit a story" .-> C
  B -. "revise or cancel" .-> B
```

Order is a suggestion, not a rule. Solid arrows are the first pass; dotted arrows are
the loops you will actually use: revise the PRD, edit a story, re-run `/tm-deps` and
`/tm-analysis` after planning.

👉 **Every skill with its updates and edge cases:** [docs/skills-flow.md](docs/skills-flow.md)

## 📦 Install

**Claude Code** (2.1.275 or later):

```
/plugin marketplace add wuqunfei/taskmonster
/plugin install taskmonster@taskmonster
/reload-plugins
```

**Codex CLI / Kimi Code** (skills are plain `SKILL.md` folders):

```bash
git clone https://github.com/wuqunfei/taskmonster
cd taskmonster/plugins/taskmonster
./install.sh codex      # or: kimi, claude
./install.sh codex --project   # this repository only
```

| Agent | Installs to | Invoke with |
|---|---|---|
| Claude Code | plugin | `/tm-prd` |
| Codex CLI | `~/.agents/skills` | `$tm-prd` |
| Kimi Code | `~/.kimi/skills` | `/skill:tm-prd` |

✅ **Check it worked:** ask your agent for `/tm-list`. It should answer with a table (or
tell you which GitHub requirement is missing).

### 🔑 Requirements

- 🐙 [`gh` CLI](https://cli.github.com), logged in, with the `project` scope:
  `gh auth refresh -s project` (or a GitHub MCP server)
- 🐍 Python 3.8+ for the bundled read script
- 📁 A GitHub **Project** tied to your repository, with issues, native status, issue
  artifacts (for `/tm-plan`) and issue dependencies (for `/tm-deps`) enabled.
  Priority, Effort and issue types use native fields when your account has them and
  fall back to labels when it does not.

## 🧰 The seven skills

| | Command | What it does | Writes to |
|---|---|---|---|
| 📄 | `/tm-prd` | Researches, interviews, writes a 1-page PRD ending in a Story Index | `docs/PRD.md` |
| 📝 | `/tm-story` | Turns each index row into a full story with Given/When/Then | GitHub issues, PRD index |
| 🔗 | `/tm-deps` | Finds what blocks what, draws a status-coloured graph | GitHub blocked-by, PRD backup |
| ⚖️ | `/tm-analysis` | Sets Priority first, then Effort, and explains why | GitHub fields or labels |
| 🛠️ | `/tm-plan` | Plans one story with design, API contract and UI mock | Issue artifacts, status → Todo |
| 📋 | `/tm-list` | Every story in every status, with filters | nothing (read-only) |
| 🎯 | `/tm-next` | What can start now, and what can run in parallel | nothing (read-only) |

📄 📝 🛠️ run in **plan mode** and search the web first. Nothing is written until you approve.

## 🎬 See it in action

A small, complete example: **user registration**, from idea to six linked tickets.

| | |
|---|---|
| 📖 [Walkthrough](examples/user-registration/WALKTHROUGH.md) | Each step: the command, what happens, what you get |
| 📄 [Example PRD](examples/user-registration/PRD.md) | The PRD the skills produce, with ticket table and dependency diagram |

```mermaid
graph LR
  R1["REG-001<br/>Sign up"]:::done --> R2["REG-002<br/>Verify email"]:::wip
  R1 --> R5["REG-005<br/>Reset password"]:::todo
  R1 --> R6["REG-006<br/>Limit sign-ups"]:::backlog
  R2 --> R3["REG-003<br/>Sign in"]:::todo
  R2 --> R4["REG-004<br/>Resend email"]:::backlog
  classDef backlog fill:#e5e7eb,stroke:#6b7280,color:#111827
  classDef todo fill:#e0f2fe,stroke:#7dd3fc,color:#111827
  classDef wip fill:#fde68a,stroke:#b45309,color:#111827
  classDef done fill:#bbf7d0,stroke:#15803d,color:#111827
```

## 📚 Why it works

| 😩 Problem | 💡 Idea behind the fix | 🔗 Read more |
|---|---|---|
| Ideas live in chats and docs nobody updates | **Docs-as-code**: the PRD is one Markdown file in the repo, reviewed like code. Docs kept apart from the work drift and go stale. | [Sourcegraph](https://sourcegraph.com/blog/documentation-as-code), [Slite](https://slite.com/learn/docs-as-code) |
| Two copies disagree | **Single source of truth**: status, priority and dependencies live on GitHub. The PRD holds a backup copy, and GitHub wins. | DRY principle, *The Pragmatic Programmer* |
| Heavy specs nobody reads | **Just enough documentation**: a 1-page PRD, in the spirit of "working software over comprehensive documentation". | [Agile Manifesto](https://agilemanifesto.org/) |
| "User can log in" and nothing else | **Given / When / Then**: state the start, the action and an observable result, so a story can be tested. | [Martin Fowler](https://martinfowler.com/bliki/GivenWhenThen.html), [Gherkin reference](https://cucumber.io/docs/gherkin/reference/) |
| Stories too big or untestable | **INVEST**: good stories are small and testable. `/tm-story` asks for edge cases and proposes a split when a story grows. | [Bill Wake](https://xp123.com/invest-in-good-stories-and-smart-tasks/), [Mike Cohn](https://www.mountaingoatsoftware.com/agile/user-stories) |

## 🧠 Good to know

- 🏠 **GitHub is the source of truth.** The repo holds one file, `docs/PRD.md`. Stories,
  plans and artifacts live on GitHub; the PRD keeps a backup copy.
- 🏷️ A story is an issue titled `REG-001: Title` with the `user-story` label. The ID
  prefix is picked from your topic, you never have to choose one.
- 🚦 Priority: `Urgent / High / Medium / Low`. Effort: `High / Medium / Low`. Status:
  `/tm-story` sets `Backlog`, `/tm-plan` sets `Todo`, GitHub does the rest.
- 🔗 Every story ID in every answer is a clickable link.
- 🛡️ Skills never delete IDs, never move a status backwards, and ask before they
  overwrite anything.

## 🗂️ Repository layout

```
.claude-plugin/marketplace.json     marketplace entry
plugins/taskmonster/                the plugin
├── skills/tm-*/                    the seven skills
├── shared/                         single source of conventions, GitHub reference, script
├── scripts/sync-shared.sh          copies shared/ into every skill
├── install.sh                      Codex / Kimi / Claude installer
└── tests/test-cases.md             test prompts per skill
docs/skills-flow.md                 flow diagrams with updates and edge cases
examples/user-registration/         worked example
```

## 🤝 Contributing

Issues and pull requests are welcome. Edit files in `plugins/taskmonster/shared/`, run
`plugins/taskmonster/scripts/sync-shared.sh`, and never edit the copies inside the skill
folders (each skill carries its own copy so it works when installed alone). Expected
behaviour is in `plugins/taskmonster/tests/test-cases.md`.

## 📜 Licence

[MIT](LICENSE) © Qunfei Wu
