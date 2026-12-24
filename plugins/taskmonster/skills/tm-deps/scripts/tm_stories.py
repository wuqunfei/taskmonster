#!/usr/bin/env python3
"""Read user-story issues from GitHub for the taskmonster skills.

Subcommands:
  list     JSON list of every user-story issue with status, priority, effort,
           labels, milestone, assignees and dependencies.
  next     JSON readiness report: which stories can start, which are blocked,
           and how many stories each one unblocks.
  mermaid  Mermaid dependency graph, grouped by milestone, coloured by status.
           Only the bold ID in each node is a link; no legend box.
  deps     Blocked by / Blocking per story, with links (for the PRD Story Index).

Options: --prefix MKT limits any command to stories with that ID prefix.

Needs the `gh` CLI (any version) and Python 3.8+. No third-party packages.
"""

import argparse
import json
import re
import subprocess
import sys

API_VERSION = "X-GitHub-Api-Version: 2026-03-10"
STORY_LABEL = "user-story"
ID_RE = re.compile(r"^\s*([A-Z][A-Z0-9]*-\d+)\s*:\s*(.+?)\s*$")
PRIORITY_ORDER = ["Urgent", "High", "Medium", "Low"]
EFFORT_ORDER = ["High", "Medium", "Low"]
NOT_STARTED = {"Backlog", "Todo", "Draft"}
CANCELLED = {"Not planned", "Duplicate"}


