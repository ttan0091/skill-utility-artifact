#!/usr/bin/env python3
"""Pilot mini-swe-agent with an OpenAI model on one Istio batch."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import time
from pathlib import Path
from typing import Any


ROOT = Path("<LOCAL_RA3_ROOT>")
OUT = ROOT / "6.18" / "mini_swe_openai_istio_pilot"
BENCH = ROOT / "5.25" / "swe_codex_risk_full_deps" / "SWE-Skills-Bench"
OPENAI_ENV = Path("<OPENAI_ENV_FILE>")
MINI_CONFIG = (
    Path("<USER_HOME>/.cache/uv/archive-v0/BEcdYAj-Z-q4DHr_Phemh")
    / "lib/python3.13/site-packages/minisweagent/config/mini_textbased.yaml"
)
MODEL = "openai/gpt-4o"
BATCH = "batch1"
CONDITIONS = ["no-skill", "original"]
SKILL_ID = "istio-traffic-management"
REPO_NAME = "istio"
REPO_URL = "https://github.com/istio/istio"
COMMIT = "f9e2236290e696a1ffae4c6c4e41ec3253fafb1e"
IMAGE = "zhangyiiiiii/swe-skills-bench-python:latest"
TEST_FILE = "test_istio_traffic_management.py"
AGENT_TIMEOUT_SEC = 300
MINI_STEP_LIMIT = 8
MINI_COST_LIMIT = 0.25


def run_cmd(
    cmd: list[str],
    timeout: int | None = None,
    env: dict[str, str] | None = None,
    cwd: Path | None = None,
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        env=env,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        timeout=timeout,
    )


def get_openai_key() -> str:
    if not OPENAI_ENV.exists():
        raise RuntimeError(f"OpenAI env file not found: {OPENAI_ENV}")
    for line in OPENAI_ENV.read_text(encoding="utf-8", errors="replace").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        if key.strip() == "OPENAI_API_KEY":
            value = value.strip().strip('"').strip("'")
            if value:
                return value
    raise RuntimeError("OPENAI_API_KEY not found in env file")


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


def prepare_workspace(condition: str) -> tuple[Path, Path, Path]:
    run_dir = OUT / "runs" / run_id(condition)
    workspace = run_dir / "workspace"
    repo_dir = workspace / REPO_NAME
    if run_dir.exists():
        shutil.rmtree(run_dir)
    workspace.mkdir(parents=True)
    shutil.copytree(OUT / "cache" / "repos" / REPO_NAME, repo_dir, symlinks=True)
    tests_dir = workspace / "tests"
    tests_dir.mkdir()
    shutil.copy2(BENCH / "tests" / BATCH / TEST_FILE, tests_dir / TEST_FILE)
    dep = BENCH / "tests" / BATCH / "_dependency_utils.py"
    if dep.exists():
        shutil.copy2(dep, tests_dir / "_dependency_utils.py")
    return run_dir, workspace, repo_dir


def build_task_prompt(condition: str) -> str:
    task = (BENCH / "tasks" / BATCH / f"{SKILL_ID}.md").read_text(encoding="utf-8")
    skill = (OUT / "variants" / f"{condition}.md").read_text(encoding="utf-8")
    skill_block = ""
    if condition == "original":
        skill_block = f"""
Skill package for this task:

<skill id="{SKILL_ID}">
{skill}
</skill>
"""
    return f"""
You are working in the root of the Istio repository.
Create or modify files only inside this repository.
Follow the exact file paths requested by the task.
Do not create wrapper files at sibling paths.
When done, finish with the required completion command.

{skill_block}
Task:

