# mini-swe-agent Llama 3.1 8B Istio Pilot

## 设置

- skill: `istio-traffic-management`
- batch: `batch1`
- agent: `mini-swe-agent 2.4.2`
- model: `meta-llama/llama-3.1-8b-instruct`
- provider: OpenRouter
- agent 执行: host local 隔离 repo
- 评估执行: SWE-Skills Docker pytest
- mini 步数上限: `8`
- agent 超时: `300s`

## 结果

| condition | pytest | mini 秒数 | eval 秒数 | prompt tokens | cached | completion tokens | reasoning | total tokens | api calls | skill tokens | 主要写入 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| no-skill | 失败 | 45.3 | 1.6 | 35078 | 0 | 3150 | 0 | 38228 | 8 | 1 | `samples/canary-demo/` |
| original | 失败 | 64.8 | 1.4 | 36350 | 0 | 869 | 0 | 37219 | 8 | 1439 | `istio-1.15.2/`, `istio-1.15.2-osx.tar.gz` |

## 失败原因

- `no-skill` 创建了 5 个目标文件，pytest 通过 12/14。失败点是 `VirtualService` 把 90/10 写成两个 http block，verifier 要同一个 route block 下至少两个 weighted destinations；`verify.sh` 生成了乱码，且没有保留有效的 `istioctl analyze` 调用。
- `original` 没有生成目标 YAML 文件。它先尝试在 `samples/canary-demo` 里执行 `istioctl create`，失败后开始下载 Istio release，最终只留下 103M 解压目录和 26M tar 包。
- 这轮说明 mini-swe-agent textbased 模式可以让 8B 真实执行 shell 和写文件；但在当前 harness 下，原始 skill 诱导小模型把注意力转到工具安装与命令执行，任务完成度低于 no-skill。

## 解释边界

- 这轮应作为 RQ3 的小模型加 agent scaffold pilot。
- 它不能直接和此前 Codex in Docker 结果合并，因为 agent scaffold、动作协议、执行位置都变了。
- 若继续验证 mini-swe-agent，下一轮建议加通用 harness 约束：不要下载或安装外部工具，若命令不可用则直接实现仓库文件，并把评估仍放在 Docker 中。

## 文件

- 机器可读汇总: `<LOCAL_RA3_ROOT>/6.18/mini_swe_istio_pilot/reports/summary.json`
- 英文汇总: `<LOCAL_RA3_ROOT>/6.18/mini_swe_istio_pilot/reports/summary.md`
- no-skill trajectory: `<LOCAL_RA3_ROOT>/6.18/mini_swe_istio_pilot/runs/batch1__istio-traffic-management__no-skill/trajectory.traj`
- original trajectory: `<LOCAL_RA3_ROOT>/6.18/mini_swe_istio_pilot/runs/batch1__istio-traffic-management__original/trajectory.traj`
