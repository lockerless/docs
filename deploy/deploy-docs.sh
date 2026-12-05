#!/usr/bin/env bash
# Upload the built documentation to the Plesk vhost of docs.lockerless.com.
#
# Dry run by default: prints the exact rsync transfer and touches nothing.
# Requires DEPLOY_PATH (absolute document root); never stores a credential.
#
#   DEPLOY_PATH=/var/www/vhosts/lockerless.com/docs.lockerless.com ./deploy/deploy-docs.sh
#   ... ./deploy/deploy-docs.sh --apply
set -euo pipefail

SITE_DIR="${SITE_DIR:-site}"
DEPLOY_HOST="${DEPLOY_HOST:-217.160.250.222}"
DEPLOY_USER="${DEPLOY_USER:-root}"
DEPLOY_PATH="${DEPLOY_PATH:-}"
DEPLOY_PORT="${DEPLOY_PORT:-22}"
DEPLOY_OWNER="${DEPLOY_OWNER:-}"
APPLY=false

usage() {
  cat <<'EOF'
Usage: DEPLOY_PATH=<absolute document root> ./deploy/deploy-docs.sh [options]

Options:
  --apply            Perform the upload (default: dry run)
  --site PATH        Local build directory (default: site)
  --host HOST        Remote host (default: 217.160.250.222)
  --user USER        SSH user (default: root)
  --port PORT        SSH port (default: 22)
  --owner USER       Restore this vhost owner after the copy (default: unchanged)
  --help             Show this help

The document root of this vhost is the domain directory itself, not httpdocs:
  /var/www/vhosts/lockerless.com/docs.lockerless.com
EOF
}

while (($#)); do
  case "$1" in
    --apply) APPLY=true; shift ;;
    --site) SITE_DIR="${2:?}"; shift 2 ;;
    --host) DEPLOY_HOST="${2:?}"; shift 2 ;;
    --user) DEPLOY_USER="${2:?}"; shift 2 ;;
    --port) DEPLOY_PORT="${2:?}"; shift 2 ;;
    --owner) DEPLOY_OWNER="${2:?}"; shift 2 ;;
    --help|-h) usage; exit 0 ;;
    *) echo "unknown argument: $1" >&2; usage >&2; exit 2 ;;
  esac
done

fail() { printf 'DEPLOY_DOCS_%s\n' "$1" >&2; exit "${2:-1}"; }

[[ -d "$SITE_DIR" ]] || fail "SITE_MISSING (run: mkdocs build --strict --site-dir $SITE_DIR)"
[[ -f "$SITE_DIR/index.html" ]] || fail "SITE_INCOMPLETE (no index.html in $SITE_DIR)"
[[ -n "$DEPLOY_PATH" ]] || fail "DEPLOY_PATH_REQUIRED"

RSYNC=(rsync -az --delete --itemize-changes -e "ssh -p $DEPLOY_PORT"
  "$SITE_DIR/" "$DEPLOY_USER@$DEPLOY_HOST:$DEPLOY_PATH/")

if [[ "$APPLY" != true ]]; then
  echo "dry run — no changes; add --apply to upload:"
  "${RSYNC[@]}" --dry-run | tail -20
  exit 0
fi

"${RSYNC[@]}"
# rsync -a keeps the local uid, so the vhost owner is restored explicitly when asked.
if [[ -n "$DEPLOY_OWNER" ]]; then
  ssh -p "$DEPLOY_PORT" "$DEPLOY_USER@$DEPLOY_HOST" \
    "chown -R '$DEPLOY_OWNER':psacln '$DEPLOY_PATH'; find '$DEPLOY_PATH' -type d -exec chmod 755 {} +; find '$DEPLOY_PATH' -type f -exec chmod 644 {} +"
fi
curl -sS -o /dev/null -w "https://docs.lockerless.com/ -> %{http_code}\n" https://docs.lockerless.com/
