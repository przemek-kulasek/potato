"""Tests for the potato-flow workflow loop (build mode), with stubbed agents and no model calls.

tests/flow_harness.mjs runs .claude/workflows/potato-flow.js in Node with scripted status answers.
Skipped when node is not installed. Run from the repo root: python3 -m unittest discover -s tests
"""
import json
import os
import shutil
import subprocess
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SK = "specs/001-walking-skeleton"
LN = "specs/002-lines-flag"
BRANCH = "build/word-count"


def status(action="run", folder="", step="", evaluated=None, done=0, left=2, message="", next_line="",
           unevaluated=None):
    return {"action": action, "folder": folder, "step": step, "message": message, "next": next_line,
            "findings": [], "level": 3, "hash": f"{folder}-{step}-{action}", "done": done, "left": left,
            "agent_decisions": 0, "branch": BRANCH, "evaluated": evaluated or [], "unevaluated": unevaluated or []}


FINISHED = status("stop", done=2, left=0, message="Build finished: 2 of 2 features done.", next_line="Next: push")


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class BuildModeTest(unittest.TestCase):
    def run_flow(self, statuses, budget=None, steps=None):
        scenario = {"args": "--level 3", "statuses": statuses, "budget": budget, "steps": steps or {}}
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump(scenario, f)
        try:
            res = subprocess.run(["node", os.path.join(HERE, "flow_harness.mjs"), f.name],
                                 capture_output=True, text=True, timeout=60)
        finally:
            os.unlink(f.name)
        self.assertEqual(res.returncode, 0, res.stderr)
        return json.loads(res.stdout)

    def call(self, out, label):
        return next(c for c in out["calls"] if c["label"] == label)

    def test_branch_goes_to_implement_and_ship_only(self):
        out = self.run_flow([status(folder=SK, step="spec"), status(folder=SK, step="implement"),
                             status(folder=SK, step="ship"), FINISHED])
        self.assertNotIn("branch", self.call(out, f"{SK} spec")["prompt"].split("\n")[0])
        self.assertIn(f'"{SK} level 3 branch {BRANCH}"', self.call(out, f"{SK} implement")["prompt"])
        self.assertIn(f'"{SK} level 3 branch {BRANCH}"', self.call(out, f"{SK} ship")["prompt"])

    def test_plan_uses_the_main_model_and_spec_a_lighter_one(self):
        out = self.run_flow([status(folder=SK, step="spec"), status(folder=SK, step="plan"), FINISHED])
        self.assertEqual(self.call(out, f"{SK} spec")["model"], "sonnet")
        self.assertIsNone(self.call(out, f"{SK} plan")["model"])

    def test_final_evaluation_skips_features_evaluated_in_this_run(self):
        out = self.run_flow([status(folder=SK, step="evaluate"), status(folder=SK, step="ship"),
                             status(folder=LN, step="ship", done=1, left=1), FINISHED])
        final = self.call(out, "final check")["prompt"]
        self.assertIn(LN, final)
        self.assertNotIn(SK, final)

    def test_final_evaluation_skips_features_that_passed_earlier(self):
        out = self.run_flow([status(folder=SK, step="ship", evaluated=[SK]),
                             status(folder=LN, step="ship", done=1, left=1, evaluated=[SK]),
                             {**FINISHED, "evaluated": [SK]}])
        final = self.call(out, "final check")["prompt"]
        self.assertIn(LN, final)
        self.assertNotIn(SK, final)

    def test_final_evaluation_covers_features_an_earlier_run_shipped_without_evaluating(self):
        out = self.run_flow([status(folder=LN, step="ship", done=1, left=1, unevaluated=[SK]),
                             {**FINISHED, "unevaluated": [SK]}])
        final = self.call(out, "final check")["prompt"]
        self.assertIn(f"{SK}, {LN}", final)

    def test_finished_build_still_evaluates_earlier_unevaluated_features(self):
        out = self.run_flow([{**FINISHED, "unevaluated": [SK, LN]}])
        self.assertIn(f"{SK}, {LN}", self.call(out, "final check")["prompt"])

    def test_full_suite_runs_once_at_the_end_when_everything_was_evaluated(self):
        out = self.run_flow([status(folder=SK, step="evaluate"), status(folder=SK, step="ship"), FINISHED])
        final = [c["prompt"] for c in out["calls"] if c["label"] == "final check"]
        self.assertEqual(len(final), 1)
        self.assertIn("full test suite once", final[0])
        self.assertNotIn("potato:evaluate", final[0])

    def test_steps_run_only_the_tests_of_their_change(self):
        steps = ("plan", "implement", "review", "ship")
        out = self.run_flow([status(folder=SK, step=s) for s in steps] + [FINISHED])
        for step in steps:
            self.assertIn("Never run the full test suite", self.call(out, f"{SK} {step}")["prompt"], step)

    def test_an_unfinished_build_does_not_run_the_full_suite(self):
        out = self.run_flow([status(folder=LN, step="ship", done=1, left=1),
                             status(folder=SK, step="implement")],
                            steps={f"{SK} implement": {"status": "failed", "summary": "x"}})
        final = self.call(out, "final check")["prompt"]
        self.assertNotIn("full test suite once", final)

    def test_logs_tokens_per_shipped_feature_and_in_total(self):
        out = self.run_flow([status(folder=SK, step="implement"), status(folder=SK, step="ship"), FINISHED])
        self.assertIn(f"{SK}: 3000 output tokens", out["logs"])
        self.assertTrue(any("Output tokens:" in line for line in out["logs"]), out["logs"])

    def test_stops_when_the_token_budget_runs_low(self):
        out = self.run_flow([status(folder=SK, step="spec"), status(folder=SK, step="plan")],
                            budget={"total": 250000, "perCall": 60000})
        labels = [c["label"] for c in out["calls"]]
        self.assertEqual(labels, ["status", f"{SK} spec", "status"])
        self.assertTrue(any(line.startswith("Token budget nearly spent") for line in out["logs"]), out["logs"])
        self.assertIn("Next: /potato-flow to continue (raise the token budget)", out["logs"])

    def test_no_budget_means_no_budget_stop(self):
        out = self.run_flow([status(folder=SK, step=s) for s in ("spec", "plan", "implement")] + [FINISHED])
        self.assertFalse(any("Token budget" in line for line in out["logs"]))

    def test_question_stops_the_run(self):
        out = self.run_flow([status(folder=SK, step="implement")],
                            steps={f"{SK} implement": {"status": "question", "summary": "x", "question": "Migrate?"}})
        self.assertTrue(any("Question from" in line and "Migrate?" in line for line in out["logs"]), out["logs"])


if __name__ == "__main__":
    unittest.main()
