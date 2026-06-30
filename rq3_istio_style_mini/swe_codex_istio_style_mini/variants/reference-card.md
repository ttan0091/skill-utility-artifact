---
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

## Additional Retained Details

When building Kubernetes examples, make the Service selector broad enough to select both stable and canary pods, while Deployment labels keep subsets distinct. Typical labels are `app: reviews` plus `version: v1`, `version: v2`, `version: stable`, or `version: canary`. For sample apps, include sidecar injection annotations when the task asks for them.

For progressive rollout, generate steps such as 5, 10, 25, 50, and 100 percent canary. Stable receives `100 - canary_weight`. Steps should increase monotonically. At full rollout, make sure the final traffic state sends all traffic to the new version or updates the stable subset as requested.

For ingress VirtualServices, bind `spec.gateways` to the Gateway name, set external `hosts`, and create ordered URI-prefix routes such as `/api/reviews`, `/api/ratings`, and `/` fallback. Add rewrites only when requested, and preserve service ports such as 8080 or 9080.

For ServiceEntry, use `apiVersion: networking.istio.io/v1beta1`, `kind: ServiceEntry`, `spec.hosts`, `spec.location: MESH_EXTERNAL`, `spec.ports` with `number`, `name`, and `protocol`, and `spec.resolution: DNS` unless the task states otherwise.

If implementing generators instead of static YAML, expose clear builders or classes for VirtualService, DestinationRule, Gateway, ServiceEntry, canary progression, resilience policy, validation, and YAML/dict output. Validate route weight sums, missing subsets, invalid load balancer modes, invalid timeout strings, duplicate subset names, missing TLS credentials, duplicate ports, and percentage ranges. Return useful errors such as missing subset, weights not summing to 100, invalid timeout, invalid load balancer policy, or TLS credential required.

