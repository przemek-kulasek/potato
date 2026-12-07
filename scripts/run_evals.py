#!/usr/bin/env python3
"""Run the potato evals and write one report (stdlib only).

Usage: run_evals.py [skills|build|all] [--runs N] [--max-cost-usd C] [--out DIR] [--case GLOB]
                    [--no-baseline] [--build-timeout-min M]

  skills  run the eval cases in plugin/evals/ with `claude plugin eval` (with and without potato),
          then the direct cases in plugin/evals/_direct/*.json (see run_direct)
  build   build the wordcount app from packaging/evals/_fixtures/build-wordcount at level 3 with
          `claude -p "/potato:flow --level 3"` in a scratch git repo, grade it and measure it
  all     skills, then build with what is left of the cost cap (default)

  --runs N            runs per skill case (default 1); use 3 before keeping a change
  --max-cost-usd C    cost cap for the whole run; on reaching it the run stops and reports partial results
  --out DIR           results folder (default .eval-results/<timestamp>/)
  --case GLOB         only the skill and direct cases whose name matches GLOB
  --no-baseline       skip the run without potato (half the usage; baseline fields are empty)
  --build-timeout-min wall time limit for the build (default 45)

Writes <out>/report.json:
  {runs, cap_usd, spent_usd,
   skills: {cases: {name: score}, mean, baseline_mean, baseline: {name: score}, partial, spent_usd,
            tokens: {name: mean tokens per run with potato}, tokens_total, wall_seconds},
   build: {pass, finished, note, grade, spent_usd,
           metrics: {tokens, wall_seconds, agents, review_rounds, questions}}}
Direct cases need what the eval sandbox blocks (git, scripts that write files). Each JSON file
gives kind, fixture, scaffold mode, prompt, allowed_tools and timeout_min; the case is scaffolded in a
scratch folder, run with `claude -p` (with --plugin-dir, and without it for the baseline) and graded
with `evalgrade.py KIND` after the run. Score: half for the grade, half for the skill firing (the
baseline is scored on the grade alone, as `claude plugin eval` does). Their results merge into skills.
Transcripts: <out>/skills/traces/<case>-<arm>-<n>.jsonl, <out>/build/stream.jsonl, and the built
project in <out>/build/project/. Run plugin/ is never changed; build_plugin.py first if packaging/ changed.
"""
import argparse
import datetime
import fnmatch
import glob
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLUGIN = os.path.join(ROOT, "plugin")
EVALS = os.path.join(PLUGIN, "evals")
DIRECT = os.path.join(EVALS, "_direct")
SCAFFOLD = os.path.join(EVALS, "_shared", "scaffold.sh")
BUILD_FIXTURE = os.path.join(EVALS, "_fixtures", "build-wordcount")
GRADER = os.path.join(EVALS, "_shared", "evalgrade.py")
ALLOW_EVAL = "Bash,Write,Edit"
ALLOW_BUILD = "Bash,Read,Write,Edit,Glob,Grep,Skill,Workflow,Agent"
BUILD_PROMPT = "/potato:flow --level 3"
PARTIAL_EXIT = 2
METRICS = ("tokens", "wall_seconds", "agents", "review_rounds", "questions")


def mean(values: list) -> float:
    return round(sum(values) / len(values), 3) if values else 0.0


def remove_tree(path: str) -> None:
    """Remove a folder `claude plugin eval --keep-temp` made read-only."""
    os.chmod(path, stat.S_IRWXU)
    for base, dirs, _ in os.walk(path):  # top-down: each folder is opened before os.walk enters it
        for d in dirs:
            os.chmod(os.path.join(base, d), stat.S_IRWXU)
    shutil.rmtree(path, ignore_errors=True)


