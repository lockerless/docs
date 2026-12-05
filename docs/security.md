# Security model

- **Origin binding** — a secret is stored for one canonical `https://` origin (no path, no credentials,
  port kept only when not 443). A lease is refused for any other origin (`VAULT_ORIGIN_MISMATCH`).
- **Lease TTL** — 15–300 s (default 60). The lease response is `credential-lease.v1`, so the existing
  JS and Python clients talk to this host unchanged (`POST /internal/vault/{name}/lease`).
- **Service tokens** — prefix `lk_svc_`, scoped to named entries, 1–365 days (default 90), may list and
  lease only, never reveal.
- **Shares** — single use by default, max 10 views, max TTL 604800 s; `mode=e2e` keeps the key in the
  browser fragment so the server only stores ciphertext.
- **Grants** — another person may lease one field (never reveal) until the grant expires or is revoked.
- **At rest** — `wellmanifest.secrets/envelope/v1` (AES-256-GCM, AAD = owner + entry), SQLite and the
  0600 key file outside the document root; a stored value does not appear in logs, the database file
  or the WAL.
- **Audit** — every reveal, lease, share, grant and token change is recorded without the secret value.
