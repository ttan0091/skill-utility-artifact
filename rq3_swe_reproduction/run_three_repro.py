#!/usr/bin/env python3
"""Reproduce remaining paper-positive skills with no-skill vs original skill."""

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


ROOT = Path("<LOCAL_RA3_ROOT>/5.25")
BENCH = ROOT / "swe_codex_risk_full_deps" / "SWE-Skills-Bench"
HOST_CODEX_HOME = Path("<USER_HOME>/.codex")
CODEX_PACKAGE = "@openai/codex@0.135.0"
MODEL = "gpt-5.5"
BATCHES = [f"batch{i}" for i in range(1, 11)]
CONDITIONS = ["no-skill", "no-skill-karpathy", "original", "original-karpathy"]

SKILLS: dict[str, dict[str, str]] = {
    "istio-traffic-management": {
        "short": "istio",
        "repo_name": "istio",
        "repo_url": "https://github.com/istio/istio",
        "commit": "f9e2236290e696a1ffae4c6c4e41ec3253fafb1e",
        "image": "zhangyiiiiii/swe-skills-bench-python:latest",
        "test": "test_istio_traffic_management.py",
        "paper_tasks": "14",
        "paper_plus": "100.0",
        "paper_minus": "92.9",
        "paper_delta": "+7.1",
        "paper_cplus": "95K",
        "paper_cminus": "121K",
        "paper_overhead": "-22.0%",
    },
    "distributed-tracing": {
        "short": "tracing",
        "repo_name": "opentelemetry-collector",
        "repo_url": "https://github.com/open-telemetry/opentelemetry-collector",
        "commit": "01ca8295bb51a66326354322b829b1e2cd2cf7aa",
        "image": "zhangyiiiiii/swe-skills-bench-golang:latest",
        "test": "test_distributed_tracing.py",
        "paper_tasks": "13",
        "paper_plus": "100.0",
        "paper_minus": "92.3",
        "paper_delta": "+7.7",
        "paper_cplus": "115K",
        "paper_cminus": "165K",
        "paper_overhead": "-30.4%",
    },
    "similarity-search-patterns": {
        "short": "similarity",
        "repo_name": "milvus",
        "repo_url": "https://github.com/milvus-io/milvus",
        "commit": "4bec0269ee2a32c8df31d4c7d97cde4971e5ba14",
        "image": "zhangyiiiiii/swe-skills-bench-golang:latest",
        "test": "test_similarity_search_patterns.py",
        "paper_tasks": "10",
        "paper_plus": "100.0",
        "paper_minus": "90.0",
        "paper_delta": "+10.0",
        "paper_cplus": "144K",
        "paper_cminus": "213K",
        "paper_overhead": "-32.4%",
    },
}


def run_cmd(cmd: list[str], timeout: int | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)


def token_estimate(text: str) -> int:
    return max(1, len(re.findall(r"\w+|[^\w\s]", text, flags=re.UNICODE)))


def skill_root(skill_id: str) -> Path:
    return ROOT / f"swe_codex_{SKILLS[skill_id]['short']}_repro"


def ensure_repo(skill_id: str) -> None:
    cfg = SKILLS[skill_id]
    repo = skill_root(skill_id) / "cache" / "repos" / cfg["repo_name"]
    repo.parent.mkdir(parents=True, exist_ok=True)
    if not (repo / ".git").exists():
        result = run_cmd(["git", "clone", "--filter=blob:none", cfg["repo_url"], str(repo)], timeout=3600)
        if result.returncode != 0:
            raise RuntimeError(f"clone failed for {skill_id}:\n{result.stderr}")
    result = run_cmd(["git", "-C", str(repo), "fetch", "--filter=blob:none", "origin", cfg["commit"]], timeout=3600)
    if result.returncode != 0:
        raise RuntimeError(f"fetch failed for {skill_id}:\n{result.stderr}")
    result = run_cmd(["git", "-C", str(repo), "checkout", cfg["commit"]], timeout=3600)
    if result.returncode != 0:
        raise RuntimeError(f"checkout failed for {skill_id}:\n{result.stderr}")


def ensure_static(skill_id: str) -> None:
    base = skill_root(skill_id)
    (base / "runs").mkdir(parents=True, exist_ok=True)
    (base / "reports").mkdir(parents=True, exist_ok=True)
    variants = base / "variants"
    variants.mkdir(parents=True, exist_ok=True)
    original = (BENCH / "skills" / skill_id / "SKILL.md").read_text(encoding="utf-8")
    karpathy = (ROOT / "karpathy_guidelines_claude.md").read_text(encoding="utf-8")
    (variants / "original.md").write_text(original, encoding="utf-8")
    (variants / "no-skill.md").write_text("", encoding="utf-8")
    (variants / "no-skill-karpathy.md").write_text(karpathy, encoding="utf-8")
    (variants / "original-karpathy.md").write_text(f"{original}\n\n{karpathy}", encoding="utf-8")