{task}
""".strip()


def mini_env(key: str) -> dict[str, str]:
    env = os.environ.copy()
    env["OPENAI_API_KEY"] = key
    env["MSWEA_CONFIGURED"] = "1"
    env["MSWEA_COST_TRACKING"] = "ignore_errors"
    env["PAGER"] = "cat"
    env["MANPAGER"] = "cat"
    env["LESS"] = "-R"
    return env


def parse_trajectory(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {"exists": False}
    data = json.loads(path.read_text(encoding="utf-8", errors="replace"))
    usages: list[dict[str, Any]] = []
    commands: list[str] = []
    for message in data.get("messages", []):
        extra = message.get("extra", {})
        response = extra.get("response", {})
        usage = response.get("usage")
        if isinstance(usage, dict):
            usages.append(usage)
        for action in extra.get("actions", []) or []:
            command = action.get("command")
            if isinstance(command, str):
                commands.append(command)
    totals = {
        "prompt_tokens": sum(int(u.get("prompt_tokens", 0) or 0) for u in usages),
        "completion_tokens": sum(int(u.get("completion_tokens", 0) or 0) for u in usages),
        "total_tokens": sum(int(u.get("total_tokens", 0) or 0) for u in usages),
        "cached_tokens": sum(
            int((u.get("prompt_tokens_details") or {}).get("cached_tokens", 0) or 0) for u in usages
        ),
        "reasoning_tokens": sum(
            int((u.get("completion_tokens_details") or {}).get("reasoning_tokens", 0) or 0) for u in usages
        ),
        "cost": sum(float(u.get("cost", 0) or 0) for u in usages),
    }
    return {
        "exists": True,
        "exit_status": data.get("info", {}).get("exit_status"),
        "api_calls": data.get("info", {}).get("model_stats", {}).get("api_calls"),
        "instance_cost": data.get("info", {}).get("model_stats", {}).get("instance_cost"),
        "usage": totals,
        "commands": commands,
    }


def run_mini(condition: str, run_dir: Path, repo_dir: Path, prompt: str, key: str) -> dict[str, Any]:
    prompt_path = run_dir / "prompt.txt"
    prompt_path.write_text(prompt, encoding="utf-8")
    trajectory = run_dir / "trajectory.traj"
    cmd = [
        "uvx",
        "mini-swe-agent",
        "-y",
        "--exit-immediately",
        "--config",
        str(MINI_CONFIG),
        "--config",
        f"agent.step_limit={MINI_STEP_LIMIT}",
        "--cost-limit",
        str(MINI_COST_LIMIT),
        "--model-class",
        "litellm_textbased",
        "--model",
        MODEL,
        "--output",
        str(trajectory),
        "--task",
        prompt,
    ]
    start = time.time()
    try:
        result = run_cmd(cmd, timeout=AGENT_TIMEOUT_SEC, env=mini_env(key), cwd=repo_dir)
        timeout_note = ""
    except subprocess.TimeoutExpired as exc:
        result = subprocess.CompletedProcess(cmd, -1, exc.stdout or "", exc.stderr or "")
        timeout_note = f"timeout_after_{AGENT_TIMEOUT_SEC}s"
    duration = round(time.time() - start, 3)
    (run_dir / "mini_stdout.txt").write_text(result.stdout or "", encoding="utf-8")
    (run_dir / "mini_stderr.txt").write_text(result.stderr or "", encoding="utf-8")
    status = run_cmd(["git", "-C", str(repo_dir), "status", "--short"], timeout=60)
    (run_dir / "git_status.txt").write_text(status.stdout or "", encoding="utf-8")
    return {
        "returncode": result.returncode,
        "duration_sec": duration,
        "timeout_note": timeout_note,
        "trajectory": parse_trajectory(trajectory),
        "git_status": status.stdout.strip().splitlines(),
    }


def docker_base(workspace: Path) -> list[str]:
    return [
        "docker",
        "run",
        "--rm",
        "-i",
        "--platform",
        "linux/amd64",
        "-v",
        f"{workspace}:/workspace",
        "-w",
        f"/workspace/{REPO_NAME}",
        IMAGE,
        "bash",
        "-lc",
    ]


def run_eval(run_dir: Path, workspace: Path) -> dict[str, Any]:
    cmd_text = (
        "python -c 'import pytest, yaml' && "
        f"cd /workspace/{REPO_NAME} && "
        f"python -m pytest /workspace/tests/{TEST_FILE} -v --tb=short"
    )
    start = time.time()
    result = run_cmd(docker_base(workspace) + [cmd_text], timeout=720)
    (run_dir / "pytest_stdout.txt").write_text(result.stdout or "", encoding="utf-8")
    (run_dir / "pytest_stderr.txt").write_text(result.stderr or "", encoding="utf-8")
    return {"returncode": result.returncode, "duration_sec": round(time.time() - start, 3), "passed": result.returncode == 0}


def run_one(condition: str, key: str) -> dict[str, Any]:
    run_dir, workspace, repo_dir = prepare_workspace(condition)
    prompt = build_task_prompt(condition)
    mini = run_mini(condition, run_dir, repo_dir, prompt, key)
    eval_result = run_eval(run_dir, workspace)
    summary = {
        "run_id": run_id(condition),
        "skill_id": SKILL_ID,
        "batch": BATCH,
        "condition": condition,
        "agent": "mini-swe-agent",
        "model": MODEL,
        "provider": "openai",
        "key_source": str(OPENAI_ENV),
        "agent_execution": "host-local",
        "eval_execution": "docker",
        "image": IMAGE,
        "repo_commit": COMMIT,
        "repo_dir": str(repo_dir),
        "skill_token_estimate": token_estimate((OUT / "variants" / f"{condition}.md").read_text(encoding="utf-8")),
        "mini": mini,
        "eval": eval_result,
    }
    (run_dir / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def write_report(summaries: list[dict[str, Any]]) -> None:
    reports = OUT / "reports"
    reports.mkdir(parents=True, exist_ok=True)
    (reports / "summary.json").write_text(json.dumps(summaries, indent=2), encoding="utf-8")
    lines = [
        "# mini-swe-agent OpenAI Istio Pilot",
        "",
        f"- Skill: `{SKILL_ID}`",
        f"- Batch: `{BATCH}`",
        f"- Agent: `mini-swe-agent 2.4.2`",
        f"- Model: `{MODEL}`",
        f"- Mini step limit: `{MINI_STEP_LIMIT}`",
        f"- Mini cost limit: `{MINI_COST_LIMIT}`",
        f"- Agent timeout: `{AGENT_TIMEOUT_SEC}s`",
        "- Agent execution: host local isolated repo",
        "- Eval execution: Docker pytest",
        f"- Completed runs: {len(summaries)}/2",
        f"- Pytest pass: {sum(1 for s in summaries if s.get('eval', {}).get('passed'))}/{len(summaries)}",
        "",
        "| condition | pass | mini_sec | eval_sec | prompt | cached | completion | reasoning | total | api_calls | skill_tokens | changed_paths |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for summary in summaries:
        usage = summary.get("mini", {}).get("trajectory", {}).get("usage", {})
        changed = "<br>".join(summary.get("mini", {}).get("git_status", []))
        lines.append(
            f"| {summary['condition']} | {summary.get('eval', {}).get('passed')} | "
            f"{summary.get('mini', {}).get('duration_sec', 0):.1f} | "
            f"{summary.get('eval', {}).get('duration_sec', 0):.1f} | "
            f"{usage.get('prompt_tokens', '')} | {usage.get('cached_tokens', '')} | "
            f"{usage.get('completion_tokens', '')} | {usage.get('reasoning_tokens', '')} | "
            f"{usage.get('total_tokens', '')} | "
            f"{summary.get('mini', {}).get('trajectory', {}).get('api_calls', '')} | "
            f"{summary.get('skill_token_estimate', '')} | {changed} |"
        )
    lines.extend(
        [
            "",
            "## Notes",
            "",
            "- This pilot uses mini-swe-agent textbased LiteLLM mode.",
            "- The agent modifies a per-run copied repository on the host.",
            "- The verifier runs in the SWE-Skills Docker image against that copied repository.",
        ]
    )
    (reports / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    if not MINI_CONFIG.exists():
        raise RuntimeError(f"mini-swe-agent config not found: {MINI_CONFIG}")
    OUT.mkdir(parents=True, exist_ok=True)
    ensure_repo()
    ensure_variants()
    key = get_openai_key()
    summaries: list[dict[str, Any]] = []
    for condition in CONDITIONS:
        print(f"running {condition}", flush=True)
        summary = run_one(condition, key)
        summaries.append(summary)
        write_report(summaries)
        print(
            json.dumps(
                {
                    "condition": condition,
                    "mini_rc": summary["mini"]["returncode"],
                    "passed": summary["eval"]["passed"],
                    "mini_sec": summary["mini"]["duration_sec"],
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
