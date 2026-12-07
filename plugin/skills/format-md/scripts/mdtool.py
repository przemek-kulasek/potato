#!/usr/bin/env python3
"""potato:format-md helper: normalize a Markdown file in place and print restructuring candidates.

Usage: mdtool.py FILE [FILE...]   (stdlib only)
"""
import collections.abc
import os
import re
import sys
from collections import Counter

FENCE_RE = re.compile(r"^(\s*)(`{3,}|~{3,})")
BULLET_RE = re.compile(r"^(\s*)([-*+])(\s+)(.*)$")
ORDERED_RE = re.compile(r"^(\s*)(\d+)([.)])(\s+)(.*)$")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
NOSPACE_HEADING_RE = re.compile(r"^(#{1,6})([^\s#].*)$")
URL_RE = re.compile(r"(?<![(<\[`])\bhttps?://[^\s)>\]`]+")
KV_RE = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+(?:\*\*)?([^:*`|]{1,40}?)(?:\*\*)?\s*:\s+(\S.*)$")
TASK_HINT_RE = re.compile(r"^\s*[-*+]\s+(\[[ xX]?\]|TODO\b|DONE\b|\(x\)|\( \))", re.I)
CALLOUT_RE = re.compile(r"^\s*(?:[-*+]\s+)?(note|warning|important|tip|caution|info|todo|nb)\s*[:!-]\s*", re.I)
STEP_RE = re.compile(r"^\s*[-*+]\s+(step\s*\d+|first|then|next|finally|after that)\b", re.I)
CODEISH_RE = re.compile(
    r"^\s*(\$ |# ?(sudo|apt|npm|pip|git|docker|kubectl|cd|ls|curl)\b|(sudo|npm|npx|pip|pipx|git|docker|kubectl|curl|wget|yarn|pnpm|make|cargo|go|python3?|node)\s+\S)"
)
INLINE_CODE_CAND_RE = re.compile(
    r"(?<![`\w/])("
    r"(?:\.{0,2}/)?[\w.-]+/[\w./-]+\.\w{1,5}"   # paths with extension
    r"|[\w-]+\.(?:py|js|ts|tsx|jsx|json|ya?ml|toml|md|sh|go|rs|java|c|cpp|h|sql|env|lock|cfg|ini|conf)"  # file names
    r"|--[a-z][\w-]+"                           # CLI flags
    r"|\w+\(\)"                                 # func()
    r"|[A-Z][A-Z0-9]*_[A-Z0-9_]+"               # ENV_VARS
    r")(?![`\w])"
)
ARROW_RE = re.compile(r"\s(->|=>|→)\s")
SEP_CANDIDATES = [" | ", " - ", " – ", " — ", ", ", " / ", "; "]


def strip_inline_code(s: str) -> str:
    return re.sub(r"`[^`]*`", "", s)


