#!/usr/bin/env python3
"""potato-tidy helper: find drift a script can find exactly, and open fix folders (stdlib only).

Usage:
  tidytool.py scan [--root DIR]
      print JSON {"findings", "docs", "rules", "open_fixes"}:
        findings    open low review findings: rows with severity low in a '## Review' with
                    'Verdict: Pass', not marked fixed, not accepted under Review and not named
                    as 'specs/NNN-slug F#' by any fix folder
                    [{kind: "finding", where: "specs/NNN-slug F#", file, detail}]
        docs        tracked Markdown outside specs/ and .claude/ (but .claude/CLAUDE.md) that names a
                    missing file, folder, script or skill command [{kind: "doc", where: "README.md:12", detail}]
        rules       {".claude/rules/x.md": {"paths": [globs], "files": [tracked files that match]}}
                    without generated and vendored files (node_modules, bin, obj, dist, lock files)
        open_fixes  [{folder, status}] for every fix folder that is not Done
  tidytool.py open PROBLEMS.json --level N [--dry-run] [--root DIR]
      PROBLEMS.json is a list of {kind, title, where, current, expected, detail}, kind one of
      finding, doc, rule, dead. Drops problems an open fix folder already names (any fix folder
      for kind finding) and duplicates, sorts by kind (finding, doc, rule, dead), keeps the first 5
      and writes one specs/NNN-fix-slug/fix.md per problem (Status: Draft). With --dry-run it
      writes nothing. Prints JSON {"opened", "would_open", "rest", "skipped"}.
"""
import contextlib
import datetime
import fnmatch
import io
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "potato-spec", "scripts"))
import spectool  # noqa: E402  (shared parsing, see potato-spec)

MAX_OPEN = 5
KIND_ORDER = ["finding", "doc", "rule", "dead"]
SKIP_DIRS = {"node_modules", "bin", "obj", "dist", ".git"}
LOCK_FILES = {"package-lock.json", "pnpm-lock.yaml", "yarn.lock", "Cargo.lock", "poetry.lock"}
FILE_EXTS = {"md", "py", "js", "mjs", "cjs", "ts", "tsx", "jsx", "json", "yml", "yaml", "toml", "sh",
             "bash", "fish", "ps1", "html", "htm", "css", "scss", "txt", "cs", "csproj", "sln", "rs",
             "go", "java", "rb", "php", "sql", "cfg", "ini", "xml", "razor", "props", "lock"}
RUNNERS = {"python3", "python", "node", "bash", "sh"}
CODE_SPAN_RE = re.compile(r"`([^`\n]+)`")
PATH_CHARS_RE = re.compile(r"^[\w./-]+$")
LINE_SUFFIX_RE = re.compile(r":\d+(-\d+)?$")
SLASH_CMD_RE = re.compile(r"(?<![\w/.~-])/([a-z][a-z0-9-]*[a-z0-9])(?![\w/.-])")
RUNTIME_PREFIXES = ("specs/",)  # files the potato flow writes later, like specs/settings.md
DOC_SKIP_PREFIXES = ("specs/", ".claude/")  # plans and skills name files of the project they will run in
NOT_PATH_MARKS = ("<", "*", "NNN", "://", " ", "$", "~")
FRONT_PATH_RE = re.compile(r"^\s*-\s*[\"']?([^\"'\n]+?)[\"']?\s*$")
TEMPLATE = """# Fix: {title}

Status: Draft · Created: {today}

## Current behaviour

{current}

## Expected behaviour

{expected}

## Cause

`{where}`: {detail}

## Test

To be written by /potato-fix.

## Change

- `<path>`: <change>

## Evidence

- `<command>` → <result>

## Decisions

{decisions}
"""


def read(path: str) -> str:
    with open(path, encoding="utf-8") as f:
        return f.read()


