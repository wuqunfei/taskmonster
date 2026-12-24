# PRD template

Section titles, table column names and their order are fixed and stay in English.
Prose is written in the project's primary language.

```markdown
# PRD: <Product or Feature Name>

| Field | Value |
|---|---|
| **Target Release** | <M0 (Q1 2027)> |
| **Milestone / Status** | `<M0>` · <Draft / In Review / Approved> |
| **Core Team** | Owner: <Name> · Design: <Name> · Eng: <Name> |
| **Language** | <English> |
| **ID Prefix** | `<VIEW>` |
| **Project** | <https://github.com/orgs/acme/projects/10> |

### Objective & Problem
<2-3 sentences: who has the problem, why it matters now, what success looks like.>

### Success Metrics
| Goal | Metric |
|---|---|
| <Primary outcome> | <Measurable target and timeframe> |
| Guardrail (<what must not get worse>) | <Threshold> |

### Assumptions
- <Key assumption about user behaviour, workflow or environment.>

### Story Index
| ID | Title | Milestone | Priority | Effort | Labels | Summary | Issue | Blocked by | Blocking |
|---|---|---|---|---|---|---|---|---|---|
| **<VIEW-001>** | <Short title> | <M0> |  |  | <reporting> | <One-line outcome for the user> |  |  |  |

### Open Questions
| Question | Decision / Answer | Date |
|---|---|---|
| <Unresolved product question> | *TBD — Owner: <Name>* | — |

### Out of Scope (Non-Goals)
- <What this PRD will not deliver in the target release.>

### References
- [R1] [<Title>](<url>) — <what it says> — <how it shaped this PRD>
```

## Rules

- The `Project` row is required: the PRD belongs to a GitHub Project and its repository.
- With more than one milestone, keep one `Objective & Problem` and one `Success
  Metrics` section and add a short sub-heading per milestone inside each
  (`#### M1`), so the top of the document still reads in under two minutes.
- `Priority`, `Effort`, `Issue`, `Blocked by` and `Blocking` start empty. `/tm-analysis`
  fills the first two, `/tm-story` fills `Issue` with the issue number, `/tm-deps` fills
  the last two. Once an issue exists the ID becomes a link: `[**VIEW-001**](url)`, and
  `Issue` is `[#12](url)`.
- A cancelled story keeps its row: `| ~~VIEW-004~~ | ~~Old title~~ | M0 | … |`.
- A `### Dependencies` section may exist at the end of the file (a Mermaid graph and one
  legend line). `/tm-deps` owns it; leave it as it is.
- The `ID Prefix` is chosen by the AI from the topic, not asked of the user.
- `### References` lists the sources the research used, each a working link with a line
  on what it says and how it shaped the PRD; cite them in the text as [R1], [R2]. List
  only sources actually read. Write "None" with the reason if no research was needed.
- No technical implementation detail anywhere in this document.

## Example (filled in)

```markdown
# PRD: Personal Saved Views

| Field | Value |
|---|---|
| **Target Release** | M0 (Q1 2027) |
| **Milestone / Status** | `M0` · Draft |
| **Core Team** | Owner: Alex · Design: Maya · Eng: Sam |
| **Language** | English |
| **ID Prefix** | `VIEW` |
| **Project** | https://github.com/orgs/acme/projects/10 |

### Objective & Problem
Analysts rebuild the same filters, sorting and column selections every time they open
a workspace. Giving them personal saved views cuts repetitive setup and speeds up
daily analysis.

### Success Metrics
| Goal | Metric |
|---|---|
| Reduce repetitive setup | 40% of active analysts create at least 1 saved view within 14 days of launch |
| Guardrail (no broken views) | Less than 2% of saved-view opens trigger a support complaint or error |

### Assumptions
- Most analysts work on desktop screens and reuse 2-5 recurring setups per week.
- Users do not need to share views with teammates in M0.

### Story Index
| ID | Title | Milestone | Priority | Effort | Labels | Summary | Issue | Blocked by | Blocking |
|---|---|---|---|---|---|---|---|---|---|
| **VIEW-001** | Save the current view | M0 |  |  | saved-views | An analyst saves filters, sort order and visible columns under a name. |  |  |  |
| **VIEW-002** | Open a view with missing columns | M0 |  |  | saved-views, resilience | A saved view still opens when a referenced column was removed. |  |  |  |

### Open Questions
| Question | Decision / Answer | Date |
|---|---|---|
| Should we cap the number of saved views per user? | *TBD — Owner: Alex* | — |

### Out of Scope (Non-Goals)
- Sharing or publishing saved views to teammates (planned for M2).
- Scheduling automated exports or alerts from a saved view.
```
