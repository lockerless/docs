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

## Serving it

`docs.lockerless.com` resolves to the Plesk host (`217.160.250.222`) and its certificate is installed, but
the document root answers **403** because it has no index file. Copy this site there:

```bash
git clone https://github.com/lockerless/docs.git
rsync -a --delete docs/ /var/www/vhosts/lockerless.com/docs.lockerless.com/httpdocs/
```

If you would rather serve it from GitHub Pages, point `docs` at `lockerless.github.io` in DNS and set the
custom domain in Pages — but one hostname, one owner: never both at once.
