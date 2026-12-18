#!/usr/bin/env python3
"""potato:spec helper.

Usage (stdlib only):
  spectool.py new "TITLE" [--fix] [--root DIR]  create specs/NNN-slug/ (or NNN-fix-slug/) with the next free
                                                number, print its path
  spectool.py find [QUERY] [--root DIR]         list folders (filtered by QUERY) with spec/plan/review/fix status
  spectool.py check SPEC.md              list what is still missing; exit 0 when the spec is complete
  spectool.py state FOLDER [--reviews N] [--rounds N]
                                         print the folder's status and the next potato:flow step as JSON
                                         (action "run" with step implement/review, or "stop" with message
                                         and next); --reviews = review runs so far (0), --rounds = limit (2);
                                         exit 2 when FOLDER has no spec.md, plan.md or fix.md
  spectool.py level [N] [--root DIR]     print the project autonomy level (1-4, default 2) and its gates;
                                         with N, store it in specs/settings.md first; exit 2 when N is not 1-4
  spectool.py next [FOLDER|NNN] [--level N] [--root DIR]
                                         print the command for the folder's next step (or "done"); with no
                                         folder, one line per unfinished folder ("specs/NNN-slug  status  next")
                                         or "nothing open"; with an approved specs/roadmap.md and no approved
                                         specs/architecture.md, first "specs/architecture.md
                                         architecture:<status>  /potato:architect"; --level overrides the
                                         stored level for this run;
                                         exit 2 when the folder does not exist; a folder with only brief.md
                                         and/or research.md goes to the spec step
  spectool.py build [--reviews-json J] [--rounds N] [--level N] [--root DIR]
                                         print the next build mode step over specs/roadmap.md as JSON: action
                                         "run" (folder, step = spec/plan/implement/review/evaluate/ship) or
                                         "stop" (message, next, findings), plus level, hash, done, left,
                                         agent_decisions, branch (build/<slug of the roadmap title>) and
                                         evaluated (feature folders whose plan.md has Result: Pass) and
                                         unevaluated (Done features without a passing evaluation that a
                                         commit on this branch, not on the default branch, names with
                                         `Refs: specs/NNN-slug`);
                                         stops first when `brief --check` finds problems; the walking
                                         skeleton (feature 1 titled "Walking skeleton ...") is evaluated
                                         before it ships; J = {"specs/NNN-slug": {"review": N, "evaluate": N}}
                                         (a number counts reviews), runs so far per feature; --rounds = limit (2)
  spectool.py brief [--check] [--root DIR]
                                         list roadmap features whose spec is not Approved or Done and whose
                                         brief.md is missing, has fewer than 3 answer lines (`- question: answer`)
                                         or an open answer (empty, TBD, unknown, ?, [NEEDS CLARIFICATION]);
                                         JSON {problems: [...]}; with --check print the problems or OK and
                                         exit 1 or 0
  spectool.py roadmap [--check] [--root DIR]
                                         print specs/roadmap.md as JSON {status, product, features: [{n, title,
                                         folder, needs, state}]}; state = backlog (no approved spec), plan,
                                         implement, review, ship or done; with --check, list format problems
                                         instead and exit 0 when there are none, 1 when there are some

check rules:
  - no [NEEDS CLARIFICATION: ...] markers and no <placeholders> left (HTML comments and code are ignored)
  - a "Status:" line and every required section present and non-empty ("None." counts as content)
  - "Open questions" holds nothing but "None."
  - every user story (### USn ... (Pn)) has at least one Given/When/Then line
  - every requirement is "- **Rn**: <EARS>" with a unique id, EARS = THE/WHEN/WHILE/IF/WHERE ... SHALL ...
"""
import collections.abc
import hashlib
import json
import os
import re
import subprocess
import sys
import unicodedata

SECTIONS = ["Why", "User stories", "Requirements", "Edge cases", "Success criteria",
            "Constraints", "Out of scope", "Decisions", "Open questions"]
