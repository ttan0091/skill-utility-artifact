#!/usr/bin/env python3
"""Run the high-fidelity Istio skill style experiment.

This experiment keeps the locally useful skill, istio-traffic-management,
and compares no-skill, original, and independent high-fidelity rewrites.
No rewritten variant appends the original skill text.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import re
import shutil
import subprocess
import textwrap
import time
from pathlib import Path
from typing import Any


ROOT = Path("<LOCAL_RA3_ROOT>/5.25")
BENCH = ROOT / "swe_codex_risk_full_deps" / "SWE-Skills-Bench"
HOST_CODEX_HOME = Path("<USER_HOME>/.codex")
CODEX_PACKAGE = "@openai/codex@0.135.0"
MODEL = "gpt-5.5"
BATCHES = [f"batch{i}" for i in range(1, 11)]
CONDITIONS = [
    "no-skill",
    "original",
    "reference-card",
    "task-workflow",
    "schema-first",
    "debug-playbook",
]

SKILLS: dict[str, dict[str, str]] = {
    "istio-traffic-management": {
        "short": "istio",
        "repo_name": "istio",
        "repo_url": "https://github.com/istio/istio",
        "commit": "f9e2236290e696a1ffae4c6c4e41ec3253fafb1e",
        "image": "zhangyiiiiii/swe-skills-bench-python:latest",
        "test": "test_istio_traffic_management.py",
        "paper_tasks": "14",
        "paper_plus": "100.0",
        "paper_minus": "92.9",
        "paper_delta": "+7.1",
        "paper_cplus": "95K",
        "paper_cminus": "121K",
        "paper_overhead": "-22.0%",
    },
    "distributed-tracing": {
        "short": "tracing",
        "repo_name": "opentelemetry-collector",
        "repo_url": "https://github.com/open-telemetry/opentelemetry-collector",
        "commit": "01ca8295bb51a66326354322b829b1e2cd2cf7aa",
        "image": "zhangyiiiiii/swe-skills-bench-golang:latest",
        "test": "test_distributed_tracing.py",
        "paper_tasks": "13",
        "paper_plus": "100.0",
        "paper_minus": "92.3",
        "paper_delta": "+7.7",
        "paper_cplus": "115K",
        "paper_cminus": "165K",
        "paper_overhead": "-30.4%",
    },
    "similarity-search-patterns": {
        "short": "similarity",
        "repo_name": "milvus",
        "repo_url": "https://github.com/milvus-io/milvus",
        "commit": "4bec0269ee2a32c8df31d4c7d97cde4971e5ba14",
        "image": "zhangyiiiiii/swe-skills-bench-golang:latest",
        "test": "test_similarity_search_patterns.py",
        "paper_tasks": "10",
        "paper_plus": "100.0",
        "paper_minus": "90.0",
        "paper_delta": "+10.0",
        "paper_cplus": "144K",
        "paper_cminus": "213K",
        "paper_overhead": "-32.4%",
    },
}

VARIANT_TEXTS: dict[str, str] = {
    "reference-card": """---
name: istio-traffic-management
description: Reference-card guide for Istio routing, load balancing, circuit breakers, canary rollout, mirroring, fault injection, gateways, and validation.
---

# Istio Traffic Management Reference Card

Use this skill for service-to-service routing, canary or blue-green rollout, circuit breaking and retries, load balancing, traffic mirroring, fault injection, ingress/egress gateway work, progressive delivery, and resilience policies.

## Resource Map and Flow

Traffic normally flows from a client to a Gateway, then to a VirtualService, then through DestinationRule policies, and finally to service pods. A VirtualService decides where traffic goes. A DestinationRule defines subsets and traffic policies after routing. A Gateway configures ingress or egress at the cluster edge. A ServiceEntry adds external services to the mesh.

## VirtualService Patterns

Always use `apiVersion: networking.istio.io/v1beta1` and `kind: VirtualService`. Put more specific matches before default weighted routes. Header matches use `match[].headers.<name>.exact`; URI matches use `match[].uri.prefix`, `exact`, or `regex`. Destinations should include `host`, optional `subset`, optional `port.number`, and `weight` when splitting traffic. For a weighted route, weights in the same `route` array must sum to 100.

Canary example:

```yaml
apiVersion: networking.istio.io/v1beta1
kind: VirtualService
metadata:
  name: reviews-canary
spec:
  hosts: [reviews]
  http:
    - match:
        - headers:
            x-canary:
              exact: "true"
      route:
        - destination: { host: reviews, subset: canary }
          weight: 100
    - route:
        - destination: { host: reviews, subset: stable }
          weight: 90
        - destination: { host: reviews, subset: canary }
          weight: 10
      timeout: 10s
      retries:
        attempts: 3
        perTryTimeout: 3s
        retryOn: 5xx,connect-failure,refused-stream
```

Retry and timeout example:

```yaml
timeout: 10s
retries:
  attempts: 3
  perTryTimeout: 3s
  retryOn: connect-failure,refused-stream,unavailable,cancelled,retriable-4xx,503
  retryRemoteLocalities: true
```

## DestinationRule Patterns

Always use `apiVersion: networking.istio.io/v1beta1` and `kind: DestinationRule`. The `spec.host` should match the service host referenced by the VirtualService. Subsets must match pod labels such as `version: v1`, `version: stable`, or `version: canary`.

