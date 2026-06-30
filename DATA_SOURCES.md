# Data Sources and Exclusions

## Included

- Controlled task definitions, skill variants, expected outputs, and recorded outputs for RQ2.
- Corpus-analysis manifests and derived CSV/Markdown outputs for RQ1.
- SWE-Skills-Bench reproduction variants and summary reports for RQ3.
- Istio writing-condition variants, coverage matrices, and summary reports.
- Small-model pilot summaries.
- Paper source and bibliography.

## Excluded

The following are intentionally excluded from this GitHub-sized artifact:

- Raw 2,000 public skill package corpus.
- Large upstream benchmark repositories.
- Docker images and Docker build caches.
- Agent run workspaces and cloned repositories.
- API keys, local configuration files, and credentials.

## Rebuilding Excluded Data

Use `rq1_corpus/scripts/download_sampled_skills.py` and the manifest files under `rq1_corpus/data/manifests/` to rebuild the corpus input.

Use the upstream benchmark repositories to rebuild SWE-Skills-Bench and SkillsBench task environments. The local scripts in this artifact document the expected variant names, conditions, and summary format.

## Main External Projects

- Agent Skills specification: https://agentskills.io/specification
- SWE-Skills-Bench
- SkillsBench
- SkillLearnBench
- mini-swe-agent

