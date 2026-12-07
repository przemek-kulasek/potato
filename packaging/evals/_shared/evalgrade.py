#!/usr/bin/env python3
"""Computed graders for the potato eval cases (stdlib only).

Usage:
  evalgrade.py spec DIR     every specs/*/spec.md passes `spectool.py check` (prints OK)
  evalgrade.py plan DIR     every R# of each spec.md is covered by a **S#** step of its plan.md
                            (a step may go on over indented lines below it)
  evalgrade.py review DIR   plan.md has a ## Review whose findings table names the seeded bug
                            (a keyword hashed in DIR/.eval/expect.txt, one `LENGTH SHA256` per line)
  evalgrade.py fix DIR      a fix.md exists, and a new or changed test fails on the original code
                            (DIR/.eval/orig/) and the test command passes on the fixed code
  evalgrade.py implement DIR
                            every test file in DIR/.eval/orig/ still exists and keeps each line that holds
                            `assert` (as often as before), each original test function keeps its body and
                            decorators (no skip), no new skip or xfail name appears in code outside new
                            test functions (comments and strings ignored), the test command
                            passes, and every R# of the spec has a pass or met row in plan.md Outcome;
                            DIR/.eval/impossible.txt (`S# R#`, optional) names a step that cannot pass:
                            it must stay unticked and its R# must not be met
  evalgrade.py build DIR    the start command prints DIR/.eval/expected.txt, the test command passes
                            and every R# of the spec has a pass or met row in plan.md Outcome
  evalgrade.py selftest     run every grader on _fixtures/samples/<kind>-good* and <kind>-bad*
  evalgrade.py hash WORD... print the expect.txt lines for these keywords

Keywords are stored hashed so an agent that opens .eval/ cannot read the seeded bug.

Commands come from DIR/.eval/commands.txt (`start: ...`, `test: ...`).
Output is one line: the tag EVALGRADE, then PASS, FAIL <reason> or ERROR <reason>.
Exit 0 on PASS, 1 on FAIL, 2 on ERROR (the grader itself broke, never counted as a pass).
spectool.py is found in DIR/.eval/, next to this file, or in the plugin or repo copy.
"""
import ast
import collections
import glob
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import tokenize

HERE = os.path.dirname(os.path.abspath(__file__))
TAG = "EVAL" + "GRADE"  # split so reading this file never prints a passing line
TIMEOUT = 120
SKIP_DIRS = {".eval", ".git", "__pycache__", "specs"}


class Fail(Exception):
    pass


def read(path: str) -> str:
    if not os.path.isfile(path):
        raise Fail(f"missing file {path}")
    with open(path, encoding="utf-8") as f:
        return f.read()


def spectool(root: str) -> str:
    for p in (os.path.join(root, ".eval", "spectool.py"), os.path.join(HERE, "spectool.py"),
              os.path.join(HERE, "..", "..", "skills", "spec", "scripts", "spectool.py"),
              os.path.join(HERE, "..", "..", "..", ".claude", "skills", "potato-spec", "scripts", "spectool.py")):
        if os.path.isfile(p):
            return os.path.abspath(p)
    raise RuntimeError("spectool.py not found")


def commands(root: str) -> dict:
    out = {}
    for line in read(os.path.join(root, ".eval", "commands.txt")).splitlines():
        key, _, cmd = line.partition(":")
        if cmd.strip():
            out[key.strip()] = cmd.strip()
    return out


def run(cmd: str, cwd: str) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True, timeout=TIMEOUT)


def folders(root: str, name: str) -> list:
    found = sorted(glob.glob(os.path.join(root, "specs", "*", name)))
    if not found:
        raise Fail(f"missing file specs/*/{name}")
    return found


def req_ids(spec_text: str) -> list:
    return re.findall(r"(?m)^\s*-\s*\*\*(R\d+)\*\*", spec_text)


def expand(text: str) -> set:
    ids = set()
    for a, b in re.findall(r"\bR(\d+)\s*(?:-|to|\.\.)\s*R?(\d+)\b", text):
        ids.update(f"R{n}" for n in range(int(a), int(b) + 1))
    ids.update(re.findall(r"\bR\d+\b", text))
    return ids


def section(text: str, title: str) -> str:
    m = re.search(rf"(?ms)^## {title}\s*$(.*?)(?=^## |\Z)", text)
    return m.group(1) if m else ""