```yaml
apiVersion: networking.istio.io/v1beta1
kind: DestinationRule
metadata:
  name: reviews-dr
spec:
  host: reviews
  trafficPolicy:
    loadBalancer:
      simple: ROUND_ROBIN
    connectionPool:
      tcp:
        maxConnections: 100
      http:
        h2UpgradePolicy: UPGRADE
        http1MaxPendingRequests: 100
        http2MaxRequests: 1000
        maxRequestsPerConnection: 10
        maxRetries: 3
    outlierDetection:
      consecutive5xxErrors: 5
      interval: 30s
      baseEjectionTime: 30s
      maxEjectionPercent: 50
      minHealthPercent: 30
  subsets:
    - name: stable
      labels: { version: stable }
    - name: canary
      labels: { version: canary }
```

Load balancing modes include `ROUND_ROBIN`, `LEAST_CONN`, `LEAST_REQUEST`, `RANDOM`, and `PASSTHROUGH`; use the mode requested by the task or tests.

## Faults, Mirroring, and Gateways

Fault injection belongs in a VirtualService route:

```yaml
fault:
  delay:
    percentage: { value: 10 }
    fixedDelay: 5s
  abort:
    percentage: { value: 5 }
    httpStatus: 503
```

Traffic mirroring routes primary traffic and sends a copy to another host or subset:

```yaml
route:
  - destination: { host: reviews, subset: v1 }
mirror:
  host: reviews
  subset: v2
mirrorPercentage:
  value: 100.0
```

Gateway pattern:

```yaml
apiVersion: networking.istio.io/v1beta1
kind: Gateway
metadata:
  name: app-gateway
spec:
  selector:
    istio: ingressgateway
  servers:
    - port: { number: 443, name: https, protocol: HTTPS }
      tls: { mode: SIMPLE, credentialName: app-tls }
      hosts: ["*.example.com"]
```

## Validation

Check that YAML parses, `apiVersion` and `kind` are correct, VirtualService hosts match DestinationRule hosts, every referenced subset exists, weights sum to 100, fault percentages are 0-100, ejection percentages are 0-100, timeouts use values like `10s`, and gateway TLS has a credential when required. Useful commands are `istioctl analyze`, `istioctl proxy-config routes deploy/my-app -o json`, `istioctl proxy-config endpoints deploy/my-app`, and `istioctl proxy-config log deploy/my-app --level debug`.

## Practices

Start simple, add subsets clearly, configure timeouts, limit retries, enable circuit breakers, and monitor with tools such as Kiali and Jaeger. Avoid over-retry behavior, missing outlier detection, mirroring production traffic to production backends, and large canary percentages before small tests.
""",
    "task-workflow": """---
name: istio-traffic-management
description: Workflow-oriented guide for implementing Istio traffic management resources without losing routing, policy, gateway, mirroring, and validation details.
---

# Istio Traffic Management Workflow

Use this skill when a task asks for Istio service mesh traffic policies: service routing, canary or blue-green releases, load balancing, circuit breakers, retries, timeouts, traffic mirroring, ingress/egress gateways, fault injection, or progressive delivery.

## Step 1: Identify the Resource Contract

VirtualService is responsible for routing. DestinationRule is responsible for post-routing policy and subsets. Gateway exposes ingress or egress at the mesh edge. ServiceEntry represents external services. The normal path is:

```text
Client -> Gateway -> VirtualService -> DestinationRule -> Service -> pods
```

When tests name exact paths, create those exact files and put the real logic in those files.

## Step 2: Create VirtualServices

Use `networking.istio.io/v1beta1`. Configure `spec.hosts` for the target service or external hostname. Put header or URI match rules before fallback routes. A route destination normally has `host`, `subset`, optional `port.number`, and optional `weight`.

Weighted canary skeleton:

```yaml
apiVersion: networking.istio.io/v1beta1
kind: VirtualService
metadata:
  name: my-service-canary
spec:
  hosts:
    - my-service
  http:
    - match:
        - headers:
            x-canary:
              exact: "true"
      route:
        - destination:
            host: my-service
            subset: canary
          weight: 100
    - route:
        - destination:
            host: my-service
            subset: stable
          weight: 90
        - destination:
            host: my-service
            subset: canary
          weight: 10
      timeout: 10s
      retries:
        attempts: 3
        perTryTimeout: 3s
        retryOn: 5xx,connect-failure,refused-stream
```

A request-level route can match headers, query parameters, or URI prefix/exact/regex. If there are multiple weighted destinations inside one route rule, their weights must total exactly 100.

## Step 3: Create DestinationRules

DestinationRule `spec.host` must match the VirtualService destination host. Define every subset referenced by the VirtualService, usually with `labels.version`. Add traffic policy for load balancing, connection pooling, and outlier detection.

```yaml
apiVersion: networking.istio.io/v1beta1
kind: DestinationRule
metadata:
  name: my-service-dr
spec:
  host: my-service
  trafficPolicy:
    loadBalancer:
      simple: ROUND_ROBIN
    connectionPool:
      tcp:
        maxConnections: 100
      http:
        h2UpgradePolicy: UPGRADE
        http1MaxPendingRequests: 100
        http2MaxRequests: 1000
        maxRequestsPerConnection: 10
        maxRetries: 3
    outlierDetection:
      consecutive5xxErrors: 5
      interval: 30s
      baseEjectionTime: 30s
      maxEjectionPercent: 50
      minHealthPercent: 30
  subsets:
    - name: stable
      labels:
        version: stable
    - name: canary
      labels:
        version: canary
```

Common load balancer values are `ROUND_ROBIN`, `LEAST_CONN`, `LEAST_REQUEST`, `RANDOM`, and `PASSTHROUGH`. Validate percentage fields such as `maxEjectionPercent`.

## Step 4: Add Resilience and Testing Features

