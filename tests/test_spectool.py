"""Tests for spectool.py: check, level, roadmap, brief, state, next and build.

Each test builds a small repo in a temp folder and runs spectool.py as a subprocess, the way the skills
and potato-flow.js call it. Run from the repo root: python3 -m unittest discover -s tests
"""
import json
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPECTOOL = os.path.join(ROOT, ".claude", "skills", "potato-spec", "scripts", "spectool.py")

SPEC = """\
# Feature

Status: {status} · Created: 2026-01-01

## Why

Users need it.

## User stories

### US1: Do it (P1)

As a user, I want it, so that it works.

- **Given** a file, **when** I run it, **then** it prints a count.

## Requirements

- **R1**: {req}

## Edge cases

None.

## Success criteria

- **SC1**: the count is right.

## Constraints

None.

## Out of scope

None.

## Decisions

None.

## Open questions

{questions}
"""

REVIEW_PASS = "## Review\n\nDate: 2026-01-02 · Verdict: Pass\n\nNo findings.\n"
REVIEW_CHANGES = ("## Review\n\nDate: 2026-01-02 · Verdict: Changes needed\n\n"
                  "| # | Severity | Where | Req | Finding |\n|---|---|---|---|---|\n"
                  "| F1 | high | `a.py:1` | R1 | wrong count |\n")
EVAL_PASS = "## Evaluation\n\nDate: 2026-01-03 · Result: Pass · Started with: `run`\n"
EVAL_FAIL = ("## Evaluation\n\nDate: 2026-01-03 · Result: Fail · Started with: `run`\n\n"
             "| # | Scenario | How | Result | Evidence |\n|---|---|---|---|---|\n"
             "| E1 | US1 | CLI | Fail | printed 0 |\n")
DONE_STEP = "- [x] **S1**: build it · covers R1 · check: `true`"
OPEN_STEP = "- [ ] **S2**: more · covers R1 · check: `true`"


def spec(status="Approved", req="THE SYSTEM SHALL print the count.", questions="None."):
    return SPEC.format(status=status, req=req, questions=questions)


def plan(status="Approved", steps=DONE_STEP, outcome="Delivered.", tail=""):
    return (f"# Plan\n\nStatus: {status} · Created: 2026-01-01\n\n## Steps\n\n{steps}\n\n"
            f"## Validation\n\n- `true`\n\n## Outcome\n\n{outcome}\n\n{tail}")


def brief(answers=3, extra=""):
    lines = [f"- Question {i}: answer {i}" for i in range(answers)]
    return "# Brief: x\n\nRoadmap: feature 1 · Needs: -\n\nWhat it does.\n\n" + "\n".join(lines) + "\n" + extra


def roadmap(title="Word count", status="Approved", rows=None):
    rows = rows or [(1, "Walking skeleton", "specs/001-walking-skeleton", "-"),
                    (2, "Lines flag", "specs/002-lines-flag", "1")]
    table = "\n".join(f"| {n} | {t} | `{f}` | {needs} |" for n, t, f, needs in rows)
    return (f"# Roadmap: {title}\n\nStatus: {status} · Created: 2026-01-01\n\n## Product\n\nCounts words.\n\n"
            f"## Decisions\n\nNone.\n\n## Features\n\n| # | Feature | Folder | Needs |\n|---|---|---|---|\n"
            f"{table}\n\n## Out of scope\n\nNone.\n")


