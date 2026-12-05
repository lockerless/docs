#!/usr/bin/env python3
"""Lease-around-call: a secret exists only for the duration of one outbound call.

This is the reference implementation for services (tellmesh `uricore`/`urirouter`, any Python worker).
It is dependency-free on purpose: `urllib` for HTTP, no SDK to install, so a service can adopt it in one
file. The vault is asked for a lease (15-300 s, bound to one origin), the value is injected into a header
or a body, the call happens, and the value is dropped — never logged, never cached beyond the lease.

    from lockerless_lease import Client, lease, leased_call

    client = Client("https://api.lockerless.com", token=os.environ["LK_TOKEN"])
    answer = leased_call(client, "openrouter", "https://openrouter.ai", "api_key",
                         "https://openrouter.ai/api/v1/models",
                         header="Authorization", template="Bearer {secret}")
"""
from __future__ import annotations

import json
import urllib.error
import urllib.request
from contextlib import contextmanager
from typing import Iterator


class VaultError(RuntimeError):
    """Raised when the vault refuses a lease or an operation."""


class Client:
    """Minimal contract client: it only speaks the operations the vault documents."""

    def __init__(self, base_url: str, token: str = "", timeout: float = 20.0) -> None:
        self.base_url = base_url.rstrip("/")
        self.token = token
        self.timeout = timeout

    def call(self, operation: str, args: dict | None = None, path: str | None = None,
             method: str = "POST") -> dict:
        args = dict(args or {})
        target = path
        if target is None:
            target = f"/api/v1/run"
            args = {"command": operation}
            method = "POST"
        payload = None if method == "GET" else json.dumps(args).encode()
        request = urllib.request.Request(self.base_url + target, data=payload, method=method)
        request.add_header("Accept", "application/json")
        if payload is not None:
            request.add_header("Content-Type", "application/json")
            # The vault refuses a cookie/dev-session write without the CSRF marker; bearer clients still
            # send it, which is exactly what the PHP CLI does.
            request.add_header("X-Requested-With", "lockerless")
        if self.token:
            request.add_header("Authorization", f"Bearer {self.token}")
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                return json.loads(response.read() or b"{}")
        except urllib.error.HTTPError as failure:  # the vault answers typed refusals
            body = failure.read() or b"{}"
            try:
                detail = json.loads(body)
            except ValueError:
                detail = {"error": f"http_{failure.code}"}
            raise VaultError(f"{detail.get('error', 'http')}: {detail.get('message', '')}") from None

    def lease(self, entry: str, origin: str, field: str, ttl: int = 60, purpose: str = "service call") -> dict:
        return self.call("lease.issue", {"name": entry, "origin": origin, "field": field,
                                         "purpose": purpose, "ttl": ttl},
                         path=f"/api/v1/secrets/{entry}/lease")


@contextmanager
def lease(client: Client, entry: str, origin: str, field: str, ttl: int = 60,
          purpose: str = "service call") -> Iterator[str]:
    """Yield the leased value; scope it to the `with` block and nothing else."""
    answer = client.lease(entry, origin, field, ttl, purpose)
    secret = str(answer.get("secret") or "")
    if not secret:
        raise VaultError(f"the vault returned no secret for {entry}")
    try:
        yield secret
    finally:
        # Nothing to revoke: the lease expires on its own. Dropping the reference is the whole cleanup.
        secret = ""


def leased_call(client: Client, entry: str, origin: str, field: str, url: str,
                header: str = "Authorization", template: str = "Bearer {secret}",
                ttl: int = 30, method: str = "GET", body: bytes | None = None,
                extra_headers: dict | None = None, timeout: float = 20.0) -> tuple[int, bytes]:
    """Call `url` once with a leased secret in `header`; return (status, body)."""
    with lease(client, entry, origin, field, ttl=ttl, purpose=f"call {url}") as secret:
        request = urllib.request.Request(url, data=body, method=method)
        request.add_header(header, template.format(secret=secret))
        for name, value in (extra_headers or {}).items():
            request.add_header(name, value)
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return response.status, response.read()
        except urllib.error.HTTPError as failure:
            return failure.code, failure.read()
