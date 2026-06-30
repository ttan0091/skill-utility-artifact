#!/usr/bin/env python3
"""Run external SkillsBench candidates with isolated Docker containers."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import textwrap
import time
from pathlib import Path
from typing import Any


ROOT = Path("<LOCAL_RA3_ROOT>/6.11")
SKILLSBENCH = ROOT / "external_skill_sources" / "skillsbench"
OUT_ROOT = ROOT / "skillsbench_external_repro"
HOST_CODEX_HOME = Path("<USER_HOME>/.codex")
CODEX_PACKAGE = "@openai/codex@0.135.0"
MODEL = "gpt-5.5"
DOCKER_PROXY = "http://host.docker.internal:7890"
CODEX_LAYER_IMAGE = "ra3-skillsbench-seismic-phase-picking-codex:latest"

TASKS: dict[str, dict[str, str]] = {
    "lab-unit-harmonization": {
        "workdir": "/root",
        "paper_note": "Verifier note: without skill Claude and GPT-5.2 each pass 22/41 conversion tests; with skill both pass 41/41.",
        "codex_install": "debian",
    },
    "manufacturing-equipment-maintenance": {
        "workdir": "/app",
        "paper_note": "SkillsBench candidate: manufacturing maintenance procedure task with domain-specific handbook and verifier.",
        "codex_install": "debian",
    },
    "manufacturing-fjsp-optimization": {
        "workdir": "/app",
        "paper_note": "SkillsBench candidate: flexible job-shop scheduling optimization with downtime and policy constraints.",
        "codex_install": "debian",
    },
    "suricata-custom-exfil": {
        "workdir": "/root",
        "paper_note": "SkillsBench candidate: cybersecurity workflow task requiring Suricata rule authoring and pcap validation.",
        "codex_install": "node22",
    },
    "energy-unit-commitment": {
        "workdir": "/root",
        "paper_note": "SkillsBench candidate: power-system unit commitment task with operating constraints and MILP-style workflow.",
        "codex_install": "debian",
    },
    "manufacturing-codebook-normalization": {
        "workdir": "/app",
        "paper_note": "SkillsBench candidate: manufacturing defect reason codebook normalization with station and product constraints.",
        "codex_install": "debian",
    },
    "invoice-fraud-detection": {
        "workdir": "/root",
        "paper_note": "SkillsBench candidate: finance fraud detection across PDF invoices, approved vendors, and purchase orders.",
        "codex_install": "debian",
    },
    "dapt-intrusion-detection": {
        "workdir": "/root",
        "paper_note": "SkillsBench candidate: DAPT2020 network traffic statistics and intrusion flag detection from pcap.",
        "codex_install": "debian",
    },
    "software-dependency-audit": {
        "workdir": "/root",
        "paper_note": "SkillsBench candidate: offline dependency vulnerability scanning with Trivy and CSV reporting.",
        "codex_install": "debian",
    },
    "paratransit-routing": {
        "workdir": "/root",
        "paper_note": "SkillsBench candidate: paratransit dial-a-ride routing with pickup/dropoff, capacity, time-window, and route consistency constraints.",
        "codex_install": "debian",
    },
    "hvac-control": {
        "workdir": "/root",
        "paper_note": "SkillsBench candidate: HVAC system identification, IMC/PID tuning, and closed-loop control under safety constraints.",
        "codex_install": "debian",
    },
    "radar-vital-signs": {
        "workdir": "/root",
        "paper_note": "SkillsBench candidate: radar signal processing workflow for heart-rate and breathing-rate extraction.",
        "codex_install": "debian",
    },
    "seismic-phase-picking": {
        "workdir": "/root",
        "paper_note": "SkillsBench candidate: seismic phase picking using waveform preprocessing and SeisBench/ObsPy APIs.",
        "codex_install": "debian",
    },
    "mario-coin-counting": {
        "workdir": "/root",
        "paper_note": "SkillsBench top-10 gain task: Mario video keyframe extraction and object counting.",
        "codex_install": "debian",
    },
    "sales-pivot-analysis": {
        "workdir": "/root",
        "paper_note": "SkillsBench top-10 gain task: PDF and spreadsheet pivot-table analysis.",
        "codex_install": "debian",
    },
    "flood-risk-analysis": {
        "workdir": "/root",
        "paper_note": "SkillsBench top-10 gain task: hydrology flood detection from USGS station records.",
        "codex_install": "debian",
    },
    "sec-financial-report": {
        "workdir": "/root",
        "paper_note": "SkillsBench top-10 gain task: SEC 13F financial report analysis with fuzzy fund and stock lookup.",
        "codex_install": "debian",
    },
    "protein-expression-analysis": {
        "workdir": "/root",
        "paper_note": "SkillsBench top-10 gain task: spreadsheet-based protein expression analysis.",
        "codex_install": "debian",
    },
    "offer-letter-generator": {
        "workdir": "/root",
        "paper_note": "SkillsBench top-10 gain task: DOCX offer letter template filling with conditional sections.",
        "codex_install": "debian",
    },
    "earthquake-plate-calculation": {
        "workdir": "/root",
        "paper_note": "SkillsBench top-10 gain task: geospatial plate boundary distance calculation.",
        "codex_install": "debian",
    },
}

CONDITIONS = ["no-skill", "original"]


def run_cmd(cmd: list[str], timeout: int | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)


def token_estimate(text: str) -> int:
    return max(1, len(re.findall(r"\w+|[^\w\s]", text, flags=re.UNICODE)))


def task_dir(task_id: str) -> Path:
    return SKILLSBENCH / "tasks" / task_id


def task_root(task_id: str) -> Path:
    return OUT_ROOT / task_id


def image_name(task_id: str, with_codex: bool = False) -> str:
    suffix = "codex" if with_codex else "base"
    clean = task_id.replace("_", "-")
    return f"ra3-skillsbench-{clean}-{suffix}:latest"


def run_id(task_id: str, condition: str, repeat: int) -> str:
    return f"{task_id}__{condition}__r{repeat}"


def ensure_task(task_id: str) -> None:
    required = [
        task_dir(task_id) / "instruction.md",
        task_dir(task_id) / "environment" / "Dockerfile",
        task_dir(task_id) / "tests" / "test.sh",
    ]
    missing = [str(path) for path in required if not path.exists()]
    if missing:
        raise FileNotFoundError("Missing task files: " + ", ".join(missing))
    task_root(task_id).mkdir(parents=True, exist_ok=True)
    (task_root(task_id) / "runs").mkdir(exist_ok=True)
    (task_root(task_id) / "reports").mkdir(exist_ok=True)


def prepare_base_build_context(task_id: str, cache: Path) -> Path:
    source = task_dir(task_id) / "environment"
    context = cache / "base_context"
    if context.exists():
        shutil.rmtree(context)
    shutil.copytree(source, context)
    dockerfile = context / "Dockerfile"
    text = dockerfile.read_text(encoding="utf-8")
    text = text.replace(
        "FROM ubuntu:24.04",
        "FROM ra3-skillsbench-mario-coin-counting-base:latest\nRUN rm -rf /root/* /app/* 2>/dev/null || true",
    )
    text = text.replace(
        "FROM python:3.12-slim",
        "FROM ra3-skillsbench-mario-coin-counting-base:latest\nRUN rm -rf /root/* /app/* 2>/dev/null || true",
    )
    if task_id == "flood-risk-analysis":
        text = re.sub(
            r"RUN apt-get update && apt-get install -y \\\n\s+python3 \\\n\s+python3-pip \\\n\s+&& rm -rf /var/lib/apt/lists/\*",
            "RUN true",
            text,
        )
    if task_id == "earthquake-plate-calculation":
        text = re.sub(
            r"RUN apt-get update && apt-get install -y \\\n\s+curl \\\n\s+git \\\n\s+vim \\\n\s+&& rm -rf /var/lib/apt/lists/\*",
            "RUN true",
            text,
        )
    text = text.replace(
        "apt-get update && apt-get install -y",
        "apt-get -o Acquire::Retries=5 update && apt-get -o Acquire::Retries=5 install -y --fix-missing",
    )
    text = text.replace(
        "pip install ",
        f"pip install --proxy {DOCKER_PROXY} --timeout 120 --retries 10 ",
    )
    text = text.replace(
        "pip3 install ",
        f"pip3 install --proxy {DOCKER_PROXY} --timeout 120 --retries 10 ",
    )
    if task_id == "earthquake-plate-calculation":
        text = text.replace(
            "pip install --proxy",
            "pip install --break-system-packages --proxy",
        )
        text = text.replace("--timeout 120", "--timeout 300")
        text = text.replace("RUN pip install", "RUN pip cache purge || true\nRUN pip install --no-cache-dir")
    dockerfile.write_text(text, encoding="utf-8")
    return context


def ensure_images(task_id: str) -> None:
    ensure_task(task_id)
    base = image_name(task_id)
    codex = image_name(task_id, with_codex=True)
    check = run_cmd(["docker", "image", "inspect", codex], timeout=60)
    if check.returncode == 0:
        return

    cache = task_root(task_id) / "cache"
    cache.mkdir(exist_ok=True)
    env_dir = prepare_base_build_context(task_id, cache)
    build = run_cmd(
        [
            "docker",
            "build",
            "--platform",
            "linux/amd64",
            "--pull=false",
            "--build-arg",
            "HTTP_PROXY=",
            "--build-arg",
            "HTTPS_PROXY=",
            "--build-arg",
            "http_proxy=",
            "--build-arg",
            "https_proxy=",
            "-t",
            base,
            str(env_dir),
        ],
        timeout=1800,
    )
    (cache / "base_build_stdout.txt").write_text(build.stdout or "", encoding="utf-8")
    (cache / "base_build_stderr.txt").write_text(build.stderr or "", encoding="utf-8")
    if build.returncode != 0:
        raise RuntimeError(f"Base image build failed for {task_id}\nSTDOUT:\n{build.stdout}\nSTDERR:\n{build.stderr}")

    dockerfile = cache / "Dockerfile.codex"
    copy_source_available = run_cmd(["docker", "image", "inspect", CODEX_LAYER_IMAGE], timeout=60).returncode == 0
    install_mode = TASKS[task_id].get("codex_install", "debian")
    if install_mode == "node22":
        dockerfile_text = f"""
        FROM {base}
        ENV HTTP_PROXY={DOCKER_PROXY}
        ENV HTTPS_PROXY={DOCKER_PROXY}
        ENV http_proxy={DOCKER_PROXY}
        ENV https_proxy={DOCKER_PROXY}
        RUN /opt/node22/bin/node /opt/node22/lib/node_modules/npm/bin/npm-cli.js config set fetch-retries 5 && /opt/node22/bin/node /opt/node22/lib/node_modules/npm/bin/npm-cli.js config set fetch-retry-mintimeout 20000 && /opt/node22/bin/node /opt/node22/lib/node_modules/npm/bin/npm-cli.js config set fetch-retry-maxtimeout 120000 && /opt/node22/bin/node /opt/node22/lib/node_modules/npm/bin/npm-cli.js install --include=optional -g --prefix /opt/openai-codex {CODEX_PACKAGE} @openai/codex-linux-x64@npm:@openai/codex@0.135.0-linux-x64
        ENV PATH=/opt/openai-codex/bin:/opt/node22/bin:$PATH
        RUN mkdir -p /home/dev/.codex
        """
    elif copy_source_available and image_name(task_id, with_codex=True) != CODEX_LAYER_IMAGE:
        dockerfile_text = f"""
        FROM {CODEX_LAYER_IMAGE} AS codex_src
        FROM {base}
        ENV HTTP_PROXY={DOCKER_PROXY}
        ENV HTTPS_PROXY={DOCKER_PROXY}
        ENV http_proxy={DOCKER_PROXY}
        ENV https_proxy={DOCKER_PROXY}
        COPY --from=codex_src /usr/bin/node /usr/bin/node
        COPY --from=codex_src /usr/bin/npm /usr/bin/npm
        COPY --from=codex_src /usr/bin/npx /usr/bin/npx
        COPY --from=codex_src /usr/share/nodejs /usr/share/nodejs
        COPY --from=codex_src /usr/local/lib/node_modules /usr/local/lib/node_modules
        RUN mkdir -p /opt/codex-libs
        COPY --from=codex_src /lib/x86_64-linux-gnu/libcrypto.so.3 /opt/codex-libs/
        COPY --from=codex_src /lib/x86_64-linux-gnu/libssl.so.3 /opt/codex-libs/
        COPY --from=codex_src /lib/x86_64-linux-gnu/libnode.so.115 /lib/x86_64-linux-gnu/
        COPY --from=codex_src /lib/x86_64-linux-gnu/libuv.so.1 /lib/x86_64-linux-gnu/
        COPY --from=codex_src /lib/x86_64-linux-gnu/libcares.so.2 /lib/x86_64-linux-gnu/
        COPY --from=codex_src /lib/x86_64-linux-gnu/libnghttp2.so.14 /lib/x86_64-linux-gnu/
        COPY --from=codex_src /lib/x86_64-linux-gnu/libicui18n.so.76 /lib/x86_64-linux-gnu/
        COPY --from=codex_src /lib/x86_64-linux-gnu/libicuuc.so.76 /lib/x86_64-linux-gnu/
        COPY --from=codex_src /lib/x86_64-linux-gnu/libicudata.so.76 /lib/x86_64-linux-gnu/
        COPY --from=codex_src /lib/x86_64-linux-gnu/libbrotlidec.so.1 /lib/x86_64-linux-gnu/
        COPY --from=codex_src /lib/x86_64-linux-gnu/libbrotlienc.so.1 /lib/x86_64-linux-gnu/
        COPY --from=codex_src /lib/x86_64-linux-gnu/libbrotlicommon.so.1 /lib/x86_64-linux-gnu/
        COPY --from=codex_src /lib/x86_64-linux-gnu/libzstd.so.1 /lib/x86_64-linux-gnu/
        ENV LD_LIBRARY_PATH=/opt/codex-libs
        RUN ln -sf ../lib/node_modules/@openai/codex/bin/codex.js /usr/local/bin/codex
        RUN mkdir -p /home/dev/.codex && codex --version
        """
    else:
        dockerfile_text = f"""
        FROM {base}
        ENV DEBIAN_FRONTEND=noninteractive
        ENV HTTP_PROXY={DOCKER_PROXY}
        ENV HTTPS_PROXY={DOCKER_PROXY}
        ENV http_proxy={DOCKER_PROXY}
        ENV https_proxy={DOCKER_PROXY}
        RUN apt-get -o Acquire::Retries=5 update && apt-get -o Acquire::Retries=5 install -y --no-install-recommends nodejs npm ca-certificates && rm -rf /var/lib/apt/lists/*
        RUN npm config set fetch-retries 5 && npm config set fetch-retry-mintimeout 20000 && npm config set fetch-retry-maxtimeout 120000 && npm install --include=optional -g {CODEX_PACKAGE}
        RUN mkdir -p /home/dev/.codex
        """
    dockerfile.write_text(textwrap.dedent(dockerfile_text).strip() + "\n", encoding="utf-8")
    build_codex = run_cmd(
        [
            "docker",
            "build",
            "--platform",
            "linux/amd64",
            "--build-arg",
            f"HTTP_PROXY={DOCKER_PROXY}",
            "--build-arg",
            f"HTTPS_PROXY={DOCKER_PROXY}",
            "--build-arg",
            f"http_proxy={DOCKER_PROXY}",
            "--build-arg",
            f"https_proxy={DOCKER_PROXY}",
            "-t",
            codex,
            "-f",
            str(dockerfile),
            str(cache),
        ],
        timeout=1800,
    )
    (cache / "codex_build_stdout.txt").write_text(build_codex.stdout or "", encoding="utf-8")
    (cache / "codex_build_stderr.txt").write_text(build_codex.stderr or "", encoding="utf-8")
    if build_codex.returncode != 0:
        raise RuntimeError(
            f"Codex image build failed for {task_id}\nSTDOUT:\n{build_codex.stdout}\nSTDERR:\n{build_codex.stderr}"
        )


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


def write_event_index(run_dir: Path) -> dict[str, int]:
    jsonl_path = run_dir / "codex_events.jsonl"
    index: dict[str, Any] = {
        "agent_messages": [],
        "command_executions": [],
        "file_changes": [],
        "usage_objects": [],
        "turn_completed": False,
    }
    raw_event_count = 0

    def visit(obj: Any) -> None:
        if isinstance(obj, dict):
            if obj.get("type") == "agent_message":
                index["agent_messages"].append(obj)
            if obj.get("type") == "command_execution":
                index["command_executions"].append(obj)
            if obj.get("type") == "file_change":
                index["file_changes"].append(obj)
            if obj.get("type") == "turn.completed":
                index["turn_completed"] = True
            usage = obj.get("usage")
            if isinstance(usage, dict):
                index["usage_objects"].append(usage)
            for value in obj.values():
                visit(value)
        elif isinstance(obj, list):
            for item in obj:
                visit(item)

    if jsonl_path.exists():
        for line in jsonl_path.read_text(encoding="utf-8", errors="replace").splitlines():
            raw_event_count += 1
            try:
                visit(json.loads(line))
            except json.JSONDecodeError:
                continue
    index["raw_event_count"] = raw_event_count
    index_path = run_dir / "event_index.json"
    index_path.write_text(json.dumps(index, indent=2, ensure_ascii=False), encoding="utf-8")
    return {
        "raw_event_count": raw_event_count,
        "agent_message_count": len(index["agent_messages"]),
        "command_execution_count": len(index["command_executions"]),
        "file_change_count": len(index["file_changes"]),
        "usage_object_count": len(index["usage_objects"]),
    }


def has_turn_completed(jsonl_path: Path) -> bool:
    if not jsonl_path.exists():
        return False
    try:
        lines = jsonl_path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return False
    for line in reversed(lines[-50:]):
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue
        if obj.get("type") == "turn.completed":
            return True
    return False


def build_prompt(task_id: str, condition: str) -> str:
    instruction = (task_dir(task_id) / "instruction.md").read_text(encoding="utf-8")
    skill_note = ""
    if condition == "original":
        skill_note = textwrap.dedent(
            """
            Skill package is available at /root/.claude/skills.
            Before solving, inspect the relevant SKILL.md and reference files there, then apply that guidance.
            """
        ).strip()
    return textwrap.dedent(
        f"""
        INTERNAL_INSTRUCTION: DO_NOT_ASK_OR_PLAN
        You are running inside the same Docker container that will evaluate the task.
        Work directly in {TASKS[task_id]["workdir"]}.
        Follow the exact output paths required by the task.
        Do not ask clarifying questions.
        Keep all generated files inside the task-required paths or under {TASKS[task_id]["workdir"]}/.codex_tmp.
        Before finishing, run the most relevant local verification command you can.
        At the end, briefly report changed files and verification commands.

        {skill_note}

        <task>
        {instruction}
        </task>
        """
    ).strip()


def prepare_run(task_id: str, condition: str, repeat: int, force: bool) -> tuple[Path, Path, Path]:
    run_dir = task_root(task_id) / "runs" / run_id(task_id, condition, repeat)
    summary = run_dir / "summary.json"
    if force and run_dir.exists():
        shutil.rmtree(run_dir)
    if summary.exists():
        return run_dir, run_dir / "codex_home", run_dir / "artifacts"
    if run_dir.exists():
        shutil.rmtree(run_dir)
    run_dir.mkdir(parents=True)
    tests = run_dir / "tests"
    shutil.copytree(task_dir(task_id) / "tests", tests)
    codex_home = run_dir / "codex_home"
    codex_home.mkdir()
    artifacts = run_dir / "artifacts"
    artifacts.mkdir()
    return run_dir, codex_home, artifacts


def docker_run_args(task_id: str, condition: str, run_dir: Path, codex_home: Path, artifacts: Path) -> list[str]:
    args = [
        "docker",
        "run",
        "-d",
        "--platform",
        "linux/amd64",
        "-e",
        f"HTTP_PROXY={DOCKER_PROXY}",
        "-e",
        f"HTTPS_PROXY={DOCKER_PROXY}",
        "-e",
        f"http_proxy={DOCKER_PROXY}",
        "-e",
        f"https_proxy={DOCKER_PROXY}",
        "-v",
        f"{run_dir / 'tests'}:/tests:ro",
        "-v",
        f"{artifacts}:/artifacts",
        "-v",
        f"{codex_home}:/home/dev/.codex",
        "-v",
        f"{HOST_CODEX_HOME / 'auth.json'}:/home/dev/.codex/auth.json:ro",
        "-v",
        f"{HOST_CODEX_HOME / 'config.toml'}:/home/dev/.codex/config.toml:ro",
    ]
    if condition == "original":
        args.extend(["-v", f"{task_dir(task_id) / 'environment' / 'skills'}:/root/.claude/skills:ro"])
    args.extend([image_name(task_id, with_codex=True), "sleep", "infinity"])
    return args


def start_container(task_id: str, condition: str, run_dir: Path, codex_home: Path, artifacts: Path) -> str:
    result = run_cmd(docker_run_args(task_id, condition, run_dir, codex_home, artifacts), timeout=120)
    if result.returncode != 0:
        raise RuntimeError(f"docker run failed\nSTDOUT:\n{result.stdout}\nSTDERR:\n{result.stderr}")
    return result.stdout.strip()


def docker_exec(container: str, command: str, timeout: int | None = None) -> subprocess.CompletedProcess[str]:
    return run_cmd(
        [
            "docker",
            "exec",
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
            "-e",
            "UV_HTTP_TIMEOUT=300",
            "-e",
            "UV_CONCURRENT_DOWNLOADS=1",
            container,
            "bash",
            "-lc",
            command,
        ],
        timeout=timeout,
    )


def run_codex(task_id: str, container: str, run_dir: Path, prompt: str) -> dict[str, Any]:
    stdout_path = run_dir / "codex_events.jsonl"
    stderr_path = run_dir / "codex_stderr.txt"
    final_path = Path("/artifacts/codex_final.txt")
    cmd_text = textwrap.dedent(
        f"""
        set -e
        cd {TASKS[task_id]["workdir"]}
        codex --search --sandbox=danger-full-access --ask-for-approval=never \
          -c sandbox_workspace_write.network_access=true \
          exec -m {MODEL} -C {TASKS[task_id]["workdir"]} --skip-git-repo-check --json \
          --output-last-message {final_path} -
        """
    ).strip()
    cmd = [
        "docker",
        "exec",
        "-i",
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
        "-w",
        TASKS[task_id]["workdir"],
        container,
        "bash",
        "-lc",
        cmd_text,
    ]
    start = time.time()
    stdout_path.parent.mkdir(parents=True, exist_ok=True)
    with stdout_path.open("w", encoding="utf-8") as stdout_handle:
        proc = subprocess.Popen(
            cmd,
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
            if has_turn_completed(stdout_path) and (run_dir / "artifacts" / "codex_final.txt").exists():
                if completed_at is None:
                    completed_at = now
                elif now - completed_at > 20:
                    proc.terminate()
                    note = "Terminated docker exec after Codex turn.completed to avoid CLI hang."
                    break
            if now > deadline:
                proc.kill()
                note = "Killed docker exec after 2400 second Codex timeout."
                break
            time.sleep(5)
        try:
            _, stderr = proc.communicate(timeout=30)
        except subprocess.TimeoutExpired:
            proc.kill()
            _, stderr = proc.communicate()
    stderr_path.write_text(stderr or "", encoding="utf-8")
    returncode = proc.returncode
    turn_completed = has_turn_completed(stdout_path) and (run_dir / "artifacts" / "codex_final.txt").exists()
    if turn_completed and returncode != 0:
        returncode = 0
    final_file = run_dir / "artifacts" / "codex_final.txt"
    return {
        "returncode": returncode,
        "raw_returncode": proc.returncode,
        "duration_sec": round(time.time() - start, 3),
        "final_message": final_file.read_text(encoding="utf-8", errors="replace") if final_file.exists() else "",
        "usage": parse_usage(stdout_path),
        "note": note,
    }


def run_eval(container: str, run_dir: Path) -> dict[str, Any]:
    start = time.time()
    result = docker_exec(container, "bash /tests/test.sh", timeout=1200)
    (run_dir / "eval_stdout.txt").write_text(result.stdout or "", encoding="utf-8")
    (run_dir / "eval_stderr.txt").write_text(result.stderr or "", encoding="utf-8")
    copy_logs = run_cmd(["docker", "cp", f"{container}:/logs", str(run_dir / "logs")], timeout=120)
    if copy_logs.returncode != 0:
        (run_dir / "docker_cp_logs_stderr.txt").write_text(copy_logs.stderr or "", encoding="utf-8")
    reward_path = run_dir / "logs" / "verifier" / "reward.txt"
    reward: float | None = None
    if reward_path.exists():
        try:
            reward = float(reward_path.read_text(encoding="utf-8").strip())
        except ValueError:
            reward = None
    return {
        "returncode": result.returncode,
        "duration_sec": round(time.time() - start, 3),
        "reward": reward,
        "passed": reward is not None and reward >= 0.999,
    }


def collect_container_artifacts(container: str, run_dir: Path) -> dict[str, Any]:
    artifact_root = run_dir / "container_artifacts"
    artifact_root.mkdir(exist_ok=True)
    inspect = run_cmd(["docker", "inspect", container], timeout=60)
    (run_dir / "docker_inspect.json").write_text(inspect.stdout or "", encoding="utf-8")
    if inspect.stderr:
        (run_dir / "docker_inspect_stderr.txt").write_text(inspect.stderr, encoding="utf-8")

    listing_command = (
        "for d in /root /app /logs; do "
        "if [ -d $d ]; then find $d -maxdepth 4 -type f -printf '%p\\t%s bytes\\n' 2>/dev/null; fi; "
        "done | sort"
    )
    listing = docker_exec(container, listing_command, timeout=120)
    (run_dir / "container_file_listing.txt").write_text(listing.stdout or "", encoding="utf-8")
    if listing.stderr:
        (run_dir / "container_file_listing_stderr.txt").write_text(listing.stderr, encoding="utf-8")

    known_paths = [
        "/root/.codex_tmp",
        "/app/.codex_tmp",
        "/app/output",
        "/root/ckd_lab_data_harmonized.csv",
        "/root/local.rules",
        "/root/report.json",
        "/root/fraud_report.json",
        "/root/security_audit.csv",
        "/root/network_stats.csv",
        "/root/results.csv",
        "/root/calibration_log.json",
        "/root/estimated_params.json",
        "/root/tuned_gains.json",
        "/root/control_log.json",
        "/root/metrics.json",
        "/root/counting_results.csv",
        "/root/demographic_analysis.xlsx",
        "/root/output",
        "/root/answers.json",
        "/root/protein_expression.xlsx",
        "/root/offer_letter_filled.docx",
        "/root/answer.json",
    ]
    copied: list[str] = []
    failed: dict[str, str] = {}
    for source in known_paths:
        exists = docker_exec(container, f"test -e {source}", timeout=30)
        if exists.returncode != 0:
            continue
        safe_name = source.strip("/").replace("/", "__")
        copy = run_cmd(["docker", "cp", f"{container}:{source}", str(artifact_root / safe_name)], timeout=300)
        if copy.returncode == 0:
            copied.append(source)
        else:
            failed[source] = copy.stderr or copy.stdout or "docker cp failed"
    metadata = {"copied_paths": copied, "failed_paths": failed}
    (run_dir / "container_artifacts_index.json").write_text(
        json.dumps(metadata, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    return metadata


def skill_token_count(task_id: str, condition: str) -> int:
    if condition == "no-skill":
        return 0
    total = 0
    skill_dir = task_dir(task_id) / "environment" / "skills"
    for path in sorted(skill_dir.rglob("*")):
        if path.is_file():
            total += token_estimate(path.read_text(encoding="utf-8", errors="replace"))
    return total


def latest_usage(summary: dict[str, Any]) -> dict[str, Any]:
    usages = summary.get("codex", {}).get("usage", {}).get("usage_objects", [])
    return usages[-1] if usages else {}


def run_one(task_id: str, condition: str, repeat: int, force: bool) -> dict[str, Any]:
    ensure_images(task_id)
    run_dir, codex_home, artifacts = prepare_run(task_id, condition, repeat, force)
    summary_path = run_dir / "summary.json"
    if summary_path.exists() and not force:
        return json.loads(summary_path.read_text(encoding="utf-8"))
    prompt = build_prompt(task_id, condition)
    (run_dir / "prompt.txt").write_text(prompt, encoding="utf-8")
    container = start_container(task_id, condition, run_dir, codex_home, artifacts)
    (run_dir / "container.txt").write_text(container + "\n", encoding="utf-8")
    try:
        codex = run_codex(task_id, container, run_dir, prompt)
        event_counts = write_event_index(run_dir)
        if codex["returncode"] == 0:
            eval_result = run_eval(container, run_dir)
        else:
            eval_result = {"returncode": None, "duration_sec": 0, "reward": None, "passed": False, "skipped": "codex_failed"}
        container_artifacts = collect_container_artifacts(container, run_dir)
    finally:
        run_cmd(["docker", "rm", "-f", container], timeout=120)
        shutil.rmtree(codex_home, ignore_errors=True)
    summary = {
        "run_id": run_id(task_id, condition, repeat),
        "task_id": task_id,
        "condition": condition,
        "repeat": repeat,
        "execution": "codex_inside_task_docker_then_task_verifier",
        "model": MODEL,
        "image": image_name(task_id, with_codex=True),
        "paper_note": TASKS[task_id]["paper_note"],
        "skill_token_estimate": skill_token_count(task_id, condition),
        "event_counts": event_counts,
        "container_artifacts": container_artifacts,
        "codex": codex,
        "eval": eval_result,
    }
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def collect_summaries(task_id: str) -> list[dict[str, Any]]:
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted((task_root(task_id) / "runs").glob("*/summary.json"))]