FOLDER_RE = re.compile(r"^(\d{3})-[a-z0-9-]+$")
MARKER_RE = re.compile(r"\[NEEDS CLARIFICATION[^\]]*\]?", re.I)
PLACEHOLDER_RE = re.compile(r"<(?!https?:|/|!--)[^<>\n]{1,80}>")
REQ_RE = re.compile(r"^\s*[-*]\s+\*\*(R\d+)\*\*:\s*(.+)$")
EARS_RE = re.compile(r"^(THE|WHEN|WHILE|IF|WHERE)\b.*\bSHALL\b")
STORY_RE = re.compile(r"^###\s+US\d+\b.*\(P\d\)")
GWT_RE = re.compile(r"\bgiven\b.*\bwhen\b.*\bthen\b", re.I)
STATUS_RE = re.compile(r"^Status:\s*(\w+)", re.M)
VERDICT_RE = re.compile(r"\bVerdict:\s*(\w+)")
RESULT_RE = re.compile(r"\bResult:\s*(\w+)")
AGENT_RE = re.compile(r"decided by (the )?agent", re.I)
OPEN_STEP_RE = re.compile(r"^\s*-\s*\[ \]\s*\*\*S\d+", re.M)
EVAL_DONE_RE = re.compile(r"^\s*-\s*\[x\]\s*\*\*S\d+\*\*\s*\(eval E\d+\)", re.M | re.I)
LEVEL_RE = re.compile(r"^Level:\s*(\S+)", re.M)
ANSWER_RE = re.compile(r"^\s*[-*]\s+(.+?):(?:\s+(.*))?$")
OPEN_ANSWER_RE = re.compile(r"^(tbd|unknown|\?+)?\.?$|\[NEEDS CLARIFICATION", re.I)
MIN_ANSWERS = 3
REFS_RE = re.compile(r"^Refs:\s*(specs/[\w.-]+)", re.M)
SKELETON_RE = re.compile(r"^walking skeleton\b", re.I)
DEFAULT_LEVEL = 2
LEVELS = {1: "Guided", 2: "Balanced", 3: "Auto", 4: "Full"}
GATES = [  # gate, then its value at levels 1, 2, 3, 4
    ("Interview for spec or idea", "yes, plus questions at plan", "yes", "yes, all up front", "yes, all up front"),
    ("Approve roadmap", "user", "user", "user", "agent"),
    ("Approve spec and plan", "user", "user", "agent", "agent"),
    ("Implement and review", "step by step, user starts each", "potato:flow loop", "automatic", "automatic"),
    ("Review findings", "user decides", "user decides", "agent fixes, up to the round limit",
     "agent fixes, up to the round limit"),
    ("Git", "user confirms each step", "user confirms each step", "commit per feature on build/<slug>, no push",
     "commit per feature on build/<slug>, no push"),
]


def arg(flag: str, default: str | None) -> str | None:
    if flag in sys.argv:
        i = sys.argv.index(flag)
        value = sys.argv[i + 1]
        del sys.argv[i:i + 2]
        return value
    return default