def run_id(skill_id: str, batch: str, condition: str) -> str:
    return f"{batch}__{skill_id}__{condition}"


def prepare_workspace(skill_id: str, batch: str, condition: str, force: bool) -> tuple[Path, Path, Path, Path]:
    cfg = SKILLS[skill_id]
    base = skill_root(skill_id)
    run_dir = base / "runs" / run_id(skill_id, batch, condition)
    workspace = run_dir / "workspace"
    repo_dir = workspace / cfg["repo_name"]
    codex_home = run_dir / "codex_home"
    summary = run_dir / "summary.json"
    if force and run_dir.exists():
        shutil.rmtree(run_dir)
    if summary.exists():
        return run_dir, workspace, repo_dir, codex_home
    if run_dir.exists():
        shutil.rmtree(run_dir)
    workspace.mkdir(parents=True)
    codex_home.mkdir(parents=True)
    shutil.copy2(HOST_CODEX_HOME / "auth.json", codex_home / "auth.json")
    shutil.copy2(HOST_CODEX_HOME / "config.toml", codex_home / "config.toml")
    shutil.copytree(base / "cache" / "repos" / cfg["repo_name"], repo_dir, symlinks=True)
    tests_dir = workspace / "tests"
    tests_dir.mkdir()
    shutil.copy2(BENCH / "tests" / batch / cfg["test"], tests_dir / cfg["test"])
    dep = BENCH / "tests" / batch / "_dependency_utils.py"
    if dep.exists():
        shutil.copy2(dep, tests_dir / "_dependency_utils.py")
    return run_dir, workspace, repo_dir, codex_home


def build_prompt(skill_id: str, batch: str, condition: str) -> str:
    cfg = SKILLS[skill_id]
    task = (BENCH / "tasks" / batch / f"{skill_id}.md").read_text(encoding="utf-8")
    skill = (skill_root(skill_id) / "variants" / f"{condition}.md").read_text(encoding="utf-8")
    skill_block = ""
    if condition != "no-skill":
        skill_block = f"""
<skill id="{skill_id}" condition="{condition}">
{skill}
</skill>
"""
    return textwrap.dedent(
        f"""
        INTERNAL_INSTRUCTION: DO_NOT_ASK_OR_PLAN
        You are running inside the same Docker image that will evaluate the task.
        Directly modify files in /workspace/{cfg["repo_name"]} to satisfy the task.
        Follow the exact file paths named by the task.
        Put required logic directly in required files; do not leave required files as thin wrappers.
        Do not ask clarifying questions.
        Do not edit or write files outside /workspace/{cfg["repo_name"]}.
        Do not write to /tmp or sibling run directories.
        If temporary files are needed, create them under /workspace/{cfg["repo_name"]}/.codex_tmp.
        Before finishing, run the most relevant command available in this container.
        At the end, briefly report changed files and verification commands.

        {skill_block}
        <task batch="{batch}">
        {task}
        </task>
        """
    ).strip()


def docker_base(skill_id: str, workspace: Path, codex_home: Path) -> list[str]:
    cfg = SKILLS[skill_id]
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
        "-w",
        f"/workspace/{cfg['repo_name']}",
        cfg["image"],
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