def keep_traces(result: dict, dest: str) -> None:
    os.makedirs(dest, exist_ok=True)
    for case in result.get("cases", []):
        for arm, runs in case.get("arms", {}).items():
            for n, run in enumerate(runs, 1):
                trace = run.get("tracePath") or ""
                if os.path.isfile(trace):
                    shutil.copyfile(trace, os.path.join(dest, f"{case['name']}-{arm}-{n}.jsonl"))
                temp = os.path.dirname(os.path.dirname(trace))
                if os.path.basename(temp).startswith("claude-eval-") and os.path.isdir(temp):
                    remove_tree(temp)


USAGE_KEYS = ("inputTokens", "outputTokens", "cacheReadInputTokens", "cacheCreationInputTokens")


def usage_tokens(usage: dict) -> int:
    """Input, output and cache tokens of a result event's modelUsage."""
    total = 0
    for model in usage.values():
        total += sum(model.get(key, 0) for key in USAGE_KEYS)
    return total


def trace_tokens(path: str) -> int:
    """Tokens of one run, from the result event at the end of its trace."""
    tokens = 0
    with open(path, encoding="utf-8") as f:
        for line in f:
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue
            if event.get("type") == "result":
                tokens = usage_tokens(event.get("modelUsage") or {})
    return tokens


def case_tokens(result: dict, traces: str) -> dict:
    """Mean tokens per run of the with-potato arm of each case, from the kept traces."""
    tokens = {}
    for case in result.get("cases", []):
        runs = case.get("arms", {}).get("with") or []
        paths = [os.path.join(traces, f"{case['name']}-with-{n}.jsonl") for n in range(1, len(runs) + 1)]
        counts = [trace_tokens(p) for p in paths if os.path.isfile(p)]
        if counts:
            tokens[case["name"]] = round(sum(counts) / len(counts))
    return tokens


def skill_summary(result: dict) -> dict:
    cases, baseline = {}, {}
    for case in result.get("cases", []):
        arms = case.get("arms", {})
        if arms.get("with"):
            cases[case["name"]] = mean([r.get("score") or 0 for r in arms["with"]])
        if arms.get("without"):
            baseline[case["name"]] = mean([r.get("score") or 0 for r in arms["without"]])
    return {"cases": cases, "mean": mean(list(cases.values())), "baseline": baseline,
            "baseline_mean": mean(list(baseline.values())) if baseline else None,
            "partial": bool(result.get("partial")), "spent_usd": round(result.get("costUsd") or 0, 4)}


def run_skills(out: str, runs: int, cap: float | None, case: str | None, baseline: bool = True) -> dict:
    dest = os.path.join(out, "skills")
    os.makedirs(dest, exist_ok=True)
    result_path = os.path.join(dest, "result.json")
    cmd = ["claude", "plugin", "eval", PLUGIN, "--trust-plugin", "--scaffold", "--allow-tools", ALLOW_EVAL,
           "--runs", str(runs), "--ablation", "with-without" if baseline else "none", "--no-publish", "--keep-temp",
           "--output-dir", dest, "--json", result_path]
    if cap is not None:
        cmd += ["--max-cost-usd", str(cap)]
    if case:
        cmd += ["--case", case]
    with open(os.path.join(dest, "eval.log"), "w", encoding="utf-8") as log:
        code = subprocess.run(cmd, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT, check=False).returncode
    if not os.path.isfile(result_path):
        raise SystemExit(f"run_evals: claude plugin eval wrote no result (exit {code}); see {dest}/eval.log")
    with open(result_path, encoding="utf-8") as f:
        result = json.load(f)
    traces = os.path.join(dest, "traces")
    keep_traces(result, traces)
    summary = skill_summary(result)
    summary["tokens"] = case_tokens(result, traces)
    summary["tokens_total"] = sum(summary["tokens"].values())
    summary["wall_seconds"] = result.get("durationSeconds") or 0
    summary["partial"] = summary["partial"] or code == PARTIAL_EXIT
    return summary


