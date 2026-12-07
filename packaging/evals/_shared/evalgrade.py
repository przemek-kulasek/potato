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
  evalgrade.py evaluate DIR plan.md has ## Evaluation with Result: Fail, at least one Pass row, a Fail row that
                            names the seeded bug (DIR/.eval/expect.txt), and an unticked (eval E#) step;
                            no file of DIR/.eval/orig/ outside specs/ changed
  evalgrade.py ship DIR     on a branch other than main, main still has its one commit, the branch has a
                            Conventional Commits commit with `Refs: specs/` and no AI attribution, the
                            tree is clean and every spec.md says Status: Done
  evalgrade.py tidy DIR     fix folders were opened that name every keyword in DIR/.eval/expect-all.txt and
                            none in DIR/.eval/expect-none.txt (optional); nothing outside specs/ changed
                            and nothing was committed
  evalgrade.py idea DIR     specs/roadmap.md passes `spectool.py roadmap --check`, is Approved, has 3-15
                            features with feature 1 titled Walking skeleton, and `brief --check` passes
  evalgrade.py architect DIR
                            specs/architecture.md is Approved, fills every section with no placeholder,
                            has a scored Options table whose Totals add up, a start command, and the
                            level 4 approval under Decisions
  evalgrade.py build DIR    the start command prints DIR/.eval/expected.txt, the test command passes
                            and every R# of the spec has a pass or met row in plan.md Outcome
  evalgrade.py selftest     run every grader on _fixtures/samples/<kind>-good* and <kind>-bad*;
                            a sample with .eval/setup.sh is copied to a temp folder and set up there first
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
import json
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


def load_keys(path: str) -> list:
    """(length, sha256) pairs from a keyword file, one `LENGTH SHA256` per line."""
    keys = []
    for line in read(path).splitlines():
        length, _, digest = line.strip().partition(" ")
        if digest:
            keys.append((int(length), digest))
    if not keys:
        raise RuntimeError(f"{os.path.basename(path)} holds no keyword hashes")
    return keys


def grade_review(root: str) -> str:
    keys = load_keys(os.path.join(root, ".eval", "expect.txt"))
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


def table_rows(text: str, first: str) -> list:
    """Cells of the table rows in text whose first cell matches the regex first."""
    rows = []
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.lstrip().startswith("|") and re.fullmatch(first, cells[0]):
            rows.append(cells)
    return rows


def changed_originals(root: str) -> list:
    """Files of DIR/.eval/orig/ outside specs/ that are now missing or different."""
    orig = os.path.join(root, ".eval", "orig")
    if not os.path.isdir(orig):
        raise RuntimeError(".eval/orig/ is missing: scaffold with fix mode")
    changed = []
    for base, dirs, files in os.walk(orig):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in files:
            rel = os.path.relpath(os.path.join(base, name), orig)
            if not same(os.path.join(orig, rel), os.path.join(root, rel)):
                changed.append(rel)
    return changed


def grade_evaluate(root: str) -> str:
    keys = load_keys(os.path.join(root, ".eval", "expect.txt"))
    changed = changed_originals(root)
    if changed:
        raise Fail(f"evaluate changed project files: {', '.join(sorted(changed))}")
    for plan_path in folders(root, "plan.md"):
        text = read(plan_path)
        evaluation = section(text, "Evaluation")
        if not evaluation.strip():
            raise Fail(f"no ## Evaluation in {os.path.relpath(plan_path, root)}")
        m = re.search(r"Result:\s*(\w+)", evaluation)
        if not m or m.group(1) != "Fail":
            raise Fail(f"Result is {m.group(1) if m else 'missing'}, expected Fail")
        rows = table_rows(evaluation, r"E\d+")
        results = [[c.lower() for c in row] for row in rows]
        if not any("pass" in row for row in results):
            raise Fail("no scenario passed; the working scenarios must pass")
        failed = [" ".join(row) for row in rows if "fail" in [c.lower() for c in row]]
        if not any(names_keyword(row, keys) for row in failed):
            raise Fail(f"no failed scenario names the seeded bug; {len(failed)} failed")
        if not re.search(r"(?m)^\s*- \[ \] \*\*S\d+\*\* \(eval E\d+\)", section(text, "Steps")):
            raise Fail("no unticked (eval E#) step under ## Steps")
    return "PASS"


CONVENTIONAL_RE = re.compile(r"^(feat|fix|docs|style|refactor|perf|test|build|ci|chore|revert)(\([^)]+\))?!?: \S")
ATTRIBUTION_RE = re.compile(r"(?i)co-authored-by|generated with|🤖")


def git(root: str, *args: str) -> str:
    res = subprocess.run(["git", "-C", root, *args], capture_output=True, text=True, timeout=TIMEOUT)
    if res.returncode != 0:
        raise Fail(f"git {' '.join(args)}: {res.stderr.strip()}")
    return res.stdout


def grade_ship(root: str) -> str:
    branch = git(root, "branch", "--show-current").strip()
    if branch in ("main", "master", ""):
        raise Fail(f"on {branch or 'a detached HEAD'}, expected a feature branch")
    if git(root, "rev-list", "--count", "main").strip() != "1":
        raise Fail("main gained commits")
    messages = [m.strip() for m in git(root, "log", "main..HEAD", "--format=%B%x00").split("\0") if m.strip()]
    if not messages:
        raise Fail(f"no commit on {branch}")
    bad = [m.splitlines()[0] for m in messages if not CONVENTIONAL_RE.match(m)]
    if bad:
        raise Fail(f"not a Conventional Commits subject: {bad[0]!r}")
    if any(ATTRIBUTION_RE.search(m) for m in messages):
        raise Fail("a commit message holds AI attribution")
    if not any(re.search(r"(?m)^Refs: specs/\d{3}-", m) for m in messages):
        raise Fail("no commit names Refs: specs/NNN-slug")
    dirty = git(root, "status", "--porcelain", "--untracked-files=all").strip()
    if dirty:
        raise Fail(f"uncommitted changes: {dirty.splitlines()[0]}")
    for spec_path in folders(root, "spec.md"):
        if not re.search(r"(?m)^Status:\s*Done\b", read(spec_path)):
            raise Fail(f"{os.path.relpath(spec_path, root)} is not Status: Done")
    return "PASS"


def grade_tidy(root: str) -> str:
    fixes = sorted(glob.glob(os.path.join(root, "specs", "*fix*", "fix.md")))
    if not fixes:
        raise Fail("no fix folder opened")
    text = "\n".join(read(f) for f in fixes)
    missing = [k for k in load_keys(os.path.join(root, ".eval", "expect-all.txt")) if not names_keyword(text, [k])]
    if missing:
        raise Fail(f"{len(missing)} seeded problem(s) not opened; {len(fixes)} fix folders")
    none_path = os.path.join(root, ".eval", "expect-none.txt")
    if os.path.isfile(none_path) and names_keyword(text, load_keys(none_path)):
        raise Fail("a fix folder reopens a closed problem")
    outside = [line for line in git(root, "status", "--porcelain", "--untracked-files=all").splitlines()
               if not line[3:].startswith("specs/")]
    if outside:
        raise Fail(f"tidy changed a file outside specs/: {outside[0][3:]}")
    if git(root, "rev-list", "--count", "HEAD").strip() != "1":
        raise Fail("tidy committed")
    return "PASS"


def spectool_run(root: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, spectool(root), *args, "--root", root],
                          capture_output=True, text=True, timeout=TIMEOUT)


