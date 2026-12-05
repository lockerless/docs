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

## Everything else

```bash
lockerless ops                      # contract operations, URIs and MCP tools
lockerless run "pokaż hasła"        # server-side DSL / Polish / English
lockerless uri proc://lockerless/secrets/list
lockerless mcp                      # MCP over stdio (JSON-RPC 2.0)
lockerless version | help
```
