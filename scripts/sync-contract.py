#!/usr/bin/env python3
"""Keep these pages in sync with the pinned contract.

    python3 scripts/sync-contract.py                       # fetch main from GitHub
    python3 scripts/sync-contract.py --contract app/contract/lockerless.api.json
    python3 scripts/sync-contract.py --check               # exit 1 when the pages are stale

It rewrites two marked regions and nothing else: the operation table in docs/operations.md and the
contract line in docs/index.md. Everything else in the documentation is written by hand.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys
import urllib.request

DEFAULT_CONTRACT = "contract/lockerless.api.json"
OPERATION_BLOCK = re.compile(r"<!-- operations:start -->.*?<!-- operations:end -->", re.S)
CONTRACT_NOTE = re.compile(r"<!-- contract-note:start -->.*?<!-- contract-note:end -->", re.S)
CONTRACT_LINE = re.compile(r"<!-- contract-line:start -->.*?<!-- contract-line:end -->", re.S)
LLMS_OPERATIONS = re.compile(r"<!-- llms-operations:start -->.*?<!-- llms-operations:end -->", re.S)
LLMS_VERSION = re.compile(r"<!-- llms-version:start -->.*?<!-- llms-version:end -->", re.S)


def load_contract(source: str) -> dict:
    if source.startswith(("http://", "https://")):
        with urllib.request.urlopen(source, timeout=30) as response:  # noqa: S310 - pinned URL
            return json.loads(response.read().decode("utf-8"))
    path = pathlib.Path(source)
    if not path.is_file():
        raise SystemExit(
            f"contract not found: {source}\n"
            "vendor it first: python3 scripts/sync-contract.py --contract <path or url> --vendor"
        )
    return json.loads(path.read_text(encoding="utf-8"))


def operation_block(contract: dict) -> str:
    rows = [
        "<!-- operations:start -->",
        "| Operation | REST | URI Bus | MCP | Principal | Summary |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for operation in contract["operations"]:
        rows.append(
            f"| `{operation['id']}` | `{operation['method']} {operation['path']}` "
            f"| `{operation.get('uri', '')}` | `{operation.get('mcp', '')}` "
            f"| {', '.join(operation.get('principals', []))} | {operation.get('summary', '')} |"
        )
    rows.append("<!-- operations:end -->")
    return "\n".join(rows)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--contract", default=DEFAULT_CONTRACT,
                        help="path or URL of app/contract/lockerless.api.json")
    parser.add_argument("--root", default=".", help="repository root (default: current directory)")
    parser.add_argument("--check", action="store_true",
                        help="write nothing; exit 1 when the pages do not match the contract")
    parser.add_argument("--vendor", action="store_true",
                        help="also copy the loaded contract into contract/lockerless.api.json")
    args = parser.parse_args()

    contract = load_contract(args.contract)
    root = pathlib.Path(args.root)
    if args.vendor:
        vendor_path = root / "contract" / "lockerless.api.json"
        vendor_path.parent.mkdir(parents=True, exist_ok=True)
        vendor_path.write_text(json.dumps(contract, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"vendored {vendor_path}")
    table = operation_block(contract)
    note = (
        "<!-- contract-note:start -->\n"
        f"Contract version {contract['version']}, {len(contract['operations'])} operations.\n"
        "<!-- contract-note:end -->"
    )
    line = (
        "<!-- contract-line:start -->\n"
        f"**Contract {contract['version']} — {len(contract['operations'])} operations.**\n"
        "<!-- contract-line:end -->"
    )

    changed, stale = [], []
    pages = sorted((root / "docs").rglob("*.md"))
    llms = root / "docs" / "llms.txt"
    if llms.is_file():
        pages.append(llms)  # plain text, but it quotes the operation count and the version
    for page in pages:
        text = page.read_text(encoding="utf-8")
        updated = OPERATION_BLOCK.sub(lambda _: table, text)
        updated = CONTRACT_NOTE.sub(lambda _: note, updated)
        updated = CONTRACT_LINE.sub(lambda _: line, updated)
        count = str(len(contract["operations"]))
        updated = LLMS_OPERATIONS.sub(lambda _: f"<!-- llms-operations:start -->{count}<!-- llms-operations:end -->", updated)
        updated = LLMS_VERSION.sub(lambda _: f"<!-- llms-version:start -->{contract['version']}<!-- llms-version:end -->", updated)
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
        print(f"{len(stale)} stale page(s)" if stale else "docs match the contract")
        return 1 if stale else 0

    for page in changed:
        print(f"updated {page}")
    print(f"contract {contract['version']}, {len(contract['operations'])} operations, {len(changed)} page(s) changed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
