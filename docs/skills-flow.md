# 🧭 Skills flow: updates and edge cases

How the seven skills fit together, what each one does when something is already there
(update), and what it does when something is wrong (edge case).

Legend: 🟥 stop and tell you why · 🟨 edge case · 🟦 update · 🟩 write · 🟪 decision · ⬜ start or end

## 1. The whole pipeline

```mermaid
flowchart TD
  idea(["💡 Idea"]) --> prd["📄 /tm-prd"]
  prd -->|"docs/PRD.md approved"| story["📝 /tm-story"]
  story -->|"issues in Backlog"| deps["🔗 /tm-deps"]
  deps -->|"blocked-by written"| analysis["⚖️ /tm-analysis"]
  analysis -->|"Priority + Effort"| plan["🛠️ /tm-plan"]
  plan -->|"PLAN + artifacts, status Todo"| next["🎯 /tm-next"]
  next --> build(["👩‍💻 Build"])
  list["📋 /tm-list"] -.->|"any time"| story

  prd -. "🔄 revise or cancel a story" .-> prd
  story -. "🔄 edit a story, split a big one" .-> story
  plan -. "⚠️ blocker found" .-> deps
  plan -. "🔄 effort now clearer" .-> analysis
  plan -. "⚠️ story too big" .-> story
  deps -. "🔄 unblocking changed" .-> analysis
  next -. "⚠️ blocker cancelled" .-> deps
  next -. "⚠️ story has no plan" .-> plan
  classDef stop fill:#fee2e2,stroke:#dc2626,color:#111827
  classDef edge fill:#fef3c7,stroke:#d97706,color:#111827
  classDef write fill:#dcfce7,stroke:#16a34a,color:#111827
  classDef upd fill:#dbeafe,stroke:#3b82f6,color:#111827
  classDef endpoint fill:#e5e7eb,stroke:#6b7280,color:#111827
  classDef dec fill:#ede9fe,stroke:#7c3aed,color:#111827
  class idea,build endpoint
```

## 2. One diagram per skill

### 📄 /tm-prd: idea to PRD

```mermaid
flowchart TD
  s(["/tm-prd idea"]) --> proj{"Project URL known?"}
  proj -- "no" --> ask["Ask for it"] --> repo
  proj -- "yes, from PRD header" --> repo{"Right repository?"}
  repo -- "no" --> stop1["🛑 Run it from a clone of the project repo"]
  repo -- "yes" --> access{"gh project scope OK?"}
  access -- "no" --> stop2["🛑 gh auth refresh -s project"]
  access -- "yes" --> exists{"docs/PRD.md exists?"}
  exists -- "no" --> create["🟢 Create mode"]
  exists -- "yes" --> revise["🔄 Revise mode: merge, never overwrite"]
  create --> research
  revise --> research["🔎 Research the web, share findings"]
  research --> interview["💬 Interview: users, metric, guardrail, scope"]
  interview --> weak{"Vague metric, no guardrail,<br/>or technical detail?"}
  weak -- "yes" --> challenge["⚠️ Challenge and propose a fix"] --> interview
  weak -- "no" --> draft["Draft Story Index"]
  draft --> approve{"You approve?"}
  approve -- "no" --> interview
  approve -- "yes" --> write["✍️ Write docs/PRD.md"]
  write --> cancel{"Cancelled a story?"}
  cancel -- "yes" --> strike["⚠️ Strike through the row, keep the ID,<br/>tell you its issue is still open"]
  cancel -- "no" --> done(["➡️ Next: /tm-story"])
  strike --> done
  classDef stop fill:#fee2e2,stroke:#dc2626,color:#111827
  classDef edge fill:#fef3c7,stroke:#d97706,color:#111827
  classDef write fill:#dcfce7,stroke:#16a34a,color:#111827
  classDef upd fill:#dbeafe,stroke:#3b82f6,color:#111827
  classDef endpoint fill:#e5e7eb,stroke:#6b7280,color:#111827
  classDef dec fill:#ede9fe,stroke:#7c3aed,color:#111827
  class stop1,stop2 stop
  class challenge,strike edge
  class write write
  class revise upd
  class s,done endpoint
  class proj,repo,access,exists,weak,approve,cancel dec
```

