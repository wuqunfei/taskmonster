---
name: tm-next
description: Find the user stories that can start now (not started, every blocker done), show them as a table with a summary, and recommend the single best story to start plus every set of stories that can safely be developed in parallel, based on what each unblocks, milestone, priority and conflicts between plans. Read-only. Use for /tm-next and whenever the user asks what to work on next, what is ready or unblocked, what can run in parallel, or how to assign several developers or agents.
---

# tm-next

Answer "what should we start now?". This skill only reads; it never assigns, changes
status or edits anything.

Read `references/conventions.md` (statuses and what they mean) and
`references/github.md` (section 3, the bundled script) before starting.

## Step 1: Load

```bash
python3 scripts/tm_stories.py next
```

The script reads all story issues, their dependencies and artifacts, and sorts them
into groups:

| Group | Meaning |
|---|---|
| `ready_to_develop` | Status `Todo` (planned), no open blockers. |
| `ready_to_plan` | Status `Backlog` (no plan yet), no open blockers. |
| `almost_ready` | Not started; every remaining blocker is `In review`. |
| `blocked` | Not started; at least one blocker is not done. |
| `needs_attention` | Not started; a blocker was closed as `Not planned` or `Duplicate`. |
| `in_progress` | `In progress` or `In review`. |
| `done` | `Done`. |

Each story carries `unblocks`: the IDs of all unfinished stories downstream of it,
direct and indirect. A cancelled blocker does **not** count as done: the thing the
story depended on will never exist, so a person has to decide what happens.

Apply `--milestone` and `--priority` filters (or the same in natural language) to the
stories you list. Keep unfiltered data in mind for the conflict analysis, since a
story outside the filter can still collide with one inside it.

## Step 2: Analyse parallel conflicts

For the stories in `ready_to_develop` and `in_progress`, read each PLAN artifact's
**Affected Areas** section and compare them pairwise:

- Two stories **conflict** when they change the same module, file, interface or data
  structure. Developing them at the same time invites merge conflicts and diverging
  designs.
- Two stories that only *read* a shared area, or touch clearly separate areas, do not
  conflict.
- A ready story also conflicts with an **in-progress** story on the same area. Starting
  it now collides with work already under way.
- A story without a PLAN has conflict status **unknown**. Say so; do not assume it is
  safe.

## Step 3: Recommend

Use judgment here, not a single sort key. Weigh, in this order:

1. **What it unblocks.** A story that frees a long chain of others is worth more than
   its own priority suggests. Consider the whole downstream chain and how valuable the
   freed stories are.
2. **Milestone.** Earlier milestones first.
3. **Priority.** `Urgent`, then `High`, `Medium`, `Low`.

Effort is deliberately **not** a factor. Recommending the easy stories first leaves the
important hard ones for last.

Then give:

- **Start first**: one story from `ready_to_develop`, with one sentence of reasoning
  that names the deciding factor.
- **Can run in parallel**: every set of ready stories that are mutually free of
  conflicts and free of conflicts with in-progress work. There is no cap on the size of
  a set; list all that qualify. Give one line of reasoning per story.
- **Do not start together**: each conflicting pair, with the shared area that causes
  the conflict.

Prefer stories nobody is assigned to. Still list assigned ones, showing the assignee.

Recommend only from `ready_to_develop`. For `ready_to_plan` stories, the next action is
`/tm-plan`, so say which of them is most worth planning next, by the same weighing.

## Step 4: Report

Answer in the shape of `references/conventions.md` ("How skills answer"). Every story ID
in every table and sentence is a link to its issue: `[VIEW-001](url)`. Status carries its
emoji. Default sort for every table: **milestone, then ID**.

1. **Ready to develop**

   | ID | Title | Milestone | Priority | Status | Unblocks | Conflicts with | Plan | Assignee |
   |---|---|---|---|---|---|---|---|---|

   `Unblocks` is the count followed by the IDs. `Conflicts with` lists IDs, or
   `unknown` when there is no PLAN.
2. **Ready to plan**: the same columns; note that `/tm-plan` comes first.
3. **Almost ready**: ID, title, and the blockers in review.
4. **Needs your attention**: ID, title, and the cancelled blocker. Explain that the
   dependency was cancelled and the user must either remove the relationship
   (`/tm-deps`) or rethink the story.
5. **Recommendation**, as described in Step 3.
6. **Summary**: counts of ready, blocked, in progress and done; for the current
   (earliest unfinished) milestone, how many stories remain.

Leave out any section that is empty. If nothing is ready, say so and name the blockers
that are holding the most work back.

### When data is missing

Still give a recommendation, and state what is missing and how it weakens the answer,
for example: "4 stories have no Priority (`/tm-analysis` has not run for them), so the
ranking among them rests on milestone and unblocking only", or "no dependencies are
recorded at all; if `/tm-deps` has not been run, everything looks ready".

## Machine-readable output

With `--json`, print one JSON document: the script's groups after filtering, plus
`recommendation` (`start_first`, `parallel_sets`, `do_not_start_together`, each with
reasons) and `caveats`. No prose around it.