def run_codex(skill_id: str, run_dir: Path, workspace: Path, codex_home: Path, prompt: str) -> dict[str, Any]:
    cfg = SKILLS[skill_id]
    stdout_path = run_dir / "codex_events.jsonl"
    cmd_text = textwrap.dedent(
        f"""
        set -e
        export npm_config_include=optional
        CODEX_TMP="$(mktemp -d /tmp/codex-cli.XXXXXX)"
        cd "$CODEX_TMP"
        npm init -y >/dev/null
        npm install --include=optional {CODEX_PACKAGE} @openai/codex-linux-x64@npm:@openai/codex@0.135.0-linux-x64 >/dev/null
        ./node_modules/.bin/codex --search --sandbox=danger-full-access --ask-for-approval=never \
          -c sandbox_workspace_write.network_access=true \
          exec -m {MODEL} -C /workspace/{cfg["repo_name"]} --skip-git-repo-check --json \
          --output-last-message /workspace/codex_final.txt -
        """
    ).strip()
    start = time.time()
    stdout_path.parent.mkdir(parents=True, exist_ok=True)
    stdout_handle = stdout_path.open("w", encoding="utf-8")
    proc = subprocess.Popen(
        docker_base(skill_id, workspace, codex_home) + [cmd_text],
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
    returncode = proc.returncode
    turn_completed = has_turn_completed(stdout_path) and (workspace / "codex_final.txt").exists()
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


def run_eval(skill_id: str, run_dir: Path, workspace: Path, codex_home: Path) -> dict[str, Any]:
    cfg = SKILLS[skill_id]
    cmd_text = (
        "python -c 'import pytest, yaml' && "
        f"cd /workspace/{cfg['repo_name']} && "
        f"python -m pytest /workspace/tests/{cfg['test']} -v --tb=short"
    )
    start = time.time()
    result = run_cmd(docker_base(skill_id, workspace, codex_home) + [cmd_text], timeout=720)
    (run_dir / "pytest_stdout.txt").write_text(result.stdout or "", encoding="utf-8")
    (run_dir / "pytest_stderr.txt").write_text(result.stderr or "", encoding="utf-8")
    return {"returncode": result.returncode, "duration_sec": round(time.time() - start, 3), "passed": result.returncode == 0}


def run_one(skill_id: str, batch: str, condition: str, force: bool) -> dict[str, Any]:
    run_dir, workspace, repo_dir, codex_home = prepare_workspace(skill_id, batch, condition, force)
    summary_path = run_dir / "summary.json"
    if summary_path.exists() and not force:
        return json.loads(summary_path.read_text(encoding="utf-8"))
    prompt = build_prompt(skill_id, batch, condition)
    (run_dir / "prompt.txt").write_text(prompt, encoding="utf-8")
    codex: dict[str, Any] = {"returncode": None}
    try:
        codex = run_codex(skill_id, run_dir, workspace, codex_home, prompt)
        if codex["returncode"] == 0:
            eval_result = run_eval(skill_id, run_dir, workspace, codex_home)
        else:
            eval_result = {"returncode": None, "duration_sec": 0, "passed": False, "skipped": "codex_failed"}
    finally:
        shutil.rmtree(codex_home, ignore_errors=True)
    summary = {
        "run_id": run_id(skill_id, batch, condition),
        "skill_id": skill_id,
        "batch": batch,
        "condition": condition,
        "execution": "codex_inside_docker_pytest_verifier",
        "image": SKILLS[skill_id]["image"],
        "model": MODEL,
        "repo_commit": SKILLS[skill_id]["commit"],
        "repo_dir": str(repo_dir),
        "skill_token_estimate": token_estimate((skill_root(skill_id) / "variants" / f"{condition}.md").read_text(encoding="utf-8")),
        "codex": codex,
        "eval": eval_result,
    }
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def collect_summaries(skill_id: str) -> list[dict[str, Any]]:
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted((skill_root(skill_id) / "runs").glob("*/summary.json"))]


def latest_usage(summary: dict[str, Any]) -> dict[str, Any]:
    usages = summary.get("codex", {}).get("usage", {}).get("usage_objects", [])
    return usages[-1] if usages else {}


def batch_number(value: str) -> int:
    return int(value.replace("batch", ""))


def write_report(skill_id: str) -> None:
    cfg = SKILLS[skill_id]
    summaries = collect_summaries(skill_id)
    reports = skill_root(skill_id) / "reports"
    reports.mkdir(parents=True, exist_ok=True)
    (reports / f"{cfg['short']}_repro_summary.json").write_text(json.dumps(summaries, indent=2), encoding="utf-8")
    lines = [
        f"# {skill_id} Reproduction",
        "",
        f"- Completed runs: {len(summaries)}/{len(BATCHES) * len(CONDITIONS)}",
        f"- Pytest pass: {sum(1 for s in summaries if s.get('eval', {}).get('passed'))}/{len(summaries)}",
        f"- Execution: Codex inside Docker image `{cfg['image']}`; pytest verifier only",
        f"- Model: `{MODEL}`",
        f"- Repo commit: `{cfg['commit']}`",
        "- Conditions: no-skill, no-skill-karpathy, original, original-karpathy",
        f"- Note: this local checkout contains 10 batch instances for this skill; the paper table reports {cfg['paper_tasks']} tasks.",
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
        token_size = token_estimate((skill_root(skill_id) / "variants" / f"{condition}.md").read_text(encoding="utf-8"))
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
    (reports / f"{cfg['short']}_repro_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--skills", nargs="*", default=list(SKILLS))
    parser.add_argument("--batches", nargs="*", default=BATCHES)
    parser.add_argument("--conditions", nargs="*", default=CONDITIONS)
    parser.add_argument("--jobs", type=int, default=3)
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--setup-only", action="store_true")
    args = parser.parse_args()
    for skill_id in args.skills:
        ensure_repo(skill_id)
        ensure_static(skill_id)
        write_report(skill_id)
        if args.setup_only:
            continue
        queue = [(batch, condition) for batch in args.batches for condition in args.conditions]

        def task(item: tuple[str, str]) -> dict[str, Any]:
            batch, condition = item
            summary = run_one(skill_id, batch, condition, args.force)
            write_report(skill_id)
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
                print(f"[{skill_id} {idx}/{len(queue)}] {batch} {condition} " + json.dumps(future.result()), flush=True)
        write_report(skill_id)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
