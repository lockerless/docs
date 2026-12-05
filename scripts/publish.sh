#!/usr/bin/env bash
# Publish docs.lockerless.com.
#
#   DOCS_OWNER=lockerless.com_j22g8dss0l \
#   DOCS_ROOT=/var/www/vhosts/lockerless.com/docs.lockerless.com \
#   DOCS_DOMAIN=docs.lockerless.com \
#   ./scripts/publish.sh [--skip-contract-check]
#
# The site is generated from the pinned contract, so the deploy first proves the pages match it and
# then copies them into the vhost. DocumentRoot for this host is the domain directory itself (not
# httpdocs) — see README.
set -euo pipefail

HOST="${DOCS_HOST:-root@217.160.250.222}"
ROOT="${DOCS_ROOT:?set DOCS_ROOT, e.g. /var/www/vhosts/lockerless.com/docs.lockerless.com}"
OWNER="${DOCS_OWNER:?set DOCS_OWNER, e.g. lockerless.com_j22g8dss0l}"
DOMAIN="${DOCS_DOMAIN:?set DOCS_DOMAIN, e.g. docs.lockerless.com}"
cd "$(dirname "$0")/.."

if [[ "${1:-}" != "--skip-contract-check" ]]; then
  python3 scripts/sync-contract.py --check
fi

rsync -az --delete --exclude README.md --exclude scripts --exclude .git ./ "$HOST:$ROOT/"
# rsync -a keeps the local uid, so the vhost owner is restored explicitly.
ssh "$HOST" "chown -R $OWNER:psacln '$ROOT/index.html' '$ROOT/assets' '$ROOT/docs'
  find '$ROOT/assets' '$ROOT/docs' -type d -exec chmod 755 {} +
  find '$ROOT/assets' '$ROOT/docs' -type f -exec chmod 644 {} +
  chmod 644 '$ROOT/index.html'"

curl -sS -o /dev/null -w "https://$DOMAIN/ -> %{http_code}\n" "https://$DOMAIN/"