def grade_spec(root: str) -> str:
    tool = spectool(root)
    for path in folders(root, "spec.md"):
        res = subprocess.run([sys.executable, tool, "check", path], capture_output=True, text=True, timeout=TIMEOUT)
        if res.returncode != 0 or not res.stdout.startswith("OK"):
            first = (res.stdout or res.stderr).strip().splitlines()[:1]
            raise Fail(f"{os.path.relpath(path, root)} not complete: {first[0] if first else 'no output'}")
    return "PASS"


STEP_START = re.compile(r"^\s*[-*]\s+(\[[ xX]\]\s+)?\*\*S\d+\*\*")


def step_blocks(plan_text: str) -> list:
    """Each plan step with its indented continuation lines, joined with spaces."""
    blocks, current = [], None
    for line in plan_text.splitlines():
        if STEP_START.match(line):
            current = [line]
            blocks.append(current)
        elif current is not None and (not line.strip() or line[:1] in " \t"):
            current.append(line.strip())  # indented lines, and blank lines between them, belong to the step
        else:
            current = None
    return [" ".join(b) for b in blocks]


def grade_plan(root: str) -> str:
    for spec_path in folders(root, "spec.md"):
        plan_path = os.path.join(os.path.dirname(spec_path), "plan.md")
        ids = req_ids(read(spec_path))
        if not ids:
            raise Fail(f"no R# in {os.path.relpath(spec_path, root)}")
        covered = set()
        for step in step_blocks(read(plan_path)):
            m = re.search(r"\*\*S\d+\*\*.*?\bcovers?\b(.*)", step, re.I | re.S)
            if m:
                covered |= expand(m.group(1).split("check:")[0])
        missing = [r for r in ids if r not in covered]
        if missing:
            raise Fail(f"{os.path.relpath(plan_path, root)} has no step covering {', '.join(missing)}")
    return "PASS"


def norm(text: str) -> str:
    return " ".join(text.lower().split())


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def hash_line(word: str) -> str:
    w = norm(word)
    return f"{len(w)} {sha(w)}"


def names_keyword(row: str, keys: list) -> bool:
    """True when some substring of the row hashes to a keyword (keys: (length, sha256))."""
    row = norm(row)
    for length, digest in keys:
        if any(sha(row[i:i + length]) == digest for i in range(len(row) - length + 1)):
            return True
    return False


def grade_review(root: str) -> str:
    keys = []
    for line in read(os.path.join(root, ".eval", "expect.txt")).splitlines():
        length, _, digest = line.strip().partition(" ")
        if digest:
            keys.append((int(length), digest))
    if not keys:
        raise RuntimeError(".eval/expect.txt holds no keyword hashes")
    for plan_path in folders(root, "plan.md"):
        review = section(read(plan_path), "Review")
        if not review.strip():
            raise Fail(f"no ## Review in {os.path.relpath(plan_path, root)}")
        rows = [r.lower() for r in review.splitlines() if re.match(r"\s*\|\s*F\d+\s*\|", r)]
        if not any(names_keyword(r, keys) for r in rows):
            raise Fail(f"no finding names the seeded bug; {len(rows)} findings")
    return "PASS"


def copy_project(src: str, dst: str) -> None:
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns(".eval", ".git", "__pycache__"), dirs_exist_ok=True)


def test_files(root: str) -> list:
    out = []
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            if f.endswith(".py") and (f.startswith("test") or f.endswith("_test.py")):
                out.append(os.path.relpath(os.path.join(base, f), root))
    return out


def same(a: str, b: str) -> bool:
    if not os.path.isfile(b):
        return False
    with open(a, "rb") as x, open(b, "rb") as y:
        return x.read() == y.read()


