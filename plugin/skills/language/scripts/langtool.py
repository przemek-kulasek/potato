#!/usr/bin/env python3
"""potato:language helper.

Usage (stdlib only):
  langtool.py scan FILE [FILE...]   print prose lines with line numbers (code, frontmatter,
                                    HTML skipped) and flag em dashes, buzzwords, repeated words
  langtool.py report CHANGES.json   print the review report, showing each change in its full sentence
  langtool.py apply CHANGES.json    apply the changes to the files

CHANGES.json:
  {"type": "README: clear, neutral",
   "changes": [{"file": "a.md", "line": 3, "old": "teh", "new": "the", "why": "typo"}],
   "unsure":  [{"file": "a.md", "line": 9, "old": "x", "options": ["y", "z"], "pick": 0, "why": "ambiguous"}]}
  "line" may be a list for the same fix on several lines. "old" is the shortest fragment that is
  unique on its line. "pick" (default 0) selects the option applied for unsure items.
"""
import collections.abc
import json
import re
import sys

FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")
HTML_LINE_RE = re.compile(r"^\s*<[^>]*>\s*$|^\s*<!--.*-->\s*$")
TABLE_SEP_RE = re.compile(r"^\s*\|?[\s:|-]+\|?\s*$")
REPEAT_RE = re.compile(r"\b(\w+)\s+\1\b", re.I)
SENT_END_RE = re.compile(r"[.!?](?=\s)")
BUZZWORDS = [
    "leverage", "leveraging", "seamless", "seamlessly", "robust", "delve", "streamline",
    "cutting-edge", "empower", "unlock", "elevate", "comprehensive", "utilize", "utilise",
    "synergy", "game-changer", "game-changing", "revolutionize", "revolutionary",
    "state-of-the-art", "best-in-class", "world-class", "next-generation", "innovative",
    "holistic", "paradigm", "harness", "foster", "navigate the", "landscape", "realm",
    "tapestry", "embark", "journey", "furthermore", "moreover", "in today's",
    "it's worth noting", "it is worth noting", "plays a crucial role", "plays a vital role",
    "in order to", "a wide range of", "at the end of the day", "dive into", "deep dive",
]
BUZZ_RE = re.compile(r"(?<![\w-])(" + "|".join(re.escape(b) for b in BUZZWORDS) + r")(?![\w-])", re.I)


def read_lines(path: str) -> list[str]:
    with open(path, encoding="utf-8") as f:
        return f.read().split("\n")


def prose_lines(lines: list[str]) -> collections.abc.Iterator[tuple[int, str]]:
    in_fence, fence = False, ""
    in_front = bool(lines) and lines[0].strip() == "---"
    for i, line in enumerate(lines, 1):
        if in_front:
            if i > 1 and line.strip() == "---":
                in_front = False
            continue
        m = FENCE_RE.match(line)
        if m:
            if not in_fence:
                in_fence, fence = True, m.group(1)[0]
            elif m.group(1)[0] == fence:
                in_fence = False
            continue
        if in_fence or not line.strip() or HTML_LINE_RE.match(line) or TABLE_SEP_RE.match(line):
            continue
        yield i, line


def flags(line: str) -> list[str]:
    text = re.sub(r"`[^`]*`|https?://\S+", "", line)
    out = []
    if "—" in text:
        out.append("em-dash")
    out += [f"buzz:{m.group(1).lower()}" for m in BUZZ_RE.finditer(text)]
    out += [f"repeat:{m.group(0)}" for m in REPEAT_RE.finditer(text)]
    return out


def scan(paths: list[str]) -> None:
    for path in paths:
        if len(paths) > 1:
            print(f"== {path}")
        for i, line in prose_lines(read_lines(path)):
            f = flags(line)
            print(f"{i}: {line}" + (f"  <<{', '.join(f)}>>" if f else ""))


def as_list(x: object) -> list:
    return x if isinstance(x, list) else [x]


