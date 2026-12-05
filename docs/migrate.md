# Migrate from tellmesh-passwords

`tellmesh-passwords` (and any other personal vault) can hand its entries to Lockerless. Nothing is copied by
hand: the old vault writes its own **handoff envelope**, one script converts it, and Lockerless imports it as
ordinary entries with origin binding.

## The handoff format

`tellmesh-passwords handoff <entry_id> --origin https://host --path out.json` writes an AES-256-GCM envelope
and prints a one-time key:

```json
{"version":1,"algorithm":"aes-256-gcm","iv":"…","tag":"…","ciphertext":"…"}
```

Decrypted, the payload is:

```json
{"schema":"tellmesh.password-handoff/v1","kind":"personal-password",
 "destination":"<uuid>","id":"<uuid>","origin":"https://openrouter.ai",
 "login":"me@example.com","password":"…"}
```

Key derivation is `sha256(one-time key)`, no AAD — so any implementation can verify it.

## Convert and import

```bash
# 1. export one envelope per entry from the old vault
tellmesh-passwords handoff <entry_id> --origin https://openrouter.ai --path /tmp/handoff.json
#    → prints the one-time key

# 2. convert to the record shape `lockerless import` accepts
python3 scripts/tellmesh-to-lockerless.py /tmp/handoff.json --key '<one-time key>' --ndjson > /tmp/records.ndjson

# 3. plan, then import
lockerless import --file /tmp/records.ndjson --dry-run
lockerless import --file /tmp/records.ndjson --note 'from tellmesh-passwords'
```

The converter is in [`scripts/tellmesh-to-lockerless.py`](https://github.com/lockerless/docs/blob/main/scripts/tellmesh-to-lockerless.py).
For many entries, loop over the handoff command and append to the same file — `import` accepts NDJSON.

## What the import does, and what it does not

| Field of the old entry | Where it lands |
| --- | --- |
| `origin` (`https://host`, no path) | the entry's origin — a lease is refused for any other host |
| `login` | field `username` (omitted when empty) |
| `password` | field `password` |
| `id`, `destination` | not stored: they belong to the old vault |

An entry whose name already exists is **skipped** unless you pass `--overwrite`; a record without a host or
without a field is refused with a reason on stderr.

## Verify, then retire the old vault

```bash
lockerless list                      # the imported names
lockerless get --name openrouter.ai  # username + password, as expected
lockerless lease --name openrouter.ai --origin https://openrouter.ai --field password --purpose "migration check"
```

Only after that: rotate what matters (`lockerless token --label …`, `lockerless rotate-token --id …`), give the
new entries a lifetime (`--ttl-days`), and archive the old vault. Do not delete the old data until `get` and
`lease` agree for every imported name.

!!! note "Other sources use the same door"
    Browser password stores (`twinerd-browser-vault`), development-credential scanners and KeePass exports all
    end in the same record shape, so `lockerless import` is the single migration path — see
    [CLI → Import existing credentials](cli.md#import-existing-credentials).
