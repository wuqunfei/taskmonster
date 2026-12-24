---
name: tm-analysis
description: Assess the Priority (Urgent/High/Medium/Low) and then the Effort (High/Medium/Low) of user stories, write both to GitHub's native issue fields (labels as fallback), record the reasoning in an issue comment, and refresh the PRD's Story Index. Use for /tm-analysis and whenever the user wants to prioritise, triage, rank, size or estimate user stories or the backlog, or asks which stories matter most or are too big.
---

# tm-analysis

Give every user story a Priority and an Effort, in that order, and store them on
GitHub.

Read `references/conventions.md` (the exact enum values, the word "Effort", the GitHub-
wins rule) and `references/github.md` (reading stories, setting field values, the
label fallback, comments) before starting.

## What this skill reads and writes

- Reads: story issues with their current values, milestone, labels and dependencies;
  PLAN artifacts where they exist; `docs/PRD.md` (objective, success metrics,
  milestones); the codebase when it helps judge effort.
- Writes to GitHub: Priority and Effort on each story, and a comment explaining the
  assessment.
- Writes to the repo: the `Priority` and `Effort` columns of the PRD's Story Index
  (a backup copy; GitHub wins on conflict).
- Never writes: story content, status, dependencies, milestones. Never splits a story.

## Step 1: Scope

| Invocation | Stories assessed |
|---|---|
| `/tm-analysis` | Open stories that lack a Priority or an Effort. |
| `/tm-analysis VIEW-001` (one or more IDs) | Those stories, even if they already have values. |
| `/tm-analysis --all` | Every open story, re-assessed. |
| add `--dry-run` | Any of the above, but show the result and write nothing. |

Always skip stories that are closed, `Done`, `Not planned` or `Duplicate`, and rows
struck through in the PRD.

Load the stories with `python3 scripts/tm_stories.py list --artifacts`. Read the PLAN
artifact of each story that has one.

## Step 2: Priority first

Priority is the business view: how much this story matters to the outcome, and how
soon. Judge it from:

1. **Contribution to the PRD's success metrics.** A story the primary metric cannot
   move without ranks above one that polishes.
2. **Milestone order.** Earlier milestones outrank later ones.
3. **Unblocking.** A story that other stories are blocked by inherits urgency from
   what waits on it (use the `blocking` data; count indirect dependants too).
4. **Guardrails.** A story that protects a guardrail metric is at least `High`.

**Effort does not influence Priority.** An important story stays important when it is
hard, and an easy story does not become important because it is quick. Keeping the two
independent is what makes each of them meaningful.

| Priority | Meaning |
|---|---|
| `Urgent` | The current milestone fails without it, or it blocks several other stories now. |
| `High` | Directly moves a success metric or protects a guardrail. |
| `Medium` | Clearly useful; the milestone still succeeds without it. |
| `Low` | Nice to have. |

## Step 3: Then Effort

Effort is the delivery view: how much work and uncertainty the story carries. Judge it
from the number and kind of behaviours, the breadth of the PLAN's Affected Areas, new
or changed interfaces, unresolved Open Questions, external dependencies, and how hard
the behaviours are to test.

| Effort | Meaning |
|---|---|
| `Low` | Few behaviours, one area, nothing new to learn. |
| `Medium` | Several behaviours or a couple of areas; the approach is known. |
| `High` | Many behaviours, several areas or interfaces, or real unknowns. |

- A story with **no PLAN** is assessed from its text alone. Mark it *low confidence*
  in the reasoning and recommend re-assessing after `/tm-plan`.
- A story with Effort `High` gets the recommendation "consider splitting with
  `/tm-story`". Recommend only; do not split.

## Step 4: Ask where you are unsure

Before writing, ask the user about the stories you cannot place with confidence, for
example which success metric a story serves, or whether a deadline exists that the PRD
does not mention. Ask as many questions as needed, grouped so they are quick to
answer. Do not ask about stories where the evidence is clear.

## Step 5: Write

Unless `--dry-run` was given, write straight after the questions are answered. No
further confirmation is needed.

1. Decide once whether native fields or the label fallback is in use
   (`references/github.md`, section 6) and use that mode for every story.
2. For each story, set Priority and Effort.
3. Add a comment to the issue for every story whose values were set or changed, in
   the project's primary language:

   ```markdown
   **tm-analysis**
   - Priority: High (was: Medium). <One or two sentences of reasoning.>
   - Effort: Medium (was: not set). <One or two sentences of reasoning.> Confidence: low, no PLAN yet.
   ```

   A value that was empty is simply written. A value that already existed is
   overwritten, and the comment's "was:" records the old value so the user can put it
   back. Add a new comment on each run; the comments form the history.
4. Update the `Priority` and `Effort` cells of the Story Index in `docs/PRD.md` to
   match GitHub. Leave the linked IDs and the other columns as they are.

## Step 6: Report

Answer in the shape of `references/conventions.md` ("How skills answer"): one line, then one
table, then the notes that apply. `ID` is a link to the issue: `[VIEW-001](url)`.

| ID | Title | Priority | Effort | Changed | Why |
|---|---|---|---|---|---|

- Stories with Effort `High`: recommend splitting.
- Low-confidence assessments: recommend `/tm-plan`, then re-running this skill.
- If more than a third of the assessed stories are `Urgent`, say that priority has
  stopped discriminating and ask whether some should move down. Do not change them
  yourself.
- If the label fallback was used, say so and why.
- With `--dry-run`, state clearly that nothing was written.