def sentence(line: str, start: int, end: int) -> tuple[str, int, int]:
    """Expand [start, end) to the surrounding sentence."""
    s = 0
    for m in SENT_END_RE.finditer(line, 0, start):
        s = m.end()
    m = SENT_END_RE.search(line, end)
    e = m.end() if m else len(line)
    return line[s:e].strip(), s, e


def show(lines: list[str], item: dict, new: str) -> tuple[str | None, str | None]:
    line_no = as_list(item["line"])[0]
    line = lines[line_no - 1]
    pos = line.find(item["old"])
    if pos < 0:
        return None, None
    sent, s, e = sentence(line, pos, pos + len(item["old"]))
    return sent, (line[s:pos] + new + line[pos + len(item["old"]):e]).strip()


def load(path: str) -> tuple[dict, dict[str, list[str]]]:
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    files = {}
    for item in data.get("changes", []) + data.get("unsure", []):
        if item["file"] not in files:
            files[item["file"]] = read_lines(item["file"])
    return data, files


def where(item: dict) -> str:
    lines = as_list(item["line"])
    extra = f" (also {', '.join(map(str, lines[1:]))})" if len(lines) > 1 else ""
    return f"{item['file']}:{lines[0]}{extra}"


def report(path: str) -> None:
    data, files = load(path)
    if data.get("type"):
        print(f"Text type: {data['type']}\n")
    bad = []
    for item in data.get("changes", []) + data.get("unsure", []):
        lines = files[item["file"]]
        bad += [f"{item['file']}:{ln} '{item['old']}'" for ln in as_list(item["line"])
                if lines[ln - 1].count(item["old"]) != 1]
    for b in bad:
        print(f"ERROR (missing or not unique, fix the JSON): {b}")
    errors = len(bad)
    if data.get("changes"):
        print("## Changes\n")
        for n, c in enumerate(data["changes"], 1):
            old, new = show(files[c["file"]], c, c["new"])
            if old is None:
                errors += 1
                print(f"{n}. {where(c)} ERROR: '{c['old']}' not found on that line\n")
                continue
            print(f"{n}. {where(c)} ({c.get('why', '')})\n   Old: {old}\n   New: {new}\n")
    if data.get("unsure"):
        print("## Not sure\n")
        for n, u in enumerate(data["unsure"], 1):
            pick = u.get("pick", 0)
            old, _ = show(files[u["file"]], u, u["old"])
            if old is None:
                errors += 1
                print(f"{n}. {where(u)} ERROR: '{u['old']}' not found on that line\n")
                continue
            print(f"{n}. {where(u)} ({u.get('why', '')})\n   Old: {old}")
            for k, opt in enumerate(u["options"]):
                _, new = show(files[u["file"]], u, opt)
                print(f"   {chr(65 + k)}: {new}" + ("  <- default" if k == pick else ""))
            print()
    if errors:
        sys.exit(1)


def apply(path: str) -> None:
    data, files = load(path)
    items = [(c, c["new"]) for c in data.get("changes", [])]
    items += [(u, u["options"][u.get("pick", 0)]) for u in data.get("unsure", [])]
    failed, applied = [], 0
    for item, new in items:
        lines = files[item["file"]]
        for ln in as_list(item["line"]):
            if lines[ln - 1].count(item["old"]) != 1:
                failed.append(f"{item['file']}:{ln} '{item['old']}'")
                continue
            lines[ln - 1] = lines[ln - 1].replace(item["old"], new)
            applied += 1
    for name, lines in files.items():
        with open(name, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
    print(f"Applied {applied} change(s).")
    for f in failed:
        print(f"NOT APPLIED (missing or not unique): {f}")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("scan", "report", "apply"):
        sys.exit(__doc__)
    cmd, args = sys.argv[1], sys.argv[2:]
    scan(args) if cmd == "scan" else report(args[0]) if cmd == "report" else apply(args[0])
