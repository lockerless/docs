# docs.lockerless.com

Documentation for **Lockerless** — a vault that stores passwords and API keys and hands out
short-lived, origin-bound leases instead of long-lived secrets.

- [Operations](docs/operations.md) — the 14 operations of contract `0.1.0`
- [Interfaces](docs/interfaces.md) — REST, CLI, MCP, A2A and the `proc://` URI Bus
- [Security model](docs/security.md) — origin binding, lease TTL, tokens, shares, audit

Quick start is below; the canonical contract is `app/contract/lockerless.api.json`.

## Quick start (verified end to end)

```bash
php app/bin/vendor.php                        # pinned dependencies, sha256-verified
docker compose -f app/compose.yml up -d       # http://localhost:8080
php app/tests/smoke.php http://localhost:8080 # 49 checks
```

```bash
C="php packages/cli/lockerless"
$C put   --name openrouter --origin https://openrouter.ai --field api_key --value sk-…
$C token --label coding-agent --entries openrouter --days 30      # -> lk_svc_… (shown once)
$C lease --token lk_svc_… --name openrouter --origin https://openrouter.ai --field api_key --purpose "agent chat"
$C get   --token lk_svc_… --name openrouter --field api_key        # -> 403: a service token may only lease
```

Observed behaviour: the lease returns `secret`, `expires_in_seconds` (15–300) and `lease_id`; the
service token can list and lease its entries but never reveal them.
