#!/usr/bin/env python3
"""PreToolUse hook (Bash): ask before committing on, or pushing to, main/master.

Reads the hook JSON on stdin. When the command runs `git commit` while the current branch
is main/master, or `git push` from main/master or to a main/master ref, it returns
permissionDecision "ask" so the user confirms in the permission prompt. Otherwise it prints
nothing and exits 0 (no effect). Never blocks on its own errors.
"""
import json
import re
import subprocess
import sys

PROTECTED = {"main", "master"}
GIT_CMD = re.compile(r"(?:^|[;&|(\s])git\b([^;&|]*)")


def branch(cwd):
    try:
        out = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=cwd,
                             capture_output=True, text=True, timeout=5)
        return out.stdout.strip()
    except Exception:
        return ""


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        return 0
    command = (data.get("tool_input") or {}).get("command") or ""
    cwd = data.get("cwd") or None
    reason = None
    for m in GIT_CMD.finditer(command):
        args = m.group(1)
        words = args.split()
        if "commit" in words or "push" in words:
            current = branch(cwd)
            if "commit" in words and current in PROTECTED:
                reason = f"git commit on protected branch '{current}'"
            elif "push" in words and (current in PROTECTED or re.search(r"(^|[\s:])(main|master)\b", args)):
                reason = f"git push to a protected branch (current: '{current}')"
        if reason:
            break
    if reason:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "ask",
            "permissionDecisionReason": f"{reason}. Commit or push to main only when the user said so.",
        }}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
