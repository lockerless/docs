# Interfaces

| Interface | Entry point | Notes |
| --- | --- | --- |
| REST | `/api/v1/*` | JSON in, JSON out, `Cache-Control: no-store` |
| Console | `/` | secrets, DSL box, E2E links, tokens, grants, audit |
| One-time link | `/s/<token>` | first click consumes a view; key stays in the URL fragment |
| A2A | `POST /a2a` | JSON-RPC `message/send`; card at `/.well-known/agent-card.json` |
| MCP | `packages/cli/bin/mcp` | stdio bridge, tool names from the contract |
| CLI | `packages/cli/lockerless` | `list…audit`, `run`, `uri`, `ops`, `mcp` |
| URI Bus | `proc://lockerless/...` | resolves to the operation with the same `uri` |

Cookie-authenticated writes need `X-Requested-With: lockerless`; bearer clients do not.
