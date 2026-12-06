# Security

## Lease lifecycle

```mermaid
stateDiagram-v2
  [*] --> requested
  requested --> issued: origin matches · scope allows · entry fresh
  requested --> refused: origin mismatch / out of scope / entry expired
  issued --> used: secret placed in the child environment
  issued --> expired: 15–300 s pass
  used --> expired
  expired --> [*]
  refused --> [*]
```

## What is bounded

| Thing | Bound |
| --- | --- |
| a lease | 15–300 s (default 60), one origin, never reusable elsewhere |
| a service token | named entries, 1–365 days, list and lease only, never reveal |
| an entry | optional lifetime (`ttl_days`); expired means unreadable |
| a share | single use by default, max 10 views, max 7 days; the key stays in the fragment |
| a device code | 600 s, single use, stored only as a sha256 hash |
| quotas | 500 entries, 100 shares, 50 tokens, 200 grants per account |

## Origin binding

A secret belongs to one canonical `https://` origin — no path, no credentials, port kept only when it is
not 443. A lease for any other origin is refused, so a key copied out of a lease cannot be replayed against
a look-alike host.

## At rest

`wellmanifest.secrets/envelope/v1`: AES-256-GCM with AAD = owner + entry, inside SQLite, with a 0600 key
file outside the document root. Stored values do not appear in logs, in the database file or in the WAL.

## Knowing what needs attention

A vault accumulates quiet debt: an entry nobody has rotated, and reach nobody put a deadline on. `stale.list`
(`lockerless stale`) reports both, per entry, with reasons rather than a score:

| Reason | Rule |
| --- | --- |
| `aged` | not updated for longer than `policy.stale_credential_days` (default 180) |
| `permanent_reach` | an **active** grant or project share with **no** `expires_at` |

Revoked and expired shares are not reach, so they cannot make an entry look stale. The report is read-only — acting on
it is `rotate-token --older-than` and re-sharing with `days`.

## What is never written down

No secret value in the audit trail: reveals, leases, shares, grants, token changes, rotations and expiries
record the entry, the field, the origin and the id — never the value. `exec` never prints it at all.

## Client hygiene

The credential file is written atomically (temp file + rename) at `0600` inside a `0700` directory; a
world-readable file is refused with the exact `chmod` to run.

!!! warning "A credential file readable by others is a hard error"
    `lockerless` refuses to read a credential whose `mode & 0o077` is non-zero instead of silently using it,
    so an accidental `chmod 644` cannot leak a token through a backup or a shared directory.

!!! tip "Prefer `exec` over `get`"
    `lockerless get` prints a secret to your terminal. `lockerless exec` hands it to one child process for
    the length of one lease, which is what an agent should use.

## Hardening in the request path

| Protection | Behaviour |
| --- | --- |
| CSRF | cookie-authenticated writes need `X-Requested-With: lockerless`; bearer clients do not |
| bearer pre-check | a malformed or unknown token is refused before any work happens |
| per-address limits | repeated authentication failures are throttled per address |
| safe errors | an unexpected failure answers a generic 500; the detail stays in the log |
| no-store | API responses and the console are `Cache-Control: no-store` |
