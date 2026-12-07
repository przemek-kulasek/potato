"""Checks that rules stated in skill text match the scripts that act on them.

Run from the repo root: python3 -m unittest discover -s tests
"""
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKELETON_RULE = "feature 1 whose title starts with `Walking skeleton`"


def skill(name: str) -> str:
    with open(os.path.join(ROOT, ".claude", "skills", name, "SKILL.md"), encoding="utf-8") as f:
        return f.read()


class SkeletonRuleTest(unittest.TestCase):
    """spectool build (SKELETON_RE) finds the skeleton by title; plan and idea must use the same rule."""

    def test_plan_detects_the_skeleton_by_title(self):
        self.assertIn(SKELETON_RULE, skill("potato-plan"))
        self.assertNotIn("`brief.md` says `Roadmap: feature 1`", skill("potato-plan"))

    def test_idea_titles_the_skeleton(self):
        self.assertIn("titled `Walking skeleton`", skill("potato-idea"))


if __name__ == "__main__":
    unittest.main()
