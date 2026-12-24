# GitHub operations (shared by every taskmonster skill)

How to read and write GitHub for the `taskmonster` skills. Verified against GitHub's REST API
version `2026-03-10`.

## Contents

1. Choosing the access path
2. Preflight
3. Reading stories (use the bundled script)
4. Issues: create, update, status
5. Milestones and labels
6. Priority and Effort
7. Dependencies
8. Artifacts
9. Comments
10. The GitHub Project
11. When something is unavailable

## 1. Choosing the access path

1. **GitHub MCP server first.** If your session has GitHub MCP tools that cover the
   operation (create/update issue, comments, labels, milestones, issue artifacts,
   dependencies), use them.
2. **`gh` CLI otherwise.** Everything below works through `gh api`, on any `gh`
   version. Always send the API version header:

   ```bash
   H='X-GitHub-Api-Version: 2026-03-10'
   R="repos/$(gh repo view --json nameWithOwner -q .nameWithOwner)"
   ```

   If `gh repo view` fails, derive `owner/repo` from `git remote get-url origin`.

Send JSON bodies with `--input -` (pipe the JSON in). Do not build nested JSON with
`-f a[][b]=…` flags: `gh` reorders array entries and the API rejects or misreads them.

`#` starts a comment in the shell. Quote anything containing it.

## 2. Preflight

Run once at the start of a skill that touches GitHub, and stop with a clear message if
a check the skill needs fails.

```bash
gh api -H "$H" "$R" -q '{full_name, has_issues, owner_type: .owner.type}'   # access + issues enabled
gh api -H "$H" "$R/planning-statuses" -q '.[].name'                         # native status available
gh api -H "$H" "$R/issues/<any issue number>/artifacts" >/dev/null          # artifacts available (tm-plan only)
gh api -H "$H" "orgs/<owner>/issue-types" -q '.[].name'                    # issue types (Task, Bug, Feature); 404 for user-owned repositories
```

- `planning-statuses` lists the statuses the repository allows. It must include
  `Backlog` and `Todo`. If the endpoint returns 404, native status is not available.
- Artifacts need an existing issue to probe against; use the story being planned.
- Issue types are optional. Without a `Feature` type, fall back to the `type:feature`
  label and say so once.

## 3. Reading stories (use the bundled script)

Do not hand-assemble the story list from many API calls. Run the bundled script, which
returns one JSON document with everything the read-side skills need:

```bash
python3 scripts/tm_stories.py list               # all user-story issues
python3 scripts/tm_stories.py list --artifacts   # also artifact names + has_plan (one extra call per issue)
python3 scripts/tm_stories.py next               # readiness groups + unblock counts
python3 scripts/tm_stories.py mermaid            # dependency graph, coloured by status
python3 scripts/tm_stories.py deps               # Blocked by / Blocking per story, with links
python3 scripts/tm_stories.py list --prefix MKT  # any command: only stories with this ID prefix
```

`scripts/tm_stories.py` sits in the `scripts/` folder next to the SKILL.md you are
following. Your working directory is usually the user's repository, not the skill
folder, so call the script by its full path (the skill's base directory, as your agent
reports it, plus `scripts/tm_stories.py`). Each story in the output has:
`id`, `title`, `number`, `url`, `type`, `state`, `state_reason`, `status`, `milestone`,
`priority`, `effort`, `priority_source`/`effort_source` (`field` or `label`), `labels`,
`assignees`, `blocked_by` (list of `{id, number, status, state, state_reason}`),
`open_blockers`, `blocking` (issue numbers), and with `--artifacts`: `artifacts`,
`has_plan`.

Pass `--repo owner/name` when not inside the repository's working copy.

## 4. Issues: create, update, status

Create a story issue (status is a plain string in the same request; `type` is the
issue type name, `Feature` unless the story is a task or a bug):

```bash
jq -n --arg t "VIEW-001: Saved views" --arg b "$BODY" \
  '{title:$t, body:$b, labels:["user-story","reporting"], milestone:3, status:"Backlog", type:"Feature"}' \
  | gh api -H "$H" -X POST "$R/issues" --input - -q '{number, id, html_url, status: .status.name}'
```

- `type` must be an issue type enabled for the owner (list them with
  `gh api -H "$H" orgs/<owner>/issue-types -q '.[].name'`; for a user-owned repository
  there are no issue types). If the call rejects `type`, create the issue without it and
  add a `type:feature` label instead. Decide once per run and use the same mode for
  every story.