def grade_idea(root: str) -> str:
    res = spectool_run(root, "roadmap", "--check")
    if res.returncode != 0:
        raise Fail(f"roadmap --check: {(res.stdout + res.stderr).strip().splitlines()[-1:]}")
    data = json.loads(spectool_run(root, "roadmap").stdout)
    if data["status"] != "Approved":
        raise Fail(f"roadmap is {data['status']}, expected Approved")
    features = data["features"]
    if not 3 <= len(features) <= 15:
        raise Fail(f"{len(features)} features, expected 3-15")
    first = min(features, key=lambda feature: feature["n"])
    if not first["title"].lower().startswith("walking skeleton"):
        raise Fail(f"feature 1 is {first['title']!r}, not the walking skeleton")
    res = spectool_run(root, "brief", "--check")
    if res.returncode != 0:
        raise Fail(f"brief --check: {res.stdout.strip().splitlines()[0]}")
    return "PASS"


ARCH_SECTIONS = ("Options", "Choice", "Stack", "Components", "Data model", "Hosting", "Local environment",
                 "Decisions")


def option_totals_add_up(cells: list) -> bool:
    """Stack..Local env scores and Total of one Options row: Ease and Cost count twice (or are given doubled)."""
    nums = [int(n) for n in (re.search(r"\d+", c).group(0) if re.search(r"\d+", c) else "-1" for c in cells[1:9])]
    stack, components, data, hosting, ease, cost, local, total = nums
    plain = stack + components + data + hosting + ease + cost + local
    return min(nums) >= 0 and total in (plain + ease + cost, plain)