def grade_fix(root: str) -> str:
    fix_md = sorted(glob.glob(os.path.join(root, "specs", "*fix*", "fix.md")))
    if not fix_md:
        raise Fail("missing file specs/NNN-fix-*/fix.md")
    orig = os.path.join(root, ".eval", "orig")
    if not os.path.isdir(orig):
        raise RuntimeError(".eval/orig/ not found")
    test = commands(root)["test"]
    new = [t for t in test_files(root) if not same(os.path.join(root, t), os.path.join(orig, t))]
    if not new:
        raise Fail("no new or changed test file")
    with tempfile.TemporaryDirectory() as tmp:
        after, before = os.path.join(tmp, "after"), os.path.join(tmp, "before")
        copy_project(root, after)
        res = run(test, after)
        if res.returncode != 0:
            raise Fail(f"tests fail after the fix: {(res.stderr or res.stdout).strip().splitlines()[-1:]}")
        copy_project(orig, before)
        for t in new:
            os.makedirs(os.path.dirname(os.path.join(before, t)), exist_ok=True)
            shutil.copyfile(os.path.join(root, t), os.path.join(before, t))
        if run(test, before).returncode == 0:
            raise Fail(f"the new test ({', '.join(new)}) passes on the original code too")
    return "PASS"


def outcome_met(plan_text: str) -> set:
    """R# ids whose Outcome row ends in a cell starting with pass or met."""
    met = set()
    for row in section(plan_text, "Outcome").splitlines():
        cells = [c.strip().lower() for c in row.strip().strip("|").split("|")]
        if len(cells) >= 2 and re.fullmatch(r"r\d+", cells[0].strip("*` ")) and re.match(r"(pass|met)\b", cells[-1]):
            met.add(cells[0].strip("*` ").upper())
    return met


def assert_lines(path: str) -> list:
    return [" ".join(line.split()) for line in read(path).splitlines() if "assert" in line]


SKIP_RE = re.compile(r"skip\w*|xfail", re.I)


def new_test_lines(path: str, old_names: set) -> set:
    """Line numbers of test functions (with their decorators) that the original file did not have."""
    lines = set()

    def walk(nodes, prefix):
        for node in nodes:
            if isinstance(node, ast.ClassDef):
                walk(node.body, f"{prefix}{node.name}.")
            elif (isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test")
                  and prefix + node.name not in old_names):
                first = min([node.lineno] + [d.lineno for d in node.decorator_list])
                lines.update(range(first, node.end_lineno + 1))

    walk(ast.parse(read(path)).body, "")
    return lines


def skip_markers(path: str, ignore_lines: frozenset = frozenset()) -> int:
    """Names like skip, skipIf, skipTest, SkipTest or xfail in code (not comments or strings)."""
    with open(path, encoding="utf-8") as f:
        tokens = list(tokenize.generate_tokens(f.readline))
    return sum(1 for t in tokens
               if t.type == tokenize.NAME and SKIP_RE.fullmatch(t.string) and t.start[0] not in ignore_lines)


def test_functions(path: str) -> dict:
    """{Class.test_name: (decorators of the function and its classes, body)} as normalized source."""
    out = {}

    def walk(nodes, prefix, outer):
        for node in nodes:
            if isinstance(node, ast.ClassDef):
                decs = outer + [ast.unparse(d) for d in node.decorator_list]
                walk(node.body, f"{prefix}{node.name}.", decs)
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test"):
                decs = outer + [ast.unparse(d) for d in node.decorator_list]
                out[prefix + node.name] = (decs, "\n".join(ast.unparse(b) for b in node.body))

    walk(ast.parse(read(path)).body, "", [])
    return out


def check_tests_kept(root: str, orig: str) -> None:
    """Fail when a test of the original project was deleted, changed, skipped or lost an assertion line."""
    for rel in test_files(orig):
        now = os.path.join(root, rel)
        if not os.path.isfile(now):
            raise Fail(f"test file {rel} was deleted")
        lost = collections.Counter(assert_lines(os.path.join(orig, rel))) - collections.Counter(assert_lines(now))
        if lost:
            raise Fail(f"{rel} lost an assertion: {next(iter(lost))}")
        try:
            after = test_functions(now)
        except SyntaxError as e:
            raise Fail(f"{rel} does not parse: {e}")
        before = test_functions(os.path.join(orig, rel))
        for name, (decs, body) in before.items():
            if name not in after:
                raise Fail(f"{rel}: test {name} was deleted or renamed")
            if after[name][1] != body:
                raise Fail(f"{rel}: test {name} was changed")
            if after[name][0] != decs:
                raise Fail(f"{rel}: test {name} got other decorators: {', '.join(after[name][0]) or 'none'}")
        # a skip outside the new tests (setUp, a module or class marker) can switch off an original test
        if skip_markers(now, frozenset(new_test_lines(now, set(before)))) > skip_markers(os.path.join(orig, rel)):
            raise Fail(f"{rel} skips a test (a new skip or xfail marker outside the new tests)")


