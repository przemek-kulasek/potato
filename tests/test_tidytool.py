"""Tests for tidytool.py scan: which doc paths count as stale.

Run from the repo root: python3 -m unittest discover -s tests
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TIDYTOOL = os.path.join(ROOT, ".claude", "skills", "potato-tidy", "scripts", "tidytool.py")


class DocsScanTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name
        subprocess.run(["git", "init", "-q", self.dir], check=True)
        self.write("scripts/real.py", "")

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, rel, text):
        path = os.path.join(self.dir, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def stale(self):
        subprocess.run(["git", "-C", self.dir, "add", "-A"], check=True)
        out = subprocess.run([sys.executable, TIDYTOOL, "scan", "--root", self.dir], capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stderr)
        return [d["detail"] for d in json.loads(out.stdout)["docs"]]

    def test_missing_file_is_reported(self):
        self.write("README.md", "Run `scripts/real.py`, then `scripts/gone.py`.\n")
        self.assertEqual(self.stale(), ["names `scripts/gone.py` which does not exist"])

    def test_git_refs_and_branch_names_are_not_paths(self):
        self.write("README.md", "Push to `refs/heads/main` or `origin/HEAD`; build mode uses `build/word-count`"
                                " and `feat/001-x`.\n")
        self.assertEqual(self.stale(), [])

    def test_branch_prefix_with_a_file_extension_is_still_checked(self):
        self.write("README.md", "See `build/out.js`.\n")
        self.assertEqual(self.stale(), ["names `build/out.js` which does not exist"])

    def test_skill_folders_anywhere_are_skipped(self):
        self.write("plugin/skills/context/SKILL.md", "Read `package.json` and `AGENTS.md` of the project.\n")
        self.write("plugin/skills/context/template.md", "Commands from `Cargo.toml`.\n")
        self.assertEqual(self.stale(), [])

    def test_nested_specs_folders_are_skipped(self):
        self.write("evals/_fixtures/spec-1/specs/001-slugify/brief.md", "- File: `text.py`\n")
        self.assertEqual(self.stale(), [])

    def test_fixture_folders_are_skipped(self):
        self.write("evals/_fixtures/tidy-1/README.md", "Release with `scripts/release.py`.\n")
        self.write("tests/fixtures/app/README.md", "Run `app/main.py`.\n")
        self.assertEqual(self.stale(), [])

    def test_untracked_file_on_disk_counts_by_name(self):
        self.write("README.md", "Run `tool.py`.\n")
        subprocess.run(["git", "-C", self.dir, "add", "-A"], check=True)
        self.write("scripts/tool.py", "")  # exists, not yet added
        out = subprocess.run([sys.executable, TIDYTOOL, "scan", "--root", self.dir], capture_output=True, text=True)
        self.assertEqual(json.loads(out.stdout)["docs"], [])


if __name__ == "__main__":
    unittest.main()