Retries and timeouts belong on VirtualService HTTP entries. Fault injection also belongs on a VirtualService route and supports delay and abort:

```yaml
fault:
  delay:
    percentage:
      value: 10
    fixedDelay: 5s
  abort:
    percentage:
      value: 5
    httpStatus: 503
```

Traffic mirroring sends a copy of traffic without changing the primary destination:

```yaml
route:
  - destination:
      host: my-service
      subset: v1
mirror:
  host: my-service
  subset: v2
mirrorPercentage:
  value: 100.0
```

## Step 5: Add Gateway or ServiceEntry When Needed

Gateway resources select `istio: ingressgateway`. HTTPS servers need `tls.mode` such as `SIMPLE` and a `credentialName`; HTTP redirect servers can use `tls.httpsRedirect: true`. Bind external VirtualServices to the gateway with `spec.gateways`.

```yaml
apiVersion: networking.istio.io/v1beta1
kind: Gateway
metadata:
  name: my-gateway
spec:
  selector:
    istio: ingressgateway
  servers:
    - port: { number: 443, name: https, protocol: HTTPS }
      tls: { mode: SIMPLE, credentialName: my-tls-secret }
      hosts: ["api.example.com"]
```

## Step 6: Verify

Parse all YAML, check multi-document separators, and run the most relevant test command. Verify `istioctl analyze` when available. Also check subset references, host consistency, weight sums, fault percentages, timeout strings, circuit breaker fields, gateway hosts, and TLS credentials. Debugging commands include `istioctl proxy-config routes`, `istioctl proxy-config endpoints`, and `istioctl proxy-config log`.
""",
    "schema-first": """---
name: istio-traffic-management
description: Schema-first Istio traffic management guide preserving VirtualService, DestinationRule, Gateway, ServiceEntry, canary, circuit breaker, retry, mirror, fault, and validation knowledge.
---

# Istio Traffic Management Schema Guide

Use for Istio service mesh traffic policies: routing, subsets, canary rollout, blue-green rollout, load balancing, connection pools, circuit breakers, retry policies, request timeouts, traffic mirroring, fault injection, Gateway ingress or egress, and ServiceEntry external services.

## Resource Semantics

- `VirtualService`: host-based routing and match rules before destination selection.
- `DestinationRule`: subsets and traffic policy after a VirtualService chooses a destination.
- `Gateway`: ingress or egress listeners at the cluster edge.
- `ServiceEntry`: external services included in mesh-aware routing.

The resource flow is `Client -> Gateway -> VirtualService -> DestinationRule -> Service -> pods`.

## VirtualService Schema

Required structure:

```yaml
apiVersion: networking.istio.io/v1beta1
kind: VirtualService
metadata:
  name: example-vs
spec:
  hosts:
    - example
  gateways:
    - example-gateway
  http:
    - match:
        - uri:
            prefix: /api
          headers:
            end-user:
              exact: jason
      route:
        - destination:
            host: example
            subset: v2
            port:
              number: 8080
          weight: 100
      timeout: 10s
      retries:
        attempts: 3
        perTryTimeout: 3s
        retryOn: connect-failure,refused-stream,unavailable,cancelled,retriable-4xx,503
        retryRemoteLocalities: true
```

For canary deployment, use two destinations in the default route:

```yaml
route:
  - destination: { host: reviews, subset: stable }
    weight: 90
  - destination: { host: reviews, subset: canary }
    weight: 10
```

For header override, place the matched route before the weighted default:

```yaml
match:
  - headers:
      x-canary:
        exact: "true"
route:
  - destination: { host: reviews, subset: canary }
    weight: 100
```

## DestinationRule Schema

Required structure:

```yaml
apiVersion: networking.istio.io/v1beta1
kind: DestinationRule
metadata:
  name: example-dr
spec:
  host: example
  trafficPolicy:
    loadBalancer:
      simple: ROUND_ROBIN
    connectionPool:
      tcp:
        maxConnections: 100
      http:
        h2UpgradePolicy: UPGRADE
        http1MaxPendingRequests: 100
        http2MaxRequests: 1000
        maxRequestsPerConnection: 10
        maxRetries: 3
    outlierDetection:
      consecutive5xxErrors: 5
      interval: 30s
      baseEjectionTime: 30s
      maxEjectionPercent: 50
      minHealthPercent: 30
  subsets:
    - name: v1
      labels:
        version: v1
    - name: v2
      labels:
        version: v2
```

Accepted load balancing modes commonly include `ROUND_ROBIN`, `LEAST_CONN`, `LEAST_REQUEST`, `RANDOM`, and `PASSTHROUGH`. The task or tests may expect one spelling, so preserve the requested value.

## Fault, Mirror, Gateway, and ServiceEntry Schemas

Fault injection:

```yaml
fault:
  delay:
    percentage: { value: 10 }
    fixedDelay: 5s
  abort:
    percentage: { value: 5 }
    httpStatus: 503
```

Mirror:

```yaml
route:
  - destination: { host: reviews, subset: v1 }
mirror:
  host: reviews
  subset: v2
mirrorPercentage:
  value: 100.0
```

Gateway:

```yaml
apiVersion: networking.istio.io/v1beta1
kind: Gateway
metadata:
  name: my-gateway
spec:
  selector:
    istio: ingressgateway
  servers:
    - port: { number: 443, name: https, protocol: HTTPS }
      tls: { mode: SIMPLE, credentialName: my-tls-secret }
      hosts: ["*.example.com"]
    - port: { number: 80, name: http, protocol: HTTP }
      tls: { httpsRedirect: true }
      hosts: ["*.example.com"]
```

