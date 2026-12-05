# Operations (contract 0.1.0)

Every interface resolves to this single set — REST path, `proc://` URI and MCP tool name included.

| Operation | REST | URI Bus | MCP tool |
| --- | --- | --- | --- |
| `secret.list` | `GET /api/v1/secrets` | `proc://lockerless/secrets/list` | `lockerless_secret_list` |
| `secret.put` | `PUT /api/v1/secrets/{name}` | `proc://lockerless/secrets/put` | `lockerless_secret_put` |
| `secret.get` | `POST /api/v1/secrets/{name}/reveal` | `proc://lockerless/secrets/reveal` | `lockerless_secret_get` |
| `secret.delete` | `DELETE /api/v1/secrets/{name}` | `proc://lockerless/secrets/delete` | `lockerless_secret_delete` |
| `lease.issue` | `POST /api/v1/secrets/{name}/lease` | `proc://lockerless/leases/issue` | `lockerless_lease_issue` |
| `share.create` | `POST /api/v1/shares` | `proc://lockerless/shares/create` | `lockerless_share_create` |
| `share.open` | `POST /api/v1/shares/{token}` | `proc://lockerless/shares/open` | `lockerless_share_open` |
| `grant.create` | `POST /api/v1/grants` | `proc://lockerless/grants/create` | `lockerless_grant_create` |
| `grant.list` | `GET /api/v1/grants` | `proc://lockerless/grants/list` | `lockerless_grant_list` |
| `grant.revoke` | `DELETE /api/v1/grants/{id}` | `proc://lockerless/grants/revoke` | `lockerless_grant_revoke` |
| `token.create` | `POST /api/v1/tokens` | `proc://lockerless/tokens/create` | `lockerless_token_create` |
| `token.list` | `GET /api/v1/tokens` | `proc://lockerless/tokens/list` | `lockerless_token_list` |
| `token.revoke` | `DELETE /api/v1/tokens/{id}` | `proc://lockerless/tokens/revoke` | `lockerless_token_revoke` |
| `audit.list` | `GET /api/v1/audit` | `proc://lockerless/audit/list` | `lockerless_audit_list` |

DSL and Polish/English sentences reach the same operations through `POST /api/v1/run`
(`secret.list`, `pokaż hasła`, `wypożycz klucz openrouter dla https://openrouter.ai`).
