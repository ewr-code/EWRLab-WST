#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────────────────────
# ewrlab-run.sh — Full smoke run: WP-CLI server checks + local Playwright tests
#
# Phase 1: SSH into the remote server and run WP-CLI health checks.
#          Results are saved to ewrlab_ssh_results.json so conftest.py can
#          embed them in the branded HTML report.
# Phase 2: Run Playwright browser tests locally via pytest.
#
# Usage:
#   chmod +x ewrlab-run.sh && ./ewrlab-run.sh
#
# Part of:  https://github.com/AeolusUX/EWR-Lab-WooCommerce-Smoke-Test
# Author:   EWR Lab (https://ewrlab.com)
# Licence:  MIT
# ─────────────────────────────────────────────────────────────────────────────
set -euo pipefail

# ── Load .env ────────────────────────────────────────────────────────────────
if [[ -f .env ]]; then
    set -a; source .env; set +a
else
    echo "EWRLAB ERROR: .env file not found. Copy .env.example → .env and fill in your values."
    exit 1
fi

# ── Validate required vars ───────────────────────────────────────────────────
for var in EWRLAB_SSH_HOST EWRLAB_SSH_PORT EWRLAB_SSH_KEY EWRLAB_REMOTE_WP_PATH; do
    if [[ -z "${!var:-}" ]]; then
        echo "EWRLAB ERROR: ${var} is not set in .env"
        exit 1
    fi
done

# ── Timestamps & report name ────────────────────────────────────────────────
EWRLAB_SITE_SLUG="${EWRLAB_SITE_SLUG:-ewrlab}"
EWRLAB_TS="$(date +%Y%m%d-%H%M%S)"
EWRLAB_REPORT="${EWRLAB_SITE_SLUG}-${EWRLAB_TS}.html"
EWRLAB_SSH_JSON="ewrlab_ssh_results.json"

# ── Activate venv if present ─────────────────────────────────────────────────
EWRLAB_VENV_DIR=".venv"
if [[ -d "${EWRLAB_VENV_DIR}" ]]; then
    source "${EWRLAB_VENV_DIR}/bin/activate"
fi

SSH_CMD="ssh -i ${EWRLAB_SSH_KEY} -p ${EWRLAB_SSH_PORT} -o StrictHostKeyChecking=no ${EWRLAB_SSH_HOST}"
WP="cd ${EWRLAB_REMOTE_WP_PATH} && wp"

# ══════════════════════════════════════════════════════════════════════════════
# Phase 1: Remote WP-CLI health checks
# ══════════════════════════════════════════════════════════════════════════════
echo ""
echo "=== EWRLAB 1/2 · Remote WP-CLI health checks (via SSH) ==="
echo ""

# Start JSON
echo '{' > "${EWRLAB_SSH_JSON}"
echo '  "timestamp": "'"${EWRLAB_TS}"'",' >> "${EWRLAB_SSH_JSON}"

# ── 1. Core checksum verification ────────────────────────────────────────────
echo "  [1/5] Core checksum verification..."
CHECKSUMS_OUT=$( ${SSH_CMD} "${WP} core verify-checksums 2>&1" ) && CHECKSUMS_OK=true || CHECKSUMS_OK=false
echo "  \"core_checksums\": { \"pass\": ${CHECKSUMS_OK}, \"output\": $(echo "${CHECKSUMS_OUT}" | python3 -c 'import sys,json; print(json.dumps(sys.stdin.read().strip()))') }," >> "${EWRLAB_SSH_JSON}"
if ${CHECKSUMS_OK}; then echo "        ✅ Core checksums OK"; else echo "        ⚠️  Checksum mismatch"; fi