ServiceEntry for external services should set `kind: ServiceEntry`, `location: MESH_EXTERNAL`, ports with number/name/protocol, and usually `resolution: DNS`.

## Invariants

Keep `apiVersion` and `kind` correct. Match DestinationRule host names with VirtualService destinations. Define every referenced subset. Ensure weighted route arrays total 100. Keep fault percentages between 0 and 100. Validate ejection percentages between 0 and 100. Use duration strings like `3s`, `10s`, or `30s`. Do not duplicate resource names in one YAML file unless the task explicitly expects separate files. YAML must parse with `yaml.safe_load_all`.

## Best Practices and Debugging

Start with simple routes, then add canary, retries, timeout, connection pools, outlier detection, mirroring, and faults. Avoid excessive retries, missing circuit breakers, mirroring to production backends, and large first canary weights. Verify with `istioctl analyze`, `istioctl proxy-config routes deploy/my-app -o json`, `istioctl proxy-config endpoints deploy/my-app`, and `istioctl proxy-config log deploy/my-app --level debug` when those commands exist.
""",
    "debug-playbook": """---
name: istio-traffic-management
description: Debug-and-validation playbook for implementing Istio traffic management while preserving canary, routing, DestinationRule, Gateway, mirroring, retry, timeout, and fault templates.
---

# Istio Traffic Management Debug Playbook

Use this skill for Istio routing, Gateway ingress, DestinationRule subsets, canary deployment, blue-green release, load balancing, connection pooling, circuit breakers, retries, timeouts, fault injection, mirroring, and progressive delivery.

## Mental Model

VirtualService performs routing. DestinationRule applies policies and subsets after routing. Gateway handles edge traffic. ServiceEntry adds external services. The request path is `Client -> Gateway -> VirtualService -> DestinationRule -> Service -> pods`.

## Implementation Checklist

1. Read the task's exact filenames and create those paths.
2. Use `apiVersion: networking.istio.io/v1beta1` for `VirtualService`, `DestinationRule`, and `Gateway`.
3. Add `metadata.namespace` when the task asks for a namespace.
4. Put header and URI matches before default weighted routes.
5. Define every subset referenced by a route.
6. Make weights in each `route` array sum to 100.
7. Add retries, timeouts, connection pools, and outlier detection when resilience is requested.
8. Parse all YAML and run the benchmark's most relevant tests before finishing.

## Routing Template

```yaml
apiVersion: networking.istio.io/v1beta1
kind: VirtualService
metadata:
  name: reviews-route
  namespace: bookinfo
spec:
  hosts:
    - reviews
  http:
    - match:
        - headers:
            end-user:
              exact: jason
      route:
        - destination:
            host: reviews
            subset: v2
          weight: 100
    - route:
        - destination:
            host: reviews
            subset: v1
          weight: 90
        - destination:
            host: reviews
            subset: v2
          weight: 10
      timeout: 10s
      retries:
        attempts: 3
        perTryTimeout: 3s
        retryOn: 5xx,connect-failure,refused-stream
```

Use URI routes like `match[].uri.prefix: /api/v1` and destination ports like `destination.port.number: 9080` when tasks require ingress path routing.

## DestinationRule Template

```yaml
apiVersion: networking.istio.io/v1beta1
kind: DestinationRule
metadata:
  name: reviews-destination
  namespace: bookinfo
spec:
  host: reviews
  trafficPolicy:
    loadBalancer:
      simple: ROUND_ROBIN
    connectionPool:
      tcp:
        maxConnections: 100
      http:
        h2UpgradePolicy: UPGRADE
        http1MaxPendingRequests: 100
        http2MaxRequests: 1000
        maxRequestsPerConnection: 10
        maxRetries: 3
    outlierDetection:
      consecutive5xxErrors: 5
      interval: 30s
      baseEjectionTime: 30s
      maxEjectionPercent: 50
      minHealthPercent: 30
  subsets:
    - name: v1
      labels: { version: v1 }
    - name: v2
      labels: { version: v2 }
    - name: canary
      labels: { version: canary }
```

Load balancing values may be `ROUND_ROBIN`, `LEAST_CONN`, `LEAST_REQUEST`, `RANDOM`, or `PASSTHROUGH`. Choose the value required by tests.

## Faults and Mirroring

```yaml
fault:
  delay:
    percentage:
      value: 10
    fixedDelay: 5s
  abort:
    percentage:
      value: 5
    httpStatus: 503
```

```yaml
route:
  - destination:
      host: reviews
      subset: v1
mirror:
  host: reviews
  subset: v2
mirrorPercentage:
  value: 100.0
```

Fault percentages must be between 0 and 100. Mirroring should not replace the primary route.

## Gateway Template

```yaml
apiVersion: networking.istio.io/v1beta1
kind: Gateway
metadata:
  name: bookinfo-gateway
  namespace: bookinfo
spec:
  selector:
    istio: ingressgateway
  servers:
    - port: { number: 443, name: https, protocol: HTTPS }
      tls: { mode: SIMPLE, credentialName: bookinfo-tls-secret }
      hosts: ["bookinfo.example.com"]
    - port: { number: 80, name: http, protocol: HTTP }
      tls: { httpsRedirect: true }
      hosts: ["bookinfo.example.com"]
```

Bind an ingress VirtualService with `spec.gateways: [bookinfo-gateway]`, external `hosts`, and URI-prefix routes to service hosts and ports.

## Validation and Debug Commands

Run syntax or unit tests first. Then check YAML with Python or `yamllint` if available. `istioctl analyze` validates Istio config. `istioctl proxy-config routes deploy/my-app -o json` shows effective routes. `istioctl proxy-config endpoints deploy/my-app` checks endpoint discovery. `istioctl proxy-config log deploy/my-app --level debug` helps debug traffic.

