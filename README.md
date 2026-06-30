# Skill Utility Artifact

This repository contains the code, task data, derived results, and documentation for the paper:

Packaging Software Engineering Knowledge for LLM Agents: Skill Structure, Representation, and Conditional Utility

The artifact is organized by research question. It is designed for review and reproduction without bundling large third-party benchmark checkouts or Docker images.

## Repository Layout

| Path | Purpose |
| --- | --- |
| `paper/` | LaTeX source and bibliography for the paper. |
| `rq1_corpus/` | Corpus-analysis scripts, annotation schema, manifests, and derived CSV/Markdown outputs. |
| `rq2_controlled_tasks/` | Six controlled software-engineering task families, skill variants, runner, result files, and analysis script. |
| `rq3_swe_reproduction/` | Local reproduction scripts, variants, and summaries for seven SWE-Skills-Bench cases. |
| `rq3_istio_style_full/` | Full Istio writing-condition experiment for the main model configuration. |
| `rq3_istio_style_mini/` | Istio writing-condition experiment for the smaller model configuration. |
| `rq3_external_candidates/` | External skill-candidate search scripts and summary reports. |
| `rq3_small_model_pilots/` | Llama and mini-swe-agent pilot scripts and summaries. |
| `docs/experiment_timeline_pack/` | Chronological experiment notes used to trace the study history. |

## Environment

Tested locally on macOS with Python 3.11 or newer. The agent experiments also require:

- Codex CLI for Codex-based runs.
- Docker for SWE-Skills-Bench and SkillsBench style task environments.
- Optional mini-swe-agent for the lightweight agent pilot.
- API access for the model used by the runner.

Install Python dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Some runners call external CLIs and Docker images. Those parts cannot be reproduced with Python dependencies alone.

## RQ1 Corpus Analysis

The artifact includes derived corpus outputs under:

```bash
rq1_corpus/data/analysis_baseline/
rq1_corpus/data/manifests/
```

The raw 2,000 skill packages are excluded to keep the repository small. Rebuild or refresh them with the scripts in `rq1_corpus/scripts/`:

```bash
python rq1_corpus/scripts/download_sampled_skills.py
python rq1_corpus/scripts/analyze_skillmd_method.py --run-dir skills_data/sampled_skills_1000
python rq1_corpus/scripts/analyze_skill_artifacts.py --run-dir skills_data/sampled_skills_1000
python rq1_corpus/scripts/audit_skill_dependencies.py --sample-dir skills_data/sampled_skills_1000
```

Expected derived files include `structuredness_score.csv`, `features_all.csv`, `script_ops.csv`, `data_asset_stats.csv`, `example_stats.csv`, and `dependency_audit.md`.

## RQ2 Controlled Tasks

This part is self-contained. It includes:

- Six task families: `SE01` to `SE06`.
- Skill conditions `S0` to `S6`, plus optional Karpathy overlay variants.
- Task inputs, expected outputs, prompts, and recorded agent outputs.
- Runner and analysis scripts.

Recompute result summaries from existing outputs:

```bash
cd rq2_controlled_tasks
python analyze_results.py
```

Rerun the agent experiment:

```bash
cd rq2_controlled_tasks
python run_experiment.py
```

The rerun requires Codex CLI and model credentials. Results can vary with model version, service state, and tool harness behavior.

## RQ3 SWE-Skills-Bench Reproduction

This folder contains the local reproduction scripts, skill variants, and summary reports:

```bash
rq3_swe_reproduction/
```

The large upstream SWE-Skills-Bench repository checkouts, run workspaces, and Docker caches are excluded. To reproduce from scratch:

1. Install Docker.
2. Clone or download SWE-Skills-Bench following the benchmark's instructions.
3. Place or configure the benchmark checkout as expected by the runner scripts.
4. Run the relevant script, for example:

```bash
python rq3_swe_reproduction/swe_codex_prompt_repro/run_prompt_repro.py
python rq3_swe_reproduction/swe_codex_gitlab_repro/run_gitlab_repro.py
python rq3_swe_reproduction/swe_codex_tdd_repro/run_tdd_repro.py
```

For the remaining reproduced cases, summaries and variants are included. Some original run scripts were exploratory and depend on local benchmark cache paths.

## RQ3 Istio Writing Conditions

Main model configuration:

```bash
python rq3_istio_style_full/run_istio_style_full.py
```

Smaller model configuration:

```bash
python rq3_istio_style_mini/run_istio_style_mini.py
```

Both require Codex CLI, Docker, and the SWE-Skills-Bench Istio task environment. Reports and coverage matrices are included under each `reports/` directory.

## Small-Model and Lightweight-Agent Pilots

Pilot scripts and summaries are in:

```bash
rq3_small_model_pilots/
```

These runs are boundary evidence only. They depend on local model routing and mini-swe-agent setup.

## Paper Build

Build the paper:

```bash
cd paper
pdflatex paper.tex
bibtex paper
pdflatex paper.tex
pdflatex paper.tex
```

## Reproducibility Notes

- Agent runs are inherently model- and harness-dependent.
- Runtime token counts depend on the agent loop and provider accounting.
- Docker image builds and upstream benchmark versions should be pinned by the reproducer when rerunning external benchmarks.
- This artifact preserves the scripts, variants, deterministic task data, derived outputs, and summary reports used for the submitted paper.
- Simulated secret strings in the controlled security-scan task were replaced with obvious placeholders to avoid repository secret-scanning false positives. This preserves correctness labels and recorded runtime usage. Static skill-token estimates may differ by a few tokens from the paper tables.
- `MANIFEST.sha256` records checksums for the packaged files.