### 📝 /tm-story: index rows to GitHub issues

```mermaid
flowchart TD
  s(["/tm-story"]) --> pre{"PRD exists and<br/>project reachable?"}
  pre -- "no" --> stop["🛑 Run /tm-prd or fix access first"]
  pre -- "yes" --> pick{"Which stories?"}
  pick -- "no argument" --> newrows["Rows without an issue"]
  pick -- "IDs" --> upd["🔄 Existing issue = update"]
  pick -- "new idea" --> nextid["New story, next free ID, add to index"]
  newrows --> draft
  upd --> draft
  nextid --> draft["🔎 Research, then draft in batches of ~5"]
  draft --> big{"More than 6-8 behaviours?"}
  big -- "yes" --> split["⚠️ Propose a split, new story gets next ID"] --> draft
  big -- "no" --> cover{"Edge cases, failures,<br/>observable Then?"}
  cover -- "no" --> challenge["⚠️ Ask and challenge"] --> draft
  cover -- "yes" --> confirm{"One confirmation list OK?"}
  confirm -- "no" --> draft
  confirm -- "yes" --> started{"Updating a story that is<br/>In progress or later?"}
  started -- "yes" --> warn["⚠️ Warn, you decide, never reset status"]
  started -- "no" --> create
  warn --> create["✍️ Create labels, milestones, issues,<br/>add each to the project"]
  create --> types{"Owner has issue types?"}
  types -- "no" --> label["⚠️ Use type:feature label"] --> out
  types -- "yes" --> out(["➡️ PRD links filled. Next: /tm-deps"])
  classDef stop fill:#fee2e2,stroke:#dc2626,color:#111827
  classDef edge fill:#fef3c7,stroke:#d97706,color:#111827
  classDef write fill:#dcfce7,stroke:#16a34a,color:#111827
  classDef upd fill:#dbeafe,stroke:#3b82f6,color:#111827
  classDef endpoint fill:#e5e7eb,stroke:#6b7280,color:#111827
  classDef dec fill:#ede9fe,stroke:#7c3aed,color:#111827
  class stop stop
  class split,challenge,warn,label edge
  class create write
  class upd upd
  class s,out endpoint
  class pre,pick,big,cover,confirm,started,types dec
```

### 🔗 /tm-deps: what blocks what

```mermaid
flowchart TD
  s(["/tm-deps"]) --> load["Load all stories, plans, existing links"]
  load --> find["Find direct dependencies:<br/>functional, interface or data, stated in a PLAN"]
  find --> notdep["⚠️ Not dependencies: same files, loose theme, priority"]
  notdep --> check{"Check the graph"}
  check -- "cycle" --> cyc["⚠️ Do not write it, ask which direction is real"]
  check -- "earlier milestone blocked by later" --> inv["⚠️ Warn, suggest moving one"]
  check -- "stale link on GitHub" --> stale["🔄 Propose removal with a reason"]
  check -- "ok" --> preview
  cyc --> preview
  inv --> preview
  stale --> preview["Preview table"]
  preview --> ok{"Write N changes?"}
  ok -- "no" --> end0(["Nothing written"])
  ok -- "yes" --> write["✍️ blocked-by + reason comment on GitHub,<br/>remove only what you agreed to"]
  write --> prdcopy["🔄 Refresh PRD columns and Dependencies graph"]
  prdcopy --> out(["➡️ Next: re-run /tm-analysis"])
  classDef stop fill:#fee2e2,stroke:#dc2626,color:#111827
  classDef edge fill:#fef3c7,stroke:#d97706,color:#111827
  classDef write fill:#dcfce7,stroke:#16a34a,color:#111827
  classDef upd fill:#dbeafe,stroke:#3b82f6,color:#111827
  classDef endpoint fill:#e5e7eb,stroke:#6b7280,color:#111827
  classDef dec fill:#ede9fe,stroke:#7c3aed,color:#111827
  class notdep,cyc,inv edge
  class write write
  class stale,prdcopy upd
  class s,end0,out endpoint
  class check,ok dec
```

Closed stories are shown in the graph but never modified. Links people added by hand are
never removed without your agreement.

### ⚖️ /tm-analysis: Priority, then Effort