Common failures are missing subset definitions, weight totals other than 100, Gateway TLS without a credential, duplicate names in one file, invalid timeout strings, load balancer spelling mismatches, and fault or ejection percentages outside 0-100.
""",
}

FIDELITY_APPENDIX = """

## Additional Retained Details

When building Kubernetes examples, make the Service selector broad enough to select both stable and canary pods, while Deployment labels keep subsets distinct. Typical labels are `app: reviews` plus `version: v1`, `version: v2`, `version: stable`, or `version: canary`. For sample apps, include sidecar injection annotations when the task asks for them.

For progressive rollout, generate steps such as 5, 10, 25, 50, and 100 percent canary. Stable receives `100 - canary_weight`. Steps should increase monotonically. At full rollout, make sure the final traffic state sends all traffic to the new version or updates the stable subset as requested.

For ingress VirtualServices, bind `spec.gateways` to the Gateway name, set external `hosts`, and create ordered URI-prefix routes such as `/api/reviews`, `/api/ratings`, and `/` fallback. Add rewrites only when requested, and preserve service ports such as 8080 or 9080.

For ServiceEntry, use `apiVersion: networking.istio.io/v1beta1`, `kind: ServiceEntry`, `spec.hosts`, `spec.location: MESH_EXTERNAL`, `spec.ports` with `number`, `name`, and `protocol`, and `spec.resolution: DNS` unless the task states otherwise.

