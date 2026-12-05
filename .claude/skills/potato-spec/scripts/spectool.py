#!/usr/bin/env python3
"""potato-spec helper.

Usage (stdlib only):
  spectool.py new "TITLE" [--fix] [--root DIR]  create specs/NNN-slug/ (or NNN-fix-slug/) with the next free
                                                number, print its path
  spectool.py find [QUERY] [--root DIR]         list folders (filtered by QUERY) with spec/plan/review/fix status
  spectool.py check SPEC.md              list what is still missing; exit 0 when the spec is complete
  spectool.py state FOLDER [--reviews N] [--rounds N]
                                         print the folder's status and the next potato-flow step as JSON
                                         (action "run" with step implement/review, or "stop" with message
                                         and next); --reviews = review runs so far (0), --rounds = limit (2);
                                         exit 2 when FOLDER has no spec.md, plan.md or fix.md
  spectool.py level [N] [--root DIR]     print the project autonomy level (1-4, default 2) and its gates;
                                         with N, store it in specs/settings.md first; exit 2 when N is not 1-4
  spectool.py next [FOLDER|NNN] [--level N] [--root DIR]
                                         print the command for the folder's next step (or "done"); with no
                                         folder, one line per unfinished folder ("specs/NNN-slug  status  next")
                                         or "nothing open"; --level overrides the stored level for this run;
                                         exit 2 when the folder does not exist; a folder with only brief.md
                                         and/or research.md goes to the spec step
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
import hashlib
import json
import os
import re
import sys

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
OPEN_STEP_RE = re.compile(r"^\s*-\s*\[ \]\s*\*\*S\d+", re.M)
LEVEL_RE = re.compile(r"^Level:\s*(\S+)", re.M)
DEFAULT_LEVEL = 2
LEVELS = {1: "Guided", 2: "Balanced", 3: "Auto", 4: "Full"}
GATES = [  # gate, then its value at levels 1, 2, 3, 4
    ("Interview for spec or idea", "yes, plus questions at plan", "yes", "yes, all up front", "yes, all up front"),
    ("Approve roadmap", "user", "user", "user", "agent"),
    ("Approve spec and plan", "user", "user", "agent", "agent"),
    ("Implement and review", "step by step, user starts each", "potato-flow loop", "automatic", "automatic"),
    ("Review findings", "user decides", "user decides", "agent fixes, up to the round limit",
     "agent fixes, up to the round limit"),
    ("Git", "user confirms each step", "user confirms each step", "commit per feature on build/<slug>, no push",
     "commit per feature on build/<slug>, no push"),
]


def arg(flag, default):
    if flag in sys.argv:
        i = sys.argv.index(flag)
        value = sys.argv[i + 1]
        del sys.argv[i:i + 2]
        return value
    return default


def slugify(title):
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return slug[:40].rstrip("-") or "feature"


def folders(root):
    base = os.path.join(root, "specs")
    if not os.path.isdir(base):
        return []
    return sorted(d for d in os.listdir(base) if FOLDER_RE.match(d) and os.path.isdir(os.path.join(base, d)))


def new(title, root, fix=False):
    existing = folders(root)
    num = max((int(d[:3]) for d in existing), default=0) + 1
    path = os.path.normpath(os.path.join(root, "specs", f"{num:03d}-{'fix-' if fix else ''}{slugify(title)}"))
    os.makedirs(path)
    print(path)


def status(path, regex=STATUS_RE):
    if not os.path.isfile(path):
        return "-"
    with open(path, encoding="utf-8") as f:
        m = regex.search(f.read())
    return m.group(1) if m else "?"


def section(text, name):
    """Body of '## name' without HTML comments, stripped; "" when missing."""
    m = re.search(rf"^##\s+{re.escape(name)}\s*$(.*?)(?=^##\s|\Z)", text, re.M | re.S)
    return re.sub(r"<!--.*?-->", "", m.group(1), flags=re.S).strip() if m else ""


def verdict(path):
    """Review verdict from the '## Review' section: Pass, Changes, '?' (no verdict) or '-' (no file)."""
    if not os.path.isfile(path):
        return "-"
    with open(path, encoding="utf-8") as f:
        m = VERDICT_RE.search(section(f.read(), "Review"))
    return m.group(1) if m else "?"


def state(folder, reviews=0, rounds=2):
    """Status of a feature or fix folder plus the next potato-flow step."""
    fix_path = os.path.join(folder, "fix.md")
    kind = "fix" if os.path.isfile(fix_path) else "feature"
    path = fix_path if kind == "fix" else os.path.join(folder, "plan.md")
    text = ""
    if os.path.isfile(path):
        with open(path, encoding="utf-8") as f:
            text = f.read()
    findings = [line for line in section(text, "Review").splitlines() if line.startswith("| F")]
    st = {"kind": kind, "spec": status(os.path.join(folder, "spec.md")), "plan": status(os.path.join(folder, "plan.md")),
          "fix": status(fix_path), "open": None, "outcome": None, "evidence": None, "verdict": verdict(path),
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
    if st["verdict"] == "Pass":
        return stop(*ship)
    if st["verdict"] == "Changes" and reviews >= rounds:
        return stop(f"Round limit ({rounds}) reached without a pass.",
                    f"Next: /potato {folder} for more rounds, or /potato-review {folder} to decide on the findings",
                    rows=True)
    if st["open"] or not st["outcome"]:
        return run("implement")
    return run("review")


def settings_path(root):
    return os.path.join(root, "specs", "settings.md")


def read_level(root):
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


def write_level(root, n):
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


def show_level(n):
    print(f"Level: {n} ({LEVELS[n]})")
    for gate, *values in GATES:
        print(f"- {gate}: {values[n - 1]}")


def next_step(folder, level):
    """Command for the folder's next step, or 'done'."""
    st = state(folder)
    flow = level >= 2
    if st["kind"] == "fix":
        if st["fix"] == "Done":
            return "done"
        if not st["evidence"] or st["verdict"] == "Changes":
            return f"/potato-fix {folder}"
        return f"/potato-ship {folder}" if st["verdict"] == "Pass" else f"/potato-review {folder}"
    if st["spec"] == "Done":
        return "done"
    if st["spec"] != "Approved":
        return f"/potato-spec {folder}"
    if st["plan"] != "Approved":
        return f"/potato-plan {folder}"
    if st["verdict"] == "Pass":
        return f"/potato-ship {folder}"
    step = "implement" if st["verdict"] == "Changes" or st["open"] or not st["outcome"] else "review"
    return f"/potato-flow {folder}" if flow else f"/potato-{step} {folder}"


