#!/usr/bin/env python3
"""potato-spec helper.

Usage (stdlib only):
  spectool.py new "TITLE" [--fix] [--root DIR]  create specs/NNN-slug/ (or NNN-fix-slug/) with the next free
                                                number, print its path
  spectool.py find [QUERY] [--root DIR]         list folders (filtered by QUERY) with spec/plan/review/fix status
  spectool.py check SPEC.md              list what is still missing; exit 0 when the spec is complete

check rules:
  - no [NEEDS CLARIFICATION: ...] markers and no <placeholders> left (HTML comments and code are ignored)
  - a "Status:" line and every required section present and non-empty ("None." counts as content)
  - "Open questions" holds nothing but "None."
  - every user story (### USn ... (Pn)) has at least one Given/When/Then line
  - every requirement is "- **Rn**: <EARS>" with a unique id, EARS = THE/WHEN/WHILE/IF/WHERE ... SHALL ...
"""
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
VERDICT_RE = re.compile(r"^Verdict:\s*(\w+)", re.M)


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


def find(query, root):
    words = slugify(query).split("-") if query else []
    for d in folders(root):
        if all(w in d for w in words):
            p = os.path.normpath(os.path.join(root, "specs", d))
            if os.path.isfile(os.path.join(p, "fix.md")):
                print(f"{p}  fix:{status(os.path.join(p, 'fix.md'))}")
                continue
            plan = os.path.join(p, "plan.md")
            print(f"{p}  spec:{status(os.path.join(p, 'spec.md'))}  plan:{status(plan)}"
                  f"  review:{status(plan, VERDICT_RE)}")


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
    if len(sys.argv) < 2 or sys.argv[1] not in ("new", "find", "check"):
        print(__doc__)
        return 2
    cmd, rest = sys.argv[1], sys.argv[2:]
    if cmd == "new" and rest:
        new(" ".join(rest), root, fix)
    elif cmd == "find":
        find(" ".join(rest), root)
    elif cmd == "check" and rest:
        return check(rest[0])
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
