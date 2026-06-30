# Coverage Matrix: istio-traffic-management

All four rewritten variants are independent rewrites. They do not append the original `SKILL.md`.
The goal is high information retention with different organization/style, not aggressive compression.

| key | retained point | original | reference-card | task-workflow | schema-first | debug-playbook |
| --- | --- | --- | --- | --- | --- | --- |
| scope | Use for routing, canary/blue-green rollout, load balancing, circuit breakers, retries, timeouts, mirroring, fault injection, gateways, ServiceEntry, and progressive delivery. | yes | yes | yes | yes | yes |
| resources | VirtualService routes, DestinationRule defines subsets and post-routing policy, Gateway handles edge traffic, ServiceEntry adds external services. | yes | yes | yes | yes | yes |
| flow | Client -> Gateway -> VirtualService -> DestinationRule -> Service -> pods. | yes | yes | yes | yes | yes |
| virtualservice | Use networking.istio.io/v1beta1, hosts, ordered match rules, route destinations, subsets, ports, weights, timeout, retries. | yes | yes | yes | yes | yes |
| weights | Weights in the same route destination array must sum to 100. | yes | yes | yes | yes | yes |
| headers_uri | Header exact matches and URI prefix/exact/regex matches should be placed before defaults. | yes | yes | yes | yes | yes |
| destinationrule | Host must match service destination; define all referenced subsets with labels. | yes | yes | yes | yes | yes |
| traffic_policy | Include loadBalancer, connectionPool tcp/http, and outlierDetection fields for resilience. | yes | yes | yes | yes | yes |
| load_balancer | Use requested LB mode such as ROUND_ROBIN, LEAST_CONN, LEAST_REQUEST, RANDOM, or PASSTHROUGH. | yes | yes | yes | yes | yes |
| fault | Fault injection supports delay and abort with percentage values and duration/status fields. | yes | yes | yes | yes | yes |
| mirror | Traffic mirroring keeps primary route and adds mirror plus mirrorPercentage. | yes | yes | yes | yes | yes |
| gateway | Gateway uses istio ingressgateway selector, HTTP/HTTPS ports, TLS mode, credentialName, and hosts. | yes | yes | yes | yes | yes |
| validation | Validate YAML parse, apiVersion/kind, subset references, weight sums, percentages, timeout formats, TLS credentials, and resource names. | yes | yes | yes | yes | yes |
| debugging | Use istioctl analyze and proxy-config routes/endpoints/log when available. | yes | yes | yes | yes | yes |
| practices | Start simple, set timeouts, limit retries, enable circuit breakers, monitor, avoid over-retry and unsafe mirroring. | yes | yes | yes | yes | yes |

## Skill Text Size

| condition | chars | token_estimate | note |
| --- | ---: | ---: | --- |
| no-skill | 0 | 1 | empty baseline |
| original | 7120 | 1439 | exact original SKILL.md |
| reference-card | 6662 | 1375 | independent high-fidelity rewrite; original text not appended |
| task-workflow | 6663 | 1312 | independent high-fidelity rewrite; original text not appended |
| schema-first | 6730 | 1359 | independent high-fidelity rewrite; original text not appended |
| debug-playbook | 6605 | 1322 | independent high-fidelity rewrite; original text not appended |