def folder_status(p):
    if os.path.isfile(os.path.join(p, "fix.md")):
        return f"fix:{status(os.path.join(p, 'fix.md'))}"
    plan = os.path.join(p, "plan.md")
    return f"spec:{status(os.path.join(p, 'spec.md'))}  plan:{status(plan)}  review:{verdict(plan)}"


def resolve(target, root):
    """Folder path for a path or a number (4, 004); None when it does not exist."""
    if re.fullmatch(r"\d{1,3}", target):
        hits = [d for d in folders(root) if d[:3] == f"{int(target):03d}"]
        return os.path.normpath(os.path.join(root, "specs", hits[0])) if hits else None
    path = os.path.normpath(target)
    return path if os.path.isdir(path) else None


def next_cmd(target, root, level):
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


def roadmap_state(folder):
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
    if st["verdict"] == "Pass":
        return "ship"
    if st["verdict"] == "Changes" or st["open"] or not st["outcome"]:
        return "implement"
    return "review"


def parse_roadmap(root):
    """(data, problems) for specs/roadmap.md; data is None when the file is missing."""
    path = os.path.join(root, "specs", "roadmap.md")
    if not os.path.isfile(path):
        return None, [f"{path}: missing (write it with /potato-idea)"]
    with open(path, encoding="utf-8") as f:
        text = f.read()
    problems = []
    m = STATUS_RE.search(text)
    if not m:
        problems.append("missing 'Status:' line under the title")
    title = re.search(r"^#\s+(?:Roadmap:\s*)?(.+?)\s*$", text, re.M)
    for name in ("Product", "Decisions", "Features", "Out of scope"):
        if not re.search(rf"^##\s+{re.escape(name)}\s*$", text, re.M):
            problems.append(f"missing section '## {name}'")
    rows = []
    for line in section(text, "Features").splitlines():
        r = ROW_RE.match(line.strip())
        if not r:
            continue
        cells = [c.strip().strip("`").strip() for c in r.group(1).split("|")]
        if len(cells) < 4 or not cells[0].isdigit():
            continue
        needs = [] if cells[3] in ("-", "", "None") else [x.strip() for x in cells[3].split(",")]
        rows.append({"n": int(cells[0]), "title": cells[1], "folder": cells[2], "needs": needs})
    if re.search(r"^##\s+Features\s*$", text, re.M) and not rows:
        problems.append("no feature table '| # | Feature | Folder | Needs |' in '## Features'")
    numbers = [r["n"] for r in rows]
    for n in sorted({n for n in numbers if numbers.count(n) > 1}):
        problems.append(f"feature {n}: duplicate number")
    for r in rows:
        if not os.path.isdir(os.path.join(root, r["folder"])):
            problems.append(f"feature {r['n']}: folder {r['folder']} does not exist")
        good = []
        for x in r["needs"]:
            if not x.isdigit() or int(x) not in numbers:
                problems.append(f"feature {r['n']}: needs {x}, which is not in the table")
            else:
                good.append(int(x))
        r["needs"] = good
    graph = {r["n"]: r["needs"] for r in rows}
    seen, cycles = {}, set()

    def visit(n, path):
        if seen.get(n) == 1:
            cycles.add(" -> ".join(map(str, path[path.index(n):] + [n])))
            return
        if seen.get(n) == 2:
            return
        seen[n] = 1
        for x in graph.get(n, []):
            visit(x, path + [n])
        seen[n] = 2
    for n in graph:
        visit(n, [])
    problems += [f"cycle in Needs: {c}" for c in sorted(cycles)]
    for r in rows:
        r["state"] = roadmap_state(os.path.normpath(os.path.join(root, r["folder"])))
    data = {"status": m.group(1) if m else "?", "product": title.group(1) if title else "",
            "summary": section(text, "Product"), "features": rows}
    return data, problems


