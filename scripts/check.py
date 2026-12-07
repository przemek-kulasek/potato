#!/usr/bin/env python3
"""Run every free, offline check of the potato repo (stdlib only).

Usage, from anywhere:
  python3 scripts/check.py

Runs, in order: py_compile on the helper scripts, the test suite in tests/, the eval grader and
improve loop selftests, `spectool.py roadmap --check`, `node --check` on the workflows,
ShellCheck on the shell scripts outside plugin/, `build_plugin.py --check`, and
`claude plugin validate plugin`. A check whose tool (node, shellcheck, claude) is not installed is skipped with a note. Prints one line per check and the output of each failed
one; exits 1 when any check fails, else 0. Runs no eval and spends no money.
"""
import glob
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = sys.executable
TIMEOUT = 600
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".eval-results"}


def python_scripts() -> list[str]:
    patterns = (".claude/skills/*/scripts/*.py", "scripts/*.py", ".claude/hooks/*.py",
                "packaging/evals/_shared/evalgrade.py", "tests/*.py")
    found = []
    for pattern in patterns:
        found += glob.glob(os.path.join(ROOT, pattern))
    return sorted(found)


def shell_scripts() -> list[str]:
    """Bash scripts outside plugin/ (a build copy): eval scaffolds, sample setups and helpers."""
    found = []
    for base, dirs, names in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not (base == ROOT and d == "plugin")]
        found += [os.path.join(base, n) for n in names if n.endswith(".sh")]
    return sorted(found)


def checks() -> list[tuple[str, list[str] | None, str]]:
    """(name, command or None when its tool is missing, why it is skipped)."""
    node = shutil.which("node")
    claude = shutil.which("claude")
    shellcheck = shutil.which("shellcheck")
    workflows = sorted(glob.glob(os.path.join(ROOT, ".claude", "workflows", "*.js")))
    return [
        ("py_compile", [PY, "-m", "py_compile", *python_scripts()], ""),
        ("tests", [PY, "-m", "unittest", "discover", "-s", "tests"], ""),
        ("evalgrade selftest", [PY, "packaging/evals/_shared/evalgrade.py", "selftest"], ""),
        ("improvetool selftest", [PY, ".claude/skills/potato-improve/scripts/improvetool.py", "selftest"], ""),
        ("roadmap check", [PY, ".claude/skills/potato-spec/scripts/spectool.py", "roadmap", "--check"], ""),
        *[(f"node --check {os.path.basename(w)}", [node, "--check", w] if node else None, "node not installed")
          for w in workflows],
        ("shellcheck", [shellcheck, *shell_scripts()] if shellcheck else None, "shellcheck not installed"),
        ("plugin up to date", [PY, "scripts/build_plugin.py", "--check"], ""),
        ("plugin validate", [claude, "plugin", "validate", "plugin"] if claude else None, "claude not installed"),
    ]


def run_check(cmd: list[str]) -> tuple[bool, str]:
    try:
        res = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=TIMEOUT,
                             env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    except (OSError, subprocess.TimeoutExpired) as err:
        return False, str(err)
    return res.returncode == 0, (res.stdout + res.stderr).strip()


def main() -> int:
    failed = 0
    for name, cmd, why in checks():
        if cmd is None:
            print(f"skip  {name}: {why}")
            continue
        ok, output = run_check(cmd)
        print(f"{'ok  ' if ok else 'FAIL'}  {name}")
        if not ok:
            failed += 1
            print("\n".join(f"      {line}" for line in output.splitlines()[-20:]))
    print(f"{'All checks passed.' if not failed else f'{failed} check(s) failed.'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
