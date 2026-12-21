# Operations

Every interface resolves to this one set. Nothing here is hardcoded in a client: the CLI, the MCP bridge
and the URI Bus read these names from the pinned contract.

<!-- operations:start -->
| Operation | REST | URI Bus | MCP | Principal | Summary |
| --- | --- | --- | --- | --- | --- |
| `secret.list` | `GET /api/v1/secrets` | `proc://lockerless/secrets/list` | `lockerless_secret_list` | person, service | List secret names, origins and field names (never values). |
| `secret.put` | `PUT /api/v1/secrets/{name}` | `proc://lockerless/secrets/put` | `lockerless_secret_put` | person | Store or update one field (`field` + `value`) or an atomic typed credential (`credential_type` + `fields` map or typed args such as `host`, `port`, `username`, `password`, `api_key`, `database`, `client_id`, `client_secret`, `private_key`) bound to an HTTPS origin (or derived from `host`/`url`), optionally placed in a scope://<domain>/<org>/<project> project. |
| `secret.verify` | `POST /api/v1/secrets/{name}/verify` | `proc://lockerless/secrets/verify` | `lockerless_secret_verify` | person | Record encrypted sensitive device provenance and working-status check for an entry. |
| `secret.activity` | `GET /api/v1/secrets/{name}/activity` | `proc://lockerless/secrets/activity` | `lockerless_secret_activity` | person | Return dual-source entry telemetry: durable Lockerless use/modify counters + audit rows and permission-gated 3-day UriBus events. |
| `secret.get` | `POST /api/v1/secrets/{name}/reveal` | `proc://lockerless/secrets/reveal` | `lockerless_secret_get` | person | Reveal one field to its owner (audited). Agents use lease.issue instead. |
| `secret.delete` | `DELETE /api/v1/secrets/{name}` | `proc://lockerless/secrets/delete` | `lockerless_secret_delete` | person | Delete a secret with its grants. |
| `shares.list` | `GET /api/v1/shares` | `proc://lockerless/shares/list` | `lockerless_shares_list` | person | Every share you own in one list: entry, kind, field, target (username or project name), expiry and whether it is still active. |
| `stale.list` | `GET /api/v1/stale` | `proc://lockerless/stale/list` | `lockerless_stale_list` | person | Entries that have gone stale: older than policy.stale_credential_days, or reachable through a share nobody gave a deadline. |
| `secret.shares` | `GET /api/v1/secrets/{name}/shares` | `proc://lockerless/secrets/shares` | `lockerless_secret_shares` | person | Where this entry is reachable from: every grant and every project share that names it, owner only, by username, with expiry and whether it is still active. |
| `lease.issue` | `POST /api/v1/secrets/{name}/lease` | `proc://lockerless/leases/issue` | `lockerless_lease_issue` | person, service, grantee | Issue a short-lived, origin-bound credential-lease.v1 for one field (oqllm, tellmesh, agents); an optional trace_id correlates the audit trail and grants nothing. |
| `share.create` | `POST /api/v1/shares` | `proc://lockerless/shares/create` | `lockerless_share_create` | person | Create a single-use link: a stored field, or browser-encrypted text whose key stays in the URL fragment. |
| `share.open` | `POST /api/v1/shares/open` | `proc://lockerless/shares/open` | `lockerless_share_open` | anyone | Open a single-use link once; it is destroyed after its last view. The token travels in the request body (and in the link's #fragment), never in a URL path. |
| `grant.create` | `POST /api/v1/grants` | `proc://lockerless/grants/create` | `lockerless_grant_create` | person | Let another person lease (never reveal) one field, e.g. a team LLM API key. |
| `grant.list` | `GET /api/v1/grants` | `proc://lockerless/grants/list` | `lockerless_grant_list` | person | List grants given and received. |
| `grant.revoke` | `DELETE /api/v1/grants/{id}` | `proc://lockerless/grants/revoke` | `lockerless_grant_revoke` | person | Revoke a grant. |
| `org.create` | `POST /api/v1/orgs` | `proc://lockerless/orgs/create` | `lockerless_org_create` | person | Create an organisation; the caller becomes its first owner and the slug is unique to it. |
| `org.member.add` | `POST /api/v1/orgs/{slug}/members` | `proc://lockerless/orgs/members/add` | `lockerless_org_member_add` | person | Add a person to an organisation or change their role (owner, maintainer, user); only an owner may mint an owner. |
| `org.list` | `GET /api/v1/orgs` | `proc://lockerless/orgs/list` | `lockerless_org_list` | person | List the organisations you belong to: role, member count and, for an owner or maintainer, the roster by username. |
| `project.create` | `POST /api/v1/orgs/{slug}/projects` | `proc://lockerless/projects/create` | `lockerless_project_create` | person | Create a project in an organisation you own or maintain; orgs lists further organisations it also belongs to, comma separated. |
| `project.share` | `POST /api/v1/projects/{slug}/entries` | `proc://lockerless/projects/share` | `lockerless_project_share` | person | Share one field of an entry into a project; the entry keeps its owner and nothing is copied. A colleague’s entry needs owner plus the maintainer_can_share_foreign_entries policy; days makes the share expire after that many days. |
| `project.lease` | `POST /api/v1/projects/{slug}/lease` | `proc://lockerless/projects/lease` | `lockerless_project_lease` | person | Lease an entry a project shares, bound to one origin and a short ttl; a member of any organisation the project belongs to may ask. |
| `project.member.add` | `POST /api/v1/projects/{slug}/members` | `proc://lockerless/projects/members/add` | `lockerless_project_member_add` | person | Add a member of one of the project organisations to the project (owner, maintainer or member); organisation membership alone never grants project access. |
| `project.member.remove` | `DELETE /api/v1/projects/{slug}/members/{email}` | `proc://lockerless/projects/members/remove` | `lockerless_project_member_remove` | person | Take someone off a project; their entries keep their owner and the next lease they attempt is refused. The last project owner cannot be removed. |
| `approval.request` | `POST /api/v1/approvals` | `proc://lockerless/approvals/request` | `lockerless_approval_request` | person | Ask the owner of a sensitive entry for one lease; name the owner address or the project that shares it. Asking twice returns the same pending request. |
| `approval.decide` | `POST /api/v1/approvals/{id}/decide` | `proc://lockerless/approvals/decide` | `lockerless_approval_decide` | person | The entry owner approves (one lease inside a short window, 15 minutes by default) or denies a request. |
| `approval.list` | `GET /api/v1/approvals` | `proc://lockerless/approvals/list` | `lockerless_approval_list` | person | The owner inbox (incoming) and the requester outbox (outgoing), by username, entry, field and status. |
| `token.create` | `POST /api/v1/tokens` | `proc://lockerless/tokens/create` | `lockerless_token_create` | person | Issue lease authority (default) or catalog.read for the selected named servers. |
| `token.catalog-scope` | `PUT /api/v1/tokens/{id}/entries` | `proc://lockerless/tokens/catalog-scope` | `lockerless_token_catalog_scope` | person | Replace the named servers visible through an active catalog grant. |
| `token.list` | `GET /api/v1/tokens` | `proc://lockerless/tokens/list` | `lockerless_token_list` | person | List service tokens (prefix and scope only). |
| `token.rotate` | `POST /api/v1/tokens/{id}/rotate` | `proc://lockerless/tokens/rotate` | `lockerless_token_rotate` | person | Rotate a service token in place: a new secret, the same label, scope and window. |
| `token.rotate.batch` | `POST /api/v1/tokens/rotate` | `proc://lockerless/tokens/rotate-older` | `lockerless_token_rotate_batch` | person | Rotate every live service token older than N days in one pass and return the new secrets once, so a scheduled job needs no id enumeration. |
| `auth.device.start` | `POST /api/v1/auth/device` | `proc://lockerless/auth/device/start` | `lockerless_auth_device_start` | anonymous | Start a CLI service-token request. The signed-in owner selects entries and lifetime when approving the user code. |
| `auth.device.approve` | `POST /api/v1/auth/device/{user_code}/approve` | `proc://lockerless/auth/device/approve` | `lockerless_auth_device_approve` | person | Authorize this CLI service token for specified owned entry names (comma-separated) and a lifetime of 1–365 days. |
| `auth.device.token` | `POST /api/v1/auth/device/token` | `proc://lockerless/auth/device/token` | `lockerless_auth_device_token` | anonymous | Poll once: mint the service token for an approved code; pending, expired and consumed are refusals. |
| `token.revoke` | `DELETE /api/v1/tokens/{id}` | `proc://lockerless/tokens/revoke` | `lockerless_token_revoke` | person | Revoke a service token. |
| `audit.list` | `GET /api/v1/audit` | `proc://lockerless/audit/list` | `lockerless_audit_list` | person | Secret-free audit trail of reveals, leases, shares and grants. |
<!-- operations:end -->

<!-- contract-note:start -->
Contract version 0.18.0, 36 operations.
<!-- contract-note:end -->

DSL and Polish/English sentences reach the same operations through `POST /api/v1/run`
(`secret.list`, `pokaż hasła`, `wypożycz klucz openrouter dla https://openrouter.ai`).
