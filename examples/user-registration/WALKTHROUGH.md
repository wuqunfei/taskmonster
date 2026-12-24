# 🎬 Walkthrough: user registration, idea to ready-to-build

Six commands, one small product. Each step shows **what you type**, **what the skill
does**, and **what you get**. The finished PRD is in [PRD.md](PRD.md).

> Names, project and issue numbers are invented.

```mermaid
flowchart LR
  A["1 📄 /tm-prd"] --> B["2 📝 /tm-story"] --> C["3 🔗 /tm-deps"] --> D["4 ⚖️ /tm-analysis"] --> E["5 🛠️ /tm-plan"] --> F["6 🎯 /tm-next"]
```

## 📄 Step 1: write the PRD

**You type**
```
/tm-prd Visitors cannot buy without an account and many give up at sign-up.
I want a short, safe registration flow.
```

**What happens**
- Links your GitHub Project to the repository, then switches to plan mode (read-only).
- Searches the web for how similar shops handle sign-up and shares the findings.
- Asks one topic at a time: who, why now, the success number, the guardrail, scope.
- Picks the ID prefix itself (`REG`) and shows the draft for approval.

**Result**

| You get | Where |
|---|---|
| A 1-page PRD with objective, metrics, scope and six story rows | `docs/PRD.md` |

| ID | Title | Labels |
|---|---|---|
| REG-001 | Sign up with email and password | onboarding |
| REG-002 | Confirm my email address | onboarding |
| REG-003 | Sign in to my account | onboarding |
| REG-004 | Get the confirmation email again | onboarding, resilience |
| REG-005 | Reset a forgotten password | account-recovery |
| REG-006 | Limit repeated sign-up attempts | abuse-protection |

⚠️ *Edge case:* you say "make sign-up better". The skill asks for a number and a
timeframe. It will not write a goal it cannot measure.

## 📝 Step 2: turn rows into stories

**You type**
```
/tm-story
```

**What happens**
- Drafts each story with a role, a benefit, Given/When/Then behaviours and an Out of Scope list.
- Asks about the unhappy paths: expired link, email already used, weak password.
- Shows **one** list of everything it will create, then waits for your yes.
- Creates the issues in the project with status `Backlog`.

**Result**

| Story | Type | Milestone | Status | Issue |
|---|---|---|---|---|
| REG-001: Sign up with email and password | Feature | M0 | ⬜ Backlog | #1 |
| REG-002: Confirm my email address | Feature | M0 | ⬜ Backlog | #2 |
| REG-003: Sign in to my account | Feature | M0 | ⬜ Backlog | #3 |
| REG-004: Get the confirmation email again | Feature | M0 | ⬜ Backlog | #4 |
| REG-005: Reset a forgotten password | Feature | M0 | ⬜ Backlog | #5 |
| REG-006: Limit repeated sign-up attempts | Feature | M0 | ⬜ Backlog | #6 |

A story as it appears on the issue (shortened):

```markdown
REG-001: Sign up with email and password
As a visitor, I want to create an account, so that I can buy and come back later.

Behaviors
1. Valid sign-up
   Given I am not signed in
   When I enter a new email address and a strong password
   Then I see "Check your email" and my account exists, not yet confirmed
2. Email already used
   Given an account exists for this email
   When I try to sign up with it
   Then I am told to sign in instead, and nobody learns whether the email was registered

Out of scope: social sign-in, two-factor authentication
```

🔄 *Update:* run `/tm-story REG-001` again to edit it. You see the difference first, and
if work has started you are warned before anything changes.

## 🔗 Step 3: find what blocks what

**You type**
```
/tm-deps
```

**What happens**
- Reads all six stories and finds only direct dependencies.
- Shows a preview table and asks "Write 5 changes?" once.
- Writes native **blocked-by** links on GitHub, with a one-line reason as a comment each.
- Copies the links and a graph back into the PRD as a backup.

**Result**

