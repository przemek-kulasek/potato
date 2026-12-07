"""Tests for packaging/evals/_shared/scaffold.sh: it seeds an eval sandbox and follows rules/shell.md.

Run from the repo root: python3 -m unittest discover -s tests
"""
import os
import re
import subprocess
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCAFFOLD = os.path.join(ROOT, "packaging", "evals", "_shared", "scaffold.sh")
SINGLE_BRACKET_RE = re.compile(r"(?<!\[)\[ .* \](?!\])")


def run(*args: str, cwd: str) -> subprocess.CompletedProcess:
    return subprocess.run(["bash", SCAFFOLD, *args], cwd=cwd, capture_output=True, text=True)


def git(cwd: str, *args: str) -> str:
    return subprocess.run(["git", "-C", cwd, *args], capture_output=True, text=True, check=True).stdout


class ScaffoldTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def test_review_mode_puts_code_on_a_feature_branch(self):
        res = run("review-3", "review", cwd=self.dir)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(git(self.dir, "branch", "--show-current").strip(), "feat/001")
        self.assertNotIn("bank.py", git(self.dir, "ls-tree", "-r", "--name-only", "main"))
        self.assertIn("bank.py", git(self.dir, "diff", "--name-only", "main"))
        self.assertTrue(os.path.isfile(os.path.join(self.dir, ".eval", "evalgrade.py")))
        self.assertTrue(os.path.isfile(os.path.join(self.dir, ".eval", "spectool.py")))

    def test_fix_mode_keeps_an_original_copy(self):
        res = run("implement-1", "fix", cwd=self.dir)
        self.assertEqual(res.returncode, 0, res.stderr)
        orig = os.path.join(self.dir, ".eval", "orig")
        self.assertTrue(os.path.isdir(os.path.join(orig, "specs")))
        self.assertFalse(os.path.exists(os.path.join(orig, ".eval")))

    def test_missing_fixture_fails_on_stderr(self):
        res = run("no-such-fixture", cwd=self.dir)
        self.assertEqual(res.returncode, 1)
        self.assertIn("no fixture no-such-fixture", res.stderr)

    def test_follows_shell_rules(self):
        with open(SCAFFOLD, encoding="utf-8") as f:
            text = f.read()
        code = [line for line in text.splitlines() if not line.lstrip().startswith("#")]
        self.assertEqual([line for line in code if SINGLE_BRACKET_RE.search(line)], [], "use [[ ]]")
        self.assertEqual(code[-1], 'main "$@"')
        self.assertIn("readonly EVALS", text)


if __name__ == "__main__":
    unittest.main()