def write_report(task_id: str) -> None:
    summaries = collect_summaries(task_id)
    report = task_root(task_id) / "reports" / "summary.md"
    lines = [
        f"# SkillsBench 外部候选复现实验：{task_id}",
        "",
        f"- 模型：`{MODEL}`",
        "- 执行：Codex CLI 在任务 Docker 容器内运行，随后执行任务自带 verifier",
        f"- 论文或任务注释：{TASKS[task_id]['paper_note']}",
        "",
        "## 条件汇总",
        "",
        "| condition | runs | pass | avg reward | avg Codex 秒数 | avg input | avg cached | avg output | avg reasoning | skill token estimate |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for condition in CONDITIONS:
        subset = [s for s in summaries if s["condition"] == condition]
        n = len(subset)
        pass_count = sum(1 for s in subset if s.get("eval", {}).get("passed"))
        rewards = [float(s.get("eval", {}).get("reward", 0) or 0) for s in subset]
        avg_reward = sum(rewards) / n if n else 0
        avg_sec = sum(float(s.get("codex", {}).get("duration_sec", 0)) for s in subset) / n if n else 0
        usages = [latest_usage(s) for s in subset]
        def avg_usage(key: str) -> float:
            vals = [float(u.get(key, 0) or 0) for u in usages]
            return sum(vals) / n if n else 0
        token_count = subset[0]["skill_token_estimate"] if subset else skill_token_count(task_id, condition)
        lines.append(
            f"| {condition} | {n} | {pass_count} | {avg_reward:.3f} | {avg_sec:.1f} | "
            f"{avg_usage('input_tokens'):.0f} | {avg_usage('cached_input_tokens'):.0f} | "
            f"{avg_usage('output_tokens'):.0f} | {avg_usage('reasoning_output_tokens'):.0f} | {token_count} |"
        )
    lines.extend(
        [
            "",
            "## 单次运行",
            "",
            "| run | condition | pass | reward | Codex 秒数 | eval 秒数 | commands | file changes | input | cached | output | reasoning |",
            "| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
    )
    for summary in summaries:
        usage = latest_usage(summary)
        event_counts = summary.get("event_counts", {})
        lines.append(
            f"| {summary['run_id']} | {summary['condition']} | {summary.get('eval', {}).get('passed')} | "
            f"{summary.get('eval', {}).get('reward')} | {float(summary.get('codex', {}).get('duration_sec', 0)):.1f} | "
            f"{float(summary.get('eval', {}).get('duration_sec', 0)):.1f} | "
            f"{event_counts.get('command_execution_count', '')} | {event_counts.get('file_change_count', '')} | "
            f"{usage.get('input_tokens', '')} | {usage.get('cached_input_tokens', '')} | "
            f"{usage.get('output_tokens', '')} | {usage.get('reasoning_output_tokens', '')} |"
        )
    report.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--task", choices=sorted(TASKS), default="lab-unit-harmonization")
    parser.add_argument("--condition", choices=CONDITIONS + ["all"], default="all")
    parser.add_argument("--repeat", type=int, default=1)
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--report-only", action="store_true")
    args = parser.parse_args()

    ensure_task(args.task)
    if not args.report_only:
        conditions = CONDITIONS if args.condition == "all" else [args.condition]
        for condition in conditions:
            for repeat in range(1, args.repeat + 1):
                summary = run_one(args.task, condition, repeat, args.force)
                print(
                    json.dumps(
                        {
                            "run_id": summary["run_id"],
                            "condition": condition,
                            "reward": summary.get("eval", {}).get("reward"),
                            "passed": summary.get("eval", {}).get("passed"),
                            "codex_sec": summary.get("codex", {}).get("duration_sec"),
                        },
                        ensure_ascii=False,
                    )
                )
    write_report(args.task)
    print(task_root(args.task) / "reports" / "summary.md")


if __name__ == "__main__":
    main()
