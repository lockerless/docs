# LOCKERLESSDOCS-SITE-MISSING: Built MkDocs site directory or index.html is missing

## Error DSL

```log-error-dsl
{"category":"DEPENDENCY","causes":["mkdocs build --strict --site-dir site was not executed prior to deploy/deploy-docs.sh.","SITE_DIR points to an empty or incomplete directory missing index.html."],"code":"LOCKERLESSDOCS-SITE-MISSING","doNot":["Do not rsync an incomplete build directory or disable mkdocs --strict."],"meaning":"deploy/deploy-docs.sh rejected deployment because site/ or site/index.html is absent.","owner":"service:lockerless-docs","relatedEventTypes":["validation_failed","error_raised"],"remediation":["Build the static site with mkdocs build --strict --site-dir site (or make build) and confirm site/index.html exists and is non-empty."],"schema":"wellmanifest.logs/error/v1","severity":"ERROR","title":"Built MkDocs site directory or index.html is missing","verification":["Confirm test -s site/index.html passes and re-run ./deploy/deploy-docs.sh dry-run."],"version":1}
```

## Situation

`DEPLOY_DOCS_SITE_MISSING` or `DEPLOY_DOCS_SITE_INCOMPLETE` emitted by [`deploy/deploy-docs.sh`](../../deploy/deploy-docs.sh).

## Meaning

The strict MkDocs site output is missing or incomplete.

## Safe resolution

Run `mkdocs build --strict --site-dir site` and retry dry-run verification.

## Verification

- Confirm `test -s site/index.html` passes and re-run `./deploy/deploy-docs.sh` dry-run.

## Do not

- Do not rsync an incomplete build directory or disable `mkdocs --strict`.

## Related events

`validation_failed`, `error_raised`
