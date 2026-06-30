# mini-swe-agent OpenAI Istio Pilot

## 设置

- skill: `istio-traffic-management`
- batch: `batch1`
- agent: `mini-swe-agent 2.4.2`
- model: `openai/gpt-4o`
- key 来源: `<OPENAI_ENV_FILE>`
- agent 执行: host local 隔离 repo
- 评估执行: SWE-Skills Docker pytest
- mini 步数上限: `8`
- agent 超时: `300s`

## 结果

| condition | pytest | mini 秒数 | eval 秒数 | prompt tokens | cached | completion tokens | reasoning | total tokens | api calls | skill tokens |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| no-skill | 通过 | 25.9 | 1.3 | 19909 | 17280 | 1438 | 0 | 21347 | 8 | 1 |
| original | 通过 | 19.9 | 1.3 | 16326 | 12288 | 1104 | 0 | 17430 | 4 | 1439 |

## 行为观察

- `no-skill` 通过 8 次 agent 调用完成，先检查 `samples`，再逐个生成 `virtual-service.yaml`、`destination-rule.yaml`、`deployments.yaml`、`gateway.yaml` 和 `verify.sh`。
- `original` 通过 4 次 agent 调用完成，直接创建目标目录并生成所需文件。
- 两组都只写入 `samples/canary-demo/`，没有下载 Istio release，也没有污染其他路径。

## 与 Llama 3.1 8B pilot 对比

| model | no-skill | original | 主要结论 |
| --- | ---: | ---: | --- |
| `meta-llama/llama-3.1-8b-instruct` | 失败，12/14 | 失败，0/14 | 8B 能执行 shell，但任务生成不稳，original 被 `istioctl` 相关内容带偏 |
| `openai/gpt-4o` | 通过，14/14 | 通过，14/14 | agent scaffold 可用，OpenAI 模型能正确执行同一任务 |

## 解释

这轮说明 mini-swe-agent 本身可作为轻量 agent scaffold 使用。之前 Llama 失败的主因更像是小模型能力与指令跟随不足，尤其是遇到原始 skill 里的工具命令后容易偏离文件生成任务。

但这轮也说明 `istio batch1` 对 `gpt-4o` 已经饱和，`no-skill` 也能过。它适合验证 agent scaffold 和执行环境，不适合作为研究 skill 是否带来正确率提升的主实验 case。

## 文件

- 机器可读汇总: `<LOCAL_RA3_ROOT>/6.18/mini_swe_openai_istio_pilot/reports/summary.json`
- 英文汇总: `<LOCAL_RA3_ROOT>/6.18/mini_swe_openai_istio_pilot/reports/summary.md`
- no-skill trajectory: `<LOCAL_RA3_ROOT>/6.18/mini_swe_openai_istio_pilot/runs/batch1__istio-traffic-management__no-skill/trajectory.traj`
- original trajectory: `<LOCAL_RA3_ROOT>/6.18/mini_swe_openai_istio_pilot/runs/batch1__istio-traffic-management__original/trajectory.traj`
