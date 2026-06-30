#!/usr/bin/env python3
"""Run SkillLearnBench stock-data-visualization-1 with no-skill and human-authored skill."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import time
from pathlib import Path
from typing import Any


ROOT = Path("<LOCAL_RA3_ROOT>/6.11")
SOURCE_ROOT = ROOT / "external_skill_sources" / "SkillLearnBench_min" / "repo"
TASK_ROOT = SOURCE_ROOT / "tasks" / "stock-data-visualization" / "stock-data-visualization-1"
SKILL_ROOT = SOURCE_ROOT / "skills" / "human_authored" / "stock-data-visualization"
OUT_ROOT = ROOT / "skilllearnbench_repro" / "stock-data-visualization-1"
BUILD_ROOT = OUT_ROOT / "docker_build"
HOST_CODEX_HOME = Path("<USER_HOME>/.codex")
IMAGE = "ra3-skilllearnbench-stock-data-visualization-1-codex-arm64:latest"
BASE_IMAGE = "ra3-skilllearnbench-dbscan-parameter-tuning-1-codex-arm64:latest"
MODEL = "gpt-5.5"
DOCKER_PROXY = "http://host.docker.internal:7890"
CONDITIONS = ("no-skill", "human-authored")


def run_cmd(cmd: list[str], *, input_text: str | None = None, timeout: int | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        input=input_text,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        timeout=timeout,
    )


def token_estimate(text: str) -> int:
    return max(1, len(re.findall(r"\w+|[^\w\s]", text, flags=re.UNICODE)))


def skill_token_estimate(condition: str) -> int:
    if condition != "human-authored":
        return 0
    total = 0
    for path in sorted(SKILL_ROOT.glob("*/SKILL.md")):
        total += token_estimate(path.read_text(encoding="utf-8"))
    return total


def parse_usage(events_path: Path) -> dict[str, int]:
    usage = {
        "input_tokens": 0,
        "cached_input_tokens": 0,
        "output_tokens": 0,
        "reasoning_output_tokens": 0,
    }
    if not events_path.exists():
        return usage
    for line in events_path.read_text(encoding="utf-8", errors="replace").splitlines():
        if not line.strip():
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue
        payloads: list[Any] = [obj]
        if isinstance(obj, dict):
            payloads.extend(value for value in obj.values() if isinstance(value, dict))
        for payload in payloads:
            if not isinstance(payload, dict):
                continue
            candidate = payload.get("usage") or payload.get("token_usage") or payload.get("tokens")
            if not isinstance(candidate, dict):
                continue
            usage["input_tokens"] = max(usage["input_tokens"], int(candidate.get("input_tokens", 0) or 0))
            usage["cached_input_tokens"] = max(
                usage["cached_input_tokens"],
                int(candidate.get("cached_input_tokens", 0) or candidate.get("input_tokens_details", {}).get("cached_tokens", 0) or 0),
            )
            usage["output_tokens"] = max(usage["output_tokens"], int(candidate.get("output_tokens", 0) or 0))
            usage["reasoning_output_tokens"] = max(
                usage["reasoning_output_tokens"],
                int(candidate.get("reasoning_output_tokens", 0) or candidate.get("output_tokens_details", {}).get("reasoning_tokens", 0) or 0),
            )
    return usage


def prepare_build_context() -> None:
    if BUILD_ROOT.exists():
        shutil.rmtree(BUILD_ROOT)
    BUILD_ROOT.mkdir(parents=True)
    shutil.copytree(TASK_ROOT / "environment" / "data", BUILD_ROOT / "data")
    dockerfile = f"""
FROM {BASE_IMAGE}

ENV DEBIAN_FRONTEND=noninteractive
ENV PLAYWRIGHT_BROWSERS_PATH=/ms-playwright

