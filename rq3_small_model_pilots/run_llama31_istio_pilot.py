#!/usr/bin/env python3
"""Pilot Llama 3.1 8B on one Istio SWE-Skills batch."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import textwrap
import time
from pathlib import Path
from typing import Any


ROOT = Path("<LOCAL_RA3_ROOT>")
OUT = ROOT / "6.18" / "llama31_istio_pilot"
BENCH = ROOT / "5.25" / "swe_codex_risk_full_deps" / "SWE-Skills-Bench"
OPENROUTER_CONFIG = Path("<USER_HOME>/.codex-openrouter-llama31-8b/config.toml")
CODEX_PACKAGE = "@openai/codex@0.135.0"
MODEL = "meta-llama/llama-3.1-8b-instruct"
BATCH = "batch1"
CONDITIONS = ["no-skill", "original"]
SKILL_ID = "istio-traffic-management"
REPO_NAME = "istio"
REPO_URL = "https://github.com/istio/istio"
COMMIT = "f9e2236290e696a1ffae4c6c4e41ec3253fafb1e"
IMAGE = "zhangyiiiiii/swe-skills-bench-python:latest"
TEST_FILE = "test_istio_traffic_management.py"


def run_cmd(cmd: list[str], timeout: int | None = None, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout, env=env)


def get_openrouter_key() -> str:
    result = run_cmd(
        ["/usr/bin/security", "find-generic-password", "-a", os.environ["USER"], "-s", "codex-openrouter-api-key", "-w"],
        timeout=30,
    )
    if result.returncode != 0 or not result.stdout.strip():
        raise RuntimeError("OpenRouter key not found in macOS Keychain")
    return result.stdout.strip()


def token_estimate(text: str) -> int:
    return max(1, len(re.findall(r"\w+|[^\w\s]", text, flags=re.UNICODE)))


def ensure_repo() -> Path:
    repo = OUT / "cache" / "repos" / REPO_NAME
    repo.parent.mkdir(parents=True, exist_ok=True)
    if not (repo / ".git").exists():
        result = run_cmd(["git", "clone", "--filter=blob:none", REPO_URL, str(repo)], timeout=3600)
        if result.returncode != 0:
            raise RuntimeError(result.stderr)
    result = run_cmd(["git", "-C", str(repo), "fetch", "--filter=blob:none", "origin", COMMIT], timeout=3600)
    if result.returncode != 0:
        raise RuntimeError(result.stderr)
    result = run_cmd(["git", "-C", str(repo), "checkout", COMMIT], timeout=3600)
    if result.returncode != 0:
        raise RuntimeError(result.stderr)
    return repo


def ensure_variants() -> None:
    variants = OUT / "variants"
    variants.mkdir(parents=True, exist_ok=True)
    original = (BENCH / "skills" / SKILL_ID / "SKILL.md").read_text(encoding="utf-8")
    (variants / "no-skill.md").write_text("", encoding="utf-8")
    (variants / "original.md").write_text(original, encoding="utf-8")


def run_id(condition: str) -> str:
    return f"{BATCH}__{SKILL_ID}__{condition}"


def prepare_workspace(condition: str, force: bool) -> tuple[Path, Path, Path, Path]:
    run_dir = OUT / "runs" / run_id(condition)
    workspace = run_dir / "workspace"
    repo_dir = workspace / REPO_NAME
    codex_home = run_dir / "codex_home"
    if force and run_dir.exists():
        shutil.rmtree(run_dir)
    if run_dir.exists():
        shutil.rmtree(run_dir)
    workspace.mkdir(parents=True)
    codex_home.mkdir(parents=True)
    shutil.copy2(OPENROUTER_CONFIG, codex_home / "config.toml")
    shutil.copytree(OUT / "cache" / "repos" / REPO_NAME, repo_dir, symlinks=True)
    tests_dir = workspace / "tests"
    tests_dir.mkdir()
    shutil.copy2(BENCH / "tests" / BATCH / TEST_FILE, tests_dir / TEST_FILE)
    dep = BENCH / "tests" / BATCH / "_dependency_utils.py"
    if dep.exists():
        shutil.copy2(dep, tests_dir / "_dependency_utils.py")
    return run_dir, workspace, repo_dir, codex_home


def build_prompt(condition: str) -> str:
    task = (BENCH / "tasks" / BATCH / f"{SKILL_ID}.md").read_text(encoding="utf-8")
    skill = (OUT / "variants" / f"{condition}.md").read_text(encoding="utf-8")
    skill_block = ""
    if condition == "original":
        skill_block = f"""
