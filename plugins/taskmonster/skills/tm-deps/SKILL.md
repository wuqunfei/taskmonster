---
name: tm-deps
description: Analyse which user stories block which, write the result as GitHub native blocked-by relationships, and show a Mermaid dependency graph coloured by issue status (also saved as a backup in docs/PRD.md). Use for /tm-deps and whenever the user asks about dependencies, blockers, ordering or sequencing between stories, wants a dependency graph or diagram, or asks what a story depends on or blocks.
---

# tm-deps

Work out the real dependencies between user stories, record them on GitHub, and draw
the graph.

Read `references/conventions.md` (GitHub is the source of truth; the PRD copy is a
backup) and `references/github.md` (reading stories, dependencies, comments) before
starting.

## What this skill reads and writes

- Reads: every story issue with status and existing dependencies; PLAN, DESIGN and API
  artifacts; `docs/PRD.md`; the codebase when it helps.
- Writes to GitHub: blocked-by relationships, and a comment giving the reason for each
  new one.
- Writes to the repo: the `Blocked by` and `Blocking` columns of the Story Index and the
  `Dependencies` section at the end of `docs/PRD.md`.
- Never writes: priority, effort, status, milestones, story content.

## Step 1: Scope

| Invocation | What is analysed |
|---|---|
| `/tm-deps` | **All** stories, in every status, including done and cancelled ones, so the graph is complete. |
| `/tm-deps VIEW-001` | The dependencies into and out of that story. The graph still shows the whole backlog. |

Load everything with `python3 scripts/tm_stories.py list --artifacts`. Read the PLAN
(and API or DESIGN) artifacts of stories that have them, especially `Affected Areas`
and `Risks`: `/tm-plan` records dependencies it noticed under Risks.

## Step 2: Find the dependencies

Story B is **blocked by** story A when B cannot be built or cannot work until A is
done:

- **Functional**: B uses a capability that A delivers (you cannot open a saved view
  before views can be saved).
- **Interface or data**: B consumes an interface or data structure that A defines.
- **Stated**: a PLAN names the dependency under Risks.

What is **not** a dependency:

- Two stories touching the same files or modules. That is a parallel-work conflict,
  which `/tm-next` handles. Recording it as a dependency would serialise work that
  could merely be coordinated.
- Loose relatedness, a shared theme, or "would be nice to do first".
- Priority. A more important story does not block a less important one.

Prefer few, well-founded edges. Record the direct dependency only: if C needs B and B
needs A, do not also add C blocked by A.

New relationships are only added to stories that are not closed. Done and cancelled
stories are shown but not modified.

## Step 3: Check the graph

- **Cycles** (A blocks B blocks A): the relationships forming the cycle are not
  written. Report them and ask the user which direction is real. The script's `cycles`
  field shows cycles that already exist on GitHub.
- **Milestone inversion**: an earlier-milestone story blocked by a later-milestone
  story (an `M0` story blocked by an `M1` story). Warn and suggest moving one of them.
  Do not change milestones.
- **Bottlenecks**: a story that blocks many others. Point it out; it deserves early
  attention.
- **Stale relationships**: an existing relationship on GitHub that no longer seems
  justified. Propose removing it, with your reason. Relationships that people added
  are never removed without the user's explicit agreement.

## Step 4: Ask, then preview and confirm once

Ask the user about every dependency you are unsure of. No question limit.

Then show a **preview table** of everything that will change, and wait for a single
confirmation. Story IDs are links to their issues; the table is the whole preview, so do
not also print a list.

| # | Change | Blocked story | Blocked by | Reason |
|---|---|---|---|---|
| 1 | add | [VIEW-002](url) | [VIEW-001](url) | opening a view needs saved views to exist |
| 2 | add | [VIEW-005](url) | [VIEW-003](url) | uses the sharing permission model defined there |
| 3 | remove | [VIEW-004](url) | [VIEW-002](url) | VIEW-004 no longer reads saved views (PLAN_VIEW-004) |

Below it, one line each for anything **not** written (cycle: VIEW-006 ↔ VIEW-007) and for
warnings (bottlenecks, milestone inversions), then ask: "Write these N changes?".

## Step 5: Write

After confirmation:

1. Add each relationship (`references/github.md`, section 7: the path takes the
   blocked issue's **number**, the body takes the blocking issue's database **id**).
2. On each newly blocked issue, add one comment:

   ```markdown
   **tm-deps**
   Blocked by VIEW-001 (#12): <one sentence of reasoning>.
   ```
3. Remove only the relationships the user agreed to remove.
4. Update `docs/PRD.md` from GitHub's state **after** the writes. GitHub is the source of
   truth; the PRD gets a backup copy. Use the project's ID prefix (from the PRD header)
   with `--prefix` so stories with other prefixes are left out.

   **a. Story Index.** Keep the original columns in order (`ID`, `Title`, `Milestone`,
   `Priority`, `Effort`, `Labels`, `Summary`, `Issue`) and add two columns after them:
   `Blocked by` and `Blocking`.
   - Make each story ID a link to its issue: `[**VIEW-001**](url)`; make the `Issue` cell a
     link: `[#11](url)`.
   - Fill `Blocked by` and `Blocking` from `python3 scripts/tm_stories.py deps --prefix <PREFIX>`.
     List each as a linked story ID (`[VIEW-002](url), [VIEW-004](url)`), or `—` when none.
   - Leave every other cell as it is.

   **b. Dependencies graph.** Replace the `### Dependencies` section at the end of the
   file (create it if absent) with the graph from
   `python3 scripts/tm_stories.py mermaid --prefix <PREFIX>`:

   ````markdown
   ### Dependencies
   <!-- Backup copy generated by /tm-deps on <date>. GitHub is the source of truth and statuses go stale; re-run /tm-deps to refresh. -->

   ```mermaid
   <graph>
   ```

   <sub>Legend: ⬜ Backlog · 🟦 Todo · 🟨 In progress · 🟪 In review · 🟩 Done</sub>
   ````

   The graph rules: `graph TD`, grouped by milestone, one node per story of the project's
   prefix, an arrow from each blocker to the story it blocks. Each node is a bold ID that
   links to the issue, then `: <title>`, a line break and the current status; only the ID
   is a link. Nodes are coloured by status (Backlog grey, Todo light blue, In progress
   amber, In review purple, Done green, Not planned / Duplicate light grey with a dashed
   border). There is no legend box inside the diagram, only the one small line under it,
   and the stories are not listed again under the graph.

## Step 6: Report

Report in the shape of `references/conventions.md` ("How skills answer"). Show, in this
order:

1. One line: how many relationships were added and removed, and that `docs/PRD.md` was
   updated (not committed).
2. The relationship table, every story ID a link:

   | Blocked story | Status | Blocked by | Status | Reason | Change |
   |---|---|---|---|---|---|

   `Change` is `added`, `removed` or `existing`. Both status columns show each issue's
   current status with its emoji.
3. The Mermaid graph in a fenced `mermaid` block, followed by the one-line legend.
4. Warnings: cycles, milestone inversions, bottlenecks (only those that apply).
5. One line: dependencies changed, so re-running `/tm-analysis` is recommended, because
   unblocking is one of its priority inputs. Do not run it yourself.
