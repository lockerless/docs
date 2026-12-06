# CLI

## Session

```bash
lockerless login --device                 # approve a code in the browser, store the token (0600)
lockerless login --device-start           # stop after the start; prints device_code + user_code as JSON
lockerless login --token lk_svc_…         # the manual path, still supported
lockerless whoami                         # the identity the vault sees + which credential file is used
lockerless logout                         # remove the file (idempotent)
```

Credential precedence: `--token` → `LOCKERLESS_TOKEN` → the stored file. A stored file readable by another
user (`mode & 0o077`) is a hard error, not a warning.

## Run something with a leased secret

```mermaid
sequenceDiagram
  autonumber
  participant CLI
  participant Vault as lockerless vault
  participant Child as child process
  participant Target as https://openrouter.ai
  CLI->>Vault: lease.issue(name, origin, field, ttl)
  Vault-->>CLI: secret + lease_id + expires_in_seconds (15–300)
  CLI->>Child: spawn with OPENROUTER_API_KEY=secret
  Child->>Target: authenticated request
  Note over CLI,Vault: the CLI prints nothing; the lease expires on its own
```

```bash
lockerless exec --name openrouter --origin https://openrouter.ai --field api_key \
  [--as OPENROUTER_API_KEY] [--ttl 30] [--purpose "agent chat"] [--json] -- <command …>
```

Everything after `--` belongs to the child, including flags that look like ours. The child's exit code
becomes the CLI's.

## Secrets

```bash
lockerless list
lockerless put   --name openrouter --origin https://openrouter.ai --field api_key --value sk-… [--ttl-days 30]
lockerless get   --name openrouter [--field api_key]
lockerless delete --name openrouter
lockerless lease --name openrouter --origin https://openrouter.ai --field api_key --purpose "chat" [--ttl 60]
```

## Import existing credentials

```bash
lockerless import --file records.json [--dry-run] [--overwrite] [--note "from firefox"]
lockerless import --file -              # stdin, NDJSON or a JSON array
```

Record shape: `{provider, host|origin|url, username|password|api_key, profile}` — exactly what
`twinerd-browser-vault` emits. The entry name comes from the host (`www.` removed), the origin is
`https://host[:port]`; a URL loses its path and query. A record without a host or without a field is
refused, and a second import skips entries that already exist unless `--overwrite` is given.

## Tokens

```bash
lockerless token        --label coding-agent --entries openrouter,*  [--days 90]
lockerless tokens
lockerless rotate-token --id 12          # new secret, same label, scope and window
lockerless revoke-token --id 12
```

## What needs attention

```bash
lockerless stale
# {"ok":true,"threshold_days":180,"summary":{"entries":2,"aged":1,"permanent_reach":2},"stale":[
#   {"entry":"stripe-key","age_days":212,"shares":{"active":2,"permanent":1},"reasons":["aged","permanent_reach"]}]}
```

The work list behind the reports: an entry is `aged` when nobody has touched it for longer than
`policy.stale_credential_days` (default 180), and it has `permanent_reach` when an **active** share has **no**
`expires_at` — a grant from before deadlines, or a project share created without `days`. Revoked and expired shares are
not reach, so they never appear as a reason. Entries with no reason are omitted, and the list is sorted by age.

Acting on the list uses operations that already exist:

```bash
lockerless rotate-token --older-than 90        # rotate what is old
lockerless share --name stripe-key --days 21   # give the reach a deadline next time
```

## Rotate what is old

```bash
lockerless rotate-token --id 7              # one token
lockerless rotate-token --older-than 90     # every live token older than 90 days
# {"ok":true,"older_than_days":90,"count":2,"rotated":[{"id":3,"label":"oqllm","token":"lk_svc_…"},…]}
```

`token.list` reports `age_days` and `rotate_due` per token plus the deployment's `max_age_days`
(`policy.token_max_age_days`, default 90), so "due" is the same fact for the console, the CLI and a cron job. A batch
that finds nothing old returns `count: 0`; new secrets are shown **once**. `lockerless doctor` warns while a token is
due, naming it and the exact command.

## Who can reach a secret

```bash
lockerless shares --name stripe-key     # one entry: every grant and project share naming it
lockerless shares --all                 # the whole review: {"entries":3,"shares":4,"active":3}
```

`secret.shares` answers "who reaches this entry", with `expires_at` and `active`, by username. `shares.list` (the
`--all` form) flattens every share you own into one list, ordered by entry and kind so two reviews can be diffed, and
reports how many entries are involved and how many shares are still active. Both are owner-only — a different person
sees zeros, not your reach. See [Projects](projects.md#who-can-reach-this-entry).

## Diagnose before you use it

`lockerless doctor` checks the five things every other command assumes, and changes nothing:

```bash
lockerless doctor --base https://api.lockerless.com
#   OK   contract   24 operations, all with path, method, uri and mcp
#   OK   server     healthy, version 0.8.0
#   WARN credential credential was stored for https://lockerless.com but this command talks to https://api.lockerless.com
#   WARN auth       the server sees an anonymous caller; sign in with lockerless login --token … or login --device
#   OK   mcp        bridge …/packages/cli/bin/mcp, 24 tools
# doctor: usable — https://api.lockerless.com, contract 0.8.0
```

| Check | OK | WARN | FAIL |
| --- | --- | --- | --- |
| `contract` | every operation has path, method, `uri` and `mcp` | — | an incomplete contract |
| `server` | health ok, same version as pinned | the vault speaks another contract version | unreachable |
| `credential` | file 0600, stored for this base | no file, or stored for **another** base | other users can read it |
| `auth` | who the vault thinks you are, masked | anonymous caller | the request failed |
| `mcp` | the MCP bridge is present | bridge missing | — |

Exit `0` when nothing failed (warnings are normal), `1` when a check failed, so it can gate a script or a CI step.
`--json` prints only the report; no token and no full address ever appears in it.

## Everything else

```bash
lockerless ops                      # contract operations, URIs and MCP tools
lockerless run "pokaż hasła"        # server-side DSL / Polish / English
lockerless uri proc://lockerless/secrets/list
lockerless mcp                      # MCP over stdio (JSON-RPC 2.0)
lockerless version | help
```

## A service: one spec instead of many copies

A process that needs several credentials should not carry copies. Describe **references** and let one child
receive them all:

```json
{"schema":"lockerless.service-credentials/v1","service":"tellmesh-gw",
 "items":[{"entry":"openrouter","origin":"https://openrouter.ai","field":"api_key",
           "as":"OPENROUTER_API_KEY","ttl":30},
          {"entry":"stripe","origin":"https://api.stripe.com","field":"api_key","as":"STRIPE_KEY"}]}
```

```bash
lockerless exec --spec service.json -- ./gw        # every item leased, then one child
lockerless exec --spec - < service.json --json -- ./gw
```

| Rule | Why |
| --- | --- |
| the file holds no value, only `entry`/`origin`/`field` | it can live in a deployment registry |
| all leases happen **before** the child starts | a service never boots with half of its credentials |
| `as` defaults to `ENTRY_FIELD`, must be unique, `^[A-Z_][A-Z0-9_]*$` | a typo cannot silently drop a credential |
| `ttl` 15-300, fields `api_key`/`username`/`password`, unknown keys refused by name | the spec cannot ask for more than a lease allows |
| `--json` lists `variable`/`entry`/`field`/`lease_id`/`expires_in_seconds` | observability without values |