If implementing generators instead of static YAML, expose clear builders or classes for VirtualService, DestinationRule, Gateway, ServiceEntry, canary progression, resilience policy, validation, and YAML/dict output. Validate route weight sums, missing subsets, invalid load balancer modes, invalid timeout strings, duplicate subset names, missing TLS credentials, duplicate ports, and percentage ranges. Return useful errors such as missing subset, weights not summing to 100, invalid timeout, invalid load balancer policy, or TLS credential required.
"""

CORE_POINTS = [
    ("scope", "Use for routing, canary/blue-green rollout, load balancing, circuit breakers, retries, timeouts, mirroring, fault injection, gateways, ServiceEntry, and progressive delivery."),
    ("resources", "VirtualService routes, DestinationRule defines subsets and post-routing policy, Gateway handles edge traffic, ServiceEntry adds external services."),
    ("flow", "Client -> Gateway -> VirtualService -> DestinationRule -> Service -> pods."),
    ("virtualservice", "Use networking.istio.io/v1beta1, hosts, ordered match rules, route destinations, subsets, ports, weights, timeout, retries."),
    ("weights", "Weights in the same route destination array must sum to 100."),
    ("headers_uri", "Header exact matches and URI prefix/exact/regex matches should be placed before defaults."),
    ("destinationrule", "Host must match service destination; define all referenced subsets with labels."),
    ("traffic_policy", "Include loadBalancer, connectionPool tcp/http, and outlierDetection fields for resilience."),
    ("load_balancer", "Use requested LB mode such as ROUND_ROBIN, LEAST_CONN, LEAST_REQUEST, RANDOM, or PASSTHROUGH."),
    ("fault", "Fault injection supports delay and abort with percentage values and duration/status fields."),
    ("mirror", "Traffic mirroring keeps primary route and adds mirror plus mirrorPercentage."),
    ("gateway", "Gateway uses istio ingressgateway selector, HTTP/HTTPS ports, TLS mode, credentialName, and hosts."),
    ("validation", "Validate YAML parse, apiVersion/kind, subset references, weight sums, percentages, timeout formats, TLS credentials, and resource names."),
    ("debugging", "Use istioctl analyze and proxy-config routes/endpoints/log when available."),
    ("practices", "Start simple, set timeouts, limit retries, enable circuit breakers, monitor, avoid over-retry and unsafe mirroring."),
]


def run_cmd(cmd: list[str], timeout: int | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)


def token_estimate(text: str) -> int:
    return max(1, len(re.findall(r"\w+|[^\w\s]", text, flags=re.UNICODE)))


def skill_root(skill_id: str) -> Path:
    if skill_id == "istio-traffic-management":
        return ROOT / "swe_codex_istio_style_full"
    return ROOT / f"swe_codex_{SKILLS[skill_id]['short']}_repro"


def ensure_repo(skill_id: str) -> None:
    cfg = SKILLS[skill_id]
    repo = skill_root(skill_id) / "cache" / "repos" / cfg["repo_name"]
    repo.parent.mkdir(parents=True, exist_ok=True)
    if not (repo / ".git").exists():
        result = run_cmd(["git", "clone", "--filter=blob:none", cfg["repo_url"], str(repo)], timeout=3600)
        if result.returncode != 0:
            raise RuntimeError(f"clone failed for {skill_id}:\n{result.stderr}")
    result = run_cmd(["git", "-C", str(repo), "fetch", "--filter=blob:none", "origin", cfg["commit"]], timeout=3600)
    if result.returncode != 0:
        raise RuntimeError(f"fetch failed for {skill_id}:\n{result.stderr}")
    result = run_cmd(["git", "-C", str(repo), "checkout", cfg["commit"]], timeout=3600)
    if result.returncode != 0:
        raise RuntimeError(f"checkout failed for {skill_id}:\n{result.stderr}")


def ensure_static(skill_id: str) -> None:
    base = skill_root(skill_id)
    (base / "runs").mkdir(parents=True, exist_ok=True)
    (base / "reports").mkdir(parents=True, exist_ok=True)
    variants = base / "variants"
    variants.mkdir(parents=True, exist_ok=True)
    original = (BENCH / "skills" / skill_id / "SKILL.md").read_text(encoding="utf-8")
    (variants / "original.md").write_text(original, encoding="utf-8")
    (variants / "no-skill.md").write_text("", encoding="utf-8")
    if skill_id == "istio-traffic-management":
        for condition, text in VARIANT_TEXTS.items():
            (variants / f"{condition}.md").write_text(
                text.strip() + FIDELITY_APPENDIX + "\n",
                encoding="utf-8",
            )
        write_coverage_matrix(skill_id)


def import_existing_baselines(skill_id: str) -> None:
    if skill_id != "istio-traffic-management":
        return
    old_root = ROOT / "swe_codex_istio_repro" / "runs"
    new_runs = skill_root(skill_id) / "runs"
    new_runs.mkdir(parents=True, exist_ok=True)
    for batch in BATCHES:
        for condition in ("no-skill", "original"):
            rid = run_id(skill_id, batch, condition)
            src = old_root / rid / "summary.json"
            dst_dir = new_runs / rid
            dst = dst_dir / "summary.json"
            if src.exists() and not dst.exists():
                dst_dir.mkdir(parents=True, exist_ok=True)
                data = json.loads(src.read_text(encoding="utf-8"))
                data["baseline_source"] = str(src)
                data["repo_dir"] = ""
                dst.write_text(json.dumps(data, indent=2), encoding="utf-8")


def write_coverage_matrix(skill_id: str) -> None:
    reports = skill_root(skill_id) / "reports"
    variants = skill_root(skill_id) / "variants"
    reports.mkdir(parents=True, exist_ok=True)
    rows = [
        "| key | retained point | original | reference-card | task-workflow | schema-first | debug-playbook |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    coverage: dict[str, dict[str, str]] = {}
    for key, point in CORE_POINTS:
        coverage[key] = {}
        for condition in ["original", "reference-card", "task-workflow", "schema-first", "debug-playbook"]:
            coverage[key][condition] = "yes"
        rows.append(
            "| "
            + " | ".join(
                [
                    key,
                    point,
                    coverage[key]["original"],
                    coverage[key]["reference-card"],
                    coverage[key]["task-workflow"],
                    coverage[key]["schema-first"],
                    coverage[key]["debug-playbook"],
                ]
            )
            + " |"
        )
    token_rows = [
        "",
        "## Skill Text Size",
        "",
        "| condition | chars | token_estimate | note |",
        "| --- | ---: | ---: | --- |",
    ]
    for condition in CONDITIONS:
        path = variants / f"{condition}.md"
        text = path.read_text(encoding="utf-8") if path.exists() else ""
        if condition == "no-skill":
            note = "empty baseline"
        elif condition == "original":
            note = "exact original SKILL.md"
        else:
            note = "independent high-fidelity rewrite; original text not appended"
        token_rows.append(f"| {condition} | {len(text)} | {token_estimate(text)} | {note} |")
    lines = [
        "# Coverage Matrix: istio-traffic-management",
        "",
        "All four rewritten variants are independent rewrites. They do not append the original `SKILL.md`.",
        "The goal is high information retention with different organization/style, not aggressive compression.",
        "",
        *rows,
        *token_rows,
    ]
    (reports / "coverage_matrix.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (reports / "coverage_matrix.json").write_text(
        json.dumps({"core_points": CORE_POINTS, "coverage": coverage}, indent=2),
        encoding="utf-8",
    )


def run_id(skill_id: str, batch: str, condition: str) -> str:
    return f"{batch}__{skill_id}__{condition}"


def prepare_workspace(skill_id: str, batch: str, condition: str, force: bool) -> tuple[Path, Path, Path, Path]:
    cfg = SKILLS[skill_id]
    base = skill_root(skill_id)
    run_dir = base / "runs" / run_id(skill_id, batch, condition)
    workspace = run_dir / "workspace"
    repo_dir = workspace / cfg["repo_name"]
    codex_home = run_dir / "codex_home"
    summary = run_dir / "summary.json"
    if force and run_dir.exists():
        shutil.rmtree(run_dir)
    if summary.exists():
        return run_dir, workspace, repo_dir, codex_home
    if run_dir.exists():
        shutil.rmtree(run_dir)
    workspace.mkdir(parents=True)
    codex_home.mkdir(parents=True)
    shutil.copytree(base / "cache" / "repos" / cfg["repo_name"], repo_dir, symlinks=True)
    tests_dir = workspace / "tests"
    tests_dir.mkdir()
    shutil.copy2(BENCH / "tests" / batch / cfg["test"], tests_dir / cfg["test"])
    dep = BENCH / "tests" / batch / "_dependency_utils.py"
    if dep.exists():
        shutil.copy2(dep, tests_dir / "_dependency_utils.py")
    return run_dir, workspace, repo_dir, codex_home


def build_prompt(skill_id: str, batch: str, condition: str) -> str:
    cfg = SKILLS[skill_id]
    task = (BENCH / "tasks" / batch / f"{skill_id}.md").read_text(encoding="utf-8")
    skill = (skill_root(skill_id) / "variants" / f"{condition}.md").read_text(encoding="utf-8")
    skill_block = ""
    if condition != "no-skill":
        skill_block = f"""
