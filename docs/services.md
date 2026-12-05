# Reuse a credential for one call

A service does not need a copied secret — it needs one value, for one call, for one origin. That is exactly a
lease. [`scripts/lockerless_lease.py`](https://github.com/lockerless/docs/blob/main/scripts/lockerless_lease.py)
is a dependency-free reference implementation (std `urllib` only) for workers and services.

```mermaid
sequenceDiagram
  autonumber
  participant S as service
  participant V as lockerless
  participant T as https://openrouter.ai
  S->>V: lease.issue(entry, origin, field, ttl)
  V-->>S: secret + lease_id + expires_in_seconds (15–300)
  S->>T: GET /v1/models with Authorization: Bearer <leased>
  T-->>S: 200
  Note over S,V: the value is dropped with the lease; nothing is cached beyond it
```

## Use it

```python
from lockerless_lease import Client, leased_call

client = Client("https://api.lockerless.com", token=os.environ["LK_TOKEN"])
status, body = leased_call(
    client, "openrouter", "https://openrouter.ai", "api_key",
    "https://openrouter.ai/api/v1/models",
    header="Authorization", template="Bearer {secret}", ttl=30,
)
```

For more than one credential, or when the request needs a body, use the context manager:

```python
from lockerless_lease import lease

with lease(client, "stripe", "https://api.stripe.com", "api_key", ttl=60) as secret:
    payment = gateway.charge(amount=4200, api_key=secret)
```

## What the vault enforces, verified against a live instance

| Property | Observed behaviour |
| --- | --- |
| the value reaches the call | echo server received `Authorization: Bearer sk-lease-demo-123` |
| the origin is bound | a lease for `https://evil.example` was refused: `vault_origin_mismatch` |
| the lease is short | `ttl` is clamped to 15–300 s; default 60 |
| nothing to revoke | the lease expires on its own; dropping the reference is the whole cleanup |

## Rules that keep it a lease and not a copy

!!! warning "Never read the secret into a long-lived place"
    Do not put the value in a module-level constant, a cache, a log line or a process environment that outlives
    the call. `lease()` scopes it to the `with` block; `exec --spec` scopes it to one child process.

!!! tip "One entry per origin"
    A lease is bound to `https://host` (no path, no credentials, port kept only when not 443). If a service talks
    to three providers, it needs three entries — that is the point, not an inconvenience.

Related: [CLI `exec --spec`](cli.md#a-service-one-spec-instead-of-many-copies) for processes,
[Auth](auth.md) for tokens and devices, [Security](security.md) for the bounds.
