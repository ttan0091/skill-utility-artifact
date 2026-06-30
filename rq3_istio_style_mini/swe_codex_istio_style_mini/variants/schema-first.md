---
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

## Additional Retained Details

When building Kubernetes examples, make the Service selector broad enough to select both stable and canary pods, while Deployment labels keep subsets distinct. Typical labels are `app: reviews` plus `version: v1`, `version: v2`, `version: stable`, or `version: canary`. For sample apps, include sidecar injection annotations when the task asks for them.

For progressive rollout, generate steps such as 5, 10, 25, 50, and 100 percent canary. Stable receives `100 - canary_weight`. Steps should increase monotonically. At full rollout, make sure the final traffic state sends all traffic to the new version or updates the stable subset as requested.

For ingress VirtualServices, bind `spec.gateways` to the Gateway name, set external `hosts`, and create ordered URI-prefix routes such as `/api/reviews`, `/api/ratings`, and `/` fallback. Add rewrites only when requested, and preserve service ports such as 8080 or 9080.

For ServiceEntry, use `apiVersion: networking.istio.io/v1beta1`, `kind: ServiceEntry`, `spec.hosts`, `spec.location: MESH_EXTERNAL`, `spec.ports` with `number`, `name`, and `protocol`, and `spec.resolution: DNS` unless the task states otherwise.

If implementing generators instead of static YAML, expose clear builders or classes for VirtualService, DestinationRule, Gateway, ServiceEntry, canary progression, resilience policy, validation, and YAML/dict output. Validate route weight sums, missing subsets, invalid load balancer modes, invalid timeout strings, duplicate subset names, missing TLS credentials, duplicate ports, and percentage ranges. Return useful errors such as missing subset, weights not summing to 100, invalid timeout, invalid load balancer policy, or TLS credential required.