RUN set -eux; \\
    export HTTP_PROXY= HTTPS_PROXY= http_proxy= https_proxy=; \\
    for attempt in 1 2 3 4; do \\
      apt-get update && \\
      apt-get install -y --fix-missing -o Acquire::Retries=5 \\
        python3-pip \\
        curl \\
        nodejs \\
        npm \\
        libnss3 \\
        libnspr4 \\
        libatk-bridge2.0-0 \\
        libatk1.0-0 \\
        libcups2 \\
        libdrm2 \\
        libxkbcommon0 \\
        libxcomposite1 \\
        libxdamage1 \\
        libxfixes3 \\
        libxrandr2 \\
        libgbm1 \\
        libasound2t64 \\
        libpango-1.0-0 \\
        libcairo2 \\
        fonts-liberation && break; \\
      sleep 10; \\
    done; \\
    apt-get install -y -f; \\
    rm -rf /var/lib/apt/lists/*

RUN pip3 install --break-system-packages playwright pytest pytest-json-ctrf && \\
    playwright install chromium

WORKDIR /root
COPY data /root/data
"""
    (BUILD_ROOT / "Dockerfile").write_text(dockerfile.lstrip(), encoding="utf-8")


def build_image() -> None:
    prepare_build_context()
    result = run_cmd(
        [
            "docker",
            "build",
            "--platform",
            "linux/arm64",
            "-t",
            IMAGE,
            str(BUILD_ROOT),
        ],
        timeout=1800,
    )
    (OUT_ROOT / "build_stdout.txt").write_text(result.stdout, encoding="utf-8")
    (OUT_ROOT / "build_stderr.txt").write_text(result.stderr, encoding="utf-8")
    if result.returncode != 0:
        raise RuntimeError(result.stderr or result.stdout)


def prompt_for(condition: str) -> str:
    instruction = (TASK_ROOT / "instruction.md").read_text(encoding="utf-8")
    skill_note = ""
    if condition == "human-authored":
        skill_note = (
            "Human-authored skill packages are mounted under /home/dev/.codex/skills. "
            "Read the relevant SKILL.md files first and apply them when useful.\n\n"
        )
    return (
        "You are running inside the same Docker container that will evaluate the task.\n"
        "Work directly in /root.\n"
        "The input data is in /root/data.\n"
        "Create the single-page web app at /root/output/index.html and supporting files under /root/output.\n"
        "Do not ask questions.\n"
        "Do not only explain a plan. Implement the task and leave the output files in place.\n\n"
        f"{skill_note}"
        "Task instruction:\n"
        f"{instruction}\n"
    )


def docker_start(condition: str, run_dir: Path) -> str:
    volumes = [
        "-v",
        f"{HOST_CODEX_HOME / 'auth.json'}:/home/dev/.codex/auth.json:ro",
        "-v",
        f"{HOST_CODEX_HOME / 'config.toml'}:/home/dev/.codex/config.toml:ro",
        "-v",
        f"{TASK_ROOT / 'tests'}:/tests:ro",
        "-v",
        f"{run_dir / 'artifacts'}:/artifacts",
    ]
    if condition == "human-authored":
        volumes.extend(["-v", f"{SKILL_ROOT}:/home/dev/.codex/skills:ro"])
    cmd = [
        "docker",
        "run",
        "-d",
        "--platform",
        "linux/arm64",
        "-e",
        "HOME=/home/dev",
        "-e",
        f"HTTP_PROXY={DOCKER_PROXY}",
        "-e",
        f"HTTPS_PROXY={DOCKER_PROXY}",
        "-e",
        f"http_proxy={DOCKER_PROXY}",
        "-e",
        f"https_proxy={DOCKER_PROXY}",
        *volumes,
        IMAGE,
        "sleep",
        "infinity",
    ]
    result = run_cmd(cmd, timeout=120)
    if result.returncode != 0:
        raise RuntimeError(result.stderr or result.stdout)
    return result.stdout.strip()


def docker_exec(container: str, shell: str, *, timeout: int | None = None, input_text: str | None = None) -> subprocess.CompletedProcess[str]:
    return run_cmd(["docker", "exec", "-i", container, "bash", "-lc", shell], input_text=input_text, timeout=timeout)


def copy_from_container(container: str, source: str, dest: Path) -> str:
    result = run_cmd(["docker", "cp", f"{container}:{source}", str(dest)], timeout=240)
    return result.stdout + result.stderr


def run_condition(condition: str, keep_container: bool) -> dict[str, Any]:
    run_dir = OUT_ROOT / "runs" / condition
    if run_dir.exists():
        shutil.rmtree(run_dir)
    (run_dir / "artifacts").mkdir(parents=True)
    (run_dir / "logs").mkdir()

    prompt = prompt_for(condition)
    (run_dir / "prompt.txt").write_text(prompt, encoding="utf-8")

    container = docker_start(condition, run_dir)
    started = time.time()
    try:
        codex_shell = (
            "cd /root && "
            "codex --search --sandbox=danger-full-access --ask-for-approval=never "
            "-c sandbox_workspace_write.network_access=true "
            f"exec -m {MODEL} -C /root --skip-git-repo-check --json "
            "--output-last-message /artifacts/codex_final.txt -"
        )
        codex = docker_exec(container, codex_shell, timeout=2400, input_text=prompt)
        elapsed = time.time() - started
        (run_dir / "artifacts" / "codex_events.jsonl").write_text(codex.stdout, encoding="utf-8")
        (run_dir / "artifacts" / "codex_stderr.txt").write_text(codex.stderr, encoding="utf-8")
        (run_dir / "artifacts" / "codex_returncode.txt").write_text(str(codex.returncode), encoding="utf-8")

        eval_shell = "mkdir -p /logs/verifier && cd /root && bash /tests/test.sh > /logs/verifier/test_sh_output.log 2>&1; exit 0"
        eval_result = docker_exec(container, eval_shell, timeout=1200)
        (run_dir / "artifacts" / "eval_exec_stdout.txt").write_text(eval_result.stdout, encoding="utf-8")
        (run_dir / "artifacts" / "eval_exec_stderr.txt").write_text(eval_result.stderr, encoding="utf-8")

        copies = {
            "verifier": copy_from_container(container, "/logs/verifier", run_dir / "logs" / "verifier"),
            "output": copy_from_container(container, "/root/output", run_dir / "artifacts" / "output"),
            "root_listing": docker_exec(container, "find /root -maxdepth 3 -type f | sort", timeout=60).stdout,
        }
        (run_dir / "artifacts" / "copy_outputs.txt").write_text("\n".join(f"{k}:\n{v}" for k, v in copies.items()), encoding="utf-8")

        reward_path = run_dir / "logs" / "verifier" / "reward.txt"
        reward = reward_path.read_text(encoding="utf-8").strip() if reward_path.exists() else "missing"
        verifier_log = run_dir / "logs" / "verifier" / "test_sh_output.log"
        summary = {
            "condition": condition,
            "container": container,
            "codex_returncode": codex.returncode,
            "elapsed_seconds": round(elapsed, 2),
            "reward": reward,
            "prompt_token_estimate": token_estimate(prompt),
            "skill_token_estimate": skill_token_estimate(condition),
            **parse_usage(run_dir / "artifacts" / "codex_events.jsonl"),
            "verifier_log_tail": "\n".join(verifier_log.read_text(encoding="utf-8", errors="replace").splitlines()[-120:])
            if verifier_log.exists()
            else "",
        }
        (run_dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
        return summary
    finally:
        if keep_container:
            (run_dir / "container_id.txt").write_text(container, encoding="utf-8")
        else:
            run_cmd(["docker", "rm", "-f", container], timeout=180)


def write_report(summaries: list[dict[str, Any]]) -> None:
    reports = OUT_ROOT / "reports"
    reports.mkdir(parents=True, exist_ok=True)
    rows = []
    for item in summaries:
        rows.append(
            "| {condition} | {reward} | {elapsed_seconds} | {input_tokens} | {cached_input_tokens} | {output_tokens} | {reasoning_output_tokens} | {prompt_token_estimate} | {skill_token_estimate} |".format(
                **item
            )
        )
    content = (
        "# SkillLearnBench 复现：stock-data-visualization-1\n\n"
        "## 本地设置\n\n"
        "- 模型：gpt-5.5\n"
        f"- Docker image：{IMAGE}\n"
        "- 架构：linux/arm64\n"
        "- verifier：tasks/stock-data-visualization/stock-data-visualization-1/tests/test.sh\n\n"
        "## 结果\n\n"
        "| condition | reward | Codex 秒数 | input | cached input | output | reasoning | prompt 估算 token | skill 估算 token |\n"
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|\n"
        + "\n".join(rows)
        + "\n\n## 文件位置\n\n"
        f"- 运行目录：{OUT_ROOT / 'runs'}\n"
        f"- 原始 JSONL：{OUT_ROOT / 'runs'}/<condition>/artifacts/codex_events.jsonl\n"
        f"- Codex final：{OUT_ROOT / 'runs'}/<condition>/artifacts/codex_final.txt\n"
        f"- verifier 日志：{OUT_ROOT / 'runs'}/<condition>/logs/verifier/test_sh_output.log\n"
        f"- verifier 截图：{OUT_ROOT / 'runs'}/<condition>/logs/verifier/visualization.png\n"
        f"- 输出目录：{OUT_ROOT / 'runs'}/<condition>/artifacts/output\n"
    )
    (reports / "summary_zh.md").write_text(content, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--build", action="store_true")
    parser.add_argument("--keep-container", action="store_true")
    parser.add_argument("--conditions", nargs="*", choices=CONDITIONS, default=list(CONDITIONS))
    args = parser.parse_args()

    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    if args.build:
        build_image()
    summaries = [run_condition(condition, args.keep_container) for condition in args.conditions]
    write_report(summaries)
    print(json.dumps(summaries, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
