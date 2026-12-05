#!/usr/bin/env python3
"""Sync docs.lockerless.com with the pinned contract.

    python3 scripts/sync-contract.py                       # fetch main from GitHub
    python3 scripts/sync-contract.py --contract app/contract/lockerless.api.json
    python3 scripts/sync-contract.py --check               # exit 1 when the site is stale

It rewrites two things in every page and nothing else: the operation table on
docs/operations.html and the "contract <version> · N operations" line in the header.
A contract change therefore no longer needs a manual documentation pass.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys
import urllib.request

DEFAULT_CONTRACT = (
    "https://raw.githubusercontent.com/lockerless/lockerless-com/main/app/contract/lockerless.api.json"
)
OPERATION_TABLE = re.compile(r"<table><tr><th>Operation</th>.*?</table>", re.S)
VERSION_LINE = re.compile(r"contract <strong>[^<]+</strong> · \d+ operations")


def load_contract(source: str) -> dict:
    if source.startswith(("http://", "https://")):
        with urllib.request.urlopen(source, timeout=30) as response:  # noqa: S310 - pinned URL
            return json.loads(response.read().decode("utf-8"))
    return json.loads(pathlib.Path(source).read_text(encoding="utf-8"))


def operation_table(contract: dict) -> str:
    rows = "".join(
        f'<tr><td><code>{op["id"]}</code></td>'
        f'<td><code>{op["method"]} {op["path"]}</code></td>'
        f'<td><code>{op.get("uri", "")}</code></td>'
        f'<td><code>{op.get("mcp", "")}</code></td>'
        f'<td>{", ".join(op.get("principals", []))}</td>'
        f'<td class="muted">{op.get("summary", "")}</td></tr>'
        for op in contract["operations"]
    )
    return (
        "<table><tr><th>Operation</th><th>REST</th><th>URI Bus</th><th>MCP</th>"
        "<th>Principal</th><th>Summary</th></tr>" + rows + "</table>"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--contract", default=DEFAULT_CONTRACT,
                        help="path or URL of app/contract/lockerless.api.json")
    parser.add_argument("--root", default=".", help="site root (default: current directory)")
    parser.add_argument("--check", action="store_true",
                        help="write nothing; exit 1 if the site does not match the contract")
    args = parser.parse_args()

    contract = load_contract(args.contract)
    table = operation_table(contract)
    line = f'contract <strong>{contract["version"]}</strong> · {len(contract["operations"])} operations'
    root = pathlib.Path(args.root)

    changed, stale = [], []
    for page in sorted(root.rglob("*.html")):
        text = page.read_text(encoding="utf-8")
        updated = OPERATION_TABLE.sub(lambda _: table, text)
        updated = VERSION_LINE.sub(line, updated)
        if updated == text:
            continue
        if args.check:
            stale.append(page)
        else:
            page.write_text(updated, encoding="utf-8")
            changed.append(page)

    if args.check:
        for page in stale:
            print(f"stale: {page}")
        print(f"{len(stale)} stale page(s); run scripts/sync-contract.py" if stale else "docs match the contract")
        return 1 if stale else 0

    for page in changed:
        print(f"updated {page}")
    print(f"contract {contract['version']}, {len(contract['operations'])} operations, {len(changed)} page(s) changed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
