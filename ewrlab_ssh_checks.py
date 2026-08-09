"""
ewrlab_ssh_checks.py — Cross-platform SSH/WP-CLI health check runner.

Called by ewrlab-run.bat on Windows (the .sh script handles SSH natively).
Saves results to ewrlab_ssh_results.json for the HTML report.

Part of:  https://github.com/AeolusUX/EWR-Lab-WooCommerce-Smoke-Test
Author:   EWR Lab (https://ewrlab.com)
Licence:  MIT
"""

import json
import os
import subprocess
import sys
from datetime import datetime


def _ssh_cmd():
    """Build the base SSH command list from environment variables."""
    return [
        "ssh",
        "-i", os.environ["EWRLAB_SSH_KEY"],
        "-p", os.environ["EWRLAB_SSH_PORT"],
        "-o", "StrictHostKeyChecking=no",
        os.environ["EWRLAB_SSH_HOST"],
    ]


def _run(remote_cmd):
    """Execute a remote command via SSH; return (success, output)."""
    try:
        r = subprocess.run(
            _ssh_cmd() + [remote_cmd],
            capture_output=True, text=True, timeout=30,
        )
        return r.returncode == 0, (r.stdout + r.stderr).strip()
    except Exception as e:
        return False, str(e)


def ewrlab_run_ssh_checks():
    wp = f"cd {os.environ['EWRLAB_REMOTE_WP_PATH']} && wp"
    results = {"timestamp": datetime.now().strftime("%Y%m%d-%H%M%S")}

    # 1. Core checksums
    print("  [1/5] Core checksum verification...")
    ok, out = _run(f"{wp} core verify-checksums")
    results["core_checksums"] = {"pass": ok, "output": out}
    print(f"        {'✅' if ok else '⚠️ '} Core checksums {'OK' if ok else 'MISMATCH'}")

    # 2. DB check
    print("  [2/5] Database check...")
    ok, out = _run(f"{wp} db check")
    results["db_check"] = {"pass": ok, "output": out}
    print(f"        {'✅' if ok else '⚠️ '} Database {'OK' if ok else 'issue detected'}")

    # 3. Active plugins
    print("  [3/5] Active plugins...")
    ok, out = _run(f"{wp} plugin list --status=active --format=json --fields=name,version")
    try:
        plugins = json.loads(out) if ok else []
    except json.JSONDecodeError:
        plugins = []
    results["active_plugins"] = plugins
    print(f"        ✅ {len(plugins)} active plugin(s)")

    # 4. Plugin updates
    print("  [4/5] Plugin updates...")
    ok, out = _run(f"{wp} plugin list --update=available --format=json --fields=name,version,update_version")
    try:
        updates = json.loads(out) if ok else []
    except json.JSONDecodeError:
        updates = []
    results["plugin_updates"] = updates
    cnt = len(updates)
    print(f"        {'⚠️  ' + str(cnt) + ' update(s) available' if cnt else '✅ All plugins up to date'}")

    # 5. Versions
    print("  [5/5] WordPress & WooCommerce versions...")
    _, wp_ver = _run(f"{wp} core version")
    _, wc_ver = _run(f"{wp} plugin get woocommerce --field=version")
    _, php_ver = _run("php -r 'echo PHP_VERSION;'")
    results["wp_version"] = wp_ver or "unknown"
    results["wc_version"] = wc_ver or "unknown"
    results["php_version"] = php_ver or "unknown"
    print(f"        ✅ WP {results['wp_version']} | WC {results['wc_version']} | PHP {results['php_version']}")

    with open("ewrlab_ssh_results.json", "w") as f:
        json.dump(results, f, indent=2)

    print(f"\n  SSH results saved → ewrlab_ssh_results.json")


if __name__ == "__main__":
    ewrlab_run_ssh_checks()
