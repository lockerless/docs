# Auth

## Device authorization (RFC 8628 shape)

```mermaid
sequenceDiagram
  autonumber
  participant CLI
  participant Vault as lockerless vault
  participant Human as person (console)
  CLI->>Vault: POST /api/v1/auth/device
  Vault-->>CLI: device_code + user_code (XXXX-XXXX, 600 s)
  CLI->>Human: "approve XQHP-JD36 at /"
  Human->>Vault: POST /api/v1/auth/device/{user_code}/approve  (session cookie)
  Vault->>Vault: bind code to that account (approved)
  loop every 5 s until approved or expired
    CLI->>Vault: POST /api/v1/auth/device/token
    Vault-->>CLI: authorization_pending
  end
  CLI->>Vault: POST /api/v1/auth/device/token
  Vault-->>CLI: lk_svc_ token (single use: approved → consumed)
```

```text
POST /api/v1/auth/device                       → {device_code, user_code, verification_uri, expires_in, interval}
POST /api/v1/auth/device/{user_code}/approve   ← a signed-in person, once
POST /api/v1/auth/device/token                 → {token, kind:"service", label, entries, expires_in_days}
```

| Property | Value |
| --- | --- |
| user code | 8 characters from a look-alike-free alphabet, shown `XXXX-XXXX` |
| lifetime / interval | 600 s / poll every 5 s |
| who may approve | a `person` only — a CLI cannot approve its own code |
| storage | only the sha256 hash of the device code is stored |
| replay | impossible: `approved → consumed` in one guarded `UPDATE` |
| refusals | `authorization_pending`, `expired_token`, `invalid_grant` (400), unknown code (404) |

Minting goes through the same path as `token.create`, so the token quota and the audit trail apply to
device logins unchanged.

```bash
lockerless login --device               # start, show the code, poll, store
lockerless login --device-start         # only start (a UI or script shows the code)
lockerless login --device-code <code> --max-attempts 1   # resume, single poll
```

## Two kinds of person credential

The vault accepts either a **console session cookie** (personauth OIDC) or a **personauth access token** as a
bearer. In the second case the entry is owned by the personauth `sub` — verified: importing with a `pa_at_…`
bearer created the entry under that subject, and `GET /api/v1/me` reported the same identity. A service token
(`lk_svc_…`) is separate: the vault mints it, it is scoped to named entries and it can never reveal a value.

## Service tokens

```mermaid
stateDiagram-v2
  [*] --> issued: token.create
  issued --> rotated: token.rotate
  rotated --> rotated: token.rotate
  issued --> revoked: token.revoke
  rotated --> revoked: token.revoke
  revoked --> [*]
```

`lk_svc_…` — a scope of named entries (or `*`), 1–365 days (default 90). A service token may **list** and
**lease** its entries; it may never **reveal** one. Rotation replaces the secret and its hash while owner,
label, scope and the issuance window stay.

## Entry expiry

`ttl_days` positive sets the expiry, `0` clears it, absent **keeps** the current one — re-putting a value
never silently extends a lifetime. An expired entry refuses `reveal`, `lease` and `metadata` with
`secret_expired` (403).

```bash
lockerless put --name openrouter --origin https://openrouter.ai --field api_key --value sk-… --ttl-days 30
```

## Sensitive entries and approval

An entry can be marked `sensitive` (`secret.put --sensitive true`). With `policy.require_approval_for_sensitive` on, a
lease somebody else asks for — through a grant or a project — answers `403 pending_approval`, while the owner's own
lease always works. The flag is explicit: a `put` without it keeps the current value, so an ordinary update cannot
quietly unprotect an entry. The refusal has an answer path: `approval.request` asks, `approval.list` shows the inbox,
`approval.decide` approves a short window for exactly one lease or denies it. See [Projects](projects.md) for the
mechanics and [Security](security.md) for what is never written down.

## Delegation

A grant lets another person lease one field until it expires or is revoked — never reveal it.

| Operation | Meaning |
| --- | --- |
| `grant.create` | bind one field of one entry to one e-mail for N days |
| `grant.list` | the grants you issued and the ones you received |
| `grant.revoke` | withdraw it immediately |

## Console session

The web console signs in through personauth: authorization code with PKCE (S256), `state` compared with
`hash_equals`, a foreign `iss` refused. The session cookie is `HttpOnly`, `SameSite=Lax`, and `Secure`
whenever the base URL is https. See [docs.personauth.com](https://docs.personauth.com/oidc/).
