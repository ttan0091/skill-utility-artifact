#!/usr/bin/env python3
"""Run agent skill style experiment for SE tasks (6 tasks x 7 styles x 30 cases each)."""

import csv
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent
SANDBOX_ROOT = SCRIPT_DIR / "sandboxes"
RESULTS_DIR = SCRIPT_DIR / "results" / "agent"

TASKS = [
    "SE01_bug_triage",
    "SE02_code_review",
    "SE03_security_scan",
    "SE04_code_generation",
    "SE05_sql_generation",
    "SE06_test_generation",
]
STYLES = ["S0", "S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8"]
S0_TEXT = "# Instructions\n\nYou are a helpful assistant. Complete the task as requested.\n"
KARPATHY_PATH = SCRIPT_DIR.parent.parent / "5.25" / "karpathy_guidelines_claude.md"


def load_task_prompt(task: str) -> str:
    """Read task_instruction.txt from the task directory."""
    return (SCRIPT_DIR / task / "task_instruction.txt").read_text().strip()


def json_to_csv(json_path: Path, csv_path: Path):
    """Convert input.json to input.csv.

    Complex fields (lists, dicts) are JSON-encoded as strings so the
    agent can json.loads() them reliably (avoiding Python repr ambiguity).
    """
    with open(json_path) as f:
        data = json.load(f)
    if not data:
        return
    keys = list(data[0].keys())
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        for row in data:
            encoded = {}
            for k, v in row.items():
                if isinstance(v, (list, dict)):
                    encoded[k] = json.dumps(v, ensure_ascii=False)
                else:
                    encoded[k] = v
            w.writerow(encoded)


def build_agents_md(task: str, style: str, outfile: Path):
    if style == "S0":
        outfile.write_text(S0_TEXT)
        return
    if style == "S8":
        karpathy = KARPATHY_PATH.read_text(encoding="utf-8")
        outfile.write_text(f"{S0_TEXT}\n\n{karpathy}", encoding="utf-8")
        return
    import shutil
    pattern = list((SCRIPT_DIR / task).glob(f"{style}_*.md"))
    if not pattern:
        raise FileNotFoundError(f"Skill file not found: {SCRIPT_DIR / task / f'{style}_*.md'}")
    shutil.copy2(pattern[0], outfile)


def setup_sandbox(task: str, style: str) -> Path:
    d = SANDBOX_ROOT / f"{task}_{style}"
    d.mkdir(parents=True, exist_ok=True)
    json_to_csv(SCRIPT_DIR / task / "input.json", d / "input.csv")
    # Also copy input.json directly for tasks where agent might prefer it
    import shutil
    shutil.copy2(SCRIPT_DIR / task / "input.json", d / "input.json")
    build_agents_md(task, style, d / "AGENTS.md")
    (d / "output.json").unlink(missing_ok=True)
    return d


def run_one(task: str, style: str) -> dict:
    done_flag = RESULTS_DIR / f"{task}_{style}_done"
    if done_flag.exists():
        return {"task": task, "style": style, "status": "skipped"}

    sandbox = setup_sandbox(task, style)
    jsonl_path = RESULTS_DIR / f"{task}_{style}.jsonl"
    reply_path = RESULTS_DIR / f"{task}_{style}_reply.txt"
    prompt = load_task_prompt(task)

    ts = time.strftime("%H:%M:%S")
    print(f"[{ts}] START {task}/{style}", flush=True)
    start = time.time()

    try:
        result = subprocess.run(
            [
                "codex", "exec",
                "-C", str(sandbox),
                "-s", "workspace-write",
                "--skip-git-repo-check",
                "--json",
                "-o", str(reply_path),
                prompt,
            ],
            capture_output=True,
            text=True,
            timeout=1200,
        )
        jsonl_path.write_text(result.stdout)
    except subprocess.TimeoutExpired:
        elapsed = time.time() - start
        print(f"[{time.strftime('%H:%M:%S')}] TIMEOUT {task}/{style} ({elapsed:.0f}s)", flush=True)
        return {"task": task, "style": style, "status": "timeout", "elapsed": elapsed}

    elapsed = time.time() - start
    timing_line = json.dumps({"task": task, "style": style, "start": start, "end": start + elapsed})
    with open(RESULTS_DIR / "timing.jsonl", "a") as f:
        f.write(timing_line + "\n")

    done_flag.touch()
    print(f"[{time.strftime('%H:%M:%S')}] DONE  {task}/{style} ({elapsed:.1f}s)", flush=True)
    return {"task": task, "style": style, "status": "done", "elapsed": elapsed}


def main():
    parallel = "--parallel" in sys.argv
    only_task = None
    only_style = None
    for arg in sys.argv:
        if arg.startswith("--task="):
            only_task = arg.split("=", 1)[1]
        if arg.startswith("--style="):
            only_style = arg.split("=", 1)[1]
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    cases = [(t, s) for t in TASKS for s in STYLES]
    if only_task:
        cases = [(t, s) for t, s in cases if t == only_task]
    if only_style:
        cases = [(t, s) for t, s in cases if s == only_style]
    total = len(cases)
    done = sum(1 for t, s in cases if (RESULTS_DIR / f"{t}_{s}_done").exists())
    print(f"Total cases: {total}, already done: {done}, remaining: {total - done}")
    print(f"Mode: {'parallel' if parallel else 'sequential'}\n")

    if parallel:
        with ProcessPoolExecutor(max_workers=7) as executor:
            futures = {executor.submit(run_one, t, s): (t, s) for t, s in cases}
            for future in as_completed(futures):
                r = future.result()
                if r["status"] == "timeout":
                    t, s = futures[future]
                    print(f"  WARNING: {t}/{s} timed out")
    else:
        for t, s in cases:
            run_one(t, s)

    print("\n=== All experiments complete ===\n")
    subprocess.run([sys.executable, str(SCRIPT_DIR / "analyze_results.py")])


if __name__ == "__main__":
    main()
