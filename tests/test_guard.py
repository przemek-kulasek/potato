"""Tests for the guard-main hook: which git commands ask for confirmation.

Each test makes a repo (and a bare remote when it needs an upstream) in a temp folder and feeds the hook
the PreToolUse JSON. Run from the repo root: python3 -m unittest discover -s tests
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOK = os.path.join(ROOT, ".claude", "hooks", "guard-main.py")


def git(cwd, *args):
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "init.defaultBranch=main",
                    *args], cwd=cwd, check=True, capture_output=True)


class GuardTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.remote = os.path.join(self.tmp.name, "remote.git")
        self.repo = os.path.join(self.tmp.name, "repo")
        git(self.tmp.name, "init", "-q", "--bare", self.remote)
        git(self.tmp.name, "init", "-q", self.repo)
        git(self.repo, "commit", "-q", "--allow-empty", "-m", "init")
        git(self.repo, "remote", "add", "origin", self.remote)
        git(self.repo, "push", "-q", "-u", "origin", "main")
        git(self.repo, "switch", "-q", "-c", "feat/x")

    def tearDown(self):
        self.tmp.cleanup()

    def asks(self, command):
        payload = json.dumps({"tool_input": {"command": command}, "cwd": self.repo})
        out = subprocess.run([sys.executable, HOOK], input=payload, capture_output=True, text=True).stdout
        return bool(out.strip()) and json.loads(out)["hookSpecificOutput"]["permissionDecision"] == "ask"

    def test_push_to_refs_heads_main_asks(self):
        self.assertTrue(self.asks("git push origin HEAD:refs/heads/main"))

    def test_push_to_head_main_asks(self):
        self.assertTrue(self.asks("git push origin HEAD:main"))

    def test_push_to_main_by_name_asks(self):
        self.assertTrue(self.asks("git push origin main"))

    def test_push_feature_branch_is_silent(self):
        self.assertFalse(self.asks("git push -u origin feat/x"))

    def test_branch_named_like_main_is_silent(self):
        self.assertFalse(self.asks("git push origin main-fix"))
        self.assertFalse(self.asks("git push origin fix/main"))

    def test_plain_push_with_main_upstream_asks(self):
        git(self.repo, "branch", "--set-upstream-to=origin/main")
        self.assertTrue(self.asks("git push"))
        self.assertTrue(self.asks("git push origin"))

    def test_plain_push_with_feature_upstream_is_silent(self):
        git(self.repo, "push", "-q", "-u", "origin", "feat/x")
        self.assertFalse(self.asks("git push"))

    def test_plain_push_without_upstream_is_silent(self):
        self.assertFalse(self.asks("git push"))

    def test_commit_on_main_asks(self):
        git(self.repo, "switch", "-q", "main")
        self.assertTrue(self.asks("git add a && git commit -m x"))

    def test_commit_on_feature_branch_is_silent(self):
        self.assertFalse(self.asks("git commit -m x"))

    def test_push_from_main_asks(self):
        git(self.repo, "switch", "-q", "main")
        self.assertTrue(self.asks("git push origin feat/x"))


if __name__ == "__main__":
    unittest.main()
