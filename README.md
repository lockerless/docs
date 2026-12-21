# lockerless docs

Docs for [lockerless.com](https://lockerless.com) — built with **mkdocs** (`mkdocs-material`), same layout as
[personauth/docs](https://github.com/personauth/docs), deployed to the Plesk vhost of
docs.lockerless.com.

```
mkdocs.yml                 site config (material theme, nav, search)
requirements.txt           pinned generator: mkdocs-material==9.7.1
docs/index.md              overview + quick start
docs/operations.md         operation table, generated from the pinned contract
docs/cli.md                every CLI command (login --device, exec, import, rotate-token …)
docs/auth.md               device flow, service tokens, rotation, expiry, delegation
docs/security.md           lease bounds, origin binding, quotas, what is never logged
docs/interfaces.md         REST, console, A2A, MCP, URI Bus
scripts/sync-contract.py   rewrites the operation table + contract line, --check is the CI gate
deploy/deploy-docs.sh      rsync the built site to the vhost (dry run by default)
```

Vendored: `contract/lockerless.api.json` — the pinned contract is committed here, so the build and the CI
check work without reaching the (private) application repository. Refresh it with
`python3 scripts/sync-contract.py --contract ../lockerless-com/app/contract/lockerless.api.json --vendor`.

## Work

```bash
make install          # .venv + pinned generator
make sync             # pull the contract from main and update the marked regions
make serve            # http://127.0.0.1:8000
make build            # strict build into site/
```

`make build` is `mkdocs build --strict`, so a broken link or an unknown page fails the build. The GitHub
workflow runs `scripts/sync-contract.py --check` before the build: documentation cannot silently drift from
`app/contract/lockerless.api.json`.

## Deploy

The document root of this vhost is the **domain directory itself**, not `httpdocs`:
`/var/www/vhosts/lockerless.com/docs.lockerless.com`.

```bash
make build
DEPLOY_PATH=/var/www/vhosts/lockerless.com/docs.lockerless.com \
DEPLOY_OWNER=lockerless.com_j22g8dss0l \
  ./deploy/deploy-docs.sh            # dry run
DEPLOY_PATH=/var/www/vhosts/lockerless.com/docs.lockerless.com \
DEPLOY_OWNER=lockerless.com_j22g8dss0l \
  ./deploy/deploy-docs.sh --apply
```

## Documentation & Operational Errors

- [Documentation Index](docs/README.md) — `mkdocs-material` pages and API contract alignment
- [Operational Error Catalog](errors/README.md) — `wellmanifest/logs` deployment and contract runbooks