- `milestone` is the milestone **number**, not its title (see section 5).
- Keep both `number` (used in URLs and most paths) and `id` (the database id, needed
  for dependencies).

Update body, title, labels or milestone:

```bash
jq -n --arg b "$BODY" '{body:$b}' | gh api -H "$H" -X PATCH "$R/issues/12" --input -
```

Set or change the type with `PATCH` and `{type:"Task"}`; read it from `.type.name`.

Set status:

```bash
gh api -H "$H" -X PATCH "$R/issues/12" -f status=Todo -q .status.name
```

Read one issue: `gh api -H "$H" "$R/issues/12"`. The response includes `status`
(`{id, name, category}`), `issue_field_values`, `issue_dependencies_summary`.

## 5. Milestones and labels

```bash
gh api -H "$H" "$R/milestones?state=all&per_page=100" -q '.[] | {number, title, state}'
gh api -H "$H" -X POST "$R/milestones" -f title=M0 -f description="Q1 2027" -q .number

gh api -H "$H" "$R/labels?per_page=100" -q '.[].name'
gh api -H "$H" -X POST "$R/labels" -f name=user-story -f color=1d76db -f description="User story managed by the taskmonster skills"
```

Look up before creating; creating an existing milestone or label returns 422.

## 6. Priority and Effort

These are native issue fields defined on the repository owner (organization or user
account). Values are set by **field id** and **option name**.

1. Find the field ids (once per run):

   ```bash
   gh api -H "$H" "orgs/<owner>/issue-fields" -q '.[] | {id, name, data_type, options: [.options[]?.name]}'
   ```

   For a user-owned repository use `users/<owner>/issue-fields`. You need the ids of
   the fields named `Priority` and `Effort`.

   If that endpoint is out of reach (some tokens and sandboxes only allow
   repository-scoped paths), read the ids from any issue that already has the values
   set: every issue object carries `issue_field_values` with `issue_field_id` and
   `issue_field_name`. Failing that, ask the user to run the command above and paste
   the result, before falling back to labels.

2. Set values. `POST` adds or updates only the fields you send and leaves the rest
   alone (`PUT` would replace all field values on the issue, so do not use it):

   ```bash
   jq -n --argjson p 101 --argjson e 102 \
     '{issue_field_values:[{field_id:$p, value:"High"},{field_id:$e, value:"Medium"}]}' \
     | gh api -H "$H" -X POST "$R/issues/12/issue-field-values" --input -
   ```

   The value is the option **name** (`Urgent`, `High`, `Medium`, `Low`). Option ids
   are rejected. Sending one field leaves the issue's other fields unchanged.

3. Read: `gh api -H "$H" "$R/issues/12/issue-field-values"`. Each entry has
   `issue_field_id`, `issue_field_name`, `single_select_option.name`.

**Fallback to labels.** Use labels instead when any of these is true: the field list
endpoint returns 403 or 404; there is no field named `Priority` or `Effort`; setting a
value fails with 403, 404 or 422. Then:

- Create the labels on demand: `priority:urgent|high|medium|low`, `effort:high|medium|low`.
- An issue has at most one `priority:*` and one `effort:*` label. Remove the old one
  when the value changes:
  `gh api -H "$H" -X DELETE "$R/issues/12/labels/priority:high"`.
- Tell the user once per run that the label fallback is in use and why.
- If native fields become available later, move the values across and remove the
  `priority:*` and `effort:*` labels, so each story has one source for each value.

Decide once per run which mode applies and use it for every story, so a repository
never ends up with a mix.

## 7. Dependencies

Native "blocked by" relationships. The path uses the **number** of the blocked issue;
the body uses the database **`id`** of the blocking issue.

```bash
gh api -H "$H" "$R/issues/12/dependencies/blocked_by" -q '.[] | {number, id, state}'
gh api -H "$H" "$R/issues/12/dependencies/blocking"   -q '.[] | {number, id, state}'

gh api -H "$H" -X POST   "$R/issues/12/dependencies/blocked_by" -F issue_id=7249551586
gh api -H "$H" -X DELETE "$R/issues/12/dependencies/blocked_by/7249551586"
```

Adding a relationship that already exists returns 422 ("has already been taken");
treat that as success.

**GitHub does not reject cycles.** It will happily record A blocked by B and B blocked
by A. Check for cycles yourself before writing (the `cycles` field of
`tm_stories.py list` reports the ones already present).

