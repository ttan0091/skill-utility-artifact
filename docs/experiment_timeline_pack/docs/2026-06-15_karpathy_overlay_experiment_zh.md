# Karpathy 固定提示词 overlay 对比实验

## 实验目的

检验在本地已验证有效的 SWE skill 上，使用 original skill 加 Karpathy 固定行为提示词后，正确率是否高于 original skill。

固定提示词来源：

- README: https://github.com/multica-ai/andrej-karpathy-skills/blob/main/README.md
- 本地保存: `<LOCAL_RA3_ROOT>/5.25/karpathy_guidelines_claude.md`

## 当前状态

已完成：

- 已保存 Karpathy 固定提示词原文到 5.25 根目录。
- 已新增 `no-skill-karpathy` 与 `original-karpathy` 条件。
- 已生成四个 overlay variant：
  - `<LOCAL_RA3_ROOT>/5.25/swe_codex_istio_repro/variants/no-skill-karpathy.md`
  - `<LOCAL_RA3_ROOT>/5.25/swe_codex_istio_repro/variants/original-karpathy.md`
  - `<LOCAL_RA3_ROOT>/5.25/swe_codex_prompt_repro/variants/no-skill-karpathy.md`
  - `<LOCAL_RA3_ROOT>/5.25/swe_codex_prompt_repro/variants/original-karpathy.md`
- 已修改 runner，使报告支持 `no-skill`、`no-skill-karpathy`、`original`、`original-karpathy` 四组。
- 2026-06-14 已完成两个 skill 的 `original-karpathy` 全量 10 batch 实验。
- 2026-06-15 已完成两个 skill 的 `no-skill-karpathy` 全量 10 batch 实验。

环境记录：

- Docker Desktop 的 daemon 没有启动成功。
- Docker 日志显示 VM 启动阶段 `virtualization.framework` 进程崩溃。
- 因 Docker 返回码 125 产生的 10 个 istio 无效 run 目录已删除，未计入实验结果。
- 2026-06-12 23:27 之后再次重启 Docker Desktop，进程和 unix socket 均存在，但 `<USER_HOME>/.docker/run/docker.sock` 的 `/_ping` 请求持续超时，`docker ps` 也持续 timeout。
- 2026-06-14 Docker 恢复后，发现新版 Docker 不支持把单个 config 文件挂载到已挂载目录内部。已修复 runner，改为把 `auth.json` 和 `config.toml` 复制进每个 run 的临时 `codex_home`，只挂载整个目录。

## 结果总表

| skill | condition | runs | pass | pass_rate | avg_codex_sec | skill_token_estimate | avg_input | avg_cached_input | avg_output | avg_reasoning |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| istio-traffic-management | no-skill | 10 | 7 | 0.700 | 282.3 | 1 | 363953.7 | 296422.4 | 7643.1 | 1013.4 |
| istio-traffic-management | no-skill-karpathy | 10 | 7 | 0.700 | 268.4 | 541 | 373997.9 | 318553.6 | 7510.8 | 1122.2 |
| istio-traffic-management | original | 10 | 8 | 0.800 | 236.3 | 1439 | 318960.5 | 257100.8 | 7480.6 | 1079.0 |
| istio-traffic-management | original-karpathy | 10 | 7 | 0.700 | 282.3 | 1986 | 422218.8 | 364659.2 | 7940.5 | 1116.9 |
| prompt-engineering-patterns | no-skill | 10 | 4 | 0.400 | 496.5 | 1 | 793373.2 | 725388.8 | 11641.9 | 1950.4 |
| prompt-engineering-patterns | no-skill-karpathy | 10 | 5 | 0.500 | 355.6 | 541 | 639080.0 | 564121.6 | 10694.3 | 2130.4 |
| prompt-engineering-patterns | original | 10 | 6 | 0.600 | 517.3 | 1394 | 1027811.3 | 949875.2 | 11514.0 | 1921.2 |
| prompt-engineering-patterns | original-karpathy | 10 | 5 | 0.500 | 294.9 | 1941 | 636510.8 | 578905.6 | 10548.0 | 1570.3 |

## 初步结论

- `istio-traffic-management`：`no-skill-karpathy` 为 7/10，等于 `no-skill`；`original-karpathy` 为 7/10，低于 `original` 的 8/10。
- `prompt-engineering-patterns`：`no-skill-karpathy` 为 5/10，高于 `no-skill` 的 4/10；`original-karpathy` 为 5/10，低于 `original` 的 6/10。
- 这组结果没有显示 Karpathy 固定提示词叠加后带来正确率提升。
- `original-karpathy` 的 skill token 估算高于 `original`，所以它也没有 token 成本优势。

## 复现实验命令

```bash
python3 <LOCAL_RA3_ROOT>/5.25/run_three_repro.py --skills istio-traffic-management --conditions original-karpathy --jobs 2 --force
python3 <LOCAL_RA3_ROOT>/5.25/swe_codex_prompt_repro/run_prompt_repro.py --conditions original-karpathy --jobs 2 --force
python3 <LOCAL_RA3_ROOT>/5.25/run_three_repro.py --skills istio-traffic-management --conditions no-skill-karpathy --jobs 1
python3 <LOCAL_RA3_ROOT>/5.25/swe_codex_prompt_repro/run_prompt_repro.py --conditions no-skill-karpathy --jobs 1
```

查看报告：

```bash
<LOCAL_RA3_ROOT>/5.25/swe_codex_istio_repro/reports/istio_repro_summary.md
<LOCAL_RA3_ROOT>/5.25/swe_codex_prompt_repro/reports/prompt_repro_summary.md
```

## 注意

本轮 overlay 包含两种定义：只加固定行为提示词的 `no-skill-karpathy`，以及完整原始 skill 加固定行为提示词的 `original-karpathy`。该实验只回答固定行为提示词叠加后是否提升正确率，不能回答低 token 改写是否保真。
