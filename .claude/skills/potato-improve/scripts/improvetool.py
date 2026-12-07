#!/usr/bin/env python3
"""Mechanics of the potato-improve loop (stdlib only).

Usage: improvetool.py <command> [args]

The loop edits the built plugin in the scratch copy (plugin/skills/, plugin/rules/, plugin/workflows/),
which run_evals.py there evaluates, and never a file under .claude/: Claude Code asks before every edit
there. Only `apply` maps the kept plugin edits back to the .claude/ source of the real repo.

  scratch            copy .claude/, packaging/ and scripts/ of the repo in the current folder to a new
                     temp folder, build its plugin/, make it a git repo with one base commit. Prints JSON
                     {dir, runs, kept}: the scratch repo, a folder for eval runs, the kept report path.
  pick KEPT          print JSON {case, reason, score, tokens, trace, skill} for the weakest case of a
                     report: the lowest score below 1 (ties: most tokens), reason `failed`; else the case
                     with the most tokens, reason `costly`. `skill` is the plugin SKILL.md the case blames.
  guard DIR          list the changed paths in the scratch repo. Allowed: .md and .js files under
                     plugin/skills/, plugin/rules/, plugin/workflows/, nothing under a scripts/ folder.
                     Any other changed path is printed as `refused: <path>`, reverted, and the exit is 1.
  compare BEFORE AFTER
                     over the cases both reports hold: `KEEP <why>` when the after mean score is higher
                     and the after tokens are not higher; when every case scored 1.0 before, when the
                     score is not lower and the tokens are lower; else `DROP <why>`. A partial after
                     is `DROP`.
  keep DIR REPORT    commit the changes in the scratch repo (if any) and merge REPORT's cases into the
                     kept report next to DIR (kept.json). Use it once with the baseline report too.
  drop DIR           reset and clean the scratch repo
  diff DIR           the diff of every kept edit (base commit to HEAD)
  spent RUNS         the total spent_usd of every RUNS/*/report.json
  apply DIR          guard, map each kept plugin edit back to its .claude/ source in the repo in the
                     current folder (changed lines only, proved by rebuilding them), write them, run its
                     build_plugin.py and check its plugin/ matches the scratch. Prints the files written.
  selftest           check the keep rule, guard, pick and apply on sample data
"""
import collections.abc
import difflib
import glob
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import types

ALLOWED_DIRS = ("plugin/skills/", "plugin/rules/", "plugin/workflows/")
ALLOWED_EXT = (".md", ".js")
COPY = (".claude", "packaging", "scripts")
IGNORE = shutil.ignore_patterns("__pycache__", "agent-memory", "settings.local.json")
GITIGNORE = "__pycache__/\n.eval-results/\n"
PREFIX_SKILL = {"router": "potato"}
PREFIX = "potato" + "-"  # split, so build_plugin.py keeps it in the plugin copy


def git(cwd: str, *args: str, check: bool = True) -> str:
    res = subprocess.run(["git", "-c", "user.name=" + PREFIX + "improve", "-c", "user.email=improve@example.invalid",
                          "-c", "init.defaultBranch=main", *args], cwd=cwd, capture_output=True, text=True)
    if check and res.returncode != 0:
        raise SystemExit(f"improvetool: git {' '.join(args)} failed: {res.stderr.strip()}")
    return res.stdout


def build(repo: str) -> None:
    res = subprocess.run([sys.executable, os.path.join(repo, "scripts", "build_plugin.py")],
                         capture_output=True, text=True)
    if res.returncode != 0:
        raise SystemExit(f"improvetool: build_plugin.py failed: {(res.stderr or res.stdout).strip()}")


