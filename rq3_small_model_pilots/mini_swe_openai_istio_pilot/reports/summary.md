# mini-swe-agent OpenAI Istio Pilot

- Skill: `istio-traffic-management`
- Batch: `batch1`
- Agent: `mini-swe-agent 2.4.2`
- Model: `openai/gpt-4o`
- Mini step limit: `8`
- Mini cost limit: `0.25`
- Agent timeout: `300s`
- Agent execution: host local isolated repo
- Eval execution: Docker pytest
- Completed runs: 2/2
- Pytest pass: 2/2

| condition | pass | mini_sec | eval_sec | prompt | cached | completion | reasoning | total | api_calls | skill_tokens | changed_paths |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| no-skill | True | 25.9 | 1.3 | 19909 | 17280 | 1438 | 0 | 21347 | 8 | 1 | ?? samples/canary-demo/ |
| original | True | 19.9 | 1.3 | 16326 | 12288 | 1104 | 0 | 17430 | 4 | 1439 | ?? samples/canary-demo/ |

## Notes

- This pilot uses mini-swe-agent textbased LiteLLM mode.
- The agent modifies a per-run copied repository on the host.
- The verifier runs in the SWE-Skills Docker image against that copied repository.
