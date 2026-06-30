---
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

## Additional Retained Details

When building Kubernetes examples, make the Service selector broad enough to select both stable and canary pods, while Deployment labels keep subsets distinct. Typical labels are `app: reviews` plus `version: v1`, `version: v2`, `version: stable`, or `version: canary`. For sample apps, include sidecar injection annotations when the task asks for them.

For progressive rollout, generate steps such as 5, 10, 25, 50, and 100 percent canary. Stable receives `100 - canary_weight`. Steps should increase monotonically. At full rollout, make sure the final traffic state sends all traffic to the new version or updates the stable subset as requested.

For ingress VirtualServices, bind `spec.gateways` to the Gateway name, set external `hosts`, and create ordered URI-prefix routes such as `/api/reviews`, `/api/ratings`, and `/` fallback. Add rewrites only when requested, and preserve service ports such as 8080 or 9080.

For ServiceEntry, use `apiVersion: networking.istio.io/v1beta1`, `kind: ServiceEntry`, `spec.hosts`, `spec.location: MESH_EXTERNAL`, `spec.ports` with `number`, `name`, and `protocol`, and `spec.resolution: DNS` unless the task states otherwise.

If implementing generators instead of static YAML, expose clear builders or classes for VirtualService, DestinationRule, Gateway, ServiceEntry, canary progression, resilience policy, validation, and YAML/dict output. Validate route weight sums, missing subsets, invalid load balancer modes, invalid timeout strings, duplicate subset names, missing TLS credentials, duplicate ports, and percentage ranges. Return useful errors such as missing subset, weights not summing to 100, invalid timeout, invalid load balancer policy, or TLS credential required.

