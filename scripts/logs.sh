#!/usr/bin/env bash
set -euo pipefail

FOLLOW=false
LINES=50

usage() {
    cat <<'EOF'
Usage: logs.sh [-f|--follow] [-n|--lines N] [-h|--help]

View Read-Aloud v2 JSONL application logs.

Options:
  -f, --follow     Follow log output as new entries are written
  -n, --lines N    Number of trailing lines to show (default: 50)
  -h, --help       Show this help message
EOF
}

while [[ $# -gt 0 ]]; do
    case "$1" in
        -f|--follow)
            FOLLOW=true
            shift
            ;;
        -n|--lines)
            if [[ $# -lt 2 ]]; then
                echo "Error: $1 requires a numeric argument." >&2
                exit 2
            fi
            LINES="$2"
            shift 2
            ;;
        --lines=*)
            LINES="${1#*=}"
            shift
            ;;
        -h|--help)
            usage
            exit 0
            ;;
        *)
            echo "Error: unknown option '$1'" >&2
            usage >&2
            exit 2
            ;;
    esac
done

STATE_BASE="${XDG_STATE_HOME:-$HOME/.local/state}"
LOG_FILE="${STATE_BASE}/read-aloud-v2/logs/app.jsonl"

echo "Log file: ${LOG_FILE}"

if [[ ! -f "${LOG_FILE}" ]]; then
    echo "Log file does not exist yet."
    exit 0
fi

if [[ "${FOLLOW}" == "true" ]]; then
    exec tail -n "${LINES}" -f "${LOG_FILE}"
else
    exec tail -n "${LINES}" "${LOG_FILE}"
fi