def load(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def skills_of(report: dict) -> dict:
    return report.get("skills") or {}


def cmd_scratch(src: str) -> dict:
    if not os.path.isfile(os.path.join(src, "scripts", "run_evals.py")):
        raise SystemExit("improvetool: run from the potato repo root (scripts/run_evals.py not found)")
    work = tempfile.mkdtemp(prefix=PREFIX + "improve-")
    repo = os.path.join(work, "repo")
    for name in COPY:
        shutil.copytree(os.path.join(src, name), os.path.join(repo, name), ignore=IGNORE)
    with open(os.path.join(repo, ".gitignore"), "w", encoding="utf-8") as f:
        f.write(GITIGNORE)
    build(repo)
    git(repo, "init", "-q")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "base")
    git(repo, "tag", "base")
    runs = os.path.join(work, "runs")
    os.makedirs(runs)
    return {"dir": repo, "runs": runs, "kept": os.path.join(work, "kept.json")}


def skill_for(case: str) -> str:
    prefix = case.split("-", 1)[0]
    return f"plugin/skills/{PREFIX_SKILL.get(prefix, prefix)}/SKILL.md"


def trace_for(report_path: str, report: dict, case: str) -> str:
    """A with-potato trace of the case, a failed run's first."""
    folder = skills_of(report).get("trace_dirs", {}).get(case) or \
        os.path.join(os.path.dirname(os.path.abspath(report_path)), "skills", "traces")
    traces = sorted(glob.glob(os.path.join(folder, f"{glob.escape(case)}-with-*.jsonl")))
    result = os.path.join(os.path.dirname(folder), "result.json")
    if os.path.isfile(result):
        for c in load(result).get("cases", []):
            if c.get("name") == case:
                for n, run in enumerate(c.get("arms", {}).get("with", []), 1):
                    path = os.path.join(folder, f"{case}-with-{n}.jsonl")
                    if (run.get("score") or 0) < 1 and os.path.isfile(path):
                        return path
    return traces[0] if traces else ""


def cmd_pick(path: str) -> dict:
    report = load(path)
    s = skills_of(report)
    cases, tokens = s.get("cases") or {}, s.get("tokens") or {}
    if not cases:
        raise SystemExit("improvetool: the report has no skill cases")
    failed = [c for c in cases if cases[c] < 1]
    if failed:
        case = min(failed, key=lambda c: (cases[c], -tokens.get(c, 0), c))
        reason = "failed"
    else:
        case = max(cases, key=lambda c: (tokens.get(c, 0), c))
        reason = "costly"
    return {"case": case, "reason": reason, "score": cases[case], "tokens": tokens.get(case, 0),
            "trace": trace_for(path, report, case), "skill": skill_for(case)}


def changed(repo: str) -> list:
    """(status, path) of every changed or untracked path in the scratch repo."""
    out = git(repo, "status", "--porcelain=v1", "-z", "-uall", "--no-renames")
    return [(e[:2], e[3:]) for e in out.split("\0") if e]


def allowed(path: str) -> bool:
    return path.startswith(ALLOWED_DIRS) and path.endswith(ALLOWED_EXT) and "/scripts/" not in path


def cmd_guard(repo: str) -> int:
    code = 0
    for status, path in changed(repo):
        if allowed(path):
            print(f"changed: {path}")
            continue
        print(f"refused: {path}")
        code = 1
        if status == "??":
            os.remove(os.path.join(repo, path))  # -uall lists files, never folders
        else:
            git(repo, "checkout", "HEAD", "--", path)
    return code


PERFECT = 1.0


def compare(before: dict, after: dict) -> str:
    a = skills_of(after)
    if a.get("partial"):
        return "DROP partial: the cost cap was reached during the rerun"
    b = skills_of(before)
    shared = sorted(set(b.get("cases") or {}) & set(a.get("cases") or {}))
    if not shared:
        return "DROP no case of the rerun is in the report before"
    mb = sum(b["cases"][c] for c in shared) / len(shared)
    ma = sum(a["cases"][c] for c in shared) / len(shared)
    tb = sum((b.get("tokens") or {}).get(c, 0) for c in shared)
    ta = sum((a.get("tokens") or {}).get(c, 0) for c in shared)
    why = f"score {mb:.2f} -> {ma:.2f}, tokens {tb} -> {ta} ({', '.join(shared)})"
    if mb >= PERFECT:  # an all-pass case cannot score higher, so a costly round must win on tokens
        return f"KEEP {why}" if ma >= mb and ta < tb else f"DROP not fewer tokens at the same score: {why}"
    if ma <= mb:
        return f"DROP score not higher: {why}"
    if ta > tb:
        return f"DROP tokens higher: {why}"
    return f"KEEP {why}"