def roadmap(root, check_only):
    data, problems = parse_roadmap(root)
    if check_only:
        for p in problems:
            print(p)
        print(f"NOT OK: {len(problems)} problem(s)" if problems else
              f"OK: roadmap valid ({len(data['features'])} features)")
        return 1 if problems else 0
    if data is None:
        print(problems[0])
        return 2
    print(json.dumps(data))
    return 0


def find(query, root):
    words = slugify(query).split("-") if query else []
    for d in folders(root):
        if all(w in d for w in words):
            p = os.path.normpath(os.path.join(root, "specs", d))
            print(f"{p}  {folder_status(p)}")


def content_lines(text):
    """Yield (line_no, line) with code fences, inline code and HTML comments removed."""
    text = re.sub(r"<!--.*?-->", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)
    in_fence = False
    for i, line in enumerate(text.split("\n"), 1):
        if re.match(r"^\s*(```|~~~)", line):
            in_fence = not in_fence
            continue
        if not in_fence:
            yield i, re.sub(r"`[^`]*`", "", line)


def check(path):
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


def main():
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
    if len(sys.argv) < 2 or sys.argv[1] not in ("new", "find", "check", "state", "level", "next", "roadmap"):
        print(__doc__)
        return 2
    cmd, rest = sys.argv[1], sys.argv[2:]
    if cmd == "new" and rest:
        new(" ".join(rest), root, fix)
    elif cmd == "roadmap":
        return roadmap(root, check_only)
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