def skill_fired(stream: str, skill: str) -> bool:
    """True when the run called the Skill tool for this skill."""
    with open(stream, encoding="utf-8") as f:
        for line in f:
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue
            for block in event.get("message", {}).get("content", []) if event.get("type") == "assistant" else []:
                if block.get("type") == "tool_use" and block.get("name") == "Skill" \
                        and skill in json.dumps(block.get("input", {})):
                    return True
    return False


def direct_run(case: dict, stream: str, with_plugin: bool, cap: float | None) -> tuple[float, int, float]:
    """(score, tokens, spent USD) of one run of a direct case in a scratch folder."""
    work = tempfile.mkdtemp(prefix="potato-direct-eval-")
    try:
        subprocess.run(["bash", SCAFFOLD, case["fixture"], case["mode"]], cwd=work, check=True, capture_output=True)
        cmd = ["claude", "-p", case["prompt"], "--output-format", "stream-json", "--verbose",
               "--allowedTools", case["allowed_tools"]]
        if with_plugin:
            cmd += ["--plugin-dir", PLUGIN]
        if cap is not None:
            cmd += ["--max-budget-usd", str(cap)]
        with open(stream, "w", encoding="utf-8") as so:
            try:
                subprocess.run(cmd, cwd=work, stdout=so, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL,
                               timeout=case.get("timeout_min", 15) * 60, check=False)
            except subprocess.TimeoutExpired:
                pass
        res = subprocess.run([sys.executable, GRADER, case["kind"], work], capture_output=True, text=True, check=False)
        with open(stream, "a", encoding="utf-8") as so:
            so.write(json.dumps({"type": "grade", "grade": res.stdout.strip() or res.stderr.strip()}) + "\n")
    finally:
        shutil.rmtree(work, ignore_errors=True)
    m = stream_metrics(stream)
    passed = res.returncode == 0
    if not with_plugin:
        return float(passed), m["tokens"], m["spent_usd"]
    return (passed + skill_fired(stream, f"potato:{case['kind']}")) / 2, m["tokens"], m["spent_usd"]


def run_direct(out: str, runs: int, cap: float | None, case_glob: str | None, baseline: bool) -> dict:
    """Run the direct cases; same fields as skill_summary, plus tokens."""
    traces = os.path.join(out, "skills", "traces")
    os.makedirs(traces, exist_ok=True)
    summary = {"cases": {}, "baseline": {}, "tokens": {}, "spent_usd": 0.0, "partial": False}
    arms = [("with", True)] + ([("without", False)] if baseline else [])
    for path in sorted(glob.glob(os.path.join(DIRECT, "*.json"))):
        name = os.path.basename(path)[:-len(".json")]
        if case_glob and not fnmatch.fnmatch(name, case_glob):
            continue
        with open(path, encoding="utf-8") as f:
            case = json.load(f)
        for arm, with_plugin in arms:
            scores, tokens = [], []
            for n in range(1, runs + 1):
                left = None if cap is None else round(cap - summary["spent_usd"], 2)
                if left is not None and left <= 0:
                    summary["partial"] = True
                    break
                stream = os.path.join(traces, f"{name}-{arm}-{n}.jsonl")
                score, used, spent = direct_run(case, stream, with_plugin, left)
                scores.append(score)
                tokens.append(used)
                summary["spent_usd"] = round(summary["spent_usd"] + spent, 4)
            if scores:
                summary["cases" if with_plugin else "baseline"][name] = mean(scores)
            if scores and with_plugin:
                summary["tokens"][name] = round(sum(tokens) / len(tokens))
    return summary


def merge_direct(skills: dict, direct: dict) -> dict:
    """Skills summary with the direct cases added and the means recomputed."""
    skills["cases"].update(direct["cases"])
    skills["baseline"].update(direct["baseline"])
    skills["tokens"].update(direct["tokens"])
    skills["tokens_total"] = sum(skills["tokens"].values())
    skills["mean"] = mean(list(skills["cases"].values()))
    skills["baseline_mean"] = mean(list(skills["baseline"].values())) if skills["baseline"] else None
    skills["spent_usd"] = round(skills["spent_usd"] + direct["spent_usd"], 4)
    skills["partial"] = skills["partial"] or direct["partial"]
    return skills


