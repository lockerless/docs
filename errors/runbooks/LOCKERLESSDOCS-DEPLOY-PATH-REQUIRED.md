# LOCKERLESSDOCS-DEPLOY-PATH-REQUIRED: DEPLOY_PATH target directory is missing

## Error DSL

```log-error-dsl
{"category":"CONFIGURATION","causes":["DEPLOY_PATH environment variable was not set when invoking deploy/deploy-docs.sh."],"code":"LOCKERLESSDOCS-DEPLOY-PATH-REQUIRED","doNot":["Do not guess or hardcode ad-hoc web roots outside the Plesk domain directory."],"meaning":"deploy/deploy-docs.sh refused to run because DEPLOY_PATH is empty.","owner":"service:lockerless-docs","relatedEventTypes":["validation_failed","error_raised"],"remediation":["Set DEPLOY_PATH=/var/www/vhosts/lockerless.com/docs.lockerless.com and run dry-run ./deploy/deploy-docs.sh before --apply."],"schema":"wellmanifest.logs/error/v1","severity":"ERROR","title":"DEPLOY_PATH target directory is missing","verification":["Run DEPLOY_PATH=/var/www/vhosts/lockerless.com/docs.lockerless.com ./deploy/deploy-docs.sh and confirm rsync dry-run exits 0."],"version":1}
```

## Situation

`DEPLOY_DOCS_DEPLOY_PATH_REQUIRED` emitted by [`deploy/deploy-docs.sh`](../../deploy/deploy-docs.sh).

## Meaning

The required Plesk document root path (`DEPLOY_PATH`) was not provided.

## Safe resolution

Set `DEPLOY_PATH=/var/www/vhosts/lockerless.com/docs.lockerless.com` and run dry-run before `--apply`.

## Verification

- Run `DEPLOY_PATH=/var/www/vhosts/lockerless.com/docs.lockerless.com ./deploy/deploy-docs.sh` and confirm rsync dry-run exits 0.

## Do not

- Do not guess or hardcode ad-hoc web roots outside the Plesk domain directory.

## Related events

`validation_failed`, `error_raised`