# ── 2. Database check ────────────────────────────────────────────────────────
echo "  [2/5] Database check..."
DB_OUT=$( ${SSH_CMD} "${WP} db check 2>&1" ) && DB_OK=true || DB_OK=false
echo "  \"db_check\": { \"pass\": ${DB_OK}, \"output\": $(echo "${DB_OUT}" | python3 -c 'import sys,json; print(json.dumps(sys.stdin.read().strip()))') }," >> "${EWRLAB_SSH_JSON}"
if ${DB_OK}; then echo "        ✅ Database OK"; else echo "        ⚠️  Database issue"; fi

# ── 3. Active plugins list ───────────────────────────────────────────────────
echo "  [3/5] Active plugins..."
PLUGINS_OUT=$( ${SSH_CMD} "${WP} plugin list --status=active --format=csv --fields=name,version 2>&1" ) || true
echo "  \"active_plugins\": $(echo "${PLUGINS_OUT}" | python3 -c 'import sys,json,csv; reader=csv.DictReader(sys.stdin); print(json.dumps([r for r in reader]))')," >> "${EWRLAB_SSH_JSON}"
PLUGIN_COUNT=$(echo "${PLUGINS_OUT}" | tail -n +2 | wc -l | tr -d ' ')
echo "        ✅ ${PLUGIN_COUNT} active plugin(s)"

# ── 4. Plugin updates available ──────────────────────────────────────────────
echo "  [4/5] Plugin updates..."
UPDATES_OUT=$( ${SSH_CMD} "${WP} plugin list --update=available --format=csv --fields=name,version,update_version 2>&1" ) || true
UPDATES_DATA=$(echo "${UPDATES_OUT}" | python3 -c 'import sys,json,csv; reader=csv.DictReader(sys.stdin); print(json.dumps([r for r in reader]))' 2>/dev/null || echo '[]')
echo "  \"plugin_updates\": ${UPDATES_DATA}," >> "${EWRLAB_SSH_JSON}"
UPDATE_COUNT=$(echo "${UPDATES_DATA}" | python3 -c 'import sys,json; print(len(json.load(sys.stdin)))' 2>/dev/null || echo 0)
if [[ "${UPDATE_COUNT}" -gt 0 ]]; then echo "        ⚠️  ${UPDATE_COUNT} update(s) available"; else echo "        ✅ All plugins up to date"; fi

# ── 5. WP & WC versions ─────────────────────────────────────────────────────
echo "  [5/5] WordPress & WooCommerce versions..."
WP_VER=$( ${SSH_CMD} "${WP} core version 2>&1" ) || WP_VER="unknown"
WC_VER=$( ${SSH_CMD} "${WP} plugin get woocommerce --field=version 2>&1" ) || WC_VER="unknown"
PHP_VER=$( ${SSH_CMD} "php -r 'echo PHP_VERSION;' 2>&1" ) || PHP_VER="unknown"
echo "  \"wp_version\": \"${WP_VER}\"," >> "${EWRLAB_SSH_JSON}"
echo "  \"wc_version\": \"${WC_VER}\"," >> "${EWRLAB_SSH_JSON}"
echo "  \"php_version\": \"${PHP_VER}\"" >> "${EWRLAB_SSH_JSON}"
echo "        ✅ WP ${WP_VER} | WC ${WC_VER} | PHP ${PHP_VER}"

# Close JSON
echo '}' >> "${EWRLAB_SSH_JSON}"

echo ""
echo "  SSH results saved → ${EWRLAB_SSH_JSON}"

# ══════════════════════════════════════════════════════════════════════════════
# Phase 2: Local Playwright browser tests
# ══════════════════════════════════════════════════════════════════════════════
echo ""
echo "=== EWRLAB 2/2 · Browser smoke tests (local Playwright) ==="
echo ""

pytest ewrlab_test_smoke.py -v --tb=short \
    --html="${EWRLAB_REPORT}" --self-contained-html

echo ""
echo "╔══════════════════════════════════════════════════════════════╗"
echo "║  EWRLAB COMPLETE                                           ║"
echo "║  Report : ${EWRLAB_REPORT}                                 ║"
echo "╚══════════════════════════════════════════════════════════════╝"
