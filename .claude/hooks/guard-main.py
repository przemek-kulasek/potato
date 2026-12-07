#!/usr/bin/env python3
"""PreToolUse hook (Bash): ask before committing on, or pushing to, main/master.

Reads the hook JSON on stdin. When the command runs `git commit` while the current branch
is main/master, or `git push` from main/master, to a main/master ref (`main`, `HEAD:main`,
`refs/heads/main`), or with no refspec while the branch's upstream is main/master, it returns
permissionDecision "ask" so the user confirms in the permission prompt. Otherwise it prints
nothing and exits 0 (no effect). Never blocks on its own errors.
"""
import json
import re
import subprocess
import sys

PROTECTED = {"main", "master"}
GIT_CMD = re.compile(r"(?:^|[;&|(\s])git\b([^;&|]*)")


# a main/master target: the bare word, after a colon (HEAD:main) or as refs/heads/main
TARGET = re.compile(r"(?:^|[\s:])(?:refs/heads/)?(?:main|master)(?![\w./-])")


def git_out(cwd: str | None, *args: str) -> str:
    try:
        out = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return ""
    return out.stdout.strip() if out.returncode == 0 else ""


def branch(cwd: str | None) -> str:
    return git_out(cwd, "rev-parse", "--abbrev-ref", "HEAD")


def upstream_branch(cwd: str | None) -> str:
    """Branch name of the current branch's upstream (origin/main -> main); "" when there is none."""
    up = git_out(cwd, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}")
    return up.split("/", 1)[1] if "/" in up else up


def push_reason(args: str, cwd: str | None) -> str | None:
    current = branch(cwd)
    if current in PROTECTED or TARGET.search(args):
        return f"git push to a protected branch (current: '{current}')"
    words = args.split()
    positional = [w for w in words[words.index("push") + 1:] if not w.startswith("-")]
    if len(positional) <= 1 and upstream_branch(cwd) in PROTECTED:
        return f"git push from '{current}' to its upstream, a protected branch"
    return None


def main() -> int:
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
        current = branch(cwd) if "commit" in words else ""
        if current in PROTECTED:
            reason = f"git commit on protected branch '{current}'"
        elif "push" in words:
            reason = push_reason(args, cwd)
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
