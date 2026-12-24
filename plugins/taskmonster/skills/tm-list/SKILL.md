---
name: tm-list
description: List every user story in every status as a table with a summary, read live from GitHub, with filters for milestone, status, priority, label and assignee. Read-only. Use for /tm-list and whenever the user asks for the backlog, a status overview, progress on a milestone, what is in progress or blocked, or "show me all the stories", including filtered views like "high priority stories in M0".
---

# tm-list

Show the state of all user stories. This skill only reads; it never changes GitHub or
the repository.

Read `references/conventions.md` (enum values, what counts as a story) and
`references/github.md` (section 3, the bundled script) before starting.

## Step 1: Load

```bash
python3 scripts/tm_stories.py list --artifacts
```

This returns every issue labelled `user-story` whose title starts with a story ID.
Other issues in the repository are ignored on purpose. If the script fails, report its
error message; do not fall back to guessing.

## Step 2: Filter

| Filter | Example | Matches |
|---|---|---|
| `--milestone` | `--milestone M0` | milestone title |
| `--status` | `--status "In progress"` | status |
| `--priority` | `--priority Urgent,High` | priority |
| `--label` | `--label reporting` | category label |
| `--assignee` | `--assignee octocat` | assignee login |

- Several filters combine with AND. Several values in one filter (comma-separated)
  combine with OR.
- Natural language works too: "M0 stories that haven't started and are high priority"
  means milestone `M0`, status `Backlog` or `Todo`, priority `High`. State the filter
  you applied in one line above the table so a misreading is visible.
- With no filter, show everything, including `Done`, `Not planned` and `Duplicate`.

## Step 3: Show the table

Answer in the shape of `references/conventions.md` ("How skills answer"): the filter line,
then the table. Sort by **milestone, then ID**. Columns, in this order:

| ID | Title | Type | Milestone | Status | Priority | Effort | Labels | Assignee | Blocked by | Plan | Issue |
|---|---|---|---|---|---|---|---|---|---|---|---|

- `ID` is a link to the issue: `[VIEW-001](url)`. `Blocked by` lists linked IDs.
- `Type` is `Feature`, `Task` or `Bug`; `–` when the story has none yet.
- `Status` carries its emoji (⬜ Backlog, 🟦 Todo, 🟨 In progress, 🟪 In review, 🟩 Done).

- `Blocked by`: IDs of blockers that are not `Done`. Empty when nothing blocks it.
- `Plan`: `yes` or `no` (whether a PLAN artifact exists). `?` if artifacts could not
  be read.
- `Issue`: the issue number as a link.
- Empty Priority or Effort is shown as `–`.
- With more than 50 stories, print one table per milestone instead of one long table.
  Still show all of them.

## Step 4: Summary

Below the table, for the stories shown:

- Count per status.
- Per milestone: done / total.
- Count per priority.
- How many are currently blocked.
- How many have no Priority or Effort yet (suggest `/tm-analysis`) and how many
  have no PLAN (suggest `/tm-plan`).

## Step 5: PRD check

If `docs/PRD.md` exists, compare its Story Index with GitHub and add a short note
listing differences: a story in one place but not the other, or a Priority, Effort,
Milestone or Issue cell that differs from GitHub. Report only. GitHub is the source of
truth and this skill does not edit the PRD; the note tells the user which skill
refreshes it (`/tm-analysis` for Priority and Effort, `/tm-story` for issue numbers).
Say nothing when there are no differences.

## Machine-readable output

With `--json`, print a single JSON document instead of the table: the filtered
`stories` array from the script plus a `summary` object with the same numbers as
Step 4. No prose around it, so other agents and scripts can parse it.

## Boundaries

- No recommendations about what to work on next; that is `/tm-next`.
- No writes of any kind, even when something looks wrong. Point to the skill that
  fixes it.