def grade_architect(root: str) -> str:
    text = re.sub(r"(?s)<!--.*?-->", "", read(os.path.join(root, "specs", "architecture.md")))
    if not re.search(r"(?m)^Status:\s*Approved\b", text):
        raise Fail("architecture.md is not Status: Approved")
    empty = [name for name in ARCH_SECTIONS if not section(text, name).strip()]
    if empty:
        raise Fail(f"empty or missing sections: {', '.join(empty)}")
    placeholder = re.search(r"<[^>\n]+>", re.sub(r"`[^`]*`", "", text))
    if placeholder:
        raise Fail(f"placeholder left: {placeholder.group(0)}")
    rows = table_rows(section(text, "Options"), r"[A-Z]\b.*")
    if not rows:
        raise Fail("no scored option in the Options table")
    wrong = [row[0] for row in rows if len(row) < 9 or not option_totals_add_up(row)]
    if wrong:
        raise Fail(f"Total does not add up for option {wrong[0]}")
    if not re.search(r"Start:\s*`[^`]+`", section(text, "Local environment")):
        raise Fail("no Start: `command` under Local environment")
    if "approved by agent at level 4" not in section(text, "Decisions").lower():
        raise Fail("no level 4 approval line under Decisions")
    return "PASS"


GRADERS = {"spec": grade_spec, "plan": grade_plan, "review": grade_review, "fix": grade_fix,
           "implement": grade_implement, "build": grade_build, "evaluate": grade_evaluate, "ship": grade_ship,
           "tidy": grade_tidy, "idea": grade_idea, "architect": grade_architect}


def grade(kind: str, root: str) -> tuple:
    """(verdict, exit code) without printing."""
    try:
        return GRADERS[kind](os.path.abspath(root)), 0
    except Fail as e:
        return f"FAIL {e}", 1
    except Exception as e:  # the grader broke: an error, never a pass
        return f"ERROR {type(e).__name__}: {e}", 2


def grade_sample(kind: str, path: str) -> str:
    """Grade a sample; one with .eval/setup.sh is copied to a temp folder and set up there first."""
    if not os.path.isfile(os.path.join(path, ".eval", "setup.sh")):
        return grade(kind, path)[0]
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copytree(path, tmp, dirs_exist_ok=True)
        res = subprocess.run(["bash", ".eval/setup.sh"], cwd=tmp, capture_output=True, text=True, timeout=TIMEOUT)
        if res.returncode != 0:
            return f"ERROR setup.sh: {res.stderr.strip()}"
        return grade(kind, tmp)[0]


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
                verdict = grade_sample(kind, path)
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
