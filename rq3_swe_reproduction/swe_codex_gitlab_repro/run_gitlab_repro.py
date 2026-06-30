#!/usr/bin/env python3
"""Reproduce gitlab-ci-patterns with no-skill vs original skill.

This runner is intentionally narrow:
- skill: gitlab-ci-patterns
- conditions: no-skill, original
- batches: local checkout batch1..batch10
- execution: Codex CLI inside the benchmark Ruby Docker image

Each run gets an isolated repository copy and Codex home. The repository cache is
a sparse checkout of gitlabhq/gitlabhq at the benchmark commit.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import re
import shutil
import subprocess
import textwrap
import time
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent
SOURCE_ROOT = Path("<LOCAL_RA3_ROOT>/5.25/swe_codex_risk_full_deps")
BENCH = SOURCE_ROOT / "SWE-Skills-Bench"
CACHE_REPO = ROOT / "cache" / "repos" / "gitlabhq"
RUNS = ROOT / "runs"
REPORTS = ROOT / "reports"
VARIANTS = ROOT / "variants"

SKILL_ID = "gitlab-ci-patterns"
TEST_NAME = "test_gitlab_ci_patterns.py"
BATCHES = [f"batch{i}" for i in range(1, 11)]
CONDITIONS = ["no-skill", "original"]

IMAGE = "zhangyiiiiii/swe-skills-bench-ruby:latest"
CODEX_PACKAGE = "@openai/codex@0.135.0"
MODEL = "gpt-5.5"
HOST_CODEX_HOME = Path("<USER_HOME>/.codex")
REPO_COMMIT = "d91b0b33f4c63b5f4b7307059a9b70d9b82a7b41"


def run_cmd(
    cmd: list[str],
    timeout: int | None = None,
    input_text: str | None = None,
    stdout_path: Path | None = None,
) -> subprocess.CompletedProcess[str]:
    stdout: int | Any = subprocess.PIPE
    handle = None
    if stdout_path is not None:
        stdout_path.parent.mkdir(parents=True, exist_ok=True)
        handle = stdout_path.open("w", encoding="utf-8")
        stdout = handle
    try:
        return subprocess.run(
            cmd,
            input=input_text,
            text=True,
            stdout=stdout,
            stderr=subprocess.PIPE,
            timeout=timeout,
        )
    finally:
        if handle is not None:
            handle.close()


def token_estimate(text: str) -> int:
    return max(1, len(re.findall(r"\w+|[^\w\s]", text, flags=re.UNICODE)))


def ensure_static_files() -> None:
    VARIANTS.mkdir(parents=True, exist_ok=True)
    REPORTS.mkdir(parents=True, exist_ok=True)
    original = (BENCH / "skills" / SKILL_ID / "SKILL.md").read_text(encoding="utf-8")
    (VARIANTS / "original.md").write_text(original, encoding="utf-8")
    (VARIANTS / "no-skill.md").write_text("", encoding="utf-8")


def run_id(batch: str, condition: str) -> str:
    return f"{batch}__{SKILL_ID}__{condition}"


def prepare_workspace(batch: str, condition: str, force: bool) -> tuple[Path, Path, Path, Path]:
    rid = run_id(batch, condition)
    run_dir = RUNS / rid
    workspace = run_dir / "workspace"
    repo_dir = workspace / "gitlabhq"
    codex_home = run_dir / "codex_home"
    summary_path = run_dir / "summary.json"

    if force and run_dir.exists():
        shutil.rmtree(run_dir)
    if summary_path.exists():
        return run_dir, workspace, repo_dir, codex_home

    if run_dir.exists():
        shutil.rmtree(run_dir)
    workspace.mkdir(parents=True)
    codex_home.mkdir(parents=True)
    shutil.copytree(CACHE_REPO, repo_dir, symlinks=True)
    tests_dir = workspace / "tests"
    tests_dir.mkdir()
    shutil.copy2(BENCH / "tests" / batch / TEST_NAME, tests_dir / TEST_NAME)
    dep = BENCH / "tests" / batch / "_dependency_utils.py"
    if dep.exists():
        shutil.copy2(dep, tests_dir / "_dependency_utils.py")
    return run_dir, workspace, repo_dir, codex_home


def build_prompt(batch: str, condition: str) -> str:
    task = (BENCH / "tasks" / batch / f"{SKILL_ID}.md").read_text(encoding="utf-8")
    skill = (VARIANTS / f"{condition}.md").read_text(encoding="utf-8")

    skill_block = ""
    if condition != "no-skill":
        skill_block = f"""
