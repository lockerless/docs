# Interfaces

| Interface | Entry point | Notes |
| --- | --- | --- |
| REST | `/api/v1/*` | JSON in, JSON out, `Cache-Control: no-store` — live at <https://lockerless.com/api/v1/health> |
| Console | `/` | secrets, DSL box, one-time links, tokens, grants, audit |
| One-time link | `/s/<token>` | first click consumes a view; the key stays in the fragment |
| A2A | `POST /a2a` | JSON-RPC `message/send`; card at `/.well-known/agent-card.json` |
| MCP | `packages/cli/bin/mcp` | stdio bridge, tool names from the contract |
| CLI | `packages/cli/lockerless` | session, exec, secrets, import, tokens, audit, uri, mcp |
| URI Bus | `proc://lockerless/…` | resolves to the operation that declares the same `uri` |

Cookie-authenticated writes need `X-Requested-With: lockerless`; bearer clients do not.

## Contract-driven, not copy-pasted

Machine descriptions of the live surface:

| Format | URL | What it is |
| --- | --- | --- |
| contract | <https://lockerless.com/api/v1/contract> | the pinned JSON the CLI, MCP and URI Bus resolve |
| OpenAPI 3.1 | <https://lockerless.com/openapi.json> | generated from the contract on every request: every operation, for generic tooling |
| llms.txt | <https://lockerless.com/llms.txt> | the same list for language models, also generated |

```mermaid
flowchart TD
  contract["app/contract/lockerless.api.json<br/>pinned, versioned"]
  contract --> rest["REST /api/v1/*"]
  contract --> uri["URI Bus proc://lockerless/…"]
  contract --> mcp["MCP tool names"]
  contract --> cli["CLI commands"]
  contract --> nl["DSL · Polish · English"]
  rest -. same handlers .- uri
  rest -. same handlers .- mcp
```

An operation id, a `proc://lockerless/…` URI and an MCP tool name all point at the same REST call, resolved
from the pinned contract. That is why `lockerless ops` can list the surface, `lockerless uri` can call it and
the MCP bridge can expose it without a second definition.

```bash
lockerless ops                                        # id, method, path, uri, mcp
lockerless uri proc://lockerless/leases/issue --name openrouter \
  --origin https://openrouter.ai --field api_key --purpose chat
```

## Compatibility surface

The vault also answers the older client shape, so the JS and Python `VaultLeaseClient`s keep working
unchanged:

```text
POST /internal/vault/{name}/lease      → credential-lease.v1 (secret, expires_in_seconds, lease_id)
GET  /internal/vault/{name}/metadata
```

See [Operations](operations.md) for the full list.
