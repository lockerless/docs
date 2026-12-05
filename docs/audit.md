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

## A trace across many calls

Since contract `0.6.0`, `lease.issue` accepts an optional `trace_id`:

```bash
curl -s -X POST https://api.lockerless.com/api/v1/secrets/openrouter/lease \
  -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"origin":"https://openrouter.ai","field":"api_key","purpose":"job 42","ttl":30,"trace_id":"job-42.step-1"}'
```

| Property | Value |
| --- | --- |
| shape | `^[A-Za-z0-9][A-Za-z0-9._:-]{0,63}$` (entry-id alphabet, log safe) |
| stored in | `audit.detail.trace_id` for that lease |
| authority | none — it correlates, it cannot widen a scope, extend a ttl or reach a secret |
| invalid shape | refused with `400 invalid_request`; no lease is issued |
| bridge | prefers `detail.trace_id` over `ticket_id`/`lease_id`, so one job keeps one trace across every call |

!!! note "Still not automatic"
    Passing the same `trace_id` to every lease of a request is the caller's job (or the SDK's). A service that
    wants the id to travel further can put it in its own logs and in the `purpose`, which the audit keeps verbatim.


Related: [Security](security.md) (what is never logged), [Services](services.md) (lease-around-call),
[Operations](operations.md) (`audit.list` among the 18 operations).
