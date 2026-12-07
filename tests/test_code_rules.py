"""Checks the helper scripts against rules/python.md where a script can check it exactly.

Run from the repo root: python3 -m unittest discover -s tests
"""
import ast
import glob
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATTERNS = (".claude/skills/*/scripts/*.py", ".claude/hooks/*.py", "scripts/*.py",
            "packaging/evals/_shared/evalgrade.py")


def helper_scripts() -> list[str]:
    found = []
    for pattern in PATTERNS:
        found += glob.glob(os.path.join(ROOT, pattern))
    return sorted(found)


def public_functions(tree: ast.Module) -> list[ast.FunctionDef]:
    """Module-level functions and methods of module-level classes whose name has no leading underscore."""
    found = []
    for node in tree.body:
        members = node.body if isinstance(node, ast.ClassDef) else [node]
        found += [m for m in members if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef))
                  and not m.name.startswith("_")]
    return found


def missing_hints(fn: ast.FunctionDef) -> bool:
    params = [a for a in fn.args.posonlyargs + fn.args.args + fn.args.kwonlyargs if a.arg not in ("self", "cls")]
    params += [a for a in (fn.args.vararg, fn.args.kwarg) if a is not None]
    return fn.returns is None or any(a.annotation is None for a in params)


class TypeHintTest(unittest.TestCase):
    """rules/python.md: add type hints to every public function signature."""

    def test_public_functions_have_type_hints(self):
        missing = []
        for path in helper_scripts():
            with open(path, encoding="utf-8") as f:
                tree = ast.parse(f.read())
            rel = os.path.relpath(path, ROOT)
            missing += [f"{rel}:{fn.lineno} {fn.name}" for fn in public_functions(tree) if missing_hints(fn)]
        self.assertEqual(missing, [], "\n".join(missing))


class ComprehensionTest(unittest.TestCase):
    """rules/python.md: keep comprehensions to one for and one condition."""

    def test_comprehensions_have_one_for(self):
        found = []
        for path in helper_scripts():
            with open(path, encoding="utf-8") as f:
                tree = ast.parse(f.read())
            rel = os.path.relpath(path, ROOT)
            found += [f"{rel}:{node.lineno}" for node in ast.walk(tree)
                      if isinstance(node, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp))
                      and len(node.generators) > 1]
        self.assertEqual(found, [], "\n".join(found))


if __name__ == "__main__":
    unittest.main()
