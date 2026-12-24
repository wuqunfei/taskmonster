# PLAN artifact

Name: `PLAN_<story id>.md` (e.g. `PLAN_VIEW-001.md`). Section titles are fixed and stay
in English, because `/tm-analysis`, `/tm-deps` and `/tm-next` read them. Prose is in
the project's primary language.

```markdown
# PLAN: <ID> <Story title>

Type: <Feature | Task | Bug>

## Summary
<2-4 sentences: what will be built and the outcome for the user.>

## Approach
<The chosen approach and why. Name the alternatives considered and why they lost, in a
line each. Point to DESIGN_/API_/MOCK_ artifacts for detail. Where a choice rests on a
source, cite it as [R1], [R2] and so on, matching the References section.>

## Affected Areas
- `<module or path>` — <new | changed> — <what changes>
- `<interface or data structure>` — <new | changed> — <what changes>

## Steps
1. <Step> — covers behaviour <n>
2. <Step> — covers behaviours <n>, <m>

## Test Plan
| Behaviour | Given / When / Then (short) | How it is verified |
|---|---|---|
| 1. <name> | <short form> | <unit / integration / end-to-end test, or manual check> |

## Constraints Applied
- <Rule> — from `<AGENTS.md | CLAUDE.md | referenced document>` — <how the plan honours it>

## Risks
- <Risk or open dependency> — <mitigation, or the story it depends on>

## Out of Scope
- <What this plan deliberately does not do.>

## References
- [R1] [<Title>](<url>) — <what it says> — <how it shaped the plan, or why it was set aside>
- None: <why no outside source was needed, e.g. the story is specific to this product>

## Open Questions
- <Question> — Owner: <Name>
```

## Rules

- **Affected Areas is required and must be specific.** `/tm-next` compares this list
  across stories to tell which ones can be developed in parallel without colliding.
  Name modules, paths, interfaces and data structures; "backend" is not specific
  enough. In a new repository, list what will be created.
- Every behaviour of the story appears in at least one Step and one Test Plan row.
- Steps are ordered and small enough that each could be one commit or pull request.
- `Constraints Applied` lists only rules that shaped this plan. Write "None apply" if
  that is true.
- Record dependencies on other stories under Risks, by story ID.
- `References`: every decision in `Approach` that came from outside knowledge cites a
  source. List only sources you actually read, with a working link. Write "None" with the
  reason when no research was needed; never invent a link.
- Keep the plan to roughly one or two screens. Put long material in a `DESIGN_`
  artifact and refer to it.

## Wrapping code and data files

An `API_*.yaml`, `API_*.json`, `API_*.rs` or similar artifact is stored as a Markdown
artifact whose body is one line of description followed by the entire file in one
fenced code block with its language tag:

````markdown
REST contract for saved views (OpenAPI 3.1).

```yaml
openapi: 3.1.0
info:
  title: Saved Views
  version: 0.1.0
paths: {}
```
````

A `MOCK_*.html` artifact is stored as an HTML artifact and holds a complete, static,
self-contained page: inline CSS only, no JavaScript, no external requests (fonts,
images and stylesheets included). GitHub shows HTML artifacts in a restricted sandbox,
and some environments reject artifacts that contain scripts, so a static page is the
form that works everywhere. Show each state the story describes (empty, error, after
an action) as its own labelled section of the page instead of scripting transitions.
