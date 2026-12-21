# LOCKERLESSDOCS-SSH-KEY-MISSING: DOCS_SSH_KEY secret is not configured in GitHub Actions

## Error DSL

```log-error-dsl
{"category":"CONFIGURATION","causes":["GitHub Actions environment secret DOCS_SSH_KEY is unset or empty in environment 'docs'."],"code":"LOCKERLESSDOCS-SSH-KEY-MISSING","doNot":["Do not commit private SSH keys to the repository or bypass environment approval gates."],"meaning":"The deploy job skipped rsync upload because DOCS_SSH_KEY is not configured.","owner":"service:lockerless-docs","relatedEventTypes":["validation_failed","error_raised"],"remediation":["Configure DOCS_SSH_KEY (and optional DOCS_KNOWN_HOSTS) in the repository docs GitHub Actions environment as owner, then re-run workflow dispatch."],"schema":"wellmanifest.logs/error/v1","severity":"ERROR","title":"DOCS_SSH_KEY secret is not configured in GitHub Actions","verification":["Confirm GitHub Actions deploy job step 'Is a deploy key configured?' outputs have=yes and https://docs.lockerless.com/ returns HTTP 200."],"version":1}
```

## Situation

`DOCS_SSH_KEY is not set; add it to enable automatic deploys` in [`.github/workflows/build.yml`](../../.github/workflows/build.yml).

## Meaning

No deployment SSH private key is configured for the `docs` environment in GitHub Actions.

## Safe resolution

Have the repository owner configure `DOCS_SSH_KEY` in GitHub repository environment `docs` and re-run the deploy workflow.

## Verification

- Confirm GitHub Actions deploy job step `Is a deploy key configured?` outputs `have=yes` and `https://docs.lockerless.com/` returns HTTP 200.

## Do not

- Do not commit private SSH keys to the repository or bypass environment approval gates.

## Related events

`validation_failed`, `error_raised`
