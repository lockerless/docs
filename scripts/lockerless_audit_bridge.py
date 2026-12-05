#!/usr/bin/env python3
"""Bridge the lockerless audit trail into URTLog records.

    python3 scripts/lockerless_audit_bridge.py --base https://api.lockerless.com --token lk_svc_… --limit 100
    python3 scripts/lockerless_audit_bridge.py --base http://127.0.0.1:8080 --jsonl > events.jsonl

Every audit row becomes one `UrtEventRecord`:

    urt://lockerless/<process>/<action>      # secret.put -> urt://lockerless/secrets/put
    status=succeeded · sensitivity=internal  # the vault only audits what it allowed
    actor / owner_principal                  # from the row, the principal from `detail`
    metadata                                 # entry, origin, field, lease_id, token_id, grant_id, purpose
    trace_id                                 # ticket_id -> lease_id -> deterministic fallback

`event_id` is a uuid5 over (at, action, entry, sha256(detail)), so re-running the bridge emits the same ids and
a consumer can deduplicate by id. No secret value is read, mapped or printed: the audit row does not contain one.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import urllib.error
import urllib.request
import uuid
from dataclasses import asdict
from datetime import datetime

try:
    from urtlog import OperationUri, UrtEventRecord, UrtTime
except ImportError:  # pragma: no cover - the bridge is only useful with urtlog available
    raise SystemExit("pip install urtlog")

PROCESS = {
    "secret": "secrets",
    "lease": "leases",
    "share": "shares",
    "grant": "grants",
    "token": "tokens",
    "audit": "audit",
    "auth": "auth",
}
NAMESPACE = uuid.UUID("6f3d8f3e-2b7a-5a1e-9d1c-6c1f0b8e4a10")


def fetch(base: str, token: str, limit: int, timeout: float = 20.0) -> list[dict]:
    request = urllib.request.Request(f"{base.rstrip('/')}/api/v1/audit?limit={limit}", method="GET")
    request.add_header("Accept", "application/json")
    if token:
        request.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            payload = json.loads(response.read() or b"{}")
    except urllib.error.HTTPError as failure:
        raise SystemExit(f"audit.list refused: {failure.code} {failure.reason}")
    return list(payload.get("events") or [])


def detail_of(row: dict) -> dict:
    raw = row.get("detail")
    if isinstance(raw, dict):
        return raw
    try:
        parsed = json.loads(raw or "{}")
        return parsed if isinstance(parsed, dict) else {}
    except ValueError:
        return {}


def uri_for(action: str) -> OperationUri:
    head, _, tail = action.partition(".")
    process = PROCESS.get(head, head + "s" if not head.endswith("s") else head)
    return OperationUri.parse(f"urt://lockerless/{process}/{tail or 'run'}")


def trace_of(detail: dict, event_id: str) -> str:
    for key in ("ticket_id", "lease_id", "grant_id"):
        value = str(detail.get(key) or "")
        if value:
            return value
    token = detail.get("token_id")
    return f"token:{token}" if token else f"lk-{event_id[:12]}"


def at_us(value: str) -> int:
    try:
        return int(datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp() * 1_000_000)
    except ValueError:
        return 0


def summary_of(row: dict, detail: dict) -> str:
    parts = [str(row.get("action") or "operation")]
    if row.get("entry"):
        parts.append(str(row["entry"]))
    for key in ("field", "origin", "purpose"):
        if detail.get(key):
            parts.append(f"{key}={detail[key]}")
    if detail.get("lease_id"):
        parts.append(f"lease={detail['lease_id']}")
    return " ".join(parts)


def to_record(row: dict) -> UrtEventRecord:
    detail = detail_of(row)
    action = str(row.get("action") or "")
    digest = hashlib.sha256(json.dumps(detail, sort_keys=True).encode()).hexdigest()
    event_id = str(uuid.uuid5(NAMESPACE, "|".join([
        str(row.get("at", "")), action, str(row.get("entry", "")), digest,
    ])))
    actor = str(row.get("actor") or "system")
    return UrtEventRecord(
        event_id=event_id,
        kind="log",
        source="lockerless",
        urt=UrtTime(at_us=at_us(str(row.get("at") or ""))),
        uri=uri_for(action),
        status="succeeded",
        actor=actor,
        owner_principal=str(detail.get("principal") or actor),
        causation_id=str(detail.get("lease_id") or detail.get("grant_id") or "") or None,
        summary=summary_of(row, detail),
        sensitivity="internal",
        metadata={
            "entry": row.get("entry") or None,
            "origin": detail.get("origin"),
            "field": detail.get("field"),
            "lease_id": detail.get("lease_id"),
            "token_id": detail.get("token_id"),
            "grant_id": detail.get("grant_id") or None,
            "ticket_id": detail.get("ticket_id") or None,
            "label": detail.get("label"),
            "expires_in_seconds": detail.get("expires_in_seconds"),
            "trace_id": trace_of(detail, event_id),
        },
        run_id=str(detail.get("ticket_id") or "") or None,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default="http://localhost:8080")
    parser.add_argument("--token", default="")
    parser.add_argument("--limit", type=int, default=100)
    parser.add_argument("--jsonl", action="store_true", help="one JSON object per line (default: a JSON array)")
    args = parser.parse_args()

    rows = fetch(args.base, args.token, args.limit)
    records = [asdict(to_record(row)) for row in rows]
    traces = {record["metadata"]["trace_id"] for record in records}
    duplicates = len(records) - len({record["event_id"] for record in records})
    if args.jsonl:
        for record in records:
            print(json.dumps(record, ensure_ascii=False, sort_keys=True))
    else:
        print(json.dumps(records, indent=2, ensure_ascii=False, sort_keys=True))
    print(f"{len(records)} event(s), {len(traces)} trace(s), {duplicates} duplicate id(s)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