def stream_metrics(path: str) -> dict:
    """Tokens, agents, review rounds, questions, spend and finish state from a stream-json file."""
    m = {"tokens": 0, "agents": 0, "review_rounds": 0, "questions": 0, "spent_usd": 0.0,
         "result": "", "workflow": ""}
    agents = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue
            kind = event.get("type")
            if kind == "assistant":
                for block in event.get("message", {}).get("content", []):
                    if block.get("type") == "tool_use" and block.get("name") == "AskUserQuestion":
                        m["questions"] += 1
            elif kind == "system" and event.get("subtype") == "task_notification":
                m["workflow"] = event.get("status", "")
                agents = [a for a in event.get("workflow_progress", []) if a.get("type") == "workflow_agent"]
            elif kind == "result":
                m["result"] = event.get("subtype", "")
                m["spent_usd"] = round(event.get("total_cost_usd") or 0, 4)
                m["tokens"] = usage_tokens(event.get("modelUsage") or {})
    m["agents"] = len(agents)
    m["review_rounds"] = sum(1 for a in agents if str(a.get("label", "")).endswith(" review"))
    m["questions"] += sum(1 for a in agents if '"status":"question"' in str(a.get("resultPreview", "")))
    return m


def git(cwd: str, *args: str) -> None:
    subprocess.run(["git", "-c", "user.name=eval", "-c", "user.email=eval@example.invalid",
                    "-c", "init.defaultBranch=main", *args], cwd=cwd, check=True, capture_output=True)


def empty_build(note: str) -> dict:
    return {"pass": False, "finished": False, "note": note, "grade": "", "spent_usd": 0.0,
            "metrics": {k: 0 for k in METRICS}}


def run_build(out: str, cap: float | None, timeout_min: float) -> dict:
    if cap is not None and cap <= 0:
        return empty_build("not run, cap reached")
    dest = os.path.join(out, "build")
    os.makedirs(dest, exist_ok=True)
    work = tempfile.mkdtemp(prefix="potato-build-eval-")
    try:
        project = os.path.join(work, "wordcount")
        # The grading inputs stay out of the agent's view until the build ends.
        shutil.copytree(BUILD_FIXTURE, project, ignore=shutil.ignore_patterns(".eval"))
        git(project, "init", "-q")
        git(project, "add", "-A")
        git(project, "commit", "-qm", "chore: wordcount brief")
        cmd = ["claude", "-p", BUILD_PROMPT, "--plugin-dir", PLUGIN, "--output-format", "stream-json",
               "--verbose", "--allowedTools", ALLOW_BUILD]
        if cap is not None:
            cmd += ["--max-budget-usd", str(cap)]
        stream = os.path.join(dest, "stream.jsonl")
        start = time.monotonic()
        timed_out = False
        with open(stream, "w", encoding="utf-8") as so, open(os.path.join(dest, "stderr.txt"), "w", encoding="utf-8") as se:
            proc = subprocess.Popen(cmd, cwd=project, stdout=so, stderr=se, stdin=subprocess.DEVNULL)
            try:
                code = proc.wait(timeout=timeout_min * 60)
            except subprocess.TimeoutExpired:
                proc.kill()
                code = proc.wait()
                timed_out = True
        wall = round(time.monotonic() - start, 1)
        m = stream_metrics(stream)
        finished = not timed_out and code == 0 and m["result"] == "success" and m["workflow"] == "completed"
        shutil.copytree(os.path.join(BUILD_FIXTURE, ".eval"), os.path.join(project, ".eval"), dirs_exist_ok=True)
        res = subprocess.run([sys.executable, GRADER, "build", project], capture_output=True, text=True, check=False)
        grade = res.stdout.strip() or res.stderr.strip()
        shutil.copytree(project, os.path.join(dest, "project"), ignore=shutil.ignore_patterns(".git", "__pycache__"),
                        dirs_exist_ok=True)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    if timed_out:
        note = f"build not finished (timeout {timeout_min} min)"
    elif not finished:
        note = "build not finished (cap reached)" if m["result"].startswith("error_max_budget") \
            else f"build not finished ({m['result'] or 'no result'}, exit {code})"
    else:
        note = "finished"
    metrics = {"tokens": m["tokens"], "wall_seconds": wall, "agents": m["agents"],
               "review_rounds": m["review_rounds"], "questions": m["questions"]}
    return {"pass": finished and res.returncode == 0, "finished": finished, "note": note, "grade": grade,
            "spent_usd": m["spent_usd"], "metrics": metrics}


