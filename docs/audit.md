# Audit trail into URTLog

The vault records every reveal, lease, share, grant, token change, rotation and expiry — never a value. A service
mesh needs that trail in **one trace**: who acted, which credential, which lease, which call. The bridge in
[`scripts/lockerless_audit_bridge.py`](https://github.com/lockerless/docs/blob/main/scripts/lockerless_audit_bridge.py)
turns `audit.list` rows into `UrtEventRecord` objects.

```bash
python3 scripts/lockerless_audit_bridge.py --base https://api.lockerless.com --token lk_svc_… --limit 200 --jsonl
```

## Field mapping

| Audit row | URT record |
| --- | --- |
| `action` (`secret.put`) | `uri` = `urt://lockerless/secrets/put` (`secret→secrets`, `lease→leases`, `token→tokens`, `grant→grants`, `share→shares`, `audit`, `auth`) |
| `at` (RFC 3339) | `urt.at_us` (microseconds) |
| `actor` (`person:…`, `service:…`) | `actor` and, when the row carries it, `owner_principal` = `detail.principal` |
| `entry`, `detail.origin`, `detail.field` | `metadata.entry/origin/field`, and `summary` |
| `detail.lease_id` | `metadata.lease_id` + `causation_id` |
| `detail.token_id`, `detail.label` | `metadata.token_id`, `metadata.label` |
| `detail.grant_id`, `detail.ticket_id`, `detail.purpose` | `metadata.*`, `run_id` (ticket) |
| whole row | `kind=log`, `source=lockerless`, `status=succeeded`, `sensitivity=internal` |

The vault only audits what it **allowed**, so `status` is always `succeeded`; a refusal is a `4xx` the caller sees
and nothing is written.

## Trace rules

```
detail.ticket_id  →  detail.lease_id  →  detail.grant_id  →  token:<id>  →  lk-<event_id prefix>
```

A lease therefore becomes the trace that ties an actor to the call it authorised: pass `ticket_id` to
`lease.issue` and every downstream event of that request shares one id. `event_id` is a **uuid5** over
`(at, action, entry, sha256(detail))`, so re-running the bridge is idempotent — a consumer deduplicates by id.

## What one record looks like

```json
{"event_id": "89046448-…", "kind": "log", "source": "lockerless",
 "uri": {"raw": "urt://lockerless/leases/issue", "service": "lockerless", "process": "leases", "action": "issue"},
 "urt": {"at_us": 1796499378000000}, "status": "succeeded",
 "actor": "person:dev@lockerless.local", "owner_principal": "person:dev@lockerless.local",
 "causation_id": "lease_4a588702c93f3d4d61e89991",
 "summary": "lease.issue openrouter.ai field=api_key origin=https://openrouter.ai lease=lease_4a58…",
 "sensitivity": "internal",
 "metadata": {"entry": "openrouter.ai", "origin": "https://openrouter.ai", "field": "api_key",
              "lease_id": "lease_4a58…", "expires_in_seconds": 30, "trace_id": "lease_4a58…"}}
```

## Verified behaviour

| Check | Result |
| --- | --- |
| three audit rows → three records | `3 event(s), 3 trace(s), 0 duplicate id(s)` |
| re-running the bridge | byte-identical output (deterministic uuid5) |
| a secret value in the output | **0 occurrences** (the audit row never contains one) |
| action → URI | `token.create → tokens/create`, `lease.issue → leases/issue`, `secret.put → secrets/put` |

!!! note "Known gap: the trace is not yet end-to-end"
    `lease.issue` accepts `ticket_id` and `grant_id`, and those become the trace. A real `trace_id` that follows a
    request *through* a service and back would need one new optional argument on `lease.issue` propagated into the
    audit detail — a contract change, so it is deliberately not done here.

Related: [Security](security.md) (what is never logged), [Services](services.md) (lease-around-call),
[Operations](operations.md) (`audit.list` among the 18 operations).