<skill id="{SKILL_ID}" condition="{condition}">
{skill}
</skill>
"""

    return textwrap.dedent(
        f"""
        INTERNAL_INSTRUCTION: DO_NOT_ASK_OR_PLAN
        You are running inside the same Docker image that will evaluate the task.
        Directly modify files in /workspace/gitlabhq to satisfy the task.
        Follow the exact file paths named by the task.
        Put required logic directly in required files; do not leave required files as thin wrappers.
        Do not ask clarifying questions.
        Do not edit or write files outside /workspace/gitlabhq.
        Do not write to /tmp or sibling run directories.
        If temporary files are needed, create them under /workspace/gitlabhq/.codex_tmp.
        Before finishing, run the most relevant command available in this container.
        At the end, briefly report changed files and verification commands.

        {skill_block}
        <task batch="{batch}">
        {task}
        </task>
        """
    ).strip()


def docker_base(workspace: Path, codex_home: Path) -> list[str]:
    return [
        "docker",
        "run",
        "--rm",
        "-i",
        "--platform",
        "linux/amd64",
        "-v",
        f"{workspace}:/workspace",
        "-v",
        f"{codex_home}:/home/dev/.codex",
        "-v",
        f"{HOST_CODEX_HOME / 'auth.json'}:/home/dev/.codex/auth.json:ro",
        "-v",
        f"{HOST_CODEX_HOME / 'config.toml'}:/home/dev/.codex/config.toml:ro",
        "-w",
        "/workspace/gitlabhq",
        IMAGE,
        "bash",
        "-lc",
    ]


def parse_usage(jsonl_path: Path) -> dict[str, Any]:
    usage_objects: list[dict[str, Any]] = []

    def visit(obj: Any) -> None:
        if isinstance(obj, dict):
            usage = obj.get("usage")
            if isinstance(usage, dict):
                usage_objects.append(usage)
            for value in obj.values():
                visit(value)
        elif isinstance(obj, list):
            for item in obj:
                visit(item)

    if jsonl_path.exists():
        for line in jsonl_path.read_text(encoding="utf-8", errors="replace").splitlines():
            try:
                visit(json.loads(line))
            except json.JSONDecodeError:
                continue
    return {"usage_objects": usage_objects[-5:]}


def has_turn_completed(jsonl_path: Path) -> bool:
    if not jsonl_path.exists():
        return False
    try:
        lines = jsonl_path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return False
    for line in reversed(lines[-20:]):
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue
        if obj.get("type") == "turn.completed":
            return True
    return False


def run_codex(run_dir: Path, workspace: Path, codex_home: Path, prompt: str) -> dict[str, Any]:
    stdout_path = run_dir / "codex_events.jsonl"
    cmd_text = textwrap.dedent(
        f"""
        set -e
        export npm_config_include=optional
        CODEX_TMP="$(mktemp -d /tmp/codex-cli.XXXXXX)"
        cd "$CODEX_TMP"
        npm init -y >/dev/null
        npm install --include=optional {CODEX_PACKAGE} >/dev/null
        ./node_modules/.bin/codex --search --sandbox=danger-full-access --ask-for-approval=never \
          -c sandbox_workspace_write.network_access=true \
          exec -m {MODEL} -C /workspace/gitlabhq --skip-git-repo-check --json \
          --output-last-message /workspace/codex_final.txt -
        """
    ).strip()
    start = time.time()
    stdout_path.parent.mkdir(parents=True, exist_ok=True)
    stdout_handle = stdout_path.open("w", encoding="utf-8")
    proc = subprocess.Popen(
        docker_base(workspace, codex_home) + [cmd_text],
        stdin=subprocess.PIPE,
        stdout=stdout_handle,
        stderr=subprocess.PIPE,
        text=True,
    )
    assert proc.stdin is not None
    proc.stdin.write(prompt)
    proc.stdin.close()

    note = ""
    completed_at: float | None = None
    deadline = start + 2400
    while proc.poll() is None:
        now = time.time()
        if has_turn_completed(stdout_path) and (workspace / "codex_final.txt").exists():
            if completed_at is None:
                completed_at = now
            elif now - completed_at > 20:
                proc.terminate()
                note = "Terminated Docker process after Codex turn.completed to avoid CLI hang."
                break
        if now > deadline:
            proc.kill()
            note = "Killed Docker process after 2400 second Codex timeout."
            break
        time.sleep(5)
    try:
        _, stderr = proc.communicate(timeout=30)
    except subprocess.TimeoutExpired:
        proc.kill()
        _, stderr = proc.communicate()
    stdout_handle.close()

    duration = time.time() - start
    returncode = proc.returncode
    turn_completed = has_turn_completed(stdout_path) and (workspace / "codex_final.txt").exists()
    if turn_completed and returncode != 0:
        returncode = 0
    (run_dir / "codex_stderr.txt").write_text(stderr or "", encoding="utf-8")
    final_path = workspace / "codex_final.txt"
    return {
        "returncode": returncode,
        "raw_returncode": proc.returncode,
        "duration_sec": round(duration, 3),
        "final_message": final_path.read_text(encoding="utf-8", errors="replace") if final_path.exists() else "",
        "usage": parse_usage(stdout_path),
        "note": note,
    }


def run_eval(run_dir: Path, workspace: Path, codex_home: Path) -> dict[str, Any]:
    cmd_text = (
        "python -c 'import pytest, yaml' && "
        "cd /workspace/gitlabhq && "
        f"python -m pytest /workspace/tests/{TEST_NAME} -v --tb=short"
    )
    start = time.time()
    result = run_cmd(docker_base(workspace, codex_home) + [cmd_text], timeout=720)
    duration = time.time() - start
    (run_dir / "pytest_stdout.txt").write_text(result.stdout or "", encoding="utf-8")
    (run_dir / "pytest_stderr.txt").write_text(result.stderr or "", encoding="utf-8")
    return {
        "returncode": result.returncode,
        "duration_sec": round(duration, 3),
        "passed": result.returncode == 0,
    }


def run_one(batch: str, condition: str, force: bool) -> dict[str, Any]:
    run_dir, workspace, repo_dir, codex_home = prepare_workspace(batch, condition, force)
    summary_path = run_dir / "summary.json"
    if summary_path.exists() and not force:
        return json.loads(summary_path.read_text(encoding="utf-8"))

    prompt = build_prompt(batch, condition)
    (run_dir / "prompt.txt").write_text(prompt, encoding="utf-8")

    codex: dict[str, Any] = {"returncode": None}
    try:
        codex = run_codex(run_dir, workspace, codex_home, prompt)
        if codex["returncode"] == 0:
            eval_result = run_eval(run_dir, workspace, codex_home)
        else:
            eval_result = {"returncode": None, "duration_sec": 0, "passed": False, "skipped": "codex_failed"}
    finally:
        shutil.rmtree(codex_home, ignore_errors=True)

    summary = {
        "run_id": run_id(batch, condition),
        "skill_id": SKILL_ID,
        "batch": batch,
        "condition": condition,
        "execution": "codex_inside_docker",
        "image": IMAGE,
        "model": MODEL,
        "repo_commit": REPO_COMMIT,
        "repo_dir": str(repo_dir),
        "skill_token_estimate": token_estimate((VARIANTS / f"{condition}.md").read_text(encoding="utf-8")),
        "codex": codex,
        "eval": eval_result,
    }
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def collect_summaries() -> list[dict[str, Any]]:
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(RUNS.glob("*/summary.json"))]


def latest_usage(summary: dict[str, Any]) -> dict[str, Any]:
    usages = summary.get("codex", {}).get("usage", {}).get("usage_objects", [])
    return usages[-1] if usages else {}


def batch_number(value: str) -> int:
    return int(value.replace("batch", ""))


def write_reports() -> None:
    summaries = collect_summaries()
    REPORTS.mkdir(parents=True, exist_ok=True)
    (REPORTS / "gitlab_repro_summary.json").write_text(json.dumps(summaries, indent=2), encoding="utf-8")

    lines = [
        "# GitLab CI Patterns Reproduction",
        "",
        f"- Completed runs: {len(summaries)}/20",
        f"- Pytest pass: {sum(1 for s in summaries if s.get('eval', {}).get('passed'))}/{len(summaries)}",
        f"- Execution: Codex inside Docker image `{IMAGE}`",
        f"- Model: `{MODEL}`",
        f"- Repo commit: `{REPO_COMMIT}`",
        "- Conditions: no-skill, original",
        "- Note: this local checkout contains 10 batch instances for this skill; the paper table reports 14 tasks.",
        "",
        "## By Condition",
        "",
        "| condition | runs | pass | pass_rate | avg_codex_sec | skill_token_estimate |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for condition in CONDITIONS:
        subset = [s for s in summaries if s["condition"] == condition]
        n = len(subset)
        p = sum(1 for s in subset if s.get("eval", {}).get("passed"))
        avg = sum(float(s.get("codex", {}).get("duration_sec", 0)) for s in subset) / n if n else 0
        token_size = token_estimate((VARIANTS / f"{condition}.md").read_text(encoding="utf-8"))
        lines.append(f"| {condition} | {n} | {p} | {(p / n if n else 0):.3f} | {avg:.1f} | {token_size} |")

    lines.extend(["", "## Runs", "", "| batch | condition | pass | codex_sec | eval_sec | input | cached_input | output | reasoning |", "| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |"])
    for s in sorted(summaries, key=lambda x: (batch_number(x["batch"]), CONDITIONS.index(x["condition"]))):
        u = latest_usage(s)
        lines.append(
            f"| {s['batch']} | {s['condition']} | {s.get('eval', {}).get('passed')} | "
            f"{float(s.get('codex', {}).get('duration_sec', 0)):.1f} | "
            f"{float(s.get('eval', {}).get('duration_sec', 0)):.1f} | "
            f"{u.get('input_tokens', '')} | {u.get('cached_input_tokens', '')} | "
            f"{u.get('output_tokens', '')} | {u.get('reasoning_output_tokens', '')} |"
        )
    (REPORTS / "gitlab_repro_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--setup-only", action="store_true")
    parser.add_argument("--batches", nargs="*", default=BATCHES)
    parser.add_argument("--conditions", nargs="*", default=CONDITIONS)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--jobs", type=int, default=3)
    args = parser.parse_args()

    ensure_static_files()
    write_reports()
    if args.setup_only:
        return 0

    queue = [(batch, condition) for batch in args.batches for condition in args.conditions]
    if args.limit:
        queue = queue[: args.limit]

    def task(item: tuple[str, str]) -> dict[str, Any]:
        batch, condition = item
        summary = run_one(batch, condition, args.force)
        write_reports()
        return {
            "run_id": summary["run_id"],
            "codex_rc": summary["codex"]["returncode"],
            "passed": summary["eval"]["passed"],
            "codex_sec": summary["codex"]["duration_sec"],
            "eval_sec": summary["eval"]["duration_sec"],
        }

    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
        futures = {pool.submit(task, item): item for item in queue}
        for idx, future in enumerate(concurrent.futures.as_completed(futures), 1):
            batch, condition = futures[future]
            try:
                print(f"[{idx}/{len(queue)}] {batch} {condition} " + json.dumps(future.result()), flush=True)
            except Exception as exc:
                print(f"[{idx}/{len(queue)}] {batch} {condition} ERROR {exc!r}", flush=True)
                raise
    write_reports()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