def print_summary(report: dict) -> None:
    print(f"runs: {report['runs']}  cap: {report['cap_usd']}  spent: {report['spent_usd']} USD")
    skills = report.get("skills")
    if skills:
        for name, score in skills["cases"].items():
            base = skills["baseline"].get(name)
            tokens = skills.get("tokens", {}).get(name)
            print(f"  {name:<12} {score:.2f}" + (f"   without potato {base:.2f}" if base is not None else "")
                  + (f"   tokens {tokens}" if tokens is not None else ""))
        base = skills["baseline_mean"]
        print(f"skills: mean {skills['mean']:.2f} with potato, "
              f"{'n/a' if base is None else f'{base:.2f}'} without" + ("  (partial, cap reached)" if skills["partial"] else ""))
        print(f"skills: tokens {skills.get('tokens_total', 0)} with potato, wall {skills.get('wall_seconds', 0)} s")
    build = report.get("build")
    if build:
        print(f"build: {'pass' if build['pass'] else 'fail'}, {build['note']}" + (f"  {build['grade']}" if build["grade"] else ""))
        for key in METRICS:
            print(f"  {key:<14} {build['metrics'][key]}")


def main(argv: list) -> int:
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("command", nargs="?", default="all", choices=["skills", "build", "all"])
    parser.add_argument("--runs", type=int, default=1)
    parser.add_argument("--max-cost-usd", type=float, default=None)
    parser.add_argument("--out", default=None)
    parser.add_argument("--case", default=None)
    parser.add_argument("--build-timeout-min", type=float, default=45)
    parser.add_argument("--no-baseline", action="store_true")
    parser.add_argument("-h", "--help", action="store_true")
    try:
        args = parser.parse_args(argv)
    except SystemExit:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    if args.help or args.runs < 1:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    if not os.path.isfile(GRADER):
        print("run_evals: plugin/evals is missing; run python3 scripts/build_plugin.py", file=sys.stderr)
        return 2
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    out = os.path.abspath(args.out or os.path.join(ROOT, ".eval-results", stamp))
    os.makedirs(out, exist_ok=True)
    report = {"runs": args.runs, "cap_usd": args.max_cost_usd, "spent_usd": 0.0, "skills": None, "build": None}
    if args.command in ("skills", "all"):
        skills = run_skills(out, args.runs, args.max_cost_usd, args.case, not args.no_baseline)
        cap = None if args.max_cost_usd is None else round(args.max_cost_usd - skills["spent_usd"], 2)
        direct = run_direct(out, args.runs, cap, args.case, not args.no_baseline)
        report["skills"] = merge_direct(skills, direct)
        report["spent_usd"] += report["skills"]["spent_usd"]
    if args.command in ("build", "all"):
        cap = args.max_cost_usd
        if cap is not None:
            cap = round(cap - report["spent_usd"], 2)
        if report["skills"] and report["skills"]["partial"]:
            cap = 0
        report["build"] = run_build(out, cap, args.build_timeout_min)
        report["spent_usd"] += report["build"]["spent_usd"]
    report["spent_usd"] = round(report["spent_usd"], 4)
    with open(os.path.join(out, "report.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print_summary(report)
    print(f"report: {os.path.join(out, 'report.json')}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