# ---------------------------------------------------------------- normalize
def normalize(lines: list[str]) -> tuple[list[str], Counter]:
    """Safe, content-preserving mechanical fixes. Returns (new_lines, changes)."""
    out, changes = [], Counter()
    in_fence, fence_tok = False, None
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i].rstrip("\n")
        m = FENCE_RE.match(line)
        if m:
            tok = m.group(2)
            if not in_fence:
                in_fence, fence_tok = True, tok[0] * 3
                if out and out[-1].strip() and not out[-1].lstrip().startswith((">",)):
                    out.append(""); changes["blank line before fence"] += 1
                out.append(line.rstrip())
                i += 1
                continue
            elif tok.startswith(fence_tok):
                in_fence = False
                out.append(line.rstrip())
                if i + 1 < n and lines[i + 1].strip():
                    out.append(""); changes["blank line after fence"] += 1
                i += 1
                continue
        if in_fence:
            out.append(line)
            i += 1
            continue

        # trailing whitespace (keep 2-space hard breaks if followed by text)
        stripped = line.rstrip()
        if stripped != line:
            hard_break = line.endswith("  ") and i + 1 < n and lines[i + 1].strip()
            if not hard_break:
                line = stripped
                changes["trailing whitespace"] += 1
        # tabs in leading indentation
        lead = re.match(r"^[ \t]*", line).group(0)
        if "\t" in lead:
            line = lead.replace("\t", "    ") + line[len(lead):]
            changes["tab indentation -> spaces"] += 1
        # setext headings -> ATX
        if (i + 1 < n and line.strip() and not BULLET_RE.match(line)
                and re.match(r"^\s*(=+|-+)\s*$", lines[i + 1]) and not line.lstrip().startswith(("#", ">", "|"))
                and (not out or not out[-1].strip())):
            lvl = "#" if lines[i + 1].strip()[0] == "=" else "##"
            line = f"{lvl} {line.strip()}"
            changes["setext heading -> ATX"] += 1
            i += 1  # skip underline
        # bullets: * / + -> -
        bm = BULLET_RE.match(line)
        if bm and bm.group(2) != "-" and not re.match(r"^\s*\*\s*\*\s*\*", line):
            line = f"{bm.group(1)}- {bm.group(4)}"
            changes["bullet marker -> '-'"] += 1
        elif bm and bm.group(3) != " ":
            line = f"{bm.group(1)}- {bm.group(4)}"
            changes["bullet spacing"] += 1
        om = ORDERED_RE.match(line)
        if om and om.group(3) == ")":
            line = f"{om.group(1)}{om.group(2)}. {om.group(5)}"
            changes["ordered marker ')' -> '.'"] += 1
        # '#Title words' -> '# Title words' (multi-word only; single '#tag' is left alone)
        nm = NOSPACE_HEADING_RE.match(line)
        if nm and " " in nm.group(2).strip():
            line = f"{nm.group(1)} {nm.group(2).strip()}"
            changes["space after '#' in heading"] += 1
        # heading: strip closing #'s / extra spaces
        hm = HEADING_RE.match(line)
        if hm:
            new = f"{hm.group(1)} {hm.group(2)}"
            if new != line:
                line = new; changes["heading tidy"] += 1
            if out and out[-1].strip():
                out.append(""); changes["blank line before heading"] += 1
            out.append(line)
            if i + 1 < n and lines[i + 1].strip():
                out.append(""); changes["blank line after heading"] += 1
            i += 1
            continue
        # blank line before a list that directly follows a paragraph
        is_item = bool(BULLET_RE.match(line) or ORDERED_RE.match(line))
        if is_item and out and out[-1].strip():
            prev = out[-1]
            prev_is_item_or_cont = (BULLET_RE.match(prev) or ORDERED_RE.match(prev)
                                    or prev.startswith((" ", "\t")) or prev.lstrip().startswith(("|", ">")))
            if not prev_is_item_or_cont:
                out.append(""); changes["blank line before list"] += 1
        # collapse multiple blank lines
        if not line.strip():
            if out and not out[-1].strip():
                changes["collapsed blank lines"] += 1
                i += 1
                continue
            line = ""
        out.append(line)
        i += 1
    while out and not out[0].strip():
        out.pop(0)
    while out and not out[-1].strip():
        out.pop()
    return out, changes


# ---------------------------------------------------------------- analyze
def blocks_of(lines: list[str]) -> collections.abc.Iterator[tuple[int, list[str]]]:
    """Yield (kind, start_lineno, [lines]) for list runs outside fences."""
    in_fence = False
    run, start = [], None
    for idx, line in enumerate(lines, 1):
        if FENCE_RE.match(line):
            in_fence = not in_fence
        if in_fence:
            if run:
                yield start, run; run = []
            continue
        if BULLET_RE.match(line) or ORDERED_RE.match(line) or (run and line.startswith("  ") and line.strip()):
            if not run:
                start = idx
            run.append(line)
        elif run and not line.strip():
            continue
        else:
            if run:
                yield start, run; run = []
    if run:
        yield start, run


def top_items(run: list[str]) -> list[str]:
    base = min(len(re.match(r"^\s*", l).group(0)) for l in run if BULLET_RE.match(l) or ORDERED_RE.match(l))
    items = []
    for l in run:
        m = BULLET_RE.match(l) or ORDERED_RE.match(l)
        if m and len(m.group(1)) == base:
            items.append(m.group(m.lastindex))
    return items


