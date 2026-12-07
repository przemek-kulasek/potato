#!/usr/bin/env python3
"""Build the potato Claude Code plugin (plugin/) from the repo copy in .claude/ (stdlib only).

Usage: build_plugin.py [--check]   (run from anywhere; the repo root is found from this file)

The repo copy in .claude/ is the one source. This script deletes plugin/ and rebuilds it:
  .claude/skills/potato-X/       -> plugin/skills/X/ (the router `potato` keeps its name)
  .claude/rules/, output-styles/ -> plugin/rules/, plugin/output-styles/
  .claude/hooks/*.py             -> plugin/hooks/
  .claude/workflows/potato-flow.js -> plugin/workflows/flow.js (meta.name 'flow', spectool via potato-spectool)
  packaging/plugin.json          -> plugin/.claude-plugin/plugin.json
  packaging/hooks.json           -> plugin/hooks/hooks.json
  packaging/bin/, packaging/evals/ -> plugin/bin/, plugin/evals/
Text files (.md, .py, .js) get the plugin names: a skill folder in a path (`../potato-spec`) becomes
`../spec`, any other skill or workflow name (`/potato-spec`) becomes `/potato:spec`, and the `name:`
line of each SKILL.md becomes the short name.

--check builds into a temp folder and compares names, bytes and the executable bit with plugin/.
It prints each difference and exits 1, else prints `plugin/ is up to date` and exits 0.
"""
import collections.abc
import filecmp
import os
import re
import shutil
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, ".claude")
PACKAGING = os.path.join(ROOT, "packaging")
OUT = os.path.join(ROOT, "plugin")
TEXT = (".md", ".py", ".js")
SKIP = {"__pycache__"}
WORKFLOW = "potato-flow.js"
WORKFLOW_EDITS = (
    ("name: 'potato-flow'", "name: 'flow'"),
    ("python3 .claude/skills/potato-spec/scripts/spectool.py", "potato-spectool"),
)


def skill_folders() -> list:
    root = os.path.join(SRC, "skills")
    return sorted(d for d in os.listdir(root)
                  if (d == "potato" or d.startswith("potato-")) and os.path.isdir(os.path.join(root, d)))


def short(folder: str) -> str:
    return "potato" if folder == "potato" else folder[len("potato-"):]


def make_rewriter(names: list) -> collections.abc.Callable[[str], str]:
    # Longest first, so potato-format-md wins over potato-fix.
    alt = "|".join(re.escape(n) for n in sorted(names, key=len, reverse=True))
    path = re.compile(r'(\.\./|"\.\.",\s*")potato-(' + alt + r')(?![\w-])')
    dynamic = re.compile(r"(?<![\w-])potato-(?=\$?\{|<)")
    name = re.compile(r"(?<![\w-])potato-(" + alt + r")(?![\w-]|\.(?:js|py|md)\b)")

    def rewrite(text: str) -> str:
        text = path.sub(r"\1\2", text)
        text = dynamic.sub("potato:", text)
        return name.sub(r"potato:\1", text)
    return rewrite


def copy_file(src: str, dst: str, transform: collections.abc.Callable[[str], str] | None = None) -> None:
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if transform and src.endswith(TEXT):
        with open(src, encoding="utf-8") as f:
            text = transform(f.read())
        with open(dst, "w", encoding="utf-8", newline="") as f:
            f.write(text)
    else:
        shutil.copyfile(src, dst)
    shutil.copymode(src, dst)


def copy_tree(src: str, dst: str, transform: collections.abc.Callable[[str], str] | None = None,
              only: str = "") -> None:
    for base, dirs, files in os.walk(src):
        dirs[:] = sorted(d for d in dirs if d not in SKIP)
        for name in sorted(files):
            if only and not name.endswith(only):
                continue
            path = os.path.join(base, name)
            copy_file(path, os.path.join(dst, os.path.relpath(path, src)), transform)


def build(dest: str) -> None:
    folders = skill_folders()
    rewrite = make_rewriter([short(f) for f in folders if f != "potato"] + ["flow"])
    for folder in folders:
        def skill_text(text, name=short(folder)):
            text = re.sub(r"(?m)\A(---\n(?:.*\n)*?)name: potato-[\w-]+$", r"\1name: " + name, text)
            return rewrite(text)
        copy_tree(os.path.join(SRC, "skills", folder), os.path.join(dest, "skills", short(folder)), skill_text)
    copy_tree(os.path.join(SRC, "rules"), os.path.join(dest, "rules"), rewrite)
    copy_tree(os.path.join(SRC, "output-styles"), os.path.join(dest, "output-styles"), rewrite)
    copy_tree(os.path.join(SRC, "hooks"), os.path.join(dest, "hooks"), rewrite, only=".py")

    def workflow_text(text):
        for old, new in WORKFLOW_EDITS:
            if old not in text:
                raise SystemExit(f"build_plugin: '{old}' not found in .claude/workflows/{WORKFLOW}")
            text = text.replace(old, new)
        return rewrite(text)
    copy_file(os.path.join(SRC, "workflows", WORKFLOW), os.path.join(dest, "workflows", "flow.js"), workflow_text)

    copy_file(os.path.join(PACKAGING, "plugin.json"), os.path.join(dest, ".claude-plugin", "plugin.json"))
    copy_file(os.path.join(PACKAGING, "hooks.json"), os.path.join(dest, "hooks", "hooks.json"))
    copy_tree(os.path.join(PACKAGING, "bin"), os.path.join(dest, "bin"))
    copy_tree(os.path.join(PACKAGING, "evals"), os.path.join(dest, "evals"))


def files(root: str) -> set:
    found = set()
    for base, dirs, names in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP]
        found.update(os.path.relpath(os.path.join(base, n), root) for n in names)
    return found


def differences(fresh: str, current: str) -> list:
    have, want = files(current), files(fresh)
    out = [f"extra: plugin/{p}" for p in sorted(have - want)]
    out += [f"missing: plugin/{p}" for p in sorted(want - have)]
    for p in sorted(have & want):
        a, b = os.path.join(fresh, p), os.path.join(current, p)
        if not filecmp.cmp(a, b, shallow=False):
            out.append(f"differs: plugin/{p}")
        elif os.access(a, os.X_OK) != os.access(b, os.X_OK):
            out.append(f"mode differs: plugin/{p}")
    return out


def main(argv: list) -> int:
    if argv not in ([], ["--check"]):
        print(__doc__.strip(), file=sys.stderr)
        return 2
    if argv == ["--check"]:
        with tempfile.TemporaryDirectory() as tmp:
            build(tmp)
            diff = differences(tmp, OUT) if os.path.isdir(OUT) else ["missing: plugin/"]
        for line in diff:
            print(line)
        if diff:
            print("plugin/ is stale: run python3 scripts/build_plugin.py")
            return 1
        print("plugin/ is up to date")
        return 0
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    build(OUT)
    print(f"built plugin/ ({len(files(OUT))} files)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
