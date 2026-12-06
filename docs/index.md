# lockerless docs

<!-- contract-line:start -->
**Contract 0.13.0 — 31 operations.**
<!-- contract-line:end -->

**Lockerless** keeps passwords and API keys encrypted and gives an agent a secret for one origin, for a
few seconds — never for a whole session.

## How the pieces fit

```mermaid
flowchart LR
  person["person<br/>console session"] -- OIDC + PKCE --> auth["personauth"]
  cli["CLI / agent"] -- device grant --> auth
  auth -- identity --> vault["lockerless vault"]
  person -- store / approve --> vault
  cli -- lease (15–300 s) --> vault
  cli -- exec: secret in child env --> target["https://openrouter.ai"]
  vault -- single-use link --> share["/s/{token}"]
  vault -. audit without values .-> log[("audit")]
```

Two rules follow from that shape:

1. a secret is bound to **one origin**, so it cannot be replayed against a look-alike host;
2. a consumer never holds a long-lived copy — it holds a **lease** that dies on its own.

## Quick start

```bash
php app/bin/vendor.php                          # pinned dependencies, sha256-verified
docker compose -f app/compose.yml up -d         # http://localhost:8080
php app/tests/smoke.php http://localhost:8080   # full suite
```

## Or call the API directly

The same operations are served by **<https://api.lockerless.com>**:

```bash
curl -s https://api.lockerless.com/api/v1/health          # {"ok":true,"service":"lockerless","version":"0.5.0"}
curl -s https://api.lockerless.com/api/v1/contract        # machine-readable: 18 operations
```

For agents: <https://docs.lockerless.com/llms.txt> is a single-file index of these pages plus the
contract, OpenAPI and MCP wiring.

Base URL, the device-login `curl` flow, MCP wiring and A2A are documented at
[api.lockerless.com/docs](https://api.lockerless.com/docs/).

## Log the CLI in once, then never paste a token

```bash
lockerless login --device
# approve XQHP-JD36 at http://localhost:8080/ (expires in 600s)
# {"ok":true,"stored":"~/.config/lockerless/credentials.json","label":"lockerless-cli"}
```

The CLI keeps the device code, you approve the short one. Only a signed-in person can approve, so a CLI
can never approve its own code — see [Auth](auth.md).

## Give an agent a secret for exactly one command

```bash
lockerless exec --name openrouter --origin https://openrouter.ai --field api_key \
  --as OPENROUTER_API_KEY --ttl 30 -- ./run-agent.sh
```

The secret exists only in the child process environment. It is not printed, not written, and the lease
expires on its own (15–300 s, bound to `https://openrouter.ai`).

## Bring existing credentials in

```bash
lockerless import --file records.json --dry-run   # browser vault / scanner records
lockerless import --file - < records.json         # from stdin
```

## Rotate and expire

```bash
lockerless rotate-token --id 12                   # new secret, same label and scope
lockerless put --name openrouter --origin https://openrouter.ai \
  --field api_key --value sk-… --ttl-days 30      # unreadable after 30 days
```

## Where to read next

| Page | What it answers |
| --- | --- |
| [Operations](operations.md) | every operation with REST, `proc://` and MCP names |
| [CLI](cli.md) | every command, including `login --device` and `exec` |
| [Auth](auth.md) | device code flow, service tokens, rotation, expiry |
| [Security](security.md) | origin binding, leases, quotas, what is never logged |
| [Interfaces](interfaces.md) | REST, CLI, MCP, A2A and the `proc://` URI Bus |

## Identity

The console session comes from **personauth** (OIDC + PKCE). The CLI never asks for a password: it uses
the device flow described at [docs.personauth.com](https://docs.personauth.com/device-grant/), and the
vault mints its own `lk_svc_` token after a person approves the code.