| Blocked story | Blocked by | Reason |
|---|---|---|
| REG-002 | REG-001 | there must be an account before an email can be confirmed |
| REG-003 | REG-002 | only confirmed customers can sign in |
| REG-004 | REG-002 | resending needs the confirmation flow to exist |
| REG-005 | REG-001 | a password can only be reset for an existing account |
| REG-006 | REG-001 | the limit applies to the sign-up form |

```mermaid
graph TD
  R1["REG-001 Sign up"]:::backlog --> R2["REG-002 Confirm email"]:::backlog
  R1 --> R5["REG-005 Reset password"]:::backlog
  R1 --> R6["REG-006 Limit sign-ups"]:::backlog
  R2 --> R3["REG-003 Sign in"]:::backlog
  R2 --> R4["REG-004 Resend email"]:::backlog
  classDef backlog fill:#e5e7eb,stroke:#6b7280,color:#111827
```

⚠️ *Edge case:* you suggest "REG-001 should wait for REG-003". That would make a loop
(001 → 002 → 003 → 001), so nothing is written and you are asked which direction is real.

## ⚖️ Step 4: set Priority, then Effort

**You type**
```
/tm-analysis
```

**What happens**
- Judges Priority first (success metric, milestone, what it unblocks, guardrails).
- Judges Effort second and never lets it change the Priority.
- Writes both to GitHub, with a comment that explains why.

**Result**

| Story | Priority | Effort | Why |
|---|---|---|---|
| REG-001 | Urgent | Medium | everything else waits on it |
| REG-002 | Urgent | Medium | the success metric counts confirmed emails |
| REG-003 | High | Low | needed to use the account, small |
| REG-004 | Medium | Low | helps recovery, the milestone works without it |
| REG-005 | High | Medium | stops customers getting locked out |
| REG-006 | High | Medium | protects the abuse guardrail |

⚠️ *Edge case:* no PLAN exists yet, so each answer is marked **low confidence**. Re-run
after Step 5 for a sharper Effort. Add `--dry-run` to see the result without writing.

## 🛠️ Step 5: plan one story

**You type**
```
/tm-plan REG-001
```

**What happens**
- Back in plan mode. Reads the story, the PRD, `AGENTS.md` and `CLAUDE.md`, and the code.
- Looks up how well-known projects handle sign-up (password rules, duplicate emails).
- Questions you until there are no guesses, then shows the full plan.
- After your approval, stores the artifacts on the issue and moves it `Backlog` to `Todo`.

**Result**

| Artifact | Purpose |
|---|---|
| `PLAN_REG-001.md` | Steps, affected areas, risks, a test for every behaviour |
| `API_REST.yaml` | The sign-up request and its error replies |
| `MOCK_sign-up.html` | A static page of the sign-up form |

Status: ⬜ Backlog → 🟦 Todo

⚠️ *Edge case:* `/tm-plan REG-003` first says that REG-002, which blocks it, has no plan,
and recommends planning REG-002 before this one.

## 🎯 Step 6: decide what to build

**You type**
```
/tm-next
```

**What happens**
- Lists stories whose blockers are all done and compares the PLAN "Affected Areas".
- Recommends one story to start and every set that can safely run in parallel.

**Result** (after REG-001 is done and REG-002 is planned)

| Group | Stories |
|---|---|
| 🟦 Ready to develop | REG-002 |
| ⬜ Ready to plan | REG-005, REG-006 |
| 🔒 Blocked | REG-003, REG-004 (wait for REG-002) |

> 🎯 **Start first: REG-002.** It unblocks two stories, REG-003 and REG-004.

⚠️ *Edge case:* if REG-005 and REG-006 both change the sign-up form, `/tm-next` tells you
**not to start them together**, and names the shared area.

## 📋 Any time: check the board

```
/tm-list --status "In progress"
```

Read-only table of every story with status, priority, effort and blockers, plus a note
if the PRD and GitHub have drifted apart.

---

📄 See the finished PRD: [PRD.md](PRD.md)
