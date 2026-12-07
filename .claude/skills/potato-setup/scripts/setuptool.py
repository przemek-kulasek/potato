#!/usr/bin/env python3
"""potato-setup helper: copy the potato code rules and a default specs/settings.md into a project.

Usage: setuptool.py [--dry-run]   (run from the project root, stdlib only)

Copies every *.md from the rules folder next to the skills folder (../../../rules from this
script: .claude/rules in the potato repo, rules/ in the plugin) to ./.claude/rules/, and writes
./specs/settings.md with Level 2. A file that already exists is never changed.
Prints one `copied: <path>` or `skipped: <path> (exists)` line per file, then `N copied, M skipped`.
With --dry-run it prints the same lines and writes nothing.
Exit 0 on success, 2 when the rules folder is missing or the arguments are wrong.
"""
import collections.abc
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RULES = os.path.normpath(os.path.join(HERE, "..", "..", "..", "rules"))
SETTINGS = "# potato settings\n\nLevel: 2\n"


def place(target: str, write: collections.abc.Callable[[str], None], dry_run: bool, counts: list) -> None:
    if os.path.exists(target):
        print(f"skipped: {target} (exists)")
        counts[1] += 1
        return
    if not dry_run:
        os.makedirs(os.path.dirname(target), exist_ok=True)
        write(target)
    print(f"copied: {target}")
    counts[0] += 1


def write_text(text: str) -> collections.abc.Callable[[str], None]:
    def write(target: str) -> None:
        with open(target, "w", encoding="utf-8") as f:
            f.write(text)
    return write


def main(argv: list) -> int:
    if any(a != "--dry-run" for a in argv):
        print(__doc__.strip(), file=sys.stderr)
        return 2
    dry_run = "--dry-run" in argv
    if not os.path.isdir(RULES):
        print(f"potato: rules folder not found: {RULES}", file=sys.stderr)
        return 2
    counts = [0, 0]
    for name in sorted(os.listdir(RULES)):
        source = os.path.join(RULES, name)
        if name.endswith(".md") and os.path.isfile(source):
            target = os.path.join(".claude", "rules", name)
            place(target, lambda t, s=source: shutil.copyfile(s, t), dry_run, counts)
    place(os.path.join("specs", "settings.md"), write_text(SETTINGS), dry_run, counts)
    print(f"{counts[0]} copied, {counts[1]} skipped")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
