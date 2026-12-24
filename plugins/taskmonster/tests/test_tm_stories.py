"""Unit tests for shared/tm_stories.py. Standard library only; no GitHub access needed.

Run from the repository root:  python3 -m unittest discover -s plugins/taskmonster/tests -v
The fixture is the user-registration example (examples/user-registration/PRD.md).
"""

import importlib.util
import subprocess
import sys
import unittest
from pathlib import Path

PLUGIN = Path(__file__).resolve().parent.parent
SCRIPT = PLUGIN / "shared" / "tm_stories.py"

spec = importlib.util.spec_from_file_location("tm_stories", SCRIPT)
tm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tm)

STATUS = {1: "Done", 2: "In progress", 3: "Todo", 4: "Backlog", 5: "Todo", 6: "Backlog"}
BLOCKED_BY = {1: [], 2: [1], 3: [2], 4: [2], 5: [1], 6: [1]}


def make_stories(status=None, blocked_by=None):
    status = status or STATUS
    blocked_by = blocked_by or BLOCKED_BY
    stories = []
    for n in range(1, 7):
        stories.append(
            {
                "id": f"REG-{n:03d}",
                "title": f"Story {n}",
                "number": n,
                "url": f"https://example.test/issues/{n}",
                "type": "Feature",
                "status": status[n],
                "milestone": "M0",
                "priority": None,
                "effort": None,
                "labels": [],
                "assignees": [],
                "has_plan": status[n] != "Backlog",
                "blocked_by": [
                    {"id": f"REG-{b:03d}", "number": b, "status": status[b]} for b in blocked_by[n]
                ],
                "blocking": [m for m in range(1, 7) if n in blocked_by[m]],
            }
        )
    return stories


class ScriptCli(unittest.TestCase):
    def test_help_runs(self):
        out = subprocess.run(
            [sys.executable, str(SCRIPT), "--help"], capture_output=True, text=True, check=True
        )
        self.assertIn("usage: tm_stories.py", out.stdout)

    def test_skill_copies_match_shared(self):
        for copy in (PLUGIN / "skills").glob("*/scripts/tm_stories.py"):
            self.assertEqual(copy.read_text(), SCRIPT.read_text(), f"{copy} is out of date")


class Ordering(unittest.TestCase):
    def test_id_regex(self):
        self.assertEqual(tm.ID_RE.match("REG-001: Sign up").groups(), ("REG-001", "Sign up"))
        self.assertIsNone(tm.ID_RE.match("Sign up"))

    def test_milestone_order(self):
        self.assertLess(tm.milestone_key("M0"), tm.milestone_key("M1"))
        self.assertLess(tm.milestone_key("M9"), tm.milestone_key("M10"))
        self.assertLess(tm.milestone_key("M5"), tm.milestone_key(None))

    def test_id_order(self):
        self.assertLess(tm.id_key("REG-002"), tm.id_key("REG-010"))


class Dependencies(unittest.TestCase):
    def test_transitive_unblocks_skips_done(self):
        unblocks = tm.transitive_unblocks(make_stories())
        self.assertEqual(unblocks[1], ["REG-002", "REG-003", "REG-004", "REG-005", "REG-006"])
        self.assertEqual(unblocks[2], ["REG-003", "REG-004"])
        self.assertEqual(unblocks[3], [])

    def test_deps_lists_both_directions(self):
        deps = tm.cmd_deps(make_stories())
        self.assertEqual([b["id"] for b in deps["REG-003"]["blocked_by"]], ["REG-002"])
        self.assertEqual(
            sorted(b["id"] for b in deps["REG-001"]["blocking"]),
            ["REG-002", "REG-005", "REG-006"],
        )

    def test_no_cycle_in_example(self):
        self.assertEqual(tm.find_cycles(make_stories()), [])

    def test_cycle_is_found(self):
        blocked = dict(BLOCKED_BY)
        blocked[1] = [3]  # REG-001 waits for REG-003, which waits for REG-002 and REG-001
        cycles = tm.find_cycles(make_stories(blocked_by=blocked))
        self.assertTrue(cycles)
        self.assertIn("REG-001", cycles[0])


class Readiness(unittest.TestCase):
    def ids(self, group):
        return [s["id"] for s in group]

    def test_groups(self):
        report = tm.cmd_next(make_stories())
        self.assertEqual(self.ids(report["in_progress"]), ["REG-002"])
        self.assertEqual(self.ids(report["done"]), ["REG-001"])
        self.assertEqual(self.ids(report["ready_to_develop"]), ["REG-005"])
        self.assertEqual(self.ids(report["ready_to_plan"]), ["REG-006"])
        self.assertEqual(self.ids(report["blocked"]), ["REG-003", "REG-004"])

    def test_cancelled_blocker_needs_attention(self):
        status = dict(STATUS)
        status[1] = "Not planned"
        report = tm.cmd_next(make_stories(status=status))
        self.assertIn("REG-005", self.ids(report["needs_attention"]))
        self.assertNotIn("REG-005", self.ids(report["ready_to_develop"]))

    def test_blockers_in_review_are_almost_ready(self):
        status = dict(STATUS)
        status[2] = "In review"
        report = tm.cmd_next(make_stories(status=status))
        self.assertEqual(self.ids(report["almost_ready"]), ["REG-003", "REG-004"])

    def test_missing_priority_is_reported(self):
        report = tm.cmd_next(make_stories())
        self.assertIn("REG-002", report["missing"]["no_priority"])
        self.assertNotIn("REG-001", report["missing"]["no_priority"])  # Done is excluded


class Mermaid(unittest.TestCase):
    def test_graph_shape(self):
        graph = tm.cmd_mermaid(make_stories())
        self.assertTrue(graph.startswith("graph TD"))
        self.assertIn("REG_001 --> REG_002", graph)
        self.assertIn(":::done", graph)
        self.assertIn("<a href='https://example.test/issues/1'><b>REG-001</b></a>", graph)
        self.assertEqual(graph.count(" --> "), 5)


if __name__ == "__main__":
    unittest.main()