```mermaid
flowchart TD
  s(["/tm-analysis"]) --> scope{"Scope"}
  scope -- "default" --> miss["Open stories missing a value"]
  scope -- "IDs" --> ids["Those stories"]
  scope -- "--all" --> all["Every open story, 🔄 re-assess"]
  miss --> pr
  ids --> pr
  all --> pr["1️⃣ Priority: metric, milestone, unblocking, guardrail"]
  pr --> ef["2️⃣ Effort: behaviours, areas, interfaces, unknowns"]
  ef --> noplan{"Story has a PLAN?"}
  noplan -- "no" --> low["⚠️ Mark low confidence, suggest /tm-plan"]
  noplan -- "yes" --> unsure
  low --> unsure{"Unsure about some?"}
  unsure -- "yes" --> ask["💬 Ask, grouped"] --> dry
  unsure -- "no" --> dry{"--dry-run?"}
  dry -- "yes" --> show(["Show result, write nothing"])
  dry -- "no" --> write["✍️ Native fields, else priority:* and effort:* labels,<br/>comment with the old value"]
  write --> hi{"Effort High?"}
  hi -- "yes" --> sug["⚠️ Suggest /tm-story split"]
  hi -- "no" --> urg
  sug --> urg{"More than 1/3 Urgent?"}
  urg -- "yes" --> flag["⚠️ Priority stopped discriminating, ask"]
  urg -- "no" --> out(["➡️ Next: /tm-plan"])
  flag --> out
  classDef stop fill:#fee2e2,stroke:#dc2626,color:#111827
  classDef edge fill:#fef3c7,stroke:#d97706,color:#111827
  classDef write fill:#dcfce7,stroke:#16a34a,color:#111827
  classDef upd fill:#dbeafe,stroke:#3b82f6,color:#111827
  classDef endpoint fill:#e5e7eb,stroke:#6b7280,color:#111827
  classDef dec fill:#ede9fe,stroke:#7c3aed,color:#111827
  class low,sug,flag edge
  class write write
  class all upd
  class s,show,out endpoint
  class scope,noplan,unsure,dry,hi,urg dec
```

Effort never changes Priority. Closed, `Not planned` and `Duplicate` stories are skipped.

### 🛠️ /tm-plan: one story to a build-ready plan

```mermaid
flowchart TD
  s(["/tm-plan ID"]) --> pre{"Issue has user-story label,<br/>acceptance criteria, artifacts available?"}
  pre -- "no" --> stop["🛑 Send to /tm-story or fix GitHub"]
  pre -- "yes" --> blk{"Blocker has no PLAN?"}
  blk -- "yes" --> adv["⚠️ Recommend planning the blocker first"]
  blk -- "no" --> inv
  adv --> inv["🔎 Read story, PRD, AGENTS.md, CLAUDE.md, code,<br/>search prior art"]
  inv --> conflict{"Story breaks a repo rule?"}
  conflict -- "yes" --> halt["🛑 Quote the rule, you change the story or the rule"]
  conflict -- "no" --> q["💬 Question and challenge"]
  q --> big{"Too big or over-engineered?"}
  big -- "yes" --> split["⚠️ Recommend split or simplify"] --> q
  big -- "no" --> needs{"Needs another story first?"}
  needs -- "yes" --> risk["⚠️ Note under Risks, suggest /tm-deps"]
  needs -- "no" --> present
  risk --> present["Show PLAN + DESIGN / API / MOCK"]
  present --> ok{"You approve?"}
  ok -- "no" --> q
  ok -- "yes" --> had{"Story already has a PLAN?"}
  had -- "yes" --> re["🔄 Update artifacts in place,<br/>warn if In progress or later"]
  had -- "no" --> w
  re --> w["✍️ Write artifacts, Backlog to Todo only"]
  w --> out(["➡️ Next: /tm-analysis, /tm-next"])
  classDef stop fill:#fee2e2,stroke:#dc2626,color:#111827
  classDef edge fill:#fef3c7,stroke:#d97706,color:#111827
  classDef write fill:#dcfce7,stroke:#16a34a,color:#111827
  classDef upd fill:#dbeafe,stroke:#3b82f6,color:#111827
  classDef endpoint fill:#e5e7eb,stroke:#6b7280,color:#111827
  classDef dec fill:#ede9fe,stroke:#7c3aed,color:#111827
  class stop,halt stop
  class adv,split,risk edge
  class w write
  class re upd
  class s,out endpoint
  class pre,blk,conflict,big,needs,ok,had dec
```