def gh(path, repo=None, paginate=False):
    """GET a REST path with gh and return parsed JSON."""
    cmd = ["gh", "api", "-H", API_VERSION]
    if paginate:
        cmd.append("--paginate")
    cmd.append(path)
    out = subprocess.run(cmd, capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(f"gh api {path} failed: {out.stderr.strip() or out.stdout.strip()}")
    text = out.stdout.strip()
    if not text:
        return []
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        # --paginate concatenates one JSON array per page
        items = []
        dec = json.JSONDecoder()
        i = 0
        while i < len(text):
            while i < len(text) and text[i].isspace():
                i += 1
            if i >= len(text):
                break
            obj, i = dec.raw_decode(text, i)
            items.extend(obj if isinstance(obj, list) else [obj])
        return items


def detect_repo():
    out = subprocess.run(
        ["gh", "repo", "view", "--json", "nameWithOwner", "-q", ".nameWithOwner"],
        capture_output=True,
        text=True,
    )
    if out.returncode == 0 and out.stdout.strip():
        return out.stdout.strip()
    out = subprocess.run(["git", "remote", "get-url", "origin"], capture_output=True, text=True)
    m = re.search(r"[:/]([^/:]+)/([^/]+?)(?:\.git)?/?$", out.stdout.strip())
    if m:
        return f"{m.group(1)}/{m.group(2)}"
    sys.exit("Could not work out the repository. Pass --repo owner/name.")


def status_of(issue):
    """Native status name, or a state-derived stand-in when status is unavailable."""
    st = issue.get("status")
    if isinstance(st, dict) and st.get("name"):
        return st["name"]
    if issue.get("state") == "closed":
        reason = issue.get("state_reason")
        return {"not_planned": "Not planned", "duplicate": "Duplicate"}.get(reason, "Done")
    return "Open"


def field_value(issue, name, order):
    """Return (value, source) for Priority/Effort from a native field or a label."""
    for fv in issue.get("issue_field_values") or []:
        fname = (
            fv.get("issue_field_name")
            or fv.get("name")
            or (fv.get("issue_field") or {}).get("name")
        )
        if fname and fname.lower() == name.lower():
            opt = (fv.get("single_select_option") or {}).get("name") or fv.get("value")
            if isinstance(opt, str):
                for o in order:
                    if o.lower() == opt.lower():
                        return o, "field"
    prefix = name.lower() + ":"
    for lb in issue.get("labels") or []:
        ln = (lb.get("name") if isinstance(lb, dict) else str(lb)) or ""
        if ln.lower().startswith(prefix):
            v = ln[len(prefix) :].strip()
            for o in order:
                if o.lower() == v.lower():
                    return o, "label"
    return None, None


def load_stories(repo, with_artifacts=False):
    base = f"repos/{repo}"
    raw = gh(f"{base}/issues?state=all&labels={STORY_LABEL}&per_page=100", paginate=True)
    stories = []
    for it in raw:
        if "pull_request" in it:
            continue
        m = ID_RE.match(it.get("title") or "")
        if not m:
            continue
        priority, psrc = field_value(it, "Priority", PRIORITY_ORDER)
        effort, esrc = field_value(it, "Effort", EFFORT_ORDER)
        labels = []
        for lb in it.get("labels") or []:
            ln = lb.get("name") if isinstance(lb, dict) else str(lb)
            if ln == STORY_LABEL or ln.lower().startswith(("priority:", "effort:", "type:")):
                continue
            labels.append(ln)
        stories.append(
            {
                "id": m.group(1),
                "title": m.group(2),
                "number": it["number"],
                "issue_id": it["id"],
                "url": it.get("html_url"),
                "state": it.get("state"),
                "state_reason": it.get("state_reason"),
                "type": (it.get("type") or {}).get("name")
                or next(
                    (
                        name[5:]
                        for name in (
                            lb.get("name", "") if isinstance(lb, dict) else str(lb)
                            for lb in it.get("labels") or []
                        )
                        if name.lower().startswith("type:")
                    ),
                    None,
                ),
                "status": status_of(it),
                "milestone": (it.get("milestone") or {}).get("title"),
                "priority": priority,
                "priority_source": psrc,
                "effort": effort,
                "effort_source": esrc,
                "labels": labels,
                "assignees": [a.get("login") for a in it.get("assignees") or []],
                "_dep_summary": it.get("issue_dependencies_summary") or {},
                "blocked_by": [],
                "blocking": [],
            }
        )

    by_number = {s["number"]: s for s in stories}
    for s in stories:
        summary = s.pop("_dep_summary")
        # Fetch when the summary says there are blockers, or when there is no summary to trust.
        if summary and not summary.get("total_blocked_by", summary.get("blocked_by", 0)):
            continue
        try:
            deps = gh(f"{base}/issues/{s['number']}/dependencies/blocked_by?per_page=100")
        except RuntimeError:
            deps = []
        for d in deps:
            other = by_number.get(d.get("number"))
            m = ID_RE.match(d.get("title") or "")
            s["blocked_by"].append(
                {
                    "id": other["id"] if other else (m.group(1) if m else None),
                    "number": d.get("number"),
                    "status": other["status"] if other else status_of(d),
                    "state": d.get("state"),
                    "state_reason": d.get("state_reason"),
                    "is_story": other is not None,
                }
            )
            if other:
                other["blocking"].append(s["number"])

    for s in stories:
        s["open_blockers"] = [b["number"] for b in s["blocked_by"] if b["status"] != "Done"]
        if with_artifacts:
            try:
                arts = gh(f"{base}/issues/{s['number']}/artifacts?per_page=100")
            except RuntimeError:
                arts = None
            if arts is None:
                s["artifacts"] = None
                s["has_plan"] = None
            else:
                s["artifacts"] = [
                    {"number": a.get("number"), "type": a.get("type"), "name": a.get("name")}
                    for a in arts
                ]
                s["has_plan"] = any(
                    (a.get("name") or "").upper().startswith("PLAN") or a.get("type") == "plan"
                    for a in arts
                )
    stories.sort(key=lambda s: (milestone_key(s["milestone"]), id_key(s["id"])))
    return stories


def milestone_key(m):
    if not m:
        return (1, 10**9, "")
    n = re.search(r"\d+", m)
    return (0, int(n.group()) if n else 10**9, m)


def id_key(i):
    prefix, _, num = i.rpartition("-")
    return (prefix, int(num))


def transitive_unblocks(stories):
    """For each story number: how many not-yet-done stories sit downstream of it."""
    by_number = {s["number"]: s for s in stories}
    result = {}
    for s in stories:
        seen, stack = set(), list(s["blocking"])
        while stack:
            n = stack.pop()
            if n in seen or n not in by_number:
                continue
            seen.add(n)
            stack.extend(by_number[n]["blocking"])
        result[s["number"]] = sorted(
            by_number[n]["id"] for n in seen if by_number[n]["status"] not in ({"Done"} | CANCELLED)
        )
    return result


def cmd_next(stories):
    unblocks = transitive_unblocks(stories)
    groups = {
        k: []
        for k in (
            "ready_to_develop",
            "ready_to_plan",
            "almost_ready",
            "blocked",
            "needs_attention",
            "in_progress",
            "done",
        )
    }
    for s in stories:
        entry = {
            k: s[k]
            for k in (
                "id",
                "title",
                "number",
                "url",
                "type",
                "status",
                "milestone",
                "priority",
                "effort",
                "labels",
                "assignees",
            )
        }
        entry["has_plan"] = s.get("has_plan")
        entry["unblocks"] = unblocks[s["number"]]
        entry["unblocks_count"] = len(unblocks[s["number"]])
        entry["open_blockers"] = [
            {"id": b["id"], "number": b["number"], "status": b["status"]}
            for b in s["blocked_by"]
            if b["status"] != "Done"
        ]
        status = s["status"]
        if status in CANCELLED:
            continue
        if status == "Done":
            groups["done"].append(entry)
        elif status not in NOT_STARTED and status != "Open":
            groups["in_progress"].append(entry)
        elif any(b["status"] in CANCELLED for b in s["blocked_by"]):
            entry["cancelled_blockers"] = [
                b["id"] or b["number"] for b in s["blocked_by"] if b["status"] in CANCELLED
            ]
            groups["needs_attention"].append(entry)
        elif entry["open_blockers"]:
            if all(b["status"] == "In review" for b in entry["open_blockers"]):
                groups["almost_ready"].append(entry)
            else:
                groups["blocked"].append(entry)
        elif status == "Todo":
            groups["ready_to_develop"].append(entry)
        else:
            groups["ready_to_plan"].append(entry)
    counts = {k: len(v) for k, v in groups.items()}
    missing = {
        "no_priority": [
            s["id"]
            for s in stories
            if not s["priority"] and s["status"] not in ({"Done"} | CANCELLED)
        ],
        "no_effort": [
            s["id"]
            for s in stories
            if not s["effort"] and s["status"] not in ({"Done"} | CANCELLED)
        ],
    }
    return {"counts": counts, "missing": missing, **groups}


STATUS_CLASS = {
    "Backlog": "backlog",
    "Draft": "backlog",
    "Open": "backlog",
    "Todo": "todo",
    "In progress": "inprogress",
    "In review": "inreview",
    "Done": "done",
    "Not planned": "cancelled",
    "Duplicate": "cancelled",
}
CLASS_DEFS = [
    "classDef backlog fill:#e5e7eb,stroke:#6b7280,color:#111827",
    "classDef todo fill:#e0f2fe,stroke:#7dd3fc,color:#111827",
    "classDef inprogress fill:#fde68a,stroke:#b45309,color:#111827",
    "classDef inreview fill:#ddd6fe,stroke:#6d28d9,color:#111827",
    "classDef done fill:#bbf7d0,stroke:#15803d,color:#111827",
    "classDef cancelled fill:#f3f4f6,stroke:#9ca3af,color:#6b7280,stroke-dasharray: 4 3",
]


def node_id(story_id):
    return re.sub(r"[^A-Za-z0-9]", "_", story_id)


def cmd_mermaid(stories):
    """Compact status-coloured graph. Only the bold ID is a link; no legend box."""
    lines = ["graph TD"]
    by_ms = {}
    for s in stories:
        by_ms.setdefault(s["milestone"] or "No milestone", []).append(s)
    for ms in sorted(by_ms, key=milestone_key):
        lines.append(f'  subgraph {node_id("ms_" + ms)}["{ms}"]')
        for s in by_ms[ms]:
            title = s["title"].replace('"', "'")
            label = f"<a href='{s['url']}'><b>{s['id']}</b></a>: {title}<br/>{s['status']}"
            lines.append(
                f'    {node_id(s["id"])}["{label}"]:::{STATUS_CLASS.get(s["status"], "backlog")}'
            )
        lines.append("  end")
    by_number = {s["number"]: s for s in stories}
    for s in stories:
        for b in s["blocked_by"]:
            src = by_number.get(b["number"])
            if src:
                lines.append(f"  {node_id(src['id'])} --> {node_id(s['id'])}")
    lines.extend("  " + c for c in CLASS_DEFS)
    return "\n".join(lines)


def cmd_deps(stories):
    """Blocked by / Blocking per story, with links, for the PRD Story Index."""
    by_number = {s["number"]: s for s in stories}
    out = {}
    for s in stories:
        out[s["id"]] = {
            "url": s["url"],
            "number": s["number"],
            "status": s["status"],
            "blocked_by": [
                {"id": by_number[b["number"]]["id"], "url": by_number[b["number"]]["url"]}
                for b in s["blocked_by"]
                if b["number"] in by_number
            ],
            "blocking": [
                {"id": by_number[n]["id"], "url": by_number[n]["url"]}
                for n in s.get("blocking", [])
                if n in by_number
            ],
        }
    return out


def find_cycles(stories):
    by_number = {s["number"]: s for s in stories}
    graph = {
        s["number"]: [b["number"] for b in s["blocked_by"] if b["number"] in by_number]
        for s in stories
    }
    cycles, state, path = [], {}, []

    def visit(n):
        state[n] = 1
        path.append(n)
        for m in graph[n]:
            if state.get(m) == 1:
                cyc = path[path.index(m) :]
                cycles.append([by_number[x]["id"] for x in cyc])
            elif m not in state:
                visit(m)
        path.pop()
        state[n] = 2

    for n in graph:
        if n not in state:
            visit(n)
    return cycles


def main():
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("command", choices=["list", "next", "mermaid", "deps"])
    ap.add_argument("--repo", help="owner/name (default: the current repository)")
    ap.add_argument(
        "--artifacts",
        action="store_true",
        help="also read artifact names (one extra call per story)",
    )
    ap.add_argument(
        "--prefix", help="only stories whose ID starts with this prefix, e.g. MKT (default: all)"
    )
    args = ap.parse_args()

    repo = args.repo or detect_repo()
    try:
        stories = load_stories(repo, with_artifacts=args.artifacts or args.command == "next")
    except RuntimeError as e:
        sys.exit(str(e))

    if args.prefix:
        keep = {s["number"] for s in stories if s["id"].startswith(args.prefix.rstrip("-") + "-")}
        stories = [s for s in stories if s["number"] in keep]
        for s in stories:
            s["blocked_by"] = [b for b in s["blocked_by"] if b["number"] in keep]
            s["blocking"] = [n for n in s["blocking"] if n in keep]

    if args.command == "list":
        print(
            json.dumps(
                {
                    "repo": repo,
                    "count": len(stories),
                    "cycles": find_cycles(stories),
                    "stories": stories,
                },
                indent=2,
                ensure_ascii=False,
            )
        )
    elif args.command == "next":
        print(json.dumps({"repo": repo, **cmd_next(stories)}, indent=2, ensure_ascii=False))
    elif args.command == "deps":
        print(json.dumps(cmd_deps(stories), indent=2, ensure_ascii=False))
    else:
        print(cmd_mermaid(stories))


if __name__ == "__main__":
    main()
