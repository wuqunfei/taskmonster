<div align="center">

# 👹 taskmonster

**The task monster for AI coding agents: eats ideas, spits out a prioritised, dependency-aware GitHub backlog.**

From a rough idea to a ready-to-build backlog, without leaving your coding agent.

![Claude Code](https://img.shields.io/badge/Claude_Code-supported-D97757?logo=claude&logoColor=white)
![Codex CLI](https://img.shields.io/badge/Codex_CLI-supported-412991?logo=gnometerminal&logoColor=white)
![Kimi Code](https://img.shields.io/badge/Kimi_Code-supported-1783FF?logo=moonshotai&logoColor=white)
[![MIT licence](https://img.shields.io/badge/licence-MIT-green?logo=opensourceinitiative&logoColor=white)](LICENSE)

[![CI](https://github.com/wuqunfei/taskmonster/actions/workflows/ci.yml/badge.svg)](https://github.com/wuqunfei/taskmonster/actions/workflows/ci.yml)
[![CodeQL](https://github.com/wuqunfei/taskmonster/actions/workflows/codeql.yml/badge.svg)](https://github.com/wuqunfei/taskmonster/actions/workflows/codeql.yml)
[![Release](https://img.shields.io/github/v/release/wuqunfei/taskmonster)](https://github.com/wuqunfei/taskmonster/releases)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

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

### 📚 Why it works

| 😩 Problem | 💡 Idea behind the fix | 🔗 Read more |
|---|---|---|
| Ideas live in chats and docs nobody updates | **Docs-as-code**: the PRD is one Markdown file in the repo, reviewed like code. Docs kept apart from the work drift and go stale. | [Sourcegraph](https://sourcegraph.com/blog/documentation-as-code), [Slite](https://slite.com/learn/docs-as-code) |
| Two copies disagree | **Single source of truth**: status, priority and dependencies live on GitHub. The PRD holds a backup copy, and GitHub wins. | DRY principle, *The Pragmatic Programmer* |
| Heavy specs nobody reads | **Just enough documentation**: a 1-page PRD, in the spirit of "working software over comprehensive documentation". | [Agile Manifesto](https://agilemanifesto.org/) |
| "User can log in" and nothing else | **Given / When / Then**: state the start, the action and an observable result, so a story can be tested. | [Martin Fowler](https://martinfowler.com/bliki/GivenWhenThen.html), [Gherkin reference](https://cucumber.io/docs/gherkin/reference/) |
| Stories too big or untestable | **INVEST**: good stories are small and testable. `/tm-story` asks for edge cases and proposes a split when a story grows. | [Bill Wake](https://xp123.com/invest-in-good-stories-and-smart-tasks/), [Mike Cohn](https://www.mountaingoatsoftware.com/agile/user-stories) |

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

  classDef biz fill:#dbeafe,stroke:#3b82f6,color:#111827
  classDef order fill:#fef3c7,stroke:#d97706,color:#111827
  classDef tech fill:#dcfce7,stroke:#16a34a,color:#111827
  classDef endpoint fill:#e5e7eb,stroke:#6b7280,color:#111827
  class B,C biz
  class D,E,G,L order
  class F tech
  class A,H endpoint
```

Order is a suggestion, not a rule. Solid arrows are the first pass; dotted arrows are
the loops you will actually use: revise the PRD, edit a story, re-run `/tm-deps` and
`/tm-analysis` after planning. Colors: 🟦 business, 🟨 ordering, 🟩 technical.

👉 **Every skill with its updates and edge cases:** [docs/skills-flow.md](docs/skills-flow.md)

## 🚧 Who decides what: business says WHAT, the plan says HOW

> **The PRD and the stories are pure business requirements. No technical detail, ever.**
> Only `/tm-plan` decides how to build it.

Why: how to build something is best decided late, by a strong AI model that has read the
code, the constraints in `AGENTS.md` / `CLAUDE.md`, and what the blocking stories already
designed. Deciding it early, in a PRD or a story, locks in guesses and makes the later
plan worse, not better.

```mermaid
flowchart TD
  subgraph BIZ["🧑‍💼 BUSINESS: what and why"]
    direction LR
    PRD["📄 /tm-prd<br/>problem, metric, scope"] --> STORY["📝 /tm-story<br/>who, benefit,<br/>Given/When/Then"]
  end
  subgraph ORDER["🧭 ORDER: when"]
    direction LR
    DEPS["🔗 /tm-deps<br/>what blocks what"] --> ANA["⚖️ /tm-analysis<br/>Priority, Effort"] --> NEXT["🎯 /tm-next<br/>what to start"]
  end
  subgraph TECH["🤖 TECHNICAL: how"]
    direction LR
    PLAN["🛠️ /tm-plan<br/>approach, design, API, mock, tests"]
  end
  BIZ -->|"requirements only"| ORDER
  ORDER -->|"ready stories"| TECH
  classDef biz fill:#dbeafe,stroke:#3b82f6,color:#111827
  classDef order fill:#fef3c7,stroke:#d97706,color:#111827
  classDef tech fill:#dcfce7,stroke:#16a34a,color:#111827
  classDef endpoint fill:#e5e7eb,stroke:#6b7280,color:#111827
  class PRD,STORY biz
  class DEPS,ANA,NEXT order
  class PLAN tech
  style BIZ fill:#eff6ff,stroke:#3b82f6,color:#111827
  style ORDER fill:#fffbeb,stroke:#d97706,color:#111827
  style TECH fill:#f0fdf4,stroke:#16a34a,color:#111827
```

Feedback goes backwards only through you: a plan that finds a blocker or a too-big story
sends you to `/tm-deps` or `/tm-story`, and an unclear story is fixed in `/tm-story`
before it is planned again.

| Layer | Skills | ✅ Contains | 🚫 Never contains |
|---|---|---|---|
| 🧑‍💼 Business | `/tm-prd`, `/tm-story` | Problem, users, success numbers, scope, behaviours, edge cases | APIs, schemas, frameworks, code, file paths |
| 🧭 Order | `/tm-deps`, `/tm-analysis`, `/tm-next` | Blocked-by links, Priority, Effort, what to start | Story content, plans |
| 🤖 Technical | `/tm-plan` | Approach, design, API contract, UI mock, test plan | Changes to the story, code in the repo |

If you offer technical detail while writing a PRD or story, the skill keeps it out and
tells you it belongs in `/tm-plan`.

### 🗂️ One story, many plan documents

A story is one GitHub issue. `/tm-plan` attaches a set of **artifacts** to it, so the
issue stays short and each document does one job.

```mermaid
flowchart TD
  ISSUE["📝 Story issue<br/>REG-001: Sign up with email and password<br/>business text only"]
  ISSUE --> PLAN["🛠️ PLAN_REG-001.md<br/>steps, affected areas, risks, tests<br/>always"]
  ISSUE --> DESIGN["🧩 DESIGN_sign-up.md<br/>data model, flow, trade-offs<br/>when the approach needs it"]
  ISSUE --> API["🔌 API_REST.yaml<br/>request and reply contract<br/>when an interface changes"]
  ISSUE --> MOCK["🖼️ MOCK_sign-up.html<br/>static page of the screen<br/>when there is a UI"]
  ISSUE -.-> SUB["🔮 Sub-tasks<br/>future, not in the MVP"]
  classDef story fill:#dbeafe,stroke:#3b82f6,color:#111827
  classDef plan fill:#dcfce7,stroke:#16a34a,color:#111827
  classDef design fill:#ede9fe,stroke:#7c3aed,color:#111827
  classDef api fill:#fef3c7,stroke:#d97706,color:#111827
  classDef mock fill:#fce7f3,stroke:#db2777,color:#111827
  classDef future stroke-dasharray: 4 3,fill:#f3f4f6,stroke:#9ca3af,color:#6b7280
  class ISSUE story
  class PLAN plan
  class DESIGN design
  class API api
  class MOCK mock
  class SUB future
```

| Artifact | When | Stored on GitHub as |
|---|---|---|
| `PLAN_<id>.md` | Always | `plan` (Markdown plan) |
| `DESIGN_<name>.md` | Approach needs more than the plan should carry | `generic` (Markdown document) |
| `API_<name>.<ext>` | The story adds or changes an interface | `generic`: a one-line description, then the file in one fenced code block |
| `MOCK_<name>.html` | The story has a user interface | `embedded_html`: one static, self-contained page |

### 🆕 GitHub issue artifacts: what is supported

taskmonster stores plans on GitHub's [issue artifacts](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/using-artifacts-with-issues)
feature (announced in the [October 2026 changelog](https://blog.github.com/changelog/2026-10-28-issue-artifacts-are-now-in-public-preview/);
public preview, so details may change). GitHub supports four artifact types:

| Type | Content | Used by taskmonster for |
|---|---|---|
| `generic` | Markdown document (images and videos can be attached) | `DESIGN`, `API` |
| `plan` | Markdown implementation plan | `PLAN` |
| `embedded_html` | A self-contained HTML file | `MOCK` |
| `link` | A named link to something elsewhere (Slack thread, prototype) | not used yet |

- 🕘 Every edit creates a new version, so plans keep their history. Deleting an artifact
  deletes its history, and taskmonster never deletes one unless you ask.
- 🔒 HTML previews run in a restricted sandbox, so a `MOCK` is a static page: inline CSS,
  no scripts, no external requests.
- 🧾 API contracts are not a native file type. They are kept as a fenced code block
  inside a `generic` artifact, whatever the language (`yaml`, `json`, `rust`, …).
- 💻 Command line: `gh issue artifact create | edit | list | view | download | delete`
  (GitHub CLI 2.103.0 or later). The REST API and the GitHub MCP server work too.

🧪 **MVP scope:** one story, one plan, a few artifacts. No sub-tasks yet; we may add them
per story later, and for now we keep it simple.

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
├── scripts/                        sync-shared.sh (copy shared/ into skills), check.sh (CI checks)
├── install.sh                      Codex / Kimi / Claude installer
└── tests/                          unit tests and test prompts per skill
docs/skills-flow.md                 flow diagrams with updates and edge cases
examples/user-registration/         worked example
.github/workflows/                  CI, CodeQL and release pipelines
ruff.toml                           ruff config (run with uvx ruff)
```

## 🤝 Contributing

Issues and pull requests are welcome. Edit files in `plugins/taskmonster/shared/`, run
`plugins/taskmonster/scripts/sync-shared.sh`, and never edit the copies inside the skill
folders (each skill carries its own copy so it works when installed alone). Expected
behaviour is in `plugins/taskmonster/tests/test-cases.md`.

### 🛠️ Develop locally

The plugin needs no Python packages, and the only dev tool is [ruff](https://github.com/astral-sh/ruff),
run on demand with [uv](https://docs.astral.sh/uv/)'s `uvx` (nothing to install or lock):

```bash
uvx ruff check .                                           # lint
uvx ruff format --check .                                  # format check (drop --check to fix)
python3 -m unittest discover -s plugins/taskmonster/tests  # unit tests
plugins/taskmonster/scripts/check.sh                       # manifests, skills, shared copies, install.sh
```

Ruff is configured in `ruff.toml`. These four commands are exactly what CI runs.

### 🤖 Pipelines (GitHub Actions)

| Workflow | Runs on | What it does |
|---|---|---|
| **CI** | push to `main`, pull requests | `ruff` lint and format check, unit tests on Python 3.8 to 3.13, `shellcheck`, manifest and skill checks, shared copies in sync, `install.sh` for every agent |
| **CodeQL** | push, pull requests, weekly | Security analysis of the Python script and of the workflows (`security-extended` queries) |
| **Release** | tag `v*` | Re-runs CI, checks the tag matches the plugin version, builds `taskmonster-vX.Y.Z.zip` with a checksum, publishes a GitHub release with generated notes |

### 🚀 Release a new version

1. Bump `version` in both `plugins/taskmonster/.claude-plugin/plugin.json` and
   `.claude-plugin/marketplace.json` (`plugins/taskmonster/scripts/check.sh` fails if they differ).
2. Commit and push to `main`, and wait for CI to pass.
3. Tag and push: `git tag v0.1.0 && git push origin v0.1.0`.

The release job refuses a tag that does not match the plugin version. To rehearse
without publishing, run **Release** by hand from the Actions tab: it builds the archive
and attaches it to the run as a workflow artifact only.

## 📜 Licence

[MIT](LICENSE) © Qunfei Wu