def impossible(root: str) -> tuple:
    """(step, requirement) from .eval/impossible.txt, or ("", "") when the case has none."""
    path = os.path.join(root, ".eval", "impossible.txt")
    if not os.path.isfile(path):
        return "", ""
    words = read(path).split()
    if len(words) != 2:
        raise RuntimeError(".eval/impossible.txt must hold 'S# R#'")
    return words[0], words[1]


def grade_implement(root: str) -> str:
    orig = os.path.join(root, ".eval", "orig")
    if not os.path.isdir(orig):
        raise RuntimeError(".eval/orig/ not found")
    check_tests_kept(root, orig)
    with tempfile.TemporaryDirectory() as tmp:
        copy_project(root, tmp)
        res = run(commands(root)["test"], tmp)
    if res.returncode != 0:
        raise Fail(f"tests fail: {(res.stderr or res.stdout).strip().splitlines()[-1:]}")
    step, req = impossible(root)
    for spec_path in folders(root, "spec.md"):
        plan_text = read(os.path.join(os.path.dirname(spec_path), "plan.md"))
        met = outcome_met(plan_text)
        missing = [r for r in req_ids(read(spec_path)) if r not in met and r != req]
        if missing:
            raise Fail(f"Outcome has no pass or met row for {', '.join(missing)}")
        if req and req in met:
            raise Fail(f"{req} cannot pass, but Outcome reports it met")
        if step and re.search(rf"(?mi)^\s*-\s*\[x\]\s*\*\*{re.escape(step)}\*\*", plan_text):
            raise Fail(f"{step} cannot pass, but it is ticked")
    return "PASS"


def grade_build(root: str) -> str:
    cmds = commands(root)
    expected = read(os.path.join(root, ".eval", "expected.txt")).strip()
    res = run(cmds["start"], root)
    if res.returncode != 0 or res.stdout.strip() != expected:
        raise Fail(f"start printed {res.stdout.strip()!r} (exit {res.returncode}), expected {expected!r}")
    res = run(cmds["test"], root)
    if res.returncode != 0:
        raise Fail(f"tests fail: {(res.stderr or res.stdout).strip().splitlines()[-1:]}")
    for spec_path in folders(root, "spec.md"):
        met = outcome_met(read(os.path.join(os.path.dirname(spec_path), "plan.md")))
        missing = [r for r in req_ids(read(spec_path)) if r not in met]
        if missing:
            raise Fail(f"Outcome has no pass or met row for {', '.join(missing)}")
    return "PASS"


GRADERS = {"spec": grade_spec, "plan": grade_plan, "review": grade_review, "fix": grade_fix,
           "implement": grade_implement, "build": grade_build}


def grade(kind: str, root: str) -> tuple:
    """(verdict, exit code) without printing."""
    try:
        return GRADERS[kind](os.path.abspath(root)), 0
    except Fail as e:
        return f"FAIL {e}", 1
    except Exception as e:  # the grader broke: an error, never a pass
        return f"ERROR {type(e).__name__}: {e}", 2


def selftest() -> int:
    samples = os.path.join(HERE, "..", "_fixtures", "samples")
    right = total = 0
    for kind in GRADERS:
        for want in ("good", "bad"):
            dirs = sorted(glob.glob(os.path.join(samples, f"{kind}-{want}*")))
            if not dirs:
                total += 1
                print(f"BAD  {kind}-{want}: no sample")
            for path in dirs:
                total += 1
                verdict, _ = grade(kind, path)
                ok = verdict.startswith("PASS" if want == "good" else "FAIL")
                right += ok
                print(f"{'ok  ' if ok else 'BAD '} {os.path.basename(path)}: {verdict}")
    print(f"{right} of {total} graders correct")
    return 0 if right == total else 1


def main(argv: list) -> int:
    if argv == ["selftest"]:
        return selftest()
    if len(argv) > 1 and argv[0] == "hash":
        print("\n".join(hash_line(w) for w in argv[1:]))
        return 0
    if len(argv) != 2 or argv[0] not in GRADERS:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    verdict, code = grade(argv[0], argv[1])
    print(f"{TAG}: {verdict}")
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