def merge(kept_path: str, report_path: str) -> dict:
    new = skills_of(load(report_path))
    kept = load(kept_path) if os.path.isfile(kept_path) else {"skills": {"cases": {}, "tokens": {}, "trace_dirs": {}}}
    k = kept["skills"]
    traces = os.path.join(os.path.dirname(os.path.abspath(report_path)), "skills", "traces")
    for case, score in (new.get("cases") or {}).items():
        k["cases"][case] = score
        k["tokens"][case] = (new.get("tokens") or {}).get(case, 0)
        k["trace_dirs"][case] = traces
    k["mean"] = round(sum(k["cases"].values()) / len(k["cases"]), 3) if k["cases"] else 0.0
    k["tokens_total"] = sum(k["tokens"].values())
    with open(kept_path, "w", encoding="utf-8") as f:
        json.dump(kept, f, indent=2)
    return kept


def cmd_keep(repo: str, report_path: str) -> None:
    if changed(repo):
        git(repo, "add", "-A")
        git(repo, "commit", "-qm", "kept edit")
    merge(os.path.join(os.path.dirname(os.path.abspath(repo)), "kept.json"), report_path)
    print("kept")


def cmd_drop(repo: str) -> None:
    git(repo, "reset", "-q", "--hard", "HEAD")
    git(repo, "clean", "-qfd")
    print("dropped")


def kept_files(repo: str) -> list:
    """(status, path) of every file the kept commits changed."""
    out = git(repo, "diff", "--name-status", "--no-renames", "base", "HEAD")
    return [tuple(line.split("\t", 1)) for line in out.splitlines() if line]


