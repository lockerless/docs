# LOCKERLESSDOCS-CONTRACT-DRIFT: Generated documentation drifts from pinned contract

## Error DSL

```log-error-dsl
{"category":"CONTRACT","causes":["Contract JSON under contract/lockerless.api.json was updated without regenerating marked sections in docs/*.md.","Hand-edited operation tables or contract version headers no longer match contract/lockerless.api.json."],"code":"LOCKERLESSDOCS-CONTRACT-DRIFT","doNot":["Do not bypass sync-contract.py --check in CI or deploy workflows."],"meaning":"scripts/sync-contract.py --check detected drift between docs/ pages and the pinned API contract.","owner":"service:lockerless-docs","relatedEventTypes":["validation_failed","error_raised"],"remediation":["Run python3 scripts/sync-contract.py --contract ../lockerless-com/app/contract/lockerless.api.json --vendor (or python3 scripts/sync-contract.py) inside an integration ticket and verify with python3 scripts/sync-contract.py --check."],"schema":"wellmanifest.logs/error/v1","severity":"ERROR","title":"Generated documentation drifts from pinned contract","verification":["Confirm python3 scripts/sync-contract.py --check outputs 'docs match the contract' and mkdocs build --strict exits 0."],"version":1}
```

## Situation

`python3 scripts/sync-contract.py --check` fails in CI or pre-deploy checks ([`scripts/sync-contract.py`](../../scripts/sync-contract.py)).

## Meaning

Generated sections in `docs/` no longer match `contract/lockerless.api.json`.

## Safe resolution

1. Allocate an `integration` ticket and refresh `contract/lockerless.api.json` and generated pages with `python3 scripts/sync-contract.py`.
2. Verify `python3 scripts/sync-contract.py --check` and `mkdocs build --strict`.

## Verification

- Confirm `python3 scripts/sync-contract.py --check` outputs `docs match the contract` and `mkdocs build --strict` exits 0.

## Do not

- Do not bypass `sync-contract.py --check` in CI or deploy workflows.

## Related events

`validation_failed`, `error_raised`
