# Documentation `lockerless/docs`

Static MkDocs Material site for [docs.lockerless.com](https://docs.lockerless.com/), pinned to API Contract `0.17.0` ([`contract/lockerless.api.json`](../contract/lockerless.api.json)).

## Documentation Index

- [Overview](index.md) — architecture, quick start, and vault lease model
- [Operations](operations.md) — REST operation reference generated from `lockerless.api.json`
- [CLI](cli.md) — `lockerless` CLI commands (`login`, `exec`, `import`, `rotate-token`)
- [Auth](auth.md) — device flow, service tokens, rotation, expiry, delegation
- [Security](security.md) — lease bounds, origin binding, quotas, audit logging boundaries
- [Interfaces](interfaces.md) — REST, console, A2A, MCP, URI Bus
- [Services](services.md) — service token lifecycle and isolation
- [Organisations](organizations.md) — multi-tenant organisation administration
- [Projects](projects.md) — project scopes and lease policies
- [Audit](audit.md) — tamper-evident audit queries and verification
- [Migrate](migrate.md) — migrating legacy credentials to short-lived leases
- [New portal](portal.md) — provisioning and operating a portal against `lockerless.com`
- [Machine index (`llms.txt`)](llms.txt)
- [Operational Error Catalog (`errors/README.md`)](../errors/README.md)
