# mini-swe-agent Llama 3.1 8B Istio Pilot

- Skill: `istio-traffic-management`
- Batch: `batch1`
- Agent: `mini-swe-agent 2.4.2`
- Model: `meta-llama/llama-3.1-8b-instruct` via OpenRouter
- Mini step limit: `8`
- Mini cost limit: `0.25`
- Agent timeout: `300s`
- Agent execution: host local isolated repo
- Eval execution: Docker pytest
- Completed runs: 2/2
- Pytest pass: 0/2

| condition | pass | mini_sec | eval_sec | prompt | cached | completion | reasoning | total | api_calls | skill_tokens | changed_paths |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| no-skill | False | 45.3 | 1.6 | 35078 | 0 | 3150 | 0 | 38228 | 8 | 1 | ?? samples/canary-demo/ |
| original | False | 64.8 | 1.4 | 36350 | 0 | 869 | 0 | 37219 | 8 | 1439 | ?? istio-1.15.2-osx.tar.gz<br>?? istio-1.15.2/ |

## Notes

- This pilot uses mini-swe-agent textbased OpenRouter mode.
- The agent modifies a per-run copied repository on the host.
- The verifier runs in the SWE-Skills Docker image against that copied repository.
