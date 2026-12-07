"""Tests for the direct eval cases in scripts/run_evals.py, without running an agent.

Run from the repo root: python3 -m unittest discover -s tests
"""
import glob
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPEC = importlib.util.spec_from_file_location("run_evals", os.path.join(ROOT, "scripts", "run_evals.py"))
run_evals = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(run_evals)
DIRECT = os.path.join(ROOT, "packaging", "evals", "_direct")
SCAFFOLD = os.path.join(ROOT, "packaging", "evals", "_shared", "scaffold.sh")
GRADER = os.path.join(ROOT, "packaging", "evals", "_shared", "evalgrade.py")
KEYS = {"kind", "fixture", "mode", "prompt", "allowed_tools", "timeout_min"}


def stream(lines: list) -> str:
    fd, path = tempfile.mkstemp(suffix=".jsonl")
    with os.fdopen(fd, "w") as f:
        f.write("\n".join(json.dumps(line) for line in lines) + "\n")
    return path


class DirectCaseTest(unittest.TestCase):
    def test_every_direct_case_is_complete_and_scaffolds_to_a_fail(self):
        paths = sorted(glob.glob(os.path.join(DIRECT, "*.json")))
        self.assertTrue(paths)
        for path in paths:
            with open(path, encoding="utf-8") as f:
                case = json.load(f)
            self.assertEqual(set(case), KEYS, path)
            self.assertIn(f"potato:{case['kind']}", case["prompt"])
            with tempfile.TemporaryDirectory() as work:
                subprocess.run(["bash", SCAFFOLD, case["fixture"], case["mode"]], cwd=work, check=True,
                               capture_output=True)
                res = subprocess.run([sys.executable, GRADER, case["kind"], work], capture_output=True, text=True)
                self.assertTrue(res.stdout.startswith("EVALGRADE: FAIL"), f"{path}: {res.stdout}{res.stderr}")

    def test_no_direct_case_is_found_by_plugin_eval(self):
        found = glob.glob(os.path.join(DIRECT, "**", "case.yaml"), recursive=True)
        found += glob.glob(os.path.join(DIRECT, "**", "prompt.md"), recursive=True)
        self.assertEqual(found, [])

    def test_skill_fired_reads_skill_calls_only(self):
        call = {"type": "assistant", "message": {"content": [
            {"type": "tool_use", "name": "Skill", "input": {"skill": "potato:ship", "args": "x"}}]}}
        other = {"type": "assistant", "message": {"content": [
            {"type": "tool_use", "name": "Bash", "input": {"command": "echo potato:ship"}}]}}
        self.assertTrue(run_evals.skill_fired(stream([other, call]), "potato:ship"))
        self.assertFalse(run_evals.skill_fired(stream([other]), "potato:ship"))

    def test_merge_direct_recomputes_means(self):
        skills = {"cases": {"a": 1.0}, "baseline": {"a": 0.0}, "tokens": {"a": 10}, "tokens_total": 10,
                  "mean": 1.0, "baseline_mean": 0.0, "spent_usd": 1.0, "partial": False}
        direct = {"cases": {"b": 0.5}, "baseline": {"b": 1.0}, "tokens": {"b": 30}, "spent_usd": 0.5,
                  "partial": True}
        merged = run_evals.merge_direct(skills, direct)
        self.assertEqual(merged["mean"], 0.75)
        self.assertEqual(merged["baseline_mean"], 0.5)
        self.assertEqual(merged["tokens_total"], 40)
        self.assertEqual(merged["spent_usd"], 1.5)
        self.assertTrue(merged["partial"])


if __name__ == "__main__":
    unittest.main()
