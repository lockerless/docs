# Operational Error Catalog (`lockerless/docs`)

Runbooks for errors emitted by [`scripts/sync-contract.py`](../scripts/sync-contract.py), [`deploy/deploy-docs.sh`](../deploy/deploy-docs.sh), and [`build.yml`](../.github/workflows/build.yml).
See [`catalog.v1.json`](catalog.v1.json) for the machine-readable `wellmanifest/logs` manifest.

| Code / Signal | Runbook | Meaning |
| --- | --- | --- |
| `scripts/sync-contract.py --check` non-zero exit | [`LOCKERLESSDOCS-CONTRACT-DRIFT`](runbooks/LOCKERLESSDOCS-CONTRACT-DRIFT.md) | Generated documentation pages drift from `contract/lockerless.api.json` |
| `DEPLOY_DOCS_DEPLOY_PATH_REQUIRED` | [`LOCKERLESSDOCS-DEPLOY-PATH-REQUIRED`](runbooks/LOCKERLESSDOCS-DEPLOY-PATH-REQUIRED.md) | `DEPLOY_PATH` document root is unset for Plesk deployment |
| `DEPLOY_DOCS_SITE_MISSING` / `DEPLOY_DOCS_SITE_INCOMPLETE` | [`LOCKERLESSDOCS-SITE-MISSING`](runbooks/LOCKERLESSDOCS-SITE-MISSING.md) | Built `site/` directory or `site/index.html` is missing |
| `DOCS_SSH_KEY` absent | [`LOCKERLESSDOCS-SSH-KEY-MISSING`](runbooks/LOCKERLESSDOCS-SSH-KEY-MISSING.md) | GitHub Actions deploy secret `DOCS_SSH_KEY` is not configured |
