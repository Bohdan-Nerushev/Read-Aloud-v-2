#!/usr/bin/env bash
set -euo pipefail

APP_NAME="read-aloud-v2"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

SKIP_VENVS=0
VERSION_OVERRIDE=""

usage() {
  cat <<'EOF'
Usage: scripts/update.sh [OPTIONS]

Atomically update Read-Aloud v2 with pre-update state.db backup and automatic rollback on failure.

Options:
  --skip-venvs       Skip provisioning virtualenv inside the new release
  --version <X.Y.Z>  Override target release version (default: read from pyproject.toml)
  -h, --help         Show this help message

Environment:
  SMOKE_TEST_CMD     Optional shell command to run as the post-swap smoke test
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --skip-venvs) SKIP_VENVS=1; shift ;;
    --version)
      [[ $# -ge 2 ]] || { echo "Error: --version requires an argument" >&2; exit 2; }
      VERSION_OVERRIDE="$2"
      shift 2
      ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Error: Unknown option: $1" >&2; usage >&2; exit 2 ;;
  esac
done

log() { printf '[update] %s\n' "$*"; }
err() { printf '[update] ERROR: %s\n' "$*" >&2; }

XDG_STATE_HOME="${XDG_STATE_HOME:-$HOME/.local/state}"
XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-/tmp}"

STATE_DIR="${XDG_STATE_HOME}/${APP_NAME}"
STATE_DB="${STATE_DIR}/state.db"
LOCK_FILE="${XDG_RUNTIME_DIR}/${APP_NAME}.lock"

OPT_DIR="${OPT_DIR:-$HOME/.local/opt/${APP_NAME}}"
RELEASES_DIR="${OPT_DIR}/releases"
CURRENT_LINK="${OPT_DIR}/current"

read_version() {
  if [[ -n "$VERSION_OVERRIDE" ]]; then
    printf '%s\n' "$VERSION_OVERRIDE"
    return
  fi
  local ver
  ver="$(sed -nE 's/^version[[:space:]]*=[[:space:]]*"([^"]+)"/\1/p' "${REPO_ROOT}/pyproject.toml" | head -n1)"
  if [[ -z "$ver" ]]; then
    err "Could not determine version from ${REPO_ROOT}/pyproject.toml"
    exit 1
  fi
  printf '%s\n' "$ver"
}

find_python315() {
  local candidate
  for candidate in \
    "${PYTHON315:-}" \
    "$(command -v python3.15 2>/dev/null || true)" \
    "${REPO_ROOT}/.venv/bin/python" \
    "$HOME/.local/share/pypoetry/python"/cpython@3.15*/bin/python3.15; do
    if [[ -n "$candidate" && -x "$candidate" ]]; then
      local minor
      minor="$("$candidate" -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")' 2>/dev/null || true)"
      if [[ "$minor" == "3.15" ]]; then
        printf '%s\n' "$candidate"
        return 0
      fi
    fi
  done
  return 1
}

acquire_lock() {
  mkdir -p "$(dirname "$LOCK_FILE")"
  exec 9>"$LOCK_FILE"
  if ! flock -n 9; then
    err "Cannot update while ${APP_NAME} is running (lock held: ${LOCK_FILE}). Close the application and retry."
    exit 1
  fi
  log "Acquired single-instance lock (${LOCK_FILE})"
}

atomic_swap_current() {
  local target="$1"
  local tmp_link="${OPT_DIR}/.current.tmp.$$"
  ln -sfn "$target" "$tmp_link"
  mv -Tf "$tmp_link" "$CURRENT_LINK"
}

rollback() {
  local prev_target="$1"
  local db_backup="$2"
  local new_release_dir="$3"

  err "Smoke test failed — rolling back update"
  if [[ -n "$prev_target" && -d "$prev_target" ]]; then
    atomic_swap_current "$prev_target"
    log "Restored current symlink -> ${prev_target}"
  else
    rm -f "$CURRENT_LINK"
  fi

  if [[ -n "$db_backup" && -f "$db_backup" ]]; then
    cp -p "$db_backup" "$STATE_DB"
    rm -f "$db_backup"
    log "Restored state.db from backup"
  fi

  if [[ -n "$new_release_dir" && "$new_release_dir" != "$prev_target" ]]; then
    rm -rf "$new_release_dir"
    log "Removed failed release directory ${new_release_dir}"
  fi
}

run_smoke_test() {
  local new_release_dir="$1"
  if [[ -n "${SMOKE_TEST_CMD:-}" ]]; then
    RELEASE_DIR="$new_release_dir" CURRENT_LINK="$CURRENT_LINK" STATE_DB="$STATE_DB" \
      bash -c "$SMOKE_TEST_CMD"
    return $?
  fi

  local py_bin
  if [[ -x "${CURRENT_LINK}/.venv/bin/python" ]]; then
    py_bin="${CURRENT_LINK}/.venv/bin/python"
  else
    py_bin="$(find_python315 || command -v python3)"
  fi

  PYTHONPATH="${CURRENT_LINK}/src" "$py_bin" -c "import read_aloud, read_aloud.infrastructure.xdg"
}

main() {
  acquire_lock

  local version timestamp prev_target new_release_dir db_backup
  version="$(read_version)"
  timestamp="$(date +%Y%m%d%H%M%S)"
  prev_target=""
  db_backup=""

  if [[ -L "$CURRENT_LINK" ]]; then
    prev_target="$(readlink -f "$CURRENT_LINK" || true)"
  fi

  mkdir -p "$RELEASES_DIR" "$STATE_DIR"

  if [[ -f "$STATE_DB" ]]; then
    db_backup="${STATE_DIR}/state.db.bak.${timestamp}.$$"
    cp -p "$STATE_DB" "$db_backup"
    log "Backed up state.db to ${db_backup}"
  fi

  new_release_dir="${RELEASES_DIR}/v${version}"
  if [[ -n "$prev_target" && "$new_release_dir" == "$prev_target" ]]; then
    new_release_dir="${RELEASES_DIR}/v${version}-${timestamp}"
  fi

  log "Staging new release at ${new_release_dir}"
  rm -rf "$new_release_dir"
  mkdir -p "$new_release_dir"

  local item
  for item in src pyproject.toml poetry.lock poetry.toml scripts README.md; do
    if [[ -e "${REPO_ROOT}/${item}" ]]; then
      cp -a "${REPO_ROOT}/${item}" "${new_release_dir}/"
    fi
  done

  if [[ "$SKIP_VENVS" -eq 0 ]]; then
    local py315
    py315="$(find_python315 || true)"
    if [[ -z "$py315" ]]; then
      err "Python 3.15 not found; cannot provision release venv (use --skip-venvs to skip)."
      rm -rf "$new_release_dir"
      [[ -n "$db_backup" ]] && rm -f "$db_backup"
      exit 1
    fi
    if command -v poetry >/dev/null 2>&1; then
      (cd "$new_release_dir" && POETRY_VIRTUALENVS_IN_PROJECT=true poetry env use "$py315" && POETRY_VIRTUALENVS_IN_PROJECT=true poetry install --only main --no-interaction)
    else
      "$py315" -m venv "${new_release_dir}/.venv"
      "${new_release_dir}/.venv/bin/pip" install --upgrade pip
      "${new_release_dir}/.venv/bin/pip" install "$new_release_dir"
    fi
  fi

  atomic_swap_current "$new_release_dir"
  log "Atomically swapped ${CURRENT_LINK} -> ${new_release_dir}"

  if ! run_smoke_test "$new_release_dir"; then
    rollback "$prev_target" "$db_backup" "$new_release_dir"
    exit 1
  fi

  if [[ -n "$db_backup" && -f "$db_backup" ]]; then
    rm -f "$db_backup"
  fi

  log "Update to v${version} completed successfully (models, queue state, and final/ preserved)"
}

main