def load_builder(repo: str) -> types.ModuleType:
    """The build_plugin.py module of a repo, to reuse its names and rewrites."""
    spec = importlib.util.spec_from_file_location("build_plugin", os.path.join(repo, "scripts", "build_plugin.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Mapper:
    """Maps a plugin file back to its .claude/ source and its text both ways, as build_plugin.py does."""

    def __init__(self, bp):
        self.bp = bp
        self.folders = bp.skill_folders()
        names = [bp.short(f) for f in self.folders if f != "potato"] + ["flow"]
        self.forward_text = bp.make_rewriter(names)
        alt = "|".join(re.escape(n) for n in sorted(names, key=len, reverse=True))
        skills = "|".join(re.escape(n) for n in sorted(names[:-1], key=len, reverse=True))
        self.back_path = re.compile(r'(\.\./|"\.\.",\s*")(' + skills + r')(?![\w-])')
        self.back_name = re.compile(r"(?<![\w-])potato:(?=(?:" + alt + r")(?![\w-])|\$?\{|<)")

    def source(self, path: str) -> tuple[str, str, str] | None:
        """(kind, source path, short name) of a plugin path, or None when it has no source."""
        parts = path.split("/")
        if parts[1] == "skills" and len(parts) > 3:
            folder = "potato" if parts[2] == "potato" else PREFIX + parts[2]
            if folder in self.folders:
                return "skill", "/".join([".claude", "skills", folder] + parts[3:]), parts[2]
        if parts[1] == "rules":
            return "rule", "/".join([".claude"] + parts[1:]), ""
        if path == "plugin/workflows/flow.js":
            return "workflow", f".claude/workflows/{self.bp.WORKFLOW}", ""
        return None

    def forward(self, kind: str, name: str, text: str) -> str:
        if kind == "skill":
            text = re.sub(r"(?m)\A(---\n(?:.*\n)*?)name: potato-[\w-]+$", r"\1name: " + name, text)
        if kind == "workflow":
            for old, new in self.bp.WORKFLOW_EDITS:
                text = text.replace(old, new)
        return self.forward_text(text)

    def back(self, kind: str, name: str, line: str) -> str:
        line = self.back_name.sub("potato-", self.back_path.sub(r"\1potato-\2", line))
        if kind == "skill" and name != "potato":
            line = re.sub(r"^name: " + re.escape(name) + r"$", "name: " + PREFIX + name, line)
        if kind == "workflow":
            for old, new in self.bp.WORKFLOW_EDITS:
                line = line.replace(new, old)
        return line


def show(repo: str, rev: str, path: str) -> str:
    return git(repo, "show", f"{rev}:{path}")


def plan_apply(repo: str, dest: str, files: list) -> list:
    """(source path, new text or None to delete) per kept file; SystemExit when one cannot map back."""
    m = Mapper(load_builder(dest))
    out = []
    for status, path in files:
        src = m.source(path)
        if not src:
            raise SystemExit(f"improvetool: {path} has no source under .claude/; nothing applied")
        kind, rel, name = src
        target = os.path.join(dest, rel)
        if status == "D":
            out.append((rel, None))
            continue
        new_plugin = show(repo, "HEAD", path)
        old_plugin = show(repo, "base", path) if status != "A" else ""
        old_src = ""
        if os.path.isfile(target):
            with open(target, encoding="utf-8") as f:
                old_src = f.read()
        if m.forward(kind, name, old_src) != old_plugin:
            raise SystemExit(f"improvetool: {rel} changed since the scratch copy was made; nothing applied")
        a, b, lines = old_plugin.splitlines(True), new_plugin.splitlines(True), old_src.splitlines(True)
        result = []
        for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
            result += lines[i1:i2] if op == "equal" else [m.back(kind, name, x) for x in b[j1:j2]]
        text = "".join(result)
        if m.forward(kind, name, text) != new_plugin:
            raise SystemExit(f"improvetool: the edit of {path} does not map back to {rel} exactly; nothing applied")
        out.append((rel, text))
    return out


def cmd_apply(repo: str, dest: str) -> int:
    if cmd_guard(repo):
        print("improvetool: refused paths in the scratch repo; nothing applied", file=sys.stderr)
        return 1
    if not os.path.isfile(os.path.join(dest, "scripts", "build_plugin.py")):
        print("improvetool: run apply from the potato repo root", file=sys.stderr)
        return 1
    files = kept_files(repo)
    bad = [p for _, p in files if not allowed(p)]
    if bad:
        print(f"improvetool: kept edits touch refused paths: {', '.join(bad)}; nothing applied", file=sys.stderr)
        return 1
    if not files:
        print("nothing to apply")
        return 0
    writes = plan_apply(repo, dest, files)
    for rel, text in writes:
        target = os.path.join(dest, rel)
        if text is None:
            if os.path.exists(target):
                os.remove(target)
        else:
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with open(target, "w", encoding="utf-8", newline="") as f:
                f.write(text)
        print(f"applied: {rel}")
    build(dest)
    for status, path in files:
        built = os.path.join(dest, path)
        same = not os.path.exists(built) if status == "D" else \
            os.path.isfile(built) and open(built, encoding="utf-8").read() == show(repo, "HEAD", path)
        if not same:
            print(f"improvetool: {path} in this repo differs from the scratch after the build", file=sys.stderr)
            return 1
    return 0


def cmd_spent(runs: str) -> float:
    return round(sum(load(p).get("spent_usd") or 0 for p in glob.glob(os.path.join(runs, "*", "report.json"))), 4)


def write(path: str, text: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def quiet(fn: collections.abc.Callable[..., object], *args: object) -> object:
    devnull = open(os.devnull, "w")
    stdout, sys.stdout = sys.stdout, devnull
    try:
        return fn(*args)
    finally:
        sys.stdout = stdout
        devnull.close()


def apply_check(dest: str) -> bool:
    """A small repo with this build_plugin.py: edit the scratch plugin, apply, check the source."""
    here = os.path.dirname(os.path.abspath(__file__))
    builder = os.path.join(here, "..", "..", "..", "..", "scripts", "build_plugin.py")
    if not os.path.isfile(builder):
        builder = os.path.join(os.getcwd(), "scripts", "build_plugin.py")
    write(os.path.join(dest, "scripts", "run_evals.py"), "")
    shutil.copyfile(builder, os.path.join(dest, "scripts", "build_plugin.py"))
    p = PREFIX
    write(os.path.join(dest, ".claude/skills/potato/SKILL.md"), f"---\nname: potato\n---\nRun /{p}plan.\n")
    write(os.path.join(dest, f".claude/skills/{p}spec/SKILL.md"), f"---\nname: {p}spec\n---\nSpec.\n")
    write(os.path.join(dest, f".claude/skills/{p}plan/SKILL.md"),
          f"---\nname: {p}plan\n---\n1. Run python3 ../{p}spec/scripts/spectool.py.\n2. Next: /{p}spec\n")
    bp = load_builder(dest)
    write(os.path.join(dest, ".claude/workflows", bp.WORKFLOW), "\n".join(old for old, _ in bp.WORKFLOW_EDITS) + "\n")
    write(os.path.join(dest, "packaging/plugin.json"), "{}\n")
    write(os.path.join(dest, "packaging/hooks.json"), "{}\n")
    build(dest)
    work = None
    try:
        made = quiet(cmd_scratch, dest)
        work, repo = os.path.dirname(made["dir"]), made["dir"]
        plan = os.path.join(repo, "plugin/skills/plan/SKILL.md")
        with open(plan, encoding="utf-8") as f:
            text = f.read()
        write(plan, text.replace("2. Next: /potato:spec\n",
                                 "2. Check with /potato:spec and ../spec/scripts.\n3. Next: /potato:spec\n"))
        quiet(cmd_keep, repo, write_report(work))
        code = quiet(cmd_apply, repo, dest)
        with open(os.path.join(dest, f".claude/skills/{p}plan/SKILL.md"), encoding="utf-8") as f:
            src = f.read()
        want = (f"---\nname: {p}plan\n---\n1. Run python3 ../{p}spec/scripts/spectool.py.\n"
                f"2. Check with /{p}spec and ../{p}spec/scripts.\n3. Next: /{p}spec\n")
        return code == 0 and src == want
    finally:
        if work:
            shutil.rmtree(work, ignore_errors=True)


def write_report(folder: str) -> str:
    path = os.path.join(folder, "selftest-report.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(report({"plan-1": 1.0}, {"plan-1": 1}), f)
    return path


def report(cases: dict, tokens: dict, partial: bool = False) -> dict:
    return {"skills": {"cases": cases, "tokens": tokens, "partial": partial}}


def selftest() -> int:
    checks = []
    base = report({"plan-1": 0.5, "router-fix": 1.0}, {"plan-1": 1000, "router-fix": 500})
    checks.append(("higher score, higher tokens: DROP (SC2)",
                   compare(base, report({"plan-1": 1.0}, {"plan-1": 1001})).startswith("DROP tokens")))
    checks.append(("higher score, equal tokens: KEEP",
                   compare(base, report({"plan-1": 1.0}, {"plan-1": 1000})).startswith("KEEP")))
    checks.append(("higher score, fewer tokens: KEEP",
                   compare(base, report({"plan-1": 0.67}, {"plan-1": 900})).startswith("KEEP")))
    checks.append(("equal score, fewer tokens: DROP",
                   compare(base, report({"plan-1": 0.5}, {"plan-1": 10})).startswith("DROP score")))
    perfect = report({"plan-1": 1.0}, {"plan-1": 1000})
    checks.append(("all pass, same score, fewer tokens: KEEP",
                   compare(perfect, report({"plan-1": 1.0}, {"plan-1": 900})).startswith("KEEP")))
    checks.append(("all pass, same score, equal tokens: DROP",
                   compare(perfect, report({"plan-1": 1.0}, {"plan-1": 1000})).startswith("DROP")))
    checks.append(("all pass, lower score, fewer tokens: DROP",
                   compare(perfect, report({"plan-1": 0.67}, {"plan-1": 10})).startswith("DROP")))
    checks.append(("partial rerun: DROP",
                   compare(base, report({"plan-1": 1.0}, {"plan-1": 10}, True)).startswith("DROP partial")))
    checks.append(("no shared case: DROP",
                   compare(base, report({"spec-1": 1.0}, {"spec-1": 10})).startswith("DROP")))
    with tempfile.TemporaryDirectory() as tmp:
        def pick_of(r):
            path = os.path.join(tmp, "r.json")
            with open(path, "w", encoding="utf-8") as f:
                json.dump(r, f)
            return cmd_pick(path)
        p = pick_of(report({"plan-1": 0.67, "spec-2": 0.67, "router-fix": 1.0},
                           {"plan-1": 10, "spec-2": 20, "router-fix": 99}))
        checks.append(("pick: failed before costly, ties by tokens",
                       (p["case"], p["reason"], p["skill"]) == ("spec-2", "failed", "plugin/skills/spec/SKILL.md")))
        p = pick_of(report({"plan-1": 1.0, "router-fix": 1.0}, {"plan-1": 10, "router-fix": 99}))
        checks.append(("pick: costliest when all pass",
                       (p["case"], p["reason"], p["skill"]) == ("router-fix", "costly", "plugin/skills/potato/SKILL.md")))
        repo = os.path.join(tmp, "repo")
        first = ("plugin/skills/plan/SKILL.md", "plugin/skills/plan/scripts/t.py",
                 "plugin/evals/plan-1/case.yaml", ".claude/skills/" + "potato" + "-plan/SKILL.md")
        for rel in first:
            write(os.path.join(repo, rel), "base\n")
        git(repo, "init", "-q")
        git(repo, "add", "-A")
        git(repo, "commit", "-qm", "base")
        git(repo, "tag", "base")
        for rel in first + ("plugin/evals/_shared/new.py",):
            write(os.path.join(repo, rel), "edited\n")
        code = quiet(cmd_guard, repo)
        left = [p for _, p in changed(repo)]
        checks.append(("guard: refuses evals, .py and .claude/, keeps the plugin SKILL.md (R13)",
                       code == 1 and left == ["plugin/skills/plan/SKILL.md"]))
        git(repo, "add", "-A")
        git(repo, "commit", "-qm", "kept edit")
        checks.append(("kept files: only the plugin SKILL.md",
                       kept_files(repo) == [("M", "plugin/skills/plan/SKILL.md")]))
        checks.append(("apply: maps a plugin edit back to .claude/", apply_check(os.path.join(tmp, "dest"))))
    ok = sum(1 for _, good in checks if good)
    for name, good in checks:
        print(f"{'ok  ' if good else 'FAIL'} {name}")
    print(f"{ok} of {len(checks)} checks correct")
    return 0 if ok == len(checks) else 1


def main(argv: list) -> int:
    arity = {"scratch": 0, "pick": 1, "guard": 1, "compare": 2, "keep": 2, "drop": 1,
             "diff": 1, "spent": 1, "apply": 1, "selftest": 0}
    if not argv or argv[0] not in arity or len(argv) != arity[argv[0]] + 1:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    cmd, args = argv[0], argv[1:]
    if cmd == "scratch":
        print(json.dumps(cmd_scratch(os.getcwd())))
    elif cmd == "pick":
        print(json.dumps(cmd_pick(args[0])))
    elif cmd == "guard":
        return cmd_guard(args[0])
    elif cmd == "compare":
        print(compare(load(args[0]), load(args[1])))
    elif cmd == "keep":
        cmd_keep(args[0], args[1])
    elif cmd == "drop":
        cmd_drop(args[0])
    elif cmd == "diff":
        print(git(args[0], "diff", "base", "HEAD"), end="")
    elif cmd == "spent":
        print(cmd_spent(args[0]))
    elif cmd == "apply":
        return cmd_apply(args[0], os.getcwd())
    elif cmd == "selftest":
        return selftest()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