### 📋 /tm-list and 🎯 /tm-next: read-only

```mermaid
flowchart TD
  l(["/tm-list"]) --> lf["Apply filters: milestone, status, priority, label, assignee"]
  lf --> lt["Table + summary"]
  lt --> drift{"PRD differs from GitHub?"}
  drift -- "yes" --> note["⚠️ Report only, name the skill that fixes it"]
  drift -- "no" --> lend(["Done"])
  note --> lend

  n(["/tm-next"]) --> group["Group: ready, almost ready, blocked,<br/>needs attention, in progress, done"]
  group --> cancelled{"A blocker was cancelled?"}
  cancelled -- "yes" --> att["⚠️ Needs attention: you decide, never counts as done"]
  cancelled -- "no" --> conf
  att --> conf{"PLAN Affected Areas<br/>overlap, or no PLAN?"}
  conf -- "overlap" --> dont["⚠️ Do not start together"]
  conf -- "no PLAN" --> unk["⚠️ Conflict unknown, not assumed safe"]
  conf -- "clear" --> rec
  dont --> rec
  unk --> rec["🎯 Start first + parallel sets"]
  rec --> miss{"Priority or dependencies missing?"}
  miss -- "yes" --> cav["⚠️ Still recommend, state the weaker basis"]
  miss -- "no" --> nend(["Done"])
  cav --> nend
  classDef stop fill:#fee2e2,stroke:#dc2626,color:#111827
  classDef edge fill:#fef3c7,stroke:#d97706,color:#111827
  classDef write fill:#dcfce7,stroke:#16a34a,color:#111827
  classDef upd fill:#dbeafe,stroke:#3b82f6,color:#111827
  classDef endpoint fill:#e5e7eb,stroke:#6b7280,color:#111827
  classDef dec fill:#ede9fe,stroke:#7c3aed,color:#111827
  class note,att,dont,unk,cav edge
  class l,lend,n,nend endpoint
  class drift,cancelled,conf,miss dec
```

## 3. Edge cases at a glance

| Skill | ⚠️ Situation | What it does |
|---|---|---|
| 📄 `/tm-prd` | PRD already exists | Revises in place, never starts a second PRD |
| 📄 `/tm-prd` | Story cancelled | Strikes the row through, keeps the ID, tells you the issue is still open |
| 📄 `/tm-prd` | Vague metric, no guardrail | Challenges and proposes a concrete fix |
| 📝 `/tm-story` | Story has an issue | Shows the diff, warns if work started, never resets status |
| 📝 `/tm-story` | Story too big | Proposes a split, new story takes the next ID |
| 📝 `/tm-story` | No issue types on the owner | Uses a `type:feature` label |
| 🔗 `/tm-deps` | Cycle | Does not write it, asks which direction is real |
| 🔗 `/tm-deps` | Milestone inversion | Warns, never edits milestones |
| 🔗 `/tm-deps` | Stale or human-made link | Proposes removal, only removes with your agreement |
| ⚖️ `/tm-analysis` | No PLAN | Marks low confidence, suggests `/tm-plan` |
| ⚖️ `/tm-analysis` | Effort High | Suggests splitting, never splits |
| ⚖️ `/tm-analysis` | Over a third Urgent | Says priority stopped discriminating |
| 🛠️ `/tm-plan` | Blocker unplanned | Recommends planning it first |
| 🛠️ `/tm-plan` | Story breaks `AGENTS.md` or `CLAUDE.md` | Stops, you choose what changes |
| 🛠️ `/tm-plan` | Re-plan | Updates artifacts in place, status never moves back |
| 📋 `/tm-list` | PRD and GitHub differ | Reports the difference, GitHub wins |
| 🎯 `/tm-next` | Blocker cancelled | Lists under "needs attention", not treated as done |
| 🎯 `/tm-next` | Two ready stories touch the same area | Says not to start them together |
| 🎯 `/tm-next` | Missing data | Still recommends and states what is missing |
