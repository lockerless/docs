# docs.lockerless.com

Static documentation for **Lockerless**, generated from the pinned contract
(`app/contract/lockerless.api.json`, version `0.5.0`, 18 operations).

```
index.html              start + quick start
docs/operations.html    every operation: REST, proc://, MCP, principal
docs/cli.html           every CLI command (login --device, exec, import, rotate-token …)
docs/auth.html          device flow, service tokens, rotation, entry expiry, delegation
docs/security.html      lease bounds, origin binding, quotas, what is never logged
docs/interfaces.html    REST, console, A2A, MCP, URI Bus
assets/style.css        one stylesheet, no JavaScript, no build step
```

## Publishing

```bash
python3 scripts/sync-contract.py              # pull main's contract and rewrite the pages
python3 scripts/sync-contract.py --check      # exit 1 when the site is stale (use it in CI)
DOCS_OWNER=lockerless.com_j22g8dss0l \
DOCS_ROOT=/var/www/vhosts/lockerless.com/docs.lockerless.com \
DOCS_DOMAIN=docs.lockerless.com ./scripts/publish.sh
```

`publish.sh` refuses to deploy a stale site (it runs `--check` first), then rsyncs, restores the vhost
owner (`rsync -a` keeps the local uid) and prints the live status code. `--skip-contract-check` exists
for the case where the contract is intentionally ahead of the site.

> This vhost has a **non-standard DocumentRoot**: the domain directory itself, not `httpdocs`.
> That is why the site lives in `/var/www/vhosts/lockerless.com/docs.lockerless.com/`.

## Serving it

`docs.lockerless.com` resolves to the Plesk host (`217.160.250.222`) and its certificate is installed, but
the document root answers **403** because it has no index file. Copy this site there:

```bash
git clone https://github.com/lockerless/docs.git
rsync -a --delete docs/ /var/www/vhosts/lockerless.com/docs.lockerless.com/httpdocs/
```

If you would rather serve it from GitHub Pages, point `docs` at `lockerless.github.io` in DNS and set the
custom domain in Pages — but one hostname, one owner: never both at once.
