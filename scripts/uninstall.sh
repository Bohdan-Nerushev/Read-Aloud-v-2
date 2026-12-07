#!/usr/bin/env bash
set -euo pipefail

APP_NAME="read-aloud-v2"
MODE="keep-data"
ASSUME_YES=0

usage() {
  cat <<'EOF'
Usage: scripts/uninstall.sh [OPTIONS]

Uninstall Read-Aloud v2 from user-local Ubuntu XDG directories.
NOTE: The user's final/ audiobook output directory is NEVER deleted.

Options:
  --keep-data    Remove launcher, .desktop entry, and release files only (default)
  --purge        Also remove config, state/DB/jobs/logs, models, runtimes, and cache
  --yes, -y      Skip interactive confirmation for --purge
  -h, --help     Show this help message
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --keep-data) MODE="keep-data"; shift ;;
    --purge) MODE="purge"; shift ;;
    --yes|-y) ASSUME_YES=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Error: Unknown option: $1" >&2; usage >&2; exit 2 ;;
  esac
done

log() { printf '[uninstall] %s\n' "$*"; }
err() { printf '[uninstall] ERROR: %s\n' "$*" >&2; }

XDG_CONFIG_HOME="${XDG_CONFIG_HOME:-$HOME/.config}"
XDG_STATE_HOME="${XDG_STATE_HOME:-$HOME/.local/state}"
XDG_DATA_HOME="${XDG_DATA_HOME:-$HOME/.local/share}"
XDG_CACHE_HOME="${XDG_CACHE_HOME:-$HOME/.cache}"
XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-/tmp}"

CONFIG_DIR="${XDG_CONFIG_HOME}/${APP_NAME}"
STATE_DIR="${XDG_STATE_HOME}/${APP_NAME}"
DATA_DIR="${XDG_DATA_HOME}/${APP_NAME}"
CACHE_DIR="${XDG_CACHE_HOME}/${APP_NAME}"
LOCK_FILE="${XDG_RUNTIME_DIR}/${APP_NAME}.lock"

OPT_DIR="${OPT_DIR:-$HOME/.local/opt/${APP_NAME}}"
BIN_DIR="${BIN_DIR:-$HOME/.local/bin}"
LAUNCHER_PATH="${BIN_DIR}/${APP_NAME}"
DESKTOP_PATH="${XDG_DATA_HOME}/applications/${APP_NAME}.desktop"
ICON_PATH="${XDG_DATA_HOME}/icons/hicolor/512x512/apps/${APP_NAME}.png"

check_not_running() {
  if [[ -e "$LOCK_FILE" ]]; then
    exec 9>"$LOCK_FILE"
    if ! flock -n 9; then
      err "Cannot uninstall while ${APP_NAME} is running (lock held: ${LOCK_FILE}). Close the application and retry."
      exit 1
    fi
  fi
}

confirm_purge() {
  if [[ "$ASSUME_YES" -eq 1 ]]; then
    return 0
  fi
  printf 'WARNING: --purge will delete:\n'
  printf '  - %s\n' "$CONFIG_DIR" "$STATE_DIR" "$DATA_DIR" "$CACHE_DIR"
  printf 'Your final/ audiobook outputs will NOT be deleted.\n'
  printf "Type 'yes' to confirm: "
  local answer=""
  if ! read -r answer || [[ "$answer" != "yes" ]]; then
    log "Purge cancelled by user."
    exit 1
  fi
}

main() {
  check_not_running

  if [[ "$MODE" == "purge" ]]; then
    confirm_purge
  fi

  log "Removing launcher, desktop entry, icon, and application releases"
  rm -f "$LAUNCHER_PATH" "$DESKTOP_PATH" "$ICON_PATH"
  if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database "${XDG_DATA_HOME}/applications" 2>/dev/null || true
  fi
  rm -rf "$OPT_DIR"

  if [[ "$MODE" == "purge" ]]; then
    log "Purging XDG config, state, data (models & runtimes), and cache"
    rm -rf "$CONFIG_DIR" "$STATE_DIR" "$DATA_DIR" "$CACHE_DIR"
    log "Uninstalled ${APP_NAME} (--purge). Your final/ directory was NOT touched."
  else
    log "Uninstalled ${APP_NAME} (--keep-data). Preserved config, state, models, runtimes, and final/."
  fi
}

main