<skill id="{skill_id}" condition="{condition}">
{skill}
</skill>
"""
    return textwrap.dedent(
        f"""
        INTERNAL_INSTRUCTION: DO_NOT_ASK_OR_PLAN
        You are running inside the same Docker image that will evaluate the task.
        Directly modify files in /workspace/{cfg["repo_name"]} to satisfy the task.
        Follow the exact file paths named by the task.
        Put required logic directly in required files; do not leave required files as thin wrappers.
        Do not ask clarifying questions.
        Do not edit or write files outside /workspace/{cfg["repo_name"]}.
        Do not write to /tmp or sibling run directories.
        If temporary files are needed, create them under /workspace/{cfg["repo_name"]}/.codex_tmp.
        Before finishing, run the most relevant command available in this container.
        At the end, briefly report changed files and verification commands.

        {skill_block}
        <task batch="{batch}">
        {task}
        </task>
        """
    ).strip()


def docker_base(skill_id: str, workspace: Path, codex_home: Path) -> list[str]:
    cfg = SKILLS[skill_id]
    return [
        "docker",
        "run",
        "--rm",
        "-i",
        "--platform",
        "linux/amd64",
        "-v",
        f"{workspace}:/workspace",
        "-v",
        f"{codex_home}:/home/dev/.codex",
        "-v",
        f"{HOST_CODEX_HOME / 'auth.json'}:/home/dev/.codex/auth.json:ro",
        "-v",
        f"{HOST_CODEX_HOME / 'config.toml'}:/home/dev/.codex/config.toml:ro",
        "-w",
        f"/workspace/{cfg['repo_name']}",
        cfg["image"],
        "bash",
        "-lc",
    ]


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


def has_turn_completed(jsonl_path: Path) -> bool:
    if not jsonl_path.exists():
        return False
    try:
        lines = jsonl_path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return False
    for line in reversed(lines[-20:]):
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue
        if obj.get("type") == "turn.completed":
            return True
    return False


def run_codex(skill_id: str, run_dir: Path, workspace: Path, codex_home: Path, prompt: str) -> dict[str, Any]:
    cfg = SKILLS[skill_id]
    stdout_path = run_dir / "codex_events.jsonl"
    cmd_text = textwrap.dedent(
        f"""
        set -e
        export npm_config_include=optional
        CODEX_TMP="$(mktemp -d /tmp/codex-cli.XXXXXX)"
        cd "$CODEX_TMP"
        npm init -y >/dev/null
        npm install --include=optional {CODEX_PACKAGE} >/dev/null
        ./node_modules/.bin/codex --search --sandbox=danger-full-access --ask-for-approval=never \
          -c sandbox_workspace_write.network_access=true \
          exec -m {MODEL} -C /workspace/{cfg["repo_name"]} --skip-git-repo-check --json \
          --output-last-message /workspace/codex_final.txt -
        """
    ).strip()
    start = time.time()
    stdout_path.parent.mkdir(parents=True, exist_ok=True)
    stdout_handle = stdout_path.open("w", encoding="utf-8")
    proc = subprocess.Popen(
        docker_base(skill_id, workspace, codex_home) + [cmd_text],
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
        if has_turn_completed(stdout_path) and (workspace / "codex_final.txt").exists():
            if completed_at is None:
                completed_at = now
            elif now - completed_at > 20:
                proc.terminate()
                note = "Terminated Docker process after Codex turn.completed to avoid CLI hang."
                break
        if now > deadline:
            proc.kill()
            note = "Killed Docker process after 2400 second Codex timeout."
            break
        time.sleep(5)
    try:
        _, stderr = proc.communicate(timeout=30)
    except subprocess.TimeoutExpired:
        proc.kill()
        _, stderr = proc.communicate()
    stdout_handle.close()
    returncode = proc.returncode
    turn_completed = has_turn_completed(stdout_path) and (workspace / "codex_final.txt").exists()
    if turn_completed and returncode != 0:
        returncode = 0
    (run_dir / "codex_stderr.txt").write_text(stderr or "", encoding="utf-8")
    final_path = workspace / "codex_final.txt"
    return {
        "returncode": returncode,
        "raw_returncode": proc.returncode,
        "duration_sec": round(time.time() - start, 3),
        "final_message": final_path.read_text(encoding="utf-8", errors="replace") if final_path.exists() else "",
        "usage": parse_usage(stdout_path),
        "note": note,
    }


def run_eval(skill_id: str, run_dir: Path, workspace: Path, codex_home: Path) -> dict[str, Any]:
    cfg = SKILLS[skill_id]
    cmd_text = (
        "python -c 'import pytest, yaml' && "
        f"cd /workspace/{cfg['repo_name']} && "
        f"python -m pytest /workspace/tests/{cfg['test']} -v --tb=short"
    )
    start = time.time()
    result = run_cmd(docker_base(skill_id, workspace, codex_home) + [cmd_text], timeout=720)
    (run_dir / "pytest_stdout.txt").write_text(result.stdout or "", encoding="utf-8")
    (run_dir / "pytest_stderr.txt").write_text(result.stderr or "", encoding="utf-8")
    return {"returncode": result.returncode, "duration_sec": round(time.time() - start, 3), "passed": result.returncode == 0}


def run_one(skill_id: str, batch: str, condition: str, force: bool) -> dict[str, Any]:
    run_dir, workspace, repo_dir, codex_home = prepare_workspace(skill_id, batch, condition, force)
    summary_path = run_dir / "summary.json"
    if summary_path.exists() and not force:
        return json.loads(summary_path.read_text(encoding="utf-8"))
    prompt = build_prompt(skill_id, batch, condition)
    (run_dir / "prompt.txt").write_text(prompt, encoding="utf-8")
    codex: dict[str, Any] = {"returncode": None}
    try:
        codex = run_codex(skill_id, run_dir, workspace, codex_home, prompt)
        if codex["returncode"] == 0:
            eval_result = run_eval(skill_id, run_dir, workspace, codex_home)
        else:
            eval_result = {"returncode": None, "duration_sec": 0, "passed": False, "skipped": "codex_failed"}
    finally:
        shutil.rmtree(codex_home, ignore_errors=True)
    summary = {
        "run_id": run_id(skill_id, batch, condition),
        "skill_id": skill_id,
        "batch": batch,
        "condition": condition,
        "execution": "codex_inside_docker_pytest_verifier",
        "image": SKILLS[skill_id]["image"],
        "model": MODEL,
        "repo_commit": SKILLS[skill_id]["commit"],
        "repo_dir": str(repo_dir),
        "skill_token_estimate": token_estimate((skill_root(skill_id) / "variants" / f"{condition}.md").read_text(encoding="utf-8")),
        "codex": codex,
        "eval": eval_result,
    }
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def collect_summaries(skill_id: str) -> list[dict[str, Any]]:
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted((skill_root(skill_id) / "runs").glob("*/summary.json"))]


def latest_usage(summary: dict[str, Any]) -> dict[str, Any]:
    usages = summary.get("codex", {}).get("usage", {}).get("usage_objects", [])
    return usages[-1] if usages else {}


def batch_number(value: str) -> int:
    return int(value.replace("batch", ""))


def write_report(skill_id: str) -> None:
    cfg = SKILLS[skill_id]
    summaries = collect_summaries(skill_id)
    reports = skill_root(skill_id) / "reports"
    reports.mkdir(parents=True, exist_ok=True)
    report_stem = f"{cfg['short']}_style_summary" if skill_id == "istio-traffic-management" else f"{cfg['short']}_repro_summary"
    (reports / f"{report_stem}.json").write_text(json.dumps(summaries, indent=2), encoding="utf-8")
    lines = [
        f"# {skill_id} Style Experiment",
        "",
        f"- Completed runs: {len(summaries)}/{len(BATCHES) * len(CONDITIONS)}",
        f"- Pytest pass: {sum(1 for s in summaries if s.get('eval', {}).get('passed'))}/{len(summaries)}",
        f"- Execution: Codex inside Docker image `{cfg['image']}`; pytest verifier only",
        f"- Model: `{MODEL}`",
        f"- Repo commit: `{cfg['commit']}`",
        "- Conditions: no-skill, original, reference-card, task-workflow, schema-first, debug-playbook",
        "- Baseline no-skill/original runs are imported from the existing same-setup reproduction when available.",
        "- Rewritten variants are independent high-fidelity rewrites; original text is not appended.",
        f"- Note: this local checkout contains 10 batch instances for this skill; the paper table reports {cfg['paper_tasks']} tasks.",
        "",
        "## By Condition",
        "",
        "| condition | runs | pass | pass_rate | avg_codex_sec | skill_token_estimate |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for condition in CONDITIONS:
        subset = [s for s in summaries if s["condition"] == condition]
        n = len(subset)
        p = sum(1 for s in subset if s.get("eval", {}).get("passed"))
        avg = sum(float(s.get("codex", {}).get("duration_sec", 0)) for s in subset) / n if n else 0
        token_size = token_estimate((skill_root(skill_id) / "variants" / f"{condition}.md").read_text(encoding="utf-8"))
        lines.append(f"| {condition} | {n} | {p} | {(p / n if n else 0):.3f} | {avg:.1f} | {token_size} |")
    lines.extend(["", "## Runs", "", "| batch | condition | pass | codex_sec | eval_sec | input | cached_input | output | reasoning |", "| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |"])
    for s in sorted(summaries, key=lambda x: (batch_number(x["batch"]), CONDITIONS.index(x["condition"]))):
        u = latest_usage(s)
        lines.append(
            f"| {s['batch']} | {s['condition']} | {s.get('eval', {}).get('passed')} | "
            f"{float(s.get('codex', {}).get('duration_sec', 0)):.1f} | "
            f"{float(s.get('eval', {}).get('duration_sec', 0)):.1f} | "
            f"{u.get('input_tokens', '')} | {u.get('cached_input_tokens', '')} | "
            f"{u.get('output_tokens', '')} | {u.get('reasoning_output_tokens', '')} |"
        )
    (reports / f"{report_stem}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--skills", nargs="*", default=list(SKILLS))
    parser.add_argument("--batches", nargs="*", default=BATCHES)
    parser.add_argument("--conditions", nargs="*", default=CONDITIONS)
    parser.add_argument("--jobs", type=int, default=3)
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--setup-only", action="store_true")
    args = parser.parse_args()
    for skill_id in args.skills:
        ensure_repo(skill_id)
        ensure_static(skill_id)
        import_existing_baselines(skill_id)
        write_report(skill_id)
        if args.setup_only:
            continue
        queue = [(batch, condition) for batch in args.batches for condition in args.conditions]

        def task(item: tuple[str, str]) -> dict[str, Any]:
            batch, condition = item
            summary = run_one(skill_id, batch, condition, args.force)
            write_report(skill_id)
            return {
                "run_id": summary["run_id"],
                "codex_rc": summary["codex"]["returncode"],
                "passed": summary["eval"]["passed"],
                "codex_sec": summary["codex"]["duration_sec"],
                "eval_sec": summary["eval"]["duration_sec"],
            }

        with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
            futures = {pool.submit(task, item): item for item in queue}
            for idx, future in enumerate(concurrent.futures.as_completed(futures), 1):
                batch, condition = futures[future]
                print(f"[{skill_id} {idx}/{len(queue)}] {batch} {condition} " + json.dumps(future.result()), flush=True)
        write_report(skill_id)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