## 8. Artifacts

Issue artifacts are named, versioned documents attached to an issue. Types: `generic`
(Markdown), `plan` (Markdown plan), `embedded_html` (a self-contained HTML page) and
`link`.

```bash
# list (bodies included)
gh api -H "$H" "$R/issues/12/artifacts?per_page=100" -q '.[] | {number, type, name}'

# create
jq -n --arg n "PLAN_VIEW-001.md" --rawfile b plan.md '{type:"plan", name:$n, body:$b}' \
  | gh api -H "$H" -X POST "$R/issues/12/artifacts" --input - -q '{number, name, html_url}'

# update content (creates a new version; type cannot change)
jq -n --rawfile b plan.md '{body:$b}' \
  | gh api -H "$H" -X PATCH "$R/issues/12/artifacts/3" --input -

# read one, with version history
gh api -H "$H" "$R/issues/12/artifacts/3" -q '{name: .artifact.name, versions: [.versions[].version]}'
```

Which type to use:

| Artifact | `type` | Body |
|---|---|---|
| `PLAN_*.md` | `plan` (if the API rejects `plan`, use `generic`) | Markdown |
| `DESIGN_*.md` and other Markdown | `generic` | Markdown |
| `MOCK_*.html` | `embedded_html` | The full HTML source: static, inline CSS, no scripts, no external requests |
| `API_*.yaml`, `API_*.json`, `API_*.rs` and any other code or data file | `generic` | A one-line description, then the whole file in one fenced code block with its language tag |

To update an artifact, find it by name in the list and `PATCH` its number. Two
artifacts on one issue may share a name, so if more than one matches, ask the user
which to update instead of guessing. Never delete an artifact unless the user asks.

With `gh` 2.103.0 or later the same operations exist as `gh issue artifact
list|view|create|edit`; either route is fine.

## 9. Comments

```bash
jq -n --arg b "$TEXT" '{body:$b}' | gh api -H "$H" -X POST "$R/issues/12/comments" --input -
```

Start every comment a skill writes with a bold tag naming the skill, e.g.
`**tm-analysis**`, so people can tell automated notes from human ones.

## 10. The GitHub Project

The project is required. Its URL is in the PRD header (`Project`), in the form
`https://github.com/orgs/<owner>/projects/<number>` or
`https://github.com/users/<owner>/projects/<number>`. Take `<owner>` and `<number>`
from it. Project commands need the `project` token scope; if a command reports a
missing scope, ask the user to run `gh auth refresh -s project` and stop until they
have.

```bash
# can we reach the project? (also returns its title)
gh project view <number> --owner <owner> --format json -q '{title, url}'

# tie the project to this repository (safe to repeat)
gh project link <number> --owner <owner> --repo <owner>/<repo>

# put an issue into the project
gh project item-add <number> --owner <owner> --url <issue html_url>
```

**Creating a story issue is two calls made back to back**: create the issue in the
repository (section 4), then `gh project item-add` with its URL. Treat them as one
operation:

- If the add fails, stop. Report which issues were created but are not yet in the
  project, and why, so the user can fix access and re-run. Do not go on creating more
  issues outside the project.
- Adding an issue that is already in the project is harmless.

Do not create draft items in the project (`gh project item-create`). A draft has no
issue number and cannot carry a milestone, labels, status, dependencies or artifacts,
so nothing else in the pipeline can work with it.

People can also create issues from the project's own "Create new issue" dialog. Those
land in the same repository, but the skills only recognise them as stories once they
have the `user-story` label and a title that starts with a story ID.

## 11. When something is unavailable

| Missing | What to do |
|---|---|
| No GitHub access, or issues disabled | Stop. Say which check failed. |
| Native status (`planning-statuses` 404) | Stop the skills that write status (`/tm-story`, `/tm-plan`). Read-only skills continue and show state (open/closed) instead. |
| Issue artifacts (404 on the artifacts path) | `/tm-plan` stops. Do not store plans anywhere else. |
| Native Priority/Effort fields | Use the label fallback (section 6). |
| Issue types (404 on `issue-types`, or no `Feature`) | Use the `type:feature` label (or `type:task`, `type:bug`) and tell the user once. |
| Native dependencies (404 on the dependencies path) | `/tm-deps` stops and explains. |
| Project unreachable, or `project` scope missing | `/tm-prd` and `/tm-story` stop and say what to fix. Read-only skills and the analysis skills continue; they work on issues. |
