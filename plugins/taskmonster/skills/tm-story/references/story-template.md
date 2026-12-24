# Story issue body

The issue title is `<ID>: <Title>`. The body follows this structure. Headings and the
words `Given`, `When`, `Then` stay in English; the rest is in the project's primary
language.

```markdown
**User Story:** As a <specific role>, I want <capability>, so that <benefit>.

## Behaviors & Acceptance Criteria

1. **<Behavior name>** *(Happy path)*
   - **Given** <initial context>,
   - **When** <user action or event>,
   - **Then** <observable outcome>.

2. **<Behavior name>** *(Edge case)*
   - **Given** <initial context>,
   - **When** <user action or event>,
   - **Then** <observable outcome>.

3. **<Behavior name>** *(Failure / recovery)*
   - **Given** <initial context>,
   - **When** <user action or event>,
   - **Then** <observable outcome>.

## Out of Scope
- <What this story does not cover.>

## References
- [R1] [<Title>](<url>) — <what it says> — <how it shaped this story>

---
PRD: [docs/PRD.md](<link to docs/PRD.md in the repository>) · Story `<ID>`
```

## Rules

- One Given/When/Then block per distinct behaviour. Name each behaviour and tag its
  kind: *Happy path*, *Edge case*, *Conflict*, *Failure / recovery*, *Permission*.
- More than 6-8 behaviours means the story should be split.
- Written from the user's or business stakeholder's point of view. No APIs, schemas,
  frameworks, code or file paths.
- `## References` lists the sources the research used, each a working link with a line on
  how it shaped the story. Cite them in a behaviour's text as [R1] only where they
  decided something. Omit the section when no outside source was used.
- Do not put milestone, priority, effort, status or dependencies in the body. They are
  issue metadata on GitHub and would only go stale here.

## Example

Title: `VIEW-001: Save the current view`

```markdown
**User Story:** As an analyst, I want to save my current filters, sort order and
visible columns under a name, so that I don't have to rebuild them every time I open
the workspace.

## Behaviors & Acceptance Criteria

1. **Save a new view** *(Happy path)*
   - **Given** I have applied filters, a sort order and a column selection,
   - **When** I save the view under a name that is not in use,
   - **Then** the view appears in my list of saved views and opening it restores all
     three settings.

2. **Name already in use** *(Conflict)*
   - **Given** I already have a saved view called "Weekly review",
   - **When** I save another view under the same name,
   - **Then** I am warned that it will replace the existing view and nothing is
     replaced until I confirm.

3. **Empty name** *(Edge case)*
   - **Given** I am saving a view,
   - **When** I leave the name empty,
   - **Then** I am told a name is required and the view is not saved.

4. **Saving fails** *(Failure / recovery)*
   - **Given** I am saving a view,
   - **When** the save cannot be completed,
   - **Then** I am told it did not save, my current filters stay as they are, and I
     can try again.

## Out of Scope
- Sharing a saved view with teammates.
- Setting a saved view as the default for a workspace.

---
PRD: [docs/PRD.md](https://github.com/acme/analytics/blob/main/docs/PRD.md) · Story `VIEW-001`
```