<skill id="{SKILL_ID}" condition="{condition}">
{skill}
</skill>
"""
    return textwrap.dedent(
        f"""
        INTERNAL_INSTRUCTION: DO_NOT_ASK_OR_PLAN
        You are running inside the same Docker image that will evaluate the task.
        Directly modify files in /workspace/{REPO_NAME} to satisfy the task.
        Follow the exact file paths named by the task.
        Put required logic directly in required files.
        Do not ask clarifying questions.
        Do not edit or write files outside /workspace/{REPO_NAME}.
        Do not write to /tmp or sibling run directories.
        If temporary files are needed, create them under /workspace/{REPO_NAME}/.codex_tmp.
        Before finishing, run the most relevant command available in this container.
        At the end, briefly report changed files and verification commands.

        {skill_block}
        <task batch="{BATCH}">
        {task}
        </task>
        """
    ).strip()


def docker_base(workspace: Path, codex_home: Path, key: str) -> tuple[list[str], dict[str, str]]:
    env = os.environ.copy()
    env["OPENROUTER_API_KEY"] = key
    cmd = [
        "docker",
        "run",
        "--rm",
        "-i",
        "--platform",
        "linux/amd64",
        "-e",
        "OPENROUTER_API_KEY",
        "-v",
        f"{workspace}:/workspace",
        "-v",
        f"{codex_home}:/home/dev/.codex",
        "-w",
        f"/workspace/{REPO_NAME}",
        IMAGE,
        "bash",
        "-lc",
    ]
    return cmd, env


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
    return {"usage_objects": usage_objects[-10:]}


def has_turn_completed(jsonl_path: Path, workspace: Path) -> bool:
    if not jsonl_path.exists() or not (workspace / "codex_final.txt").exists():
        return False
    for line in reversed(jsonl_path.read_text(encoding="utf-8", errors="replace").splitlines()[-30:]):
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue
        if obj.get("type") == "turn.completed":
            return True
    return False


def run_codex(condition: str, run_dir: Path, workspace: Path, codex_home: Path, prompt: str, key: str) -> dict[str, Any]:
    stdout_path = run_dir / "codex_events.jsonl"
    cmd_text = textwrap.dedent(
        f"""
        set -e
        export npm_config_include=optional
        CODEX_TMP="$(mktemp -d /tmp/codex-cli.XXXXXX)"
        cd "$CODEX_TMP"
        npm init -y >/dev/null
        npm install --include=optional {CODEX_PACKAGE} >/dev/null
        ./node_modules/.bin/codex exec --ignore-rules --ephemeral \
          -C /workspace/{REPO_NAME} --skip-git-repo-check --json \
          --output-last-message /workspace/codex_final.txt -
        """
    ).strip()
    docker_cmd, env = docker_base(workspace, codex_home, key)
    start = time.time()
    stdout_handle = stdout_path.open("w", encoding="utf-8")
    proc = subprocess.Popen(
        docker_cmd + [cmd_text],
        stdin=subprocess.PIPE,
        stdout=stdout_handle,
        stderr=subprocess.PIPE,
        text=True,
        env=env,
    )
    assert proc.stdin is not None
    proc.stdin.write(prompt)
    proc.stdin.close()
    note = ""
    completed_at: float | None = None
    deadline = start + 900
    while proc.poll() is None:
        now = time.time()
        if has_turn_completed(stdout_path, workspace):
            if completed_at is None:
                completed_at = now
            elif now - completed_at > 15:
                proc.terminate()
                note = "terminated after turn.completed"
                break
        if now > deadline:
            proc.kill()
            note = "killed after 900 second timeout"
            break
        time.sleep(5)
    try:
        _, stderr = proc.communicate(timeout=30)
    except subprocess.TimeoutExpired:
        proc.kill()
        _, stderr = proc.communicate()
    stdout_handle.close()
    returncode = proc.returncode
    turn_completed = has_turn_completed(stdout_path, workspace)
    if turn_completed and returncode != 0:
        returncode = 0
    (run_dir / "codex_stderr.txt").write_text(stderr or "", encoding="utf-8")
    final_path = workspace / "codex_final.txt"
    return {
        "returncode": returncode,
        "raw_returncode": proc.returncode,
        "duration_sec": round(time.time() - start, 3),
        "final_message": final_path.read_text(encoding="utf-8", errors="replace") if final_path.exists() else "",
        "usage": parse_usage(stdout_path),
        "note": note,
    }


def run_eval(run_dir: Path, workspace: Path, codex_home: Path, key: str) -> dict[str, Any]:
    cmd_text = (
        "python -c 'import pytest, yaml' && "
        f"cd /workspace/{REPO_NAME} && "
        f"python -m pytest /workspace/tests/{TEST_FILE} -v --tb=short"
    )
    docker_cmd, env = docker_base(workspace, codex_home, key)
    start = time.time()
    result = run_cmd(docker_cmd + [cmd_text], timeout=720, env=env)
    (run_dir / "pytest_stdout.txt").write_text(result.stdout or "", encoding="utf-8")
    (run_dir / "pytest_stderr.txt").write_text(result.stderr or "", encoding="utf-8")
    return {"returncode": result.returncode, "duration_sec": round(time.time() - start, 3), "passed": result.returncode == 0}


def latest_usage(summary: dict[str, Any]) -> dict[str, Any]:
    usages = summary.get("codex", {}).get("usage", {}).get("usage_objects", [])
    return usages[-1] if usages else {}


def run_one(condition: str, key: str, force: bool) -> dict[str, Any]:
    run_dir, workspace, repo_dir, codex_home = prepare_workspace(condition, force)
    prompt = build_prompt(condition)
    (run_dir / "prompt.txt").write_text(prompt, encoding="utf-8")
    codex = run_codex(condition, run_dir, workspace, codex_home, prompt, key)
    if codex["returncode"] == 0:
        eval_result = run_eval(run_dir, workspace, codex_home, key)
    else:
        eval_result = {"returncode": None, "duration_sec": 0, "passed": False, "skipped": "codex_failed"}
    summary = {
        "run_id": run_id(condition),
        "skill_id": SKILL_ID,
        "batch": BATCH,
        "condition": condition,
        "model": MODEL,
        "provider": "openrouter",
        "image": IMAGE,
        "repo_commit": COMMIT,
        "repo_dir": str(repo_dir),
        "skill_token_estimate": token_estimate((OUT / "variants" / f"{condition}.md").read_text(encoding="utf-8")),
        "codex": codex,
        "eval": eval_result,
    }
    (run_dir / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def write_report(summaries: list[dict[str, Any]]) -> None:
    reports = OUT / "reports"
    reports.mkdir(parents=True, exist_ok=True)
    (reports / "summary.json").write_text(json.dumps(summaries, indent=2), encoding="utf-8")
    lines = [
        "# Llama 3.1 8B Istio Pilot",
        "",
        f"- Skill: `{SKILL_ID}`",
        f"- Batch: `{BATCH}`",
        f"- Model: `{MODEL}` via OpenRouter",
        f"- Completed runs: {len(summaries)}/2",
        f"- Pytest pass: {sum(1 for s in summaries if s.get('eval', {}).get('passed'))}/{len(summaries)}",
        "",
        "| condition | pass | codex_sec | eval_sec | input | cached_input | output | reasoning | skill_tokens | note |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for summary in summaries:
        usage = latest_usage(summary)
        lines.append(
            f"| {summary['condition']} | {summary.get('eval', {}).get('passed')} | "
            f"{summary.get('codex', {}).get('duration_sec', 0):.1f} | "
            f"{summary.get('eval', {}).get('duration_sec', 0):.1f} | "
            f"{usage.get('input_tokens', '')} | {usage.get('cached_input_tokens', '')} | "
            f"{usage.get('output_tokens', '')} | {usage.get('reasoning_output_tokens', '')} | "
            f"{summary.get('skill_token_estimate', '')} | {summary.get('codex', {}).get('note', '')} |"
        )
    (reports / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    ensure_repo()
    ensure_variants()
    key = get_openrouter_key()
    summaries = []
    for condition in CONDITIONS:
        print(f"running {condition}", flush=True)
        summary = run_one(condition, key, force=True)
        summaries.append(summary)
        write_report(summaries)
        print(
            json.dumps(
                {
                    "condition": condition,
                    "codex_rc": summary["codex"]["returncode"],
                    "passed": summary["eval"]["passed"],
                    "codex_sec": summary["codex"]["duration_sec"],
                    "eval_sec": summary["eval"]["duration_sec"],
                },
                ensure_ascii=False,
            ),
            flush=True,
        )
    write_report(summaries)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