def analyze(lines: list[str]) -> list[tuple[int, str]]:
    rep = []
    add = lambda ln, msg: rep.append((ln, msg))

    # headings
    in_fence = False
    levels, h1 = [], 0
    for idx, line in enumerate(lines, 1):
        if FENCE_RE.match(line):
            in_fence = not in_fence
        if in_fence:
            continue
        hm = HEADING_RE.match(line)
        if hm:
            lvl = len(hm.group(1))
            if lvl == 1:
                h1 += 1
            if levels and lvl > levels[-1] + 1:
                add(idx, f"heading level jumps H{levels[-1]} -> H{lvl}")
            levels.append(lvl)
        elif NOSPACE_HEADING_RE.match(line):
            add(idx, "possible heading missing space after '#' (or a #hashtag?)")
        if URL_RE.search(strip_inline_code(line)):
            add(idx, "bare URL -> <url> or [text](url)")
        if ARROW_RE.search(line) and len(ARROW_RE.findall(line)) >= 2:
            add(idx, "arrow chain -> numbered steps or mermaid flow?")
        if CALLOUT_RE.match(line):
            add(idx, f"'{CALLOUT_RE.match(line).group(1)}:' -> callout (> [!NOTE]/[!WARNING]/[!TIP]/[!IMPORTANT])")
        if CODEISH_RE.match(line) and not line.lstrip().startswith(">"):
            add(idx, "looks like a command/code -> fenced code block")
        cands = INLINE_CODE_CAND_RE.findall(strip_inline_code(line))
        if cands and not line.lstrip().startswith("#"):
            add(idx, "inline-code candidates: " + ", ".join(sorted(set(cands))[:6]))
        if (line.strip() and not line.lstrip().startswith(("#", "-", "*", "+", ">", "|"))
                and not ORDERED_RE.match(line) and len(line) > 400):
            add(idx, f"long paragraph ({len(line)} chars) -> split/list?")
        if (idx >= 2 and line.strip() and not line.startswith((" ", "\t")) and not BULLET_RE.match(line)
                and not ORDERED_RE.match(line) and not HEADING_RE.match(line) and not line.lstrip().startswith(("|", ">"))
                and (BULLET_RE.match(lines[idx - 2]) or ORDERED_RE.match(lines[idx - 2]))):
            add(idx, "text glued to previous list item (lazy continuation) -> separate paragraph or part of item?")
    # ---- critique of structures the author already wrote
    in_fence = False
    tbl = []
    for idx, line in enumerate(lines + [""], 1):
        fm = FENCE_RE.match(line)
        if fm:
            if not in_fence and not line.strip()[len(fm.group(2)):].strip():
                add(idx, "code fence without language tag -> add one (bash/json/yaml/...)")
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        s_ = line.strip()
        if s_.startswith("|"):
            tbl.append((idx, s_))
            continue
        if tbl:
            rows = [r for r in tbl if not re.fullmatch(r"[|:\-\s]+", r[1])]
            cells = []
            for _, row in rows:
                cells += [c.strip() for c in row.strip("|").split("|")]
            ncols = len(rows[0][1].strip("|").split("|")) if rows else 0
            if len(rows) <= 2:
                add(tbl[0][0], "table with a single data row -> bold-label list or plain sentence?")
            if ncols == 1:
                add(tbl[0][0], "single-column table -> plain list")
            if cells and max(map(len, cells)) > 120:
                add(tbl[0][0], "table has very long cells -> bold-label list / subsections?")
            if rows and len(rows) > 3:
                for col in range(ncols):
                    vals = [r.strip("|").split("|")[col].strip() for _, r in rows[1:] if len(r.strip("|").split("|")) > col]
                    if vals and len(set(vals)) == 1:
                        add(tbl[0][0], f"table column {col + 1} has the same value in every row -> drop column, state once?")
            tbl = []
        if re.fullmatch(r"(\*\*|__)[^*_]{2,80}(\*\*|__):?", s_):
            add(idx, "bold line used as a heading -> real heading")
        if HEADING_RE.match(line) and HEADING_RE.match(line).group(2).endswith(":"):
            add(idx, "heading ends with ':' -> drop colon")
        if s_ and not s_.startswith(("#", "|")):
            bolds = len(re.findall(r"\*\*[^*]+\*\*", line))
            if bolds >= 3 and not BULLET_RE.match(line):
                add(idx, f"{bolds} bold spans in one line -> too much emphasis")
        ind = re.match(r"^\s*", line).group(0)
        if (BULLET_RE.match(line) or ORDERED_RE.match(line)) and len(ind) >= 6:
            add(idx, "list nested 4+ levels -> flatten / table / subheadings?")

    if h1 == 0 and levels:
        add(1, "no H1 title")
    elif h1 > 1:
        add(1, f"{h1} H1 headings (usually one)")

    # list runs
    for start, run in blocks_of(lines):
        items = top_items(run)
        k = len(items)
        nested = any(l.startswith(" ") for l in run)
        kv = [it for it in items if KV_RE.match("- " + it)]
        if k >= 2 and len(kv) >= max(2, int(0.75 * k)):
            keys = [KV_RE.match("- " + it).group(1).strip() for it in kv]
            vals = [KV_RE.match("- " + it).group(2) for it in kv]
            avg = sum(map(len, vals)) / len(vals)
            hint = "2-col table" if avg < 80 else "bold-label list (values long)"
            add(start, f"{k} items 'Key: value' ({', '.join(keys[:4])}...) -> {hint}")
        else:
            done = False
            for sep in SEP_CANDIDATES:
                counts = [strip_inline_code(it).count(sep) for it in items]
                # find runs of >=3 consecutive items with identical non-zero separator count
                j = 0
                while j < k and not done:
                    e = j
                    while e + 1 < k and counts[e + 1] == counts[j]:
                        e += 1
                    if counts[j] >= 1 and e - j + 1 >= 3:
                        span = "" if (j == 0 and e == k - 1) else f" (items {j + 1}-{e + 1})"
                        add(start, f"{e - j + 1} items with {counts[j] + 1} fields split by '{sep.strip() or sep}'{span} -> table")
                        done = True
                    j = e + 1
                if done:
                    break
        if nested and k >= 2:
            subs_per = []
            cur = None
            for l in run:
                if not l.startswith(" "):
                    cur = []; subs_per.append(cur)
                elif cur is not None:
                    m = BULLET_RE.match(l) or ORDERED_RE.match(l)
                    if m:
                        cur.append(m.group(m.lastindex))
            kv_subs = [[KV_RE.match("- " + s).group(1).strip().lower() for s in sub if KV_RE.match("- " + s)] for sub in subs_per]
            if len(subs_per) >= 2 and all(kv_subs) and len({tuple(x) for x in kv_subs}) <= 2:
                add(start, f"{len(subs_per)} items each with sub-fields {kv_subs[0]} -> table (item | fields...)")
        if any(TASK_HINT_RE.match("- " + it) for it in items):
            add(start, "TODO/checkbox-like items -> task list '- [ ]' / '- [x]'")
        if sum(bool(STEP_RE.match("- " + it)) for it in items) >= 2:
            add(start, "sequential steps in bullets -> numbered list")
        if k >= 12 and not nested:
            add(start, f"long flat list ({k} items) -> group under subheadings / columns table?")

    # consecutive plain lines that look like a pseudo-table (aligned with tabs/multi-spaces)
    run = []
    for idx, line in enumerate(lines + [""], 1):
        if line.strip() and re.search(r"\S( {2,}|\t)\S", line) and not line.startswith((" ", "\t")):
            run.append(idx)
        else:
            if len(run) >= 2:
                add(run[0], f"{len(run)} lines aligned with spaces/tabs -> table")
            run = []

    rep.sort()
    return rep


# ---------------------------------------------------------------- main
def run(path: str) -> None:
    with open(path, encoding="utf-8") as f:
        lines = f.read().splitlines()
    new, changes = normalize(lines)
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(new) + "\n")
    print(f"== {path}")
    if changes:
        print("auto-fixed: " + "; ".join(f"{k} x{v}" for k, v in changes.items()))
    for ln, msg in analyze(new):
        print(f"L{ln}: {msg}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for p in sys.argv[1:]:
        run(p)
