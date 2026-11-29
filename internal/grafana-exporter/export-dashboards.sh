#!/usr/bin/env bash
set -euo pipefail

# =============================================================================
# Grafana 13 Dashboard Exporter (V2 API)
# =============================================================================

# Determine script directory and load .env if present
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ENV_FILE="${ENV_FILE:-${SCRIPT_DIR}/../.env}"
# Select the requested configuration before applying defaults or CLI overrides.
config_args=("$@")
for ((i=0; i<${#config_args[@]}; i++)); do
    if [[ "${config_args[i]}" == "-e" || "${config_args[i]}" == "--env" ]]; then
        if (( i + 1 >= ${#config_args[@]} )); then
            echo "Missing value for ${config_args[i]}" >&2
            exit 1
        fi
        ENV_FILE="${config_args[i+1]}"
        ((i+=1))
    fi
done
if [ -f "${ENV_FILE}" ]; then
    # shellcheck disable=SC1090
    source "${ENV_FILE}"
fi

# Configuration (override via .env, environment variables, or command-line arguments)
DEV_GRAFANA_URL="${DEV_GRAFANA_URL:-http://localhost:3000}"
DEV_GRAFANA_USER="${DEV_GRAFANA_USER:-admin}"
DEV_GRAFANA_PASSWORD="${DEV_GRAFANA_PASSWORD:-admin}"
DEV_GRAFANA_NAMESPACE="${DEV_GRAFANA_NAMESPACE:-default}"
OUTPUT_DIR="${OUTPUT_DIR:-${SCRIPT_DIR}/../../dashboards/en}"
CURL_OPTS="${CURL_OPTS:--s --fail --show-error}"

# DASHBOARDS should be defined in .env as:
#   declare -A DASHBOARDS=(
#       ["evcc-today-mobile"]="today-mobile.json"
#       ["evcc-details"]="today-details.json"
#       ["evcc-today"]="today.json"
#       ["evcc-month"]="month.json"
#       ["evcc-year"]="year.json"
#       ["evcc-all-time-vm"]="all-time.json"
#   )


# =============================================================================
# Functions
# =============================================================================

usage() {
    cat <<EOF
Usage: $(basename "$0") [OPTIONS]

Export Grafana 13 dashboards using the V2 API.

Options:
    -u, --url URL          Grafana server URL (default: ${DEV_GRAFANA_URL})
    -U, --user USER        Grafana username (default: ${DEV_GRAFANA_USER})
    -p, --password PASS    Grafana password (default: ****)
    -n, --namespace NS     Grafana namespace (default: ${DEV_GRAFANA_NAMESPACE})
    -o, --output DIR       Output directory (default: ${OUTPUT_DIR})
    -e, --env FILE         Path to .env file (default: ${ENV_FILE})
    -h, --help             Show this help message

Environment variables:
    DEV_GRAFANA_URL, DEV_GRAFANA_USER, DEV_GRAFANA_PASSWORD, DEV_GRAFANA_NAMESPACE, OUTPUT_DIR, ENV_FILE

Configuration file:
    Copy internal/.env.example to internal/.env at the repository root and edit values.

EOF
    exit 0
}

log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $*"
}

error() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] ERROR: $*" >&2
}

export_dashboard() {
    local uid="$1"
    local filename="$2"
    local api_url="${DEV_GRAFANA_URL}/apis/dashboard.grafana.app/v2/namespaces/${DEV_GRAFANA_NAMESPACE}/dashboards/${uid}"
    local output_file="${OUTPUT_DIR}/${filename}"

    log "Exporting dashboard '${uid}' -> ${output_file}"

    local http_response
    if http_response=$(curl ${CURL_OPTS} \
        -u "${DEV_GRAFANA_USER}:${DEV_GRAFANA_PASSWORD}" \
        -H "Accept: application/json" \
        -H "Content-Type: application/json" \
        "${api_url}"); then
        local temporary_file
        temporary_file=$(mktemp "${output_file}.XXXXXX")
        if ! printf '%s\n' "${http_response}" | jq -f "${SCRIPT_DIR}/external-export.jq" > "${temporary_file}"; then
            rm -f "${temporary_file}"
            error "  Failed to prepare external export for '${uid}'"
            return 1
        fi
        mv "${temporary_file}" "${output_file}"
        log "  Successfully exported: ${filename}"
    else
        error "  Failed to export dashboard '${uid}' (HTTP error)"
        return 1
    fi
}

# =============================================================================
# Parse command-line arguments
# =============================================================================

while [[ $# -gt 0 ]]; do
    case "$1" in
        -u|--url)       DEV_GRAFANA_URL="$2"; shift 2 ;;
        -U|--user)      DEV_GRAFANA_USER="$2"; shift 2 ;;
        -p|--password)  DEV_GRAFANA_PASSWORD="$2"; shift 2 ;;
        -n|--namespace) DEV_GRAFANA_NAMESPACE="$2"; shift 2 ;;
        -o|--output)    OUTPUT_DIR="$2"; shift 2 ;;
        -e|--env)       shift 2 ;;
        -h|--help)      usage ;;
        *)              error "Unknown option: $1"; usage ;;
    esac
done

# =============================================================================
# Main
# =============================================================================

# Check dependencies
if ! declare -p DASHBOARDS &>/dev/null; then
    error "DASHBOARDS not defined. Please define it in your .env file."
    exit 1
fi

for cmd in curl jq; do
    if ! command -v "${cmd}" &>/dev/null; then
        error "Required command '${cmd}' not found. Please install it."
        exit 1
    fi
done

# Create output directory
mkdir -p "${OUTPUT_DIR}"

log "Grafana URL: ${DEV_GRAFANA_URL}"
log "Namespace:   ${DEV_GRAFANA_NAMESPACE}"
log "Output dir:  ${OUTPUT_DIR}"
log "Dashboards:  ${#DASHBOARDS[@]}"
echo ""

# Export each dashboard
failed=0
for uid in "${!DASHBOARDS[@]}"; do
    if ! export_dashboard "${uid}" "${DASHBOARDS[${uid}]}"; then
        failed=$((failed + 1))
    fi
done

echo ""
log "Export complete. Success: $(( ${#DASHBOARDS[@]} - failed )), Failed: ${failed}"

exit "${failed}"
