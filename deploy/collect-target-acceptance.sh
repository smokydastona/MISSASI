#!/bin/bash
# Collect MISSASI target acceptance evidence on a Raspberry Pi.
#
# This script runs ON the target (not the build host). It exercises the
# installed release, service activation, upgrade, and rollback paths, and
# writes a machine-readable evidence record to the file passed as $1 (or
# stdout when omitted). Hardware evidence is still required before any
# release can be marked RELEASE_ACCEPTED; this script only records what
# was observed.
#
# Usage:
#   sudo bash deploy/collect-target-acceptance.sh [output.json]
#
# Environment:
#   MISSASI_UPGRADE_COMMIT  - full commit SHA to upgrade to (optional)
#   MISSASI_ROLLBACK_COMMIT - full commit SHA to roll back to (optional)
set -euo pipefail

if [[ $EUID -ne 0 ]]; then
    echo "Run with sudo; this script needs systemd and service control." >&2
    exit 1
fi

output="${1:-/dev/stdout}"
base=/opt/MISSASI
installed_commit=$(cat "$base/current/MISSASI_COMMIT" 2>/dev/null || echo "")
[[ $installed_commit =~ ^[0-9a-f]{40}$ ]] || {
    echo "No installed MISSASI commit found" >&2
    exit 1
}

# --- Boot and service activation evidence ---
service_before=$(systemctl is-active MISSASI-status.service 2>/dev/null || echo "inactive")
health_before=$(curl --silent --fail --max-time 5 http://127.0.0.1:8080/healthz 2>/dev/null || echo "")
service_enabled=$(systemctl is-enabled MISSASI-status.service 2>/dev/null || echo "disabled")

# --- Upgrade path (optional) ---
upgrade_commit="${MISSASI_UPGRADE_COMMIT:-}"
upgrade_result="not_attempted"
upgrade_health=""
if [[ -n $upgrade_commit ]]; then
    if bash "$base/current/deploy/install-status.sh" "$upgrade_commit" >/tmp/missasi-upgrade.log 2>&1; then
        upgrade_result="success"
        upgrade_health=$(curl --silent --fail --max-time 5 http://127.0.0.1:8080/healthz 2>/dev/null || echo "")
    else
        upgrade_result="failed"
        upgrade_health=$(curl --silent --fail --max-time 5 http://127.0.0.1:8080/healthz 2>/dev/null || echo "")
    fi
fi

# --- Rollback path (optional) ---
rollback_commit="${MISSASI_ROLLBACK_COMMIT:-}"
rollback_result="not_attempted"
rollback_health=""
if [[ -n $rollback_commit ]]; then
    if bash "$base/current/deploy/rollback-status.sh" "$rollback_commit" >/tmp/missasi-rollback.log 2>&1; then
        rollback_result="success"
        rollback_health=$(curl --silent --fail --max-time 5 http://127.0.0.1:8080/healthz 2>/dev/null || echo "")
    else
        rollback_result="failed"
        rollback_health=$(curl --silent --fail --max-time 5 http://127.0.0.1:8080/healthz 2>/dev/null || echo "")
    fi
fi

# --- Final state ---
final_commit=$(cat "$base/current/MISSASI_COMMIT" 2>/dev/null || echo "")
service_after=$(systemctl is-active MISSASI-status.service 2>/dev/null || echo "inactive")
health_after=$(curl --silent --fail --max-time 5 http://127.0.0.1:8080/healthz 2>/dev/null || echo "")

# Export for the Python evidence writer.
export INSTALLED_COMMIT="$installed_commit"
export SERVICE_ENABLED="$service_enabled"
export SERVICE_BEFORE="$service_before"
export HEALTH_BEFORE="$health_before"
export UPGRADE_COMMIT="$upgrade_commit"
export UPGRADE_RESULT="$upgrade_result"
export UPGRADE_HEALTH="$upgrade_health"
export ROLLBACK_COMMIT="$rollback_commit"
export ROLLBACK_RESULT="$rollback_result"
export ROLLBACK_HEALTH="$rollback_health"
export FINAL_COMMIT="$final_commit"
export SERVICE_AFTER="$service_after"
export HEALTH_AFTER="$health_after"

python3 - "$output" <<'PY'
import json, sys, datetime, os

output = sys.argv[1]
evidence = {
    "product": "MISSASI",
    "evidence_type": "target_acceptance",
    "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "hardware_validation": "pending",
    "boot": {
        "installed_commit": os.environ.get("INSTALLED_COMMIT", ""),
        "service_enabled": os.environ.get("SERVICE_ENABLED", ""),
        "service_active_before": os.environ.get("SERVICE_BEFORE", ""),
        "health_before": os.environ.get("HEALTH_BEFORE", ""),
    },
    "upgrade": {
        "target_commit": os.environ.get("UPGRADE_COMMIT", ""),
        "result": os.environ.get("UPGRADE_RESULT", "not_attempted"),
        "health_after": os.environ.get("UPGRADE_HEALTH", ""),
    },
    "rollback": {
        "target_commit": os.environ.get("ROLLBACK_COMMIT", ""),
        "result": os.environ.get("ROLLBACK_RESULT", "not_attempted"),
        "health_after": os.environ.get("ROLLBACK_HEALTH", ""),
    },
    "final": {
        "commit": os.environ.get("FINAL_COMMIT", ""),
        "service_active": os.environ.get("SERVICE_AFTER", ""),
        "health": os.environ.get("HEALTH_AFTER", ""),
    },
    "note": (
        "This record documents observed behavior on a physical target. "
        "It does not change the ledger status; hardware evidence must be "
        "reviewed before marking RELEASE_ACCEPTED."
    ),
}

if output == "/dev/stdout":
    print(json.dumps(evidence, indent=2))
else:
    with open(output, "w") as f:
        json.dump(evidence, f, indent=2)
        f.write("\n")
PY