def slugify(title: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return slug[:40].rstrip("-") or "feature"


def folders(root: str) -> list[str]:
    base = os.path.join(root, "specs")
    if not os.path.isdir(base):
        return []
    return sorted(d for d in os.listdir(base) if FOLDER_RE.match(d) and os.path.isdir(os.path.join(base, d)))


def new(title: str, root: str, fix: bool = False) -> None:
    existing = folders(root)
    num = max((int(d[:3]) for d in existing), default=0) + 1
    path = os.path.normpath(os.path.join(root, "specs", f"{num:03d}-{'fix-' if fix else ''}{slugify(title)}"))
    os.makedirs(path)
    print(path)


def status(path: str, regex: re.Pattern = STATUS_RE) -> str:
    if not os.path.isfile(path):
        return "-"
    with open(path, encoding="utf-8") as f:
        m = regex.search(f.read())
    return m.group(1) if m else "?"


def section(text: str, name: str) -> str:
    """Body of '## name' without HTML comments, stripped; "" when missing."""
    m = re.search(rf"^##\s+{re.escape(name)}\s*$(.*?)(?=^##\s|\Z)", text, re.M | re.S)
    return re.sub(r"<!--.*?-->", "", m.group(1), flags=re.S).strip() if m else ""


def verdict(path: str) -> str:
    """Review verdict from the '## Review' section: Pass, Changes, '?' (no verdict) or '-' (no file)."""
    if not os.path.isfile(path):
        return "-"
    with open(path, encoding="utf-8") as f:
        m = VERDICT_RE.search(section(f.read(), "Review"))
    return m.group(1) if m else "?"


def review_findings(text: str) -> list[str]:
    """Finding rows ('| F...') of the '## Review' section."""
    return [line for line in section(text, "Review").splitlines() if line.startswith("| F")]


def section_after(text: str, later: str, earlier: str) -> bool:
    """True when '## later' comes after '## earlier' in text (both present)."""
    positions = [re.search(rf"^##\s+{re.escape(name)}\s*$", text, re.M) for name in (later, earlier)]
    return all(positions) and positions[0].start() > positions[1].start()


def evaluation(path: str) -> str:
    """Result from the '## Evaluation' section: Pass, Fail, '?' (no result) or '-' (no section or file)."""
    if not os.path.isfile(path):
        return "-"
    with open(path, encoding="utf-8") as f:
        body = section(f.read(), "Evaluation")
    if not body:
        return "-"
    m = RESULT_RE.search(body)
    return m.group(1) if m else "?"


def state(folder: str, reviews: int = 0, rounds: int = 2) -> dict:
    """Status of a feature or fix folder plus the next potato:flow step."""
    fix_path = os.path.join(folder, "fix.md")
    kind = "fix" if os.path.isfile(fix_path) else "feature"
    path = fix_path if kind == "fix" else os.path.join(folder, "plan.md")
    text = ""
    if os.path.isfile(path):
        with open(path, encoding="utf-8") as f:
            text = f.read()
    findings = review_findings(text)
    st = {"kind": kind, "spec": status(os.path.join(folder, "spec.md")), "plan": status(os.path.join(folder, "plan.md")),
          "fix": status(fix_path), "open": None, "outcome": None, "evidence": None, "verdict": verdict(path),
          "evaluation": evaluation(path), "reopened": False,
          "findings": [], "hash": hashlib.sha256(text.encode()).hexdigest(),
          "action": "stop", "step": "", "message": "", "next": ""}
    ship = ("Review passed.", f"Next: /potato {folder}")

    def stop(message, next_line, rows=False):
        st.update(message=message, next=next_line, findings=findings if rows else [])
        return st

    def run(step):
        st.update(action="run", step=step)
        return st

    if kind == "fix":
        evidence = section(text, "Evidence")
        st["evidence"] = bool(evidence) and not PLACEHOLDER_RE.search(evidence)
        if st["fix"] == "Done":
            return stop("Already shipped.", "Next: nothing to do, the fix is Done.")
        if not st["evidence"]:
            return stop("The fix has no evidence yet.", f"Next: run /potato {folder} first")
        if st["verdict"] == "Pass":
            return stop(*ship)
        if st["verdict"] == "Changes" and reviews >= 1:
            return stop("The review found problems in the fix.", f"Next: /potato {folder}", rows=True)
        return run("review")
    outcome = section(text, "Outcome")
    st["open"] = len(OPEN_STEP_RE.findall(section(text, "Steps")))
    st["outcome"] = bool(outcome) and outcome != "Not started."
    if st["spec"] == "Done":
        return stop("Already shipped.", "Next: nothing to do, the spec is Done.")
    if st["spec"] != "Approved":
        return stop("Spec not approved.", f"Next: run /potato {folder} first")
    if st["plan"] != "Approved":
        return stop("Plan not approved.", f"Next: run /potato {folder} first")
    st["reopened"] = bool(st["open"]) or eval_fixes_unreviewed(text, st["evaluation"])
    if st["verdict"] == "Pass" and not st["reopened"]:
        if st["evaluation"] == "Fail":
            return stop("Review passed, but the last evaluation failed.", f"Next: /potato:evaluate {folder}")
        return stop(*ship)
    if st["verdict"] == "Changes" and reviews >= rounds:
        return stop(f"Round limit ({rounds}) reached without a pass.",
                    f"Next: /potato {folder} for more rounds, or /potato:review {folder} to decide on the findings",
                    rows=True)
    if st["open"] or not st["outcome"]:
        return run("implement")
    return run("review")


def settings_path(root: str) -> str:
    return os.path.join(root, "specs", "settings.md")


def read_level(root: str) -> int:
    """Project level from specs/settings.md; 2 when missing, 2 plus a warning when bad."""
    path = settings_path(root)
    try:
        with open(path, encoding="utf-8") as f:
            m = LEVEL_RE.search(f.read())
    except FileNotFoundError:
        return DEFAULT_LEVEL
    except OSError as e:
        print(f"warning: cannot read {path} ({e}), using level {DEFAULT_LEVEL}", file=sys.stderr)
        return DEFAULT_LEVEL
    value = m.group(1) if m else ""
    if value.isdigit() and int(value) in LEVELS:
        return int(value)
    print(f"warning: {path} has no valid 'Level: 1-4' line, using level {DEFAULT_LEVEL}", file=sys.stderr)
    return DEFAULT_LEVEL


def write_level(root: str, n: int) -> None:
    path = settings_path(root)
    text = ""
    if os.path.isfile(path):
        with open(path, encoding="utf-8") as f:
            text = f.read()
    if LEVEL_RE.search(text):
        text = LEVEL_RE.sub(f"Level: {n}", text, count=1)
    else:
        text = (text.rstrip() + "\n\n" if text.strip() else "# potato settings\n\n") + f"Level: {n}\n"
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def show_level(n: int) -> None:
    print(f"Level: {n} ({LEVELS[n]})")
    for gate, *values in GATES:
        print(f"- {gate}: {values[n - 1]}")


def next_step(folder: str, level: int) -> str:
    """Command for the folder's next step, or 'done'."""
    st = state(folder)
    flow = level >= 2
    if st["kind"] == "fix":
        if st["fix"] == "Done":
            return "done"
        if not st["evidence"] or st["verdict"] == "Changes":
            return f"/potato:fix {folder}"
        return f"/potato:ship {folder}" if st["verdict"] == "Pass" else f"/potato:review {folder}"
    if st["spec"] == "Done":
        return "done"
    if st["spec"] != "Approved":
        return f"/potato:spec {folder}"
    if st["plan"] != "Approved":
        return f"/potato:plan {folder}"
    if st["verdict"] == "Pass" and not st["reopened"]:
        return f"/potato:evaluate {folder}" if st["evaluation"] == "Fail" else f"/potato:ship {folder}"
    step = "implement" if st["verdict"] == "Changes" or st["open"] or not st["outcome"] else "review"
    return f"/potato:flow {folder}" if flow else f"/potato:{step} {folder}"


def folder_status(p: str) -> str:
    if os.path.isfile(os.path.join(p, "fix.md")):
        return f"fix:{status(os.path.join(p, 'fix.md'))}"
    plan = os.path.join(p, "plan.md")
    return f"spec:{status(os.path.join(p, 'spec.md'))}  plan:{status(plan)}  review:{verdict(plan)}"


def resolve(target: str, root: str) -> str | None:
    """Folder path for a path or a number (4, 004); None when it does not exist."""
    if re.fullmatch(r"\d{1,3}", target):
        hits = [d for d in folders(root) if d[:3] == f"{int(target):03d}"]
        return os.path.normpath(os.path.join(root, "specs", hits[0])) if hits else None
    path = os.path.normpath(target)
    return path if os.path.isdir(path) else None


def next_cmd(target: str, root: str, level: int) -> int:
    if target:
        folder = resolve(target, root)
        if not folder:
            print(f"No folder {target}. Existing folders:")
            for d in folders(root):
                print(f"  {os.path.normpath(os.path.join(root, 'specs', d))}")
            return 2
        print(next_step(folder, level))
        return 0
    open_ = 0
    arch = os.path.normpath(os.path.join(root, "specs", "architecture.md"))
    if status(os.path.join(root, "specs", "roadmap.md")) == "Approved" and status(arch) != "Approved":
        open_ += 1
        print(f"{arch}  architecture:{status(arch)}  /potato:architect")
    for d in folders(root):
        p = os.path.normpath(os.path.join(root, "specs", d))
        cmd = next_step(p, level)
        if cmd != "done":
            open_ += 1
            print(f"{p}  {folder_status(p)}  {cmd}")
    if not open_:
        print("nothing open")
    return 0


ROW_RE = re.compile(r"^\|(.*)\|\s*$")


def roadmap_state(folder: str) -> str:
    """Where a roadmap feature stands: backlog, plan, implement, review, ship or done."""
    if not os.path.isdir(folder):
        return "backlog"
    st = state(folder)
    if st["spec"] == "Done":
        return "done"
    if st["spec"] != "Approved":
        return "backlog"
    if st["plan"] != "Approved":
        return "plan"
    if st["verdict"] == "Pass" and not st["reopened"]:
        return "ship"
    if st["verdict"] == "Changes" or st["open"] or not st["outcome"]:
        return "implement"
    return "review"


def feature_rows(text: str) -> list[dict]:
    """Rows of the '## Features' table: number, title, folder and the raw Needs entries."""
    rows = []
    for line in section(text, "Features").splitlines():
        match = ROW_RE.match(line.strip())
        if not match:
            continue
        cells = [c.strip().strip("`").strip() for c in match.group(1).split("|")]
        if len(cells) < 4 or not cells[0].isdigit():
            continue
        needs = [] if cells[3] in ("-", "", "None") else [need.strip() for need in cells[3].split(",")]
        rows.append({"n": int(cells[0]), "title": cells[1], "folder": cells[2], "needs": needs})
    return rows


def check_features(rows: list[dict], root: str) -> list[str]:
    """Problems with numbers, folders and Needs; turns each row's Needs into known feature numbers."""
    problems = []
    numbers = [row["n"] for row in rows]
    for n in sorted({n for n in numbers if numbers.count(n) > 1}):
        problems.append(f"feature {n}: duplicate number")
    for row in rows:
        if not os.path.isdir(os.path.join(root, row["folder"])):
            problems.append(f"feature {row['n']}: folder {row['folder']} does not exist")
        known = []
        for need in row["needs"]:
            if not need.isdigit() or int(need) not in numbers:
                problems.append(f"feature {row['n']}: needs {need}, which is not in the table")
            else:
                known.append(int(need))
        row["needs"] = known
    return problems


def find_cycles(graph: dict[int, list[int]]) -> list[str]:
    """Each cycle in the Needs graph as 'a -> b -> a', sorted."""
    seen, cycles = {}, set()

    def visit(n, path):
        if seen.get(n) == 1:
            cycles.add(" -> ".join(map(str, path[path.index(n):] + [n])))
            return
        if seen.get(n) == 2:
            return
        seen[n] = 1
        for need in graph.get(n, []):
            visit(need, path + [n])
        seen[n] = 2
    for n in graph:
        visit(n, [])
    return sorted(cycles)


def parse_roadmap(root: str) -> tuple[dict | None, list[str]]:
    """(data, problems) for specs/roadmap.md; data is None when the file is missing."""
    path = os.path.join(root, "specs", "roadmap.md")
    if not os.path.isfile(path):
        return None, [f"{path}: missing (write it with /potato:idea)"]
    with open(path, encoding="utf-8") as f:
        text = f.read()
    problems = []
    status_match = STATUS_RE.search(text)
    if not status_match:
        problems.append("missing 'Status:' line under the title")
    title = re.search(r"^#\s+(?:Roadmap:\s*)?(.+?)\s*$", text, re.M)
    for name in ("Product", "Decisions", "Features", "Out of scope"):
        if not re.search(rf"^##\s+{re.escape(name)}\s*$", text, re.M):
            problems.append(f"missing section '## {name}'")
    rows = feature_rows(text)
    if re.search(r"^##\s+Features\s*$", text, re.M) and not rows:
        problems.append("no feature table '| # | Feature | Folder | Needs |' in '## Features'")
    problems += check_features(rows, root)
    problems += [f"cycle in Needs: {c}" for c in find_cycles({row["n"]: row["needs"] for row in rows})]
    for row in rows:
        row["state"] = roadmap_state(os.path.normpath(os.path.join(root, row["folder"])))
    data = {"status": status_match.group(1) if status_match else "?", "product": title.group(1) if title else "",
            "summary": section(text, "Product"), "features": rows}
    return data, problems


def roadmap_check(root: str) -> int:
    """Print the roadmap's problems and OK or NOT OK; exit code 1 when there are problems."""
    data, problems = parse_roadmap(root)
    for problem in problems:
        print(problem)
    print(f"NOT OK: {len(problems)} problem(s)" if problems else
          f"OK: roadmap valid ({len(data['features'])} features)")
    return 1 if problems else 0


def roadmap_json(root: str) -> int:
    """Print the parsed roadmap as JSON; exit code 2 when the file is missing."""
    data, problems = parse_roadmap(root)
    if data is None:
        print(problems[0])
        return 2
    print(json.dumps(data))
    return 0


class GitError(Exception):
    """git could not report the working tree status."""


def git_dirty(root: str) -> list[str]:
    """Tracked files changed outside specs/; [] when clean. Raises GitError when git fails."""
    try:
        out = subprocess.run(["git", "-C", root, "status", "--porcelain", "--untracked-files=no"],
                             capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError) as err:
        raise GitError(f"git status failed: {err}") from err
    if out.returncode != 0:
        reason = out.stderr.strip() or f"exit {out.returncode}"
        raise GitError(f"git status failed: {reason}")
    paths = [line[3:].split(" -> ")[-1].strip('"') for line in out.stdout.splitlines() if line.strip()]
    return [p for p in paths if not p.startswith("specs/")]


def default_branch(root: str) -> str | None:
    """The default branch: origin's HEAD, else a local main or master; None when there is none."""
    def git(*args: str) -> subprocess.CompletedProcess | None:
        try:
            return subprocess.run(["git", "-C", root, *args], capture_output=True, text=True, timeout=30)
        except (OSError, subprocess.SubprocessError):
            return None
    head = git("symbolic-ref", "--quiet", "--short", "refs/remotes/origin/HEAD")
    if head and head.returncode == 0 and head.stdout.strip():
        return head.stdout.strip()
    for name in ("main", "master"):
        found = git("rev-parse", "--verify", "--quiet", f"refs/heads/{name}")
        if found and found.returncode == 0:
            return name
    return None


def branch_refs(root: str) -> set[str]:
    """Folders named by a `Refs: specs/...` line in the commits on HEAD that are not on the default branch.

    Empty when git cannot tell (no default branch, no commits, git missing): the build then only evaluates what it
    shipped in the current run.
    """
    base = default_branch(root)
    if not base:
        return set()
    try:
        out = subprocess.run(["git", "-C", root, "log", "--format=%B", f"{base}..HEAD"],
                             capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return set()
    if out.returncode != 0:
        return set()
    return {os.path.normpath(ref) for ref in REFS_RE.findall(out.stdout)}


def count_agent_decisions(root: str, features: list[dict]) -> int:
    """Lines that log a decision made by the agent in the roadmap and the features' spec and plan files."""
    paths = [os.path.join(root, "specs", "roadmap.md")]
    for feature in features:
        paths += [os.path.join(root, feature["folder"], name) for name in ("spec.md", "plan.md")]
    n = 0
    for path in paths:
        if os.path.isfile(path):
            with open(path, encoding="utf-8") as f:
                n += sum(1 for line in f if AGENT_RE.search(line))
    return n


def eval_fixes_unreviewed(text: str, result: str) -> bool:
    """True when steps added by a failed evaluation are ticked and the review predates that evaluation.

    potato:review and potato:evaluate write their section at the end of plan.md, so the later section is the newer.
    """
    return (result == "Fail" and bool(EVAL_DONE_RE.search(section(text, "Steps")))
            and section_after(text, "Evaluation", "Review"))


def brief_problems(path: str) -> list[str]:
    """Why a brief.md is not ready for an unattended spec step; [] when it is."""
    if not os.path.isfile(path):
        return ["missing"]
    with open(path, encoding="utf-8") as f:
        text = re.sub(r"<!--.*?-->", "", f.read(), flags=re.S)
    answers = []
    for line in text.splitlines():
        m = ANSWER_RE.match(line)
        if m:
            answers.append((line.strip(), (m.group(2) or "").strip()))
    problems = [f"open answer: {line}" for line, answer in answers if OPEN_ANSWER_RE.search(answer)]
    if len(answers) < MIN_ANSWERS:
        problems.insert(0, f"thin ({len(answers)} answers, needs {MIN_ANSWERS}; an answer is a bullet written as `- Topic: answer`)")
    return problems


def briefs(root: str, features: list[dict]) -> list[str]:
    """'<folder>/brief.md: <problem>' for every feature without an approved or done spec."""
    out = []
    for feature in features:
        folder = os.path.normpath(os.path.join(root, feature["folder"]))
        if status(os.path.join(folder, "spec.md")) in ("Approved", "Done"):
            continue
        name = os.path.normpath(feature["folder"])
        out += [f"{name}/brief.md: {problem}" for problem in brief_problems(os.path.join(folder, "brief.md"))]
    return out


def roadmap_briefs(root: str) -> list[str] | None:
    """Brief problems of the roadmap's open features; None (after printing why) when there is no roadmap."""
    data, problems = parse_roadmap(root)
    if data is None:
        print(problems[0])
        return None
    return briefs(root, data["features"])


def brief_json(root: str) -> int:
    """Print the brief problems as JSON; exit code 2 when there is no roadmap."""
    found = roadmap_briefs(root)
    if found is None:
        return 2
    print(json.dumps({"problems": found}))
    return 0


def brief_check(root: str) -> int:
    """Print the brief problems and OK or NOT OK; exit code 1 when there are some, 2 without a roadmap."""
    found = roadmap_briefs(root)
    if found is None:
        return 2
    for line in found:
        print(line)
    print(f"NOT OK: {len(found)} problem(s)" if found else "OK: every open feature has a complete brief")
    return 1 if found else 0


def build_branch(product: str) -> str:
    """build/<slug of the roadmap title>, keeping only a-z, 0-9 and dashes."""
    ascii_title = unicodedata.normalize("NFKD", product).encode("ascii", "ignore").decode()
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_title.lower()).strip("-")[:40].rstrip("-")
    return f"build/{slug or 'roadmap'}"


def build_step(folder: str, runs: dict, rounds: int, skeleton: bool = False) -> tuple[str, str, list[str]]:
    """(step, stop_message, findings) for one roadmap feature; step is "" when the build must stop."""
    st = state(folder)
    if st["spec"] not in ("Approved", "Done"):
        return "spec", "", []
    if st["plan"] != "Approved":
        return "plan", "", []
    with open(os.path.join(folder, "plan.md"), encoding="utf-8") as f:
        text = f.read()
    high = any(re.search(r"\|\s*high\s*\|", row, re.I) for row in review_findings(text))
    if st["verdict"] == "Changes" and runs["review"] >= rounds + (1 if high else 0):
        return "", f"{folder}: round limit ({rounds}) reached without a passing review.", review_findings(text)
    if st["verdict"] == "Pass" and st["evaluation"] == "Fail" and runs["evaluate"] >= rounds:
        rows = [line for line in section(text, "Evaluation").splitlines()
                if line.startswith("| E") and re.search(r"\|\s*Fail\s*\|", line, re.I)]
        return "", f"{folder}: round limit ({rounds}) reached without a passing evaluation.", rows
    if st["open"] or not st["outcome"]:
        return "implement", "", []
    if st["verdict"] != "Pass" or eval_fixes_unreviewed(text, st["evaluation"]):
        return "review", "", []
    if skeleton and st["evaluation"] != "Pass":
        return "evaluate", "", []  # later features build on the skeleton, so check it runs before they start
    if st["evaluation"] != "Fail":
        return "ship", "", []  # the build evaluates the other shipped features once at the end
    return "evaluate", "", []


def build(root: str, runs_json: str, rounds: int, level: int | None) -> dict:
    """Next build mode step over the roadmap, as a dict."""
    level = level if level is not None else read_level(root)
    out = {"action": "stop", "folder": "", "step": "", "message": "", "next": "", "findings": [],
           "level": level, "hash": "", "done": 0, "left": 0, "agent_decisions": 0, "branch": "", "evaluated": [],
           "unevaluated": []}

    def stop(message, next_line, findings=None):
        out.update(message=message, next=next_line, findings=findings or [])
        return out

    if level < 3:
        return stop(f"Build mode needs level 3 or 4 (level is {level}).", "Next: /potato level 3")
    data, problems = parse_roadmap(root)
    if data is None:
        return stop("No roadmap (specs/roadmap.md).", "Next: /potato <your app idea>")
    if data["status"] != "Approved":
        return stop(f"Roadmap not approved (Status: {data['status']}).", "Next: /potato to approve it")
    if problems:
        return stop("Roadmap has problems.", "Next: fix specs/roadmap.md (spectool.py roadmap --check)", problems)
    out["branch"] = build_branch(data["product"])
    thin = briefs(root, data["features"])
    if thin:
        return stop("Thin briefs: answer them first.", "Next: complete the briefs (or /potato:idea), then /potato:flow",
                    thin)
    try:
        runs_all = json.loads(runs_json or "{}")
    except ValueError as err:
        return stop(f"Invalid --reviews-json: {err}.", "Next: rerun /potato:flow")
    if not isinstance(runs_all, dict):
        return stop("Invalid --reviews-json: expected an object {folder: runs}.", "Next: rerun /potato:flow")
    features = sorted(data["features"], key=lambda feature: feature["n"])
    done = {feature["n"] for feature in features if feature["state"] == "done"}
    evaluated = [os.path.normpath(feature["folder"]) for feature in features
                 if evaluation(os.path.join(root, feature["folder"], "plan.md")) == "Pass"]
    # Shipped on this build branch by an earlier run (stopped by a limit or by hand) and never evaluated.
    refs = branch_refs(root) if done else set()
    unevaluated = [os.path.normpath(feature["folder"]) for feature in features
                   if feature["n"] in done and os.path.normpath(feature["folder"]) in refs
                   and os.path.normpath(feature["folder"]) not in evaluated]
    out.update(done=len(done), left=len(features) - len(done),
               agent_decisions=count_agent_decisions(root, features),
               evaluated=evaluated, unevaluated=unevaluated)
    left = [feature for feature in features if feature["n"] not in done]
    if not left:
        return stop(f"Build finished: {len(done)} of {len(features)} features done.",
                    "Next: review the commits on this branch, then push when ready")
    ready = [feature for feature in left if all(n in done for n in feature["needs"])]
    if not ready:
        blocked = [f"feature {feature['n']} needs {', '.join(str(n) for n in feature['needs'] if n not in done)}"
                   for feature in left]
        return stop("Every feature left waits for one that is not Done.",
                    "Next: fix the Needs column in specs/roadmap.md, then /potato:flow", blocked)
    feature = ready[0]
    folder = os.path.normpath(os.path.join(root, feature["folder"]))
    key = os.path.normpath(feature["folder"])
    raw = runs_all.get(key, runs_all.get(feature["folder"], 0))
    try:
        runs = {"review": int(raw), "evaluate": 0} if not isinstance(raw, dict) else \
            {"review": int(raw.get("review", 0)), "evaluate": int(raw.get("evaluate", 0))}
    except (TypeError, ValueError):
        return stop(f"Bad --reviews-json value for {key}: {raw!r}.",
                    "Next: pass a number or {\"review\": N, \"evaluate\": N} per folder, then run again")
    skeleton = feature["n"] == 1 and bool(SKELETON_RE.match(feature["title"]))
    step, message, findings = build_step(folder, runs, rounds, skeleton) if os.path.isdir(folder) else ("spec", "", [])
    digest = hashlib.sha256(key.encode())
    for name in ("spec.md", "plan.md"):
        path = os.path.join(folder, name)
        if os.path.isfile(path):
            with open(path, "rb") as f:
                digest.update(f.read())
    out.update(folder=key, hash=digest.hexdigest())
    if not step:
        return stop(message, f"Next: /potato {key} to decide on the findings, then /potato:flow to continue",
                    findings)
    try:
        dirty = git_dirty(root) if step in ("spec", "plan") else []
    except GitError as err:
        return stop(f"Cannot check for uncommitted changes: {err}.", "Next: fix git, then /potato:flow")
    if dirty:
        return stop("Uncommitted changes outside specs/. Commit or stash them first.",
                    "Next: commit or stash, then /potato:flow", dirty)
    out.update(action="run", step=step)
    return out


def find(query: str, root: str) -> None:
    words = slugify(query).split("-") if query else []
    for d in folders(root):
        if all(w in d for w in words):
            p = os.path.normpath(os.path.join(root, "specs", d))
            print(f"{p}  {folder_status(p)}")


def content_lines(text: str) -> collections.abc.Iterator[tuple[int, str]]:
    """Yield (line_no, line) with code fences, inline code and HTML comments removed."""
    text = re.sub(r"<!--.*?-->", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)
    in_fence = False
    for i, line in enumerate(text.split("\n"), 1):
        if re.match(r"^\s*(```|~~~)", line):
            in_fence = not in_fence
            continue
        if not in_fence:
            yield i, re.sub(r"`[^`]*`", "", line)


def check(path: str) -> int:
    with open(path, encoding="utf-8") as f:
        lines = list(content_lines(f.read()))
    problems, body, current = [], {}, None
    for i, line in lines:
        for m in MARKER_RE.finditer(line):
            problems.append(f"{i}: open question: {m.group(0)}")
        for m in PLACEHOLDER_RE.finditer(line):
            problems.append(f"{i}: placeholder: {m.group(0)}")
        h = re.match(r"^##\s+(.+?)\s*$", line)
        if h:
            current = h.group(1)
            body.setdefault(current, [])
        elif current and line.strip():
            body[current].append((i, line))

    if not any(re.match(r"^Status:", l) for _, l in lines):
        problems.append("0: missing 'Status:' line under the title")
    for s in SECTIONS:
        if s not in body:
            problems.append(f"0: missing section '## {s}'")
        elif not body[s]:
            problems.append(f"0: empty section '## {s}' (write 'None.' if nothing applies)")
    for i, line in body.get("Open questions", []):
        if not re.fullmatch(r"\s*[-*]?\s*None\.?\s*", line, re.I) and not MARKER_RE.search(line):
            problems.append(f"{i}: open question left: {line.strip()}")

    stories, story = [], None
    for i, line in body.get("User stories", []):
        if line.startswith("###"):
            story = [i, line.strip(), False]
            stories.append(story)
            if not STORY_RE.match(line):
                problems.append(f"{i}: story heading must be '### USn: title (Pn)': {line.strip()}")
        elif story and GWT_RE.search(line):
            story[2] = True
    if "User stories" in body and not stories:
        problems.append("0: no user stories (### US1: title (P1))")
    problems += [f"{i}: story has no Given/When/Then: {t}" for i, t, ok in stories if not ok]

    ids, reqs = set(), 0
    for i, line in body.get("Requirements", []):
        m = REQ_RE.match(line)
        if not m:
            if re.match(r"^\s*[-*]\s", line):
                problems.append(f"{i}: requirement must be '- **Rn**: <EARS>': {line.strip()}")
            continue
        reqs += 1
        rid, text = m.groups()
        if rid in ids:
            problems.append(f"{i}: duplicate id {rid}")
        ids.add(rid)
        if not EARS_RE.match(text):
            problems.append(f"{i}: {rid} is not EARS (THE/WHEN/WHILE/IF/WHERE ... SHALL ...)")
    if "Requirements" in body and not reqs:
        problems.append("0: no requirements (- **R1**: WHEN ... THE SYSTEM SHALL ...)")

    problems.sort(key=lambda p: int(p.split(":", 1)[0]))
    for p in problems:
        print(f"{path}:{p}")
    if problems:
        print(f"NOT COMPLETE: {len(problems)} problem(s)")
        return 1
    print(f"OK: spec complete ({len(stories)} stories, {reqs} requirements)")
    return 0


def main() -> int:
    root = arg("--root", ".")
    fix = "--fix" in sys.argv
    if fix:
        sys.argv.remove("--fix")
    reviews = int(arg("--reviews", "0"))
    rounds = int(arg("--rounds", "2"))
    level_arg = arg("--level", None)
    check_only = "--check" in sys.argv
    if check_only:
        sys.argv.remove("--check")
    runs_json = arg("--reviews-json", "{}")
    if len(sys.argv) < 2 or sys.argv[1] not in ("new", "find", "check", "state", "level", "next", "roadmap", "build", "brief"):
        print(__doc__)
        return 2
    cmd, rest = sys.argv[1], sys.argv[2:]
    if cmd == "new" and rest:
        new(" ".join(rest), root, fix)
    elif cmd == "roadmap":
        return roadmap_check(root) if check_only else roadmap_json(root)
    elif cmd == "brief":
        return brief_check(root) if check_only else brief_json(root)
    elif cmd == "build":
        if level_arg is not None and not (level_arg.isdigit() and int(level_arg) in LEVELS):
            print(f"Level must be 1, 2, 3 or 4, not {level_arg}.")
            return 2
        print(json.dumps(build(root, runs_json, rounds, int(level_arg) if level_arg else None)))
    elif cmd == "find":
        find(" ".join(rest), root)
    elif cmd == "check" and rest:
        return check(rest[0])
    elif cmd == "state" and rest:
        folder = os.path.normpath(rest[0])
        if not any(os.path.isfile(os.path.join(folder, f)) for f in ("spec.md", "plan.md", "fix.md")):
            print(json.dumps({"action": "stop", "message": f"{folder} has no spec.md, plan.md or fix.md.",
                              "next": "Next: check the folder name (python3 spectool.py find)"}))
            return 2
        print(json.dumps(state(folder, reviews, rounds)))
    elif cmd in ("level", "next"):
        n = level_arg if cmd == "next" else (rest[0] if rest else None)
        if n is not None and not (n.isdigit() and int(n) in LEVELS):
            print(f"Level must be 1, 2, 3 or 4, not {n}.")
            return 2
        if cmd == "next":
            return next_cmd(rest[0] if rest else "", root, int(n) if n else read_level(root))
        if n:
            write_level(root, int(n))
        show_level(read_level(root))
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
