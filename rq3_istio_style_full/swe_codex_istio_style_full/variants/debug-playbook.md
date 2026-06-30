---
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

## Additional Retained Details

When building Kubernetes examples, make the Service selector broad enough to select both stable and canary pods, while Deployment labels keep subsets distinct. Typical labels are `app: reviews` plus `version: v1`, `version: v2`, `version: stable`, or `version: canary`. For sample apps, include sidecar injection annotations when the task asks for them.

For progressive rollout, generate steps such as 5, 10, 25, 50, and 100 percent canary. Stable receives `100 - canary_weight`. Steps should increase monotonically. At full rollout, make sure the final traffic state sends all traffic to the new version or updates the stable subset as requested.

For ingress VirtualServices, bind `spec.gateways` to the Gateway name, set external `hosts`, and create ordered URI-prefix routes such as `/api/reviews`, `/api/ratings`, and `/` fallback. Add rewrites only when requested, and preserve service ports such as 8080 or 9080.

For ServiceEntry, use `apiVersion: networking.istio.io/v1beta1`, `kind: ServiceEntry`, `spec.hosts`, `spec.location: MESH_EXTERNAL`, `spec.ports` with `number`, `name`, and `protocol`, and `spec.resolution: DNS` unless the task states otherwise.

If implementing generators instead of static YAML, expose clear builders or classes for VirtualService, DestinationRule, Gateway, ServiceEntry, canary progression, resilience policy, validation, and YAML/dict output. Validate route weight sums, missing subsets, invalid load balancer modes, invalid timeout strings, duplicate subset names, missing TLS credentials, duplicate ports, and percentage ranges. Return useful errors such as missing subset, weights not summing to 100, invalid timeout, invalid load balancer policy, or TLS credential required.