def tracked_files(root: str) -> list[str]:
    """Repo-relative paths from git ls-files, else a walk of root."""
    try:
        out = subprocess.run(["git", "-C", root, "ls-files"], capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        out = None
    if out is not None and out.returncode == 0 and out.stdout.strip():
        return out.stdout.splitlines()
    files = []
    for base, dirs, names in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        files.extend(os.path.relpath(os.path.join(base, n), root) for n in names)
    return sorted(f.replace(os.sep, "/") for f in files)


def skipped(path: str) -> bool:
    parts = path.split("/")
    name = parts[-1]
    return bool(SKIP_DIRS.intersection(parts[:-1])) or name in LOCK_FILES or name.endswith(".lock")


def fix_folders(root: str) -> list[tuple[str, str, str]]:
    """(folder, status, fix.md text) for every fix folder."""
    result = []
    for d in spectool.folders(root):
        path = os.path.join(root, "specs", d, "fix.md")
        if os.path.isfile(path):
            text = read(path)
            m = spectool.STATUS_RE.search(text)
            result.append((f"specs/{d}", m.group(1) if m else "?", text))
    return result


def names(text: str, where: str) -> bool:
    """True when text holds where as a whole token ('a.py:1' does not match 'a.py:12', 'F1' not 'F10')."""
    return re.search(rf"(?<![\w/.-]){re.escape(where)}(?![\w-])", text) is not None


def cells(row: str) -> list[str]:
    return [c.strip() for c in row.strip().strip("|").split("|")]


def accepted_ids(review: str) -> set[str]:
    """Finding ids named on a non-table line under Review that mentions accepting."""
    ids = set()
    for line in review.splitlines():
        if not line.startswith("|") and "accept" in line.lower():
            ids.update(re.findall(r"\bF\d+\b", line))
    return ids


def open_findings(root: str, fixes: list[tuple[str, str, str]]) -> list[dict]:
    fix_text = "\n".join(text for _, _, text in fixes)
    found = []
    for d in spectool.folders(root):
        base = os.path.join(root, "specs", d)
        path = os.path.join(base, "fix.md" if os.path.isfile(os.path.join(base, "fix.md")) else "plan.md")
        if not os.path.isfile(path):
            continue
        review = spectool.section(read(path), "Review")
        m = spectool.VERDICT_RE.search(review)
        if not m or m.group(1) != "Pass":
            continue
        accepted = accepted_ids(review)
        for row in spectool.review_findings(read(path)):
            c = cells(row)
            if len(c) < 5 or c[1].lower() != "low" or "fixed" in row.lower() or c[0] in accepted:
                continue
            where = f"specs/{d} {c[0]}"
            if names(fix_text, where):
                continue
            found.append({"kind": "finding", "where": where, "file": c[2].strip("`"), "detail": c[4]})
    return found


def path_candidates(line: str, in_fence: bool) -> list[str]:
    """Tokens in a Markdown line that should name a project file or folder."""
    spans = [line] if in_fence else CODE_SPAN_RE.findall(line)
    tokens = []
    for span in spans:
        words = span.split()
        for i, word in enumerate(words[:-1]):
            if word in RUNNERS and not words[i + 1].startswith("-"):
                tokens.append(words[i + 1])
        if not in_fence and looks_like_path(span):
            tokens.append(span)
    return [t for t in tokens if PATH_CHARS_RE.match(LINE_SUFFIX_RE.sub("", t)) and not t.startswith("/")]


def looks_like_path(span: str) -> bool:
    if any(mark in span for mark in NOT_PATH_MARKS) or span.startswith("/"):
        return False
    bare = LINE_SUFFIX_RE.sub("", span)
    if not PATH_CHARS_RE.match(bare) or bare.startswith(RUNTIME_PREFIXES):
        return False
    if "/" not in bare and bare.startswith("."):
        return False  # an extension such as `.razor`, not a file
    ext = bare.rsplit(".", 1)[-1] if "." in os.path.basename(bare) else ""
    return "/" in bare or ext in FILE_EXTS


def path_suffixes(files: list[str]) -> set[str]:
    """Every trailing part of every tracked file and folder path ('a/b/c.py' gives 'c.py', 'b/c.py', 'b', ...)."""
    suffixes = set()
    for f in files:
        parts = f.split("/")
        for end in range(1, len(parts) + 1):
            for start in range(end):
                suffixes.add("/".join(parts[start:end]))
    return suffixes


def path_exists(token: str, root: str, doc_dir: str, suffixes: set[str]) -> bool:
    """True when the token names a project path from the root, the doc's folder, or the end of a tracked path."""
    rel = LINE_SUFFIX_RE.sub("", token).rstrip("/")
    if rel.startswith("./"):
        rel = rel[2:]
    if os.path.exists(os.path.join(root, rel)) or os.path.exists(os.path.join(root, doc_dir, rel)):
        return True
    return rel in suffixes


def skill_names(root: str) -> tuple[set[str], set[str]]:
    """Skill and workflow command names, and the skill name prefixes."""
    names = set()
    for sub, suffix in ((".claude/skills", ""), (".claude/workflows", ".js")):
        base = os.path.join(root, sub)
        if os.path.isdir(base):
            names.update(n[:-len(suffix)] if suffix else n for n in os.listdir(base) if n.endswith(suffix))
    skills = os.path.join(root, ".claude/skills")
    prefixes = {n.split("-")[0] for n in os.listdir(skills)} if os.path.isdir(skills) else set()
    return names, prefixes


def stale_docs(root: str, files: list[str]) -> list[dict]:
    suffixes = path_suffixes(files)
    commands, prefixes = skill_names(root)
    docs = [f for f in files if f.endswith(".md") and not skipped(f)
            and not f.startswith(DOC_SKIP_PREFIXES) or f == ".claude/CLAUDE.md"]
    found = []
    for doc in docs:
        path = os.path.join(root, doc)
        if not os.path.isfile(path):
            continue
        in_fence = False
        for n, line in enumerate(read(path).splitlines(), 1):
            if line.lstrip().startswith("```"):
                in_fence = not in_fence
                continue
            missing = [t for t in path_candidates(line, in_fence)
                       if not path_exists(t, root, os.path.dirname(doc), suffixes)]
            missing += [f"/{c}" for c in SLASH_CMD_RE.findall(line)
                        if c.split("-")[0] in prefixes and c not in commands]
            for token in dict.fromkeys(missing):
                found.append({"kind": "doc", "where": f"{doc}:{n}", "detail": f"names `{token}` which does not exist"})
    return found


def brace_expand(pattern: str) -> list[str]:
    m = re.search(r"\{([^{}]*)\}", pattern)
    if not m:
        return [pattern]
    head, tail = pattern[:m.start()], pattern[m.end():]
    return [p for alt in m.group(1).split(",") for p in brace_expand(head + alt + tail)]


def match_parts(parts: list[str], pats: list[str]) -> bool:
    if not pats:
        return not parts
    if pats[0] == "**":
        return any(match_parts(parts[i:], pats[1:]) for i in range(len(parts) + 1))
    return bool(parts) and fnmatch.fnmatchcase(parts[0], pats[0]) and match_parts(parts[1:], pats[1:])


def glob_match(path: str, pattern: str) -> bool:
    return any(match_parts(path.split("/"), p.split("/")) for p in brace_expand(pattern))


def rule_paths(text: str) -> list[str]:
    m = re.match(r"^---\n(.*?)\n---", text, re.S)
    if not m:
        return []
    paths, inside = [], False
    for line in m.group(1).splitlines():
        if re.match(r"^paths:\s*$", line):
            inside = True
        elif inside and FRONT_PATH_RE.match(line):
            paths.append(FRONT_PATH_RE.match(line).group(1))
        elif inside and not line.startswith(" "):
            inside = False
    return paths


def rule_files(root: str, files: list[str]) -> dict:
    base = os.path.join(root, ".claude", "rules")
    if not os.path.isdir(base):
        return {}
    candidates = [f for f in files if not skipped(f)]
    result = {}
    for name in sorted(os.listdir(base)):
        if not name.endswith(".md"):
            continue
        globs = rule_paths(read(os.path.join(base, name)))
        matched = [f for f in candidates if any(glob_match(f, g) for g in globs)]
        result[f".claude/rules/{name}"] = {"paths": globs, "files": matched}
    return result


def scan(root: str) -> dict:
    files = tracked_files(root)
    fixes = fix_folders(root)
    return {
        "findings": open_findings(root, fixes),
        "docs": stale_docs(root, files),
        "rules": rule_files(root, files),
        "open_fixes": [{"folder": f, "status": s} for f, s, _ in fixes if s != "Done"],
    }


def covering_folder(problem: dict, fixes: list[tuple[str, str, str]]) -> str | None:
    for folder, status, text in fixes:
        if (status != "Done" or problem["kind"] == "finding") and names(text, problem["where"]):
            return folder
    return None


def select(problems: list[dict], fixes: list[tuple[str, str, str]]) -> tuple[list[dict], list[dict]]:
    """(problems to open, sorted by kind and deduplicated; skipped ones with their folder)."""
    keep, skip, seen = [], [], set()
    for p in problems:
        key = (p["kind"], p["where"], p.get("detail", ""))
        if key in seen:
            continue
        seen.add(key)
        folder = covering_folder(p, fixes)
        if folder:
            skip.append({"where": p["where"], "folder": folder})
        else:
            keep.append(p)
    keep.sort(key=lambda p: KIND_ORDER.index(p["kind"]))
    return keep, skip


def write_fix(problem: dict, root: str, level: int) -> str:
    title = problem.get("title") or f"{problem['kind']} at {problem['where']}"
    with contextlib.redirect_stdout(io.StringIO()) as out:
        spectool.new(title, root, fix=True)
    folder = out.getvalue().strip()
    decisions = [f"- Source: potato-tidy ({problem['kind']}) · Where: {problem['where']}"]
    if level >= 3:
        decisions.append(f"- Opened by tidy, decided by agent at level {level} (no user asked at this level).")
    with open(os.path.join(folder, "fix.md"), "w", encoding="utf-8") as f:
        f.write(TEMPLATE.format(title=title, today=datetime.date.today().isoformat(),
                                current=problem.get("current") or problem.get("detail", ""),
                                expected=problem.get("expected", ""), where=problem["where"],
                                detail=problem.get("detail", ""), decisions="\n".join(decisions)))
    return os.path.relpath(folder, root).replace(os.sep, "/")


def validate(problems: object) -> list[dict]:
    if not isinstance(problems, list):
        raise ValueError("PROBLEMS.json must hold a list")
    for p in problems:
        if not isinstance(p, dict) or p.get("kind") not in KIND_ORDER or not p.get("where"):
            raise ValueError(f"each problem needs kind ({', '.join(KIND_ORDER)}) and where: {p}")
    return problems


def open_problems(problems_path: str, root: str, level: int, dry_run: bool) -> dict:
    problems = validate(json.loads(read(problems_path)))
    keep, skip = select(problems, fix_folders(root))
    chosen, rest = keep[:MAX_OPEN], keep[MAX_OPEN:]
    if dry_run:
        return {"opened": [], "would_open": chosen, "rest": rest, "skipped": skip}
    opened = [write_fix(p, root, level) for p in chosen]
    return {"opened": opened, "would_open": [], "rest": rest, "skipped": skip}


def main() -> int:
    root = spectool.arg("--root", ".")
    level = spectool.arg("--level", None)
    dry_run = "--dry-run" in sys.argv
    if dry_run:
        sys.argv.remove("--dry-run")
    args = sys.argv[1:]
    if args == ["scan"]:
        print(json.dumps(scan(root), indent=1))
        return 0
    if len(args) == 2 and args[0] == "open" and level in ("1", "2", "3", "4"):
        try:
            print(json.dumps(open_problems(args[1], root, int(level), dry_run), indent=1))
        except (OSError, ValueError) as err:
            print(f"tidytool open: {err}")
            return 2
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