class Repo(unittest.TestCase):
    """A temp repo with helpers to write files and run spectool.py in it."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name
        subprocess.run(["git", "init", "-q", self.dir], check=True)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, rel, text):
        path = os.path.join(self.dir, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(textwrap.dedent(text) if text.startswith("\n") else text)
        return path

    def run_tool(self, *args):
        return subprocess.run([sys.executable, SPECTOOL, *args], cwd=self.dir, capture_output=True, text=True)

    def json_of(self, *args):
        res = self.run_tool(*args)
        return json.loads(res.stdout)

    def feature(self, folder, spec_text=None, plan_text=None, brief_text=None):
        if spec_text is not None:
            self.write(f"{folder}/spec.md", spec_text)
        if plan_text is not None:
            self.write(f"{folder}/plan.md", plan_text)
        if brief_text is not None:
            self.write(f"{folder}/brief.md", brief_text)
        os.makedirs(os.path.join(self.dir, folder), exist_ok=True)


class CheckTest(Repo):
    def test_complete_spec_is_ok(self):
        path = self.write("specs/001-a/spec.md", spec())
        res = self.run_tool("check", path)
        self.assertEqual(res.returncode, 0, res.stdout)
        self.assertIn("OK: spec complete (1 stories, 1 requirements)", res.stdout)

    def test_open_marker_fails(self):
        path = self.write("specs/001-a/spec.md", spec(questions="- [NEEDS CLARIFICATION: which file?]"))
        res = self.run_tool("check", path)
        self.assertEqual(res.returncode, 1)
        self.assertIn("open question", res.stdout)

    def test_requirement_not_in_ears_fails(self):
        path = self.write("specs/001-a/spec.md", spec(req="Prints the count."))
        res = self.run_tool("check", path)
        self.assertEqual(res.returncode, 1)
        self.assertIn("R1 is not EARS", res.stdout)

    def test_missing_section_fails(self):
        path = self.write("specs/001-a/spec.md", spec().replace("## Constraints\n\nNone.\n\n", ""))
        res = self.run_tool("check", path)
        self.assertEqual(res.returncode, 1)
        self.assertIn("missing section '## Constraints'", res.stdout)


class LevelTest(Repo):
    def test_default_is_two(self):
        self.assertTrue(self.run_tool("level").stdout.startswith("Level: 2 (Balanced)"))

    def test_set_level_writes_settings(self):
        self.run_tool("level", "3")
        with open(os.path.join(self.dir, "specs", "settings.md"), encoding="utf-8") as f:
            self.assertIn("Level: 3", f.read())
        self.assertTrue(self.run_tool("level").stdout.startswith("Level: 3 (Auto)"))

    def test_bad_level_exits_two(self):
        self.assertEqual(self.run_tool("level", "5").returncode, 2)


class RoadmapTest(Repo):
    def setUp(self):
        super().setUp()
        self.write("specs/roadmap.md", roadmap())
        self.feature("specs/001-walking-skeleton")
        self.feature("specs/002-lines-flag")

    def test_parse_gives_product_and_features(self):
        data = self.json_of("roadmap")
        self.assertEqual(data["product"], "Word count")
        self.assertEqual([(r["n"], r["needs"], r["state"]) for r in data["features"]],
                         [(1, [], "backlog"), (2, [1], "backlog")])

    def test_check_ok(self):
        res = self.run_tool("roadmap", "--check")
        self.assertEqual(res.returncode, 0, res.stdout)

    def test_check_missing_folder(self):
        os.rmdir(os.path.join(self.dir, "specs", "002-lines-flag"))
        res = self.run_tool("roadmap", "--check")
        self.assertEqual(res.returncode, 1)
        self.assertIn("folder specs/002-lines-flag does not exist", res.stdout)

    def test_check_cycle(self):
        self.write("specs/roadmap.md", roadmap(rows=[(1, "A", "specs/001-walking-skeleton", "2"),
                                                      (2, "B", "specs/002-lines-flag", "1")]))
        res = self.run_tool("roadmap", "--check")
        self.assertIn("cycle in Needs", res.stdout)


class BriefTest(Repo):
    def setUp(self):
        super().setUp()
        self.write("specs/roadmap.md", roadmap())
        self.feature("specs/001-walking-skeleton", brief_text=brief(3))
        self.feature("specs/002-lines-flag", brief_text=brief(3))

    def problems(self):
        return self.json_of("brief")["problems"]

    def test_complete_briefs_are_ok(self):
        res = self.run_tool("brief", "--check")
        self.assertEqual(res.returncode, 0, res.stdout)
        self.assertEqual(self.problems(), [])

    def test_missing_brief(self):
        os.remove(os.path.join(self.dir, "specs", "002-lines-flag", "brief.md"))
        self.assertEqual(self.problems(), ["specs/002-lines-flag/brief.md: missing"])

    def test_thin_brief(self):
        self.write("specs/002-lines-flag/brief.md", brief(2))
        self.assertEqual(self.problems(), ["specs/002-lines-flag/brief.md: thin (2 answers, needs 3; an answer is a bullet written as `- Topic: answer`)"])
        self.assertEqual(self.run_tool("brief", "--check").returncode, 1)

    def test_open_answers(self):
        self.write("specs/002-lines-flag/brief.md",
                   brief(3, "- Empty file?: TBD\n- Flag name: [NEEDS CLARIFICATION: -l or --lines]\n- Limit:\n"))
        found = self.problems()
        self.assertEqual(len(found), 3, found)
        self.assertTrue(all("open answer" in p for p in found))

    def test_approved_spec_skips_brief(self):
        os.remove(os.path.join(self.dir, "specs", "002-lines-flag", "brief.md"))
        self.write("specs/002-lines-flag/spec.md", spec())
        self.assertEqual(self.problems(), [])


class StateTest(Repo):
    F = "specs/001-a"

    def state(self, *extra):
        return self.json_of("state", self.F, *extra)

    def test_draft_spec_stops(self):
        self.feature(self.F, spec("Draft"), plan())
        st = self.state()
        self.assertEqual((st["action"], st["message"]), ("stop", "Spec not approved."))

    def test_no_plan_stops(self):
        self.feature(self.F, spec())
        self.assertEqual(self.state()["message"], "Plan not approved.")

    def test_open_steps_implement(self):
        self.feature(self.F, spec(), plan(steps=f"{DONE_STEP}\n{OPEN_STEP}"))
        st = self.state()
        self.assertEqual((st["action"], st["step"], st["open"]), ("run", "implement", 1))

    def test_outcome_not_started_implement(self):
        self.feature(self.F, spec(), plan(outcome="Not started."))
        self.assertEqual(self.state()["step"], "implement")

    def test_outcome_filled_review(self):
        self.feature(self.F, spec(), plan())
        self.assertEqual(self.state()["step"], "review")

    def test_pass_stops_for_ship(self):
        self.feature(self.F, spec(), plan(tail=REVIEW_PASS))
        st = self.state()
        self.assertEqual((st["action"], st["verdict"], st["message"]), ("stop", "Pass", "Review passed."))

    def test_verdict_in_prose_is_ignored(self):
        self.feature(self.F, spec(), plan(steps=f"{DONE_STEP} (writes `Verdict: Pass`)"))
        st = self.state()
        self.assertEqual((st["verdict"], st["step"]), ("?", "review"))

    def test_changes_needed_with_rounds_left_implements(self):
        self.feature(self.F, spec(), plan(steps=f"{DONE_STEP}\n{OPEN_STEP}", tail=REVIEW_CHANGES))
        self.assertEqual(self.state("--reviews", "1")["step"], "implement")

    def test_changes_needed_at_round_limit_stops_with_findings(self):
        self.feature(self.F, spec(), plan(steps=f"{DONE_STEP}\n{OPEN_STEP}", tail=REVIEW_CHANGES))
        st = self.state("--reviews", "2", "--rounds", "2")
        self.assertEqual(st["action"], "stop")
        self.assertEqual(st["findings"], ["| F1 | high | `a.py:1` | R1 | wrong count |"])

    def test_done_stops(self):
        self.feature(self.F, spec("Done"), plan(tail=REVIEW_PASS))
        self.assertEqual(self.state()["message"], "Already shipped.")

    def test_fix_without_evidence_stops(self):
        self.write(f"{self.F}/fix.md", "# Fix\n\nStatus: Approved\n\n## Evidence\n\n<command and output>\n")
        self.assertEqual(self.state()["message"], "The fix has no evidence yet.")

    def test_fix_with_evidence_reviews(self):
        self.write(f"{self.F}/fix.md", "# Fix\n\nStatus: Approved\n\n## Evidence\n\n`pytest` passed.\n")
        st = self.state()
        self.assertEqual((st["kind"], st["step"]), ("fix", "review"))

    def test_missing_folder_exits_two(self):
        self.assertEqual(self.run_tool("state", "specs/nope").returncode, 2)


class NextTest(Repo):
    def test_draft_spec_goes_to_spec(self):
        self.feature("specs/001-a", spec("Draft"))
        self.assertEqual(self.run_tool("next", "1").stdout.strip(), "/potato-spec specs/001-a")

    def test_brief_only_goes_to_spec(self):
        self.feature("specs/001-a", brief_text=brief())
        self.assertEqual(self.run_tool("next", "specs/001-a").stdout.strip(), "/potato-spec specs/001-a")

    def test_review_pass_goes_to_ship(self):
        self.feature("specs/001-a", spec(), plan(tail=REVIEW_PASS))
        self.assertEqual(self.run_tool("next", "1").stdout.strip(), "/potato-ship specs/001-a")

    def test_nothing_open(self):
        self.assertEqual(self.run_tool("next").stdout.strip(), "nothing open")

    def test_architect_comes_first(self):
        self.write("specs/roadmap.md", roadmap(rows=[(1, "Walking skeleton", "specs/001-walking-skeleton", "-")]))
        self.feature("specs/001-walking-skeleton", brief_text=brief())
        first = self.run_tool("next").stdout.splitlines()[0]
        self.assertTrue(first.endswith("/potato-architect"), first)

    def test_unknown_folder_exits_two(self):
        self.assertEqual(self.run_tool("next", "9").returncode, 2)


class BuildTest(Repo):
    SK = "specs/001-walking-skeleton"
    LN = "specs/002-lines-flag"

    def setUp(self):
        super().setUp()
        self.write("specs/settings.md", "Level: 3\n")
        self.write("specs/roadmap.md", roadmap())
        self.feature(self.SK, brief_text=brief())
        self.feature(self.LN, brief_text=brief())

    def build(self, runs=None):
        return self.json_of("build", "--reviews-json", json.dumps(runs or {}))

    def test_level_two_stops(self):
        self.write("specs/settings.md", "Level: 2\n")
        self.assertIn("needs level 3 or 4", self.build()["message"])

    def test_draft_roadmap_stops(self):
        self.write("specs/roadmap.md", roadmap(status="Draft"))
        self.assertIn("Roadmap not approved", self.build()["message"])

    def test_first_step_is_spec_with_branch(self):
        st = self.build()
        self.assertEqual((st["action"], st["folder"], st["step"], st["branch"]),
                         ("run", self.SK, "spec", "build/word-count"))

    def test_branch_slug_drops_odd_characters(self):
        self.write("specs/roadmap.md", roadmap(title="Ünïcode / app 2"))
        self.assertEqual(self.build()["branch"], "build/unicode-app-2")

    def test_thin_brief_stops_before_any_step(self):
        self.write(f"{self.LN}/brief.md", brief(2))
        st = self.build()
        self.assertEqual((st["action"], st["message"]), ("stop", "Thin briefs: answer them first."))
        self.assertEqual(st["findings"], [f"{self.LN}/brief.md: thin (2 answers, needs 3; an answer is a bullet written as `- Topic: answer`)"])

    def test_dirty_tree_stops_before_spec(self):
        self.write("app.py", "x = 1\n")
        subprocess.run(["git", "-C", self.dir, "add", "app.py"], check=True)
        st = self.build()
        self.assertEqual((st["action"], st["findings"]), ("stop", ["app.py"]))

    def test_skeleton_is_evaluated_before_ship(self):
        self.feature(self.SK, spec(), plan(tail=REVIEW_PASS))
        st = self.build()
        self.assertEqual((st["folder"], st["step"]), (self.SK, "evaluate"))

    def test_skeleton_ships_after_evaluation_passes(self):
        self.feature(self.SK, spec(), plan(tail=REVIEW_PASS + "\n" + EVAL_PASS))
        self.assertEqual(self.build()["step"], "ship")

    def test_skeleton_eval_fail_goes_back_to_implement(self):
        eval_step = "- [ ] **S2** (eval E1): fix the count"
        self.feature(self.SK, spec(), plan(steps=f"{DONE_STEP}\n{eval_step}", tail=REVIEW_PASS + "\n" + EVAL_FAIL))
        self.assertEqual(self.build({self.SK: {"review": 1, "evaluate": 1}})["step"], "implement")

    def test_eval_fail_at_round_limit_stops(self):
        self.feature(self.SK, spec(), plan(tail=REVIEW_PASS + "\n" + EVAL_FAIL))
        st = self.build({self.SK: {"review": 1, "evaluate": 2}})
        self.assertEqual(st["action"], "stop")
        self.assertIn("without a passing evaluation", st["message"])

    def test_other_feature_ships_without_evaluate(self):
        self.feature(self.SK, spec("Done"), plan(tail=REVIEW_PASS + "\n" + EVAL_PASS))
        self.feature(self.LN, spec(), plan(tail=REVIEW_PASS))
        st = self.build()
        self.assertEqual((st["folder"], st["step"], st["done"], st["left"]), (self.LN, "ship", 1, 1))

    def test_skeleton_rule_needs_feature_one(self):
        self.write("specs/roadmap.md", roadmap(rows=[(1, "Counter", self.LN, "-"),
                                                      (2, "Walking skeleton", self.SK, "1")]))
        self.feature(self.LN, spec(), plan(tail=REVIEW_PASS))
        self.assertEqual(self.build()["step"], "ship")

    def test_needs_block(self):
        self.write("specs/roadmap.md", roadmap(rows=[(1, "Walking skeleton", self.SK, "2"),
                                                      (2, "Lines flag", self.LN, "-")]))
        self.assertEqual(self.build()["folder"], self.LN)

    def test_all_done_finishes(self):
        self.feature(self.SK, spec("Done"))
        self.feature(self.LN, spec("Done"))
        st = self.build()
        self.assertEqual((st["action"], st["done"], st["left"]), ("stop", 2, 0))
        self.assertIn("Build finished: 2 of 2", st["message"])

    def test_evaluated_lists_folders_with_a_passing_evaluation(self):
        self.feature(self.SK, spec("Done"), plan(tail=REVIEW_PASS + "\n" + EVAL_PASS))
        self.feature(self.LN, spec(), plan(tail=REVIEW_PASS + "\n" + EVAL_FAIL))
        self.assertEqual(self.build()["evaluated"], [self.SK])

    def test_evaluated_is_empty_without_evaluations(self):
        self.feature(self.SK, spec(), plan(tail=REVIEW_PASS))
        self.assertEqual(self.build()["evaluated"], [])

    def commit(self, message):
        subprocess.run(["git", "-C", self.dir, "-c", "user.name=t", "-c", "user.email=t@example.com",
                        "commit", "-q", "--allow-empty", "-m", message], check=True)

    def test_unevaluated_lists_done_features_shipped_on_this_branch_without_a_passing_evaluation(self):
        self.commit("chore: start")
        subprocess.run(["git", "-C", self.dir, "branch", "-M", "main"], check=True)
        subprocess.run(["git", "-C", self.dir, "switch", "-q", "-c", "build/word-count"], check=True)
        self.feature(self.SK, spec("Done"), plan(tail=REVIEW_PASS + "\n" + EVAL_PASS))
        self.feature(self.LN, spec("Done"), plan(tail=REVIEW_PASS))
        self.commit(f"feat: skeleton\n\nRefs: {self.SK}")
        self.commit(f"feat: lines flag\n\nRefs: {self.LN}")
        st = self.build()
        self.assertEqual((st["evaluated"], st["unevaluated"]), ([self.SK], [self.LN]))

    def test_unevaluated_leaves_out_features_not_shipped_on_this_branch(self):
        self.feature(self.SK, spec("Done"), plan(tail=REVIEW_PASS))
        self.commit(f"feat: skeleton\n\nRefs: {self.SK}")
        subprocess.run(["git", "-C", self.dir, "branch", "-M", "main"], check=True)
        subprocess.run(["git", "-C", self.dir, "switch", "-q", "-c", "build/word-count"], check=True)
        self.assertEqual(self.build()["unevaluated"], [])

    def test_unevaluated_is_empty_without_a_default_branch(self):
        self.feature(self.SK, spec("Done"), plan(tail=REVIEW_PASS))
        self.commit(f"feat: skeleton\n\nRefs: {self.SK}")
        subprocess.run(["git", "-C", self.dir, "branch", "-M", "build/word-count"], check=True)
        self.assertEqual(self.build()["unevaluated"], [])

    def test_counts_agent_decisions(self):
        self.feature(self.SK, spec().replace("## Decisions\n\nNone.", "## Decisions\n\n- x: y (decided by agent at level 3)"))
        self.assertEqual(self.build()["agent_decisions"], 1)


if __name__ == "__main__":
    unittest.main()
