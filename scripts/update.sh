#!/usr/bin/env bash
set -euo pipefail

APP_NAME="read-aloud-v2"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

SKIP_VENVS=0
SOURCE_MODE="github"
FORCE_UPDATE=0
VERSION_OVERRIDE=""

usage() {
  cat <<'EOF'
Usage: scripts/update.sh [OPTIONS]

Atomically update Read-Aloud v2 from GitHub release tags with pre-update state.db backup
and automatic rollback on failure.

Options:
  --skip-venvs       Skip provisioning virtualenv inside the new release
  --version <X.Y.Z>  Update to a specific release tag (e.g. 0.2.0 or v0.2.0; default: latest GitHub tag)
  --local            Update from the local repository working tree instead of GitHub
  --force            Reinstall even if the target version is already active
  -h, --help         Show this help message

Environment:
  SMOKE_TEST_CMD     Optional shell command to run as the post-swap smoke test
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --skip-venvs) SKIP_VENVS=1; shift ;;
    --local) SOURCE_MODE="local"; shift ;;
    --force) FORCE_UPDATE=1; shift ;;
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
XDG_DATA_HOME="${XDG_DATA_HOME:-$HOME/.local/share}"
XDG_CACHE_HOME="${XDG_CACHE_HOME:-$HOME/.cache}"
XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-/tmp}"

STATE_DIR="${XDG_STATE_HOME}/${APP_NAME}"
DATA_DIR="${XDG_DATA_HOME}/${APP_NAME}"
CACHE_DIR="${XDG_CACHE_HOME}/${APP_NAME}"
STATE_DB="${STATE_DIR}/state.db"
LOCK_FILE="${XDG_RUNTIME_DIR}/${APP_NAME}.lock"

GITHUB_REPO="${GITHUB_REPO:-Bohdan-Nerushev/Read-Aloud-v-2}"
GITHUB_API_URL="${GITHUB_API_URL:-https://api.github.com/repos/${GITHUB_REPO}/tags?per_page=100}"
GITHUB_ARCHIVE_BASE="${GITHUB_ARCHIVE_BASE:-https://github.com/${GITHUB_REPO}/archive/refs/tags}"

OPT_DIR="${OPT_DIR:-$HOME/.local/opt/${APP_NAME}}"
RELEASES_DIR="${OPT_DIR}/releases"
CURRENT_LINK="${OPT_DIR}/current"
KEEP_RELEASES="${KEEP_RELEASES:-1}"
APPS_DIR="${XDG_DATA_HOME}/applications"
DESKTOP_PATH="${APPS_DIR}/${APP_NAME}.desktop"

normalize_tag() {
  local raw="${1#v}"
  printf 'v%s\n' "$raw"
}

read_local_version() {
  if [[ -n "$VERSION_OVERRIDE" ]]; then
    printf '%s\n' "${VERSION_OVERRIDE#v}"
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

resolve_github_tag() {
  if [[ -n "$VERSION_OVERRIDE" ]]; then
    normalize_tag "$VERSION_OVERRIDE"
    return 0
  fi

  local tags_json latest_tag
  tags_json="$(curl -fsSL "$GITHUB_API_URL")" || {
    err "Failed to fetch release tags from ${GITHUB_API_URL}"
    exit 1
  }
  latest_tag="$(printf '%s\n' "$tags_json" \
    | grep -oE '"name"[[:space:]]*:[[:space:]]*"v[0-9]+\.[0-9]+\.[0-9]+[^"]*"' \
    | sed -E 's/.*"([^"]+)"$/\1/' \
    | sort -V \
    | tail -n1 || true)"

  if [[ -z "$latest_tag" ]]; then
    err "No version tags (vX.Y.Z) found in GitHub repository ${GITHUB_REPO}."
    exit 1
  fi
  printf '%s\n' "$latest_tag"
}

find_python315() {
  local candidate
  for candidate in \
    "${PYTHON315:-}" \
    "${DATA_DIR}/runtimes/python/3.15/bin/python3.15" \
    "$(command -v python3.15 2>/dev/null || true)" \
    "${REPO_ROOT}/.venv/bin/python" \
    "$HOME/.local/share/pypoetry/python"/cpython@3.15*/bin/python3.15; do
    if [[ -n "$candidate" && -x "$candidate" ]]; then
      local minor
      minor="$("$candidate" -c 'import sys, ssl, venv, ensurepip; print(f"{sys.version_info.major}.{sys.version_info.minor}")' 2>/dev/null || true)"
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

refresh_desktop_icon() {
  local release_dir="$1"
  [[ -f "$DESKTOP_PATH" ]] || return 0
  local icon_path="${release_dir}/src/read_aloud/ui/assets/read-aloud-v2.png"
  local tmp_desktop="${DESKTOP_PATH}.tmp.$$"
  awk -v icon="Icon=${icon_path}" '
    /^Icon=/ { print icon; next }
    { print }
  ' "$DESKTOP_PATH" >"$tmp_desktop"
  mv -f "$tmp_desktop" "$DESKTOP_PATH"
  if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database "$APPS_DIR" 2>/dev/null || true
  fi
}

prune_old_releases() {
  local keep="$KEEP_RELEASES"
  if ! [[ "$keep" =~ ^[0-9]+$ ]] || [[ "$keep" -lt 1 ]]; then
    keep=1
  fi

  local active_dir=""
  if [[ -L "$CURRENT_LINK" ]]; then
    active_dir="$(readlink -f "$CURRENT_LINK" || true)"
  fi
  [[ -n "$active_dir" && -d "$RELEASES_DIR" ]] || return 0

  local max_inactive=$((keep - 1))
  local seen_inactive=0
  local entry resolved
  while IFS= read -r entry; do
    [[ -n "$entry" && -d "$entry" ]] || continue
    resolved="$(readlink -f "$entry" || true)"
    [[ -n "$resolved" && "$resolved" != "$active_dir" ]] || continue
    seen_inactive=$((seen_inactive + 1))
    if [[ "$seen_inactive" -gt "$max_inactive" ]]; then
      log "Pruning old release: ${entry}"
      rm -rf "$entry"
    fi
  done < <(ls -1dt "${RELEASES_DIR}"/v* 2>/dev/null || true)
}

stage_release_payload() {
  local tag="$1"
  local new_release_dir="$2"

  rm -rf "$new_release_dir"
  mkdir -p "$new_release_dir"

  if [[ "$SOURCE_MODE" == "github" ]]; then
    local archive_url="${GITHUB_ARCHIVE_BASE}/${tag}.tar.gz"
    log "Downloading ${tag} from GitHub (${archive_url})"
    mkdir -p "$CACHE_DIR"
    local tmp_archive="${CACHE_DIR}/${APP_NAME}-${tag}.tar.gz.tmp.$$"
    local tmp_stage="${RELEASES_DIR}/.${tag}.tmp.$$"
    rm -rf "$tmp_archive" "$tmp_stage"
    mkdir -p "$tmp_stage"

    if ! curl -fsSL "$archive_url" -o "$tmp_archive"; then
      rm -rf "$tmp_archive" "$tmp_stage" "$new_release_dir"
      err "Failed to download GitHub release archive: ${archive_url}"
      exit 1
    fi

    if ! tar -xzf "$tmp_archive" -C "$tmp_stage" --strip-components=1; then
      rm -rf "$tmp_archive" "$tmp_stage" "$new_release_dir"
      err "Failed to extract GitHub release archive: ${archive_url}"
      exit 1
    fi
    rm -f "$tmp_archive"

    local item
    for item in src pyproject.toml poetry.lock poetry.toml scripts README.md; do
      if [[ -e "${tmp_stage}/${item}" ]]; then
        cp -a "${tmp_stage}/${item}" "${new_release_dir}/"
      fi
    done
    rm -rf "$tmp_stage"
    return
  fi

  local item
  for item in src pyproject.toml poetry.lock poetry.toml scripts README.md; do
    if [[ -e "${REPO_ROOT}/${item}" ]]; then
      cp -a "${REPO_ROOT}/${item}" "${new_release_dir}/"
    fi
  done
}

main() {
  acquire_lock

  local tag version timestamp prev_target prev_tag new_release_dir db_backup
  if [[ "$SOURCE_MODE" == "github" ]]; then
    for cmd in curl tar; do
      if ! command -v "$cmd" >/dev/null 2>&1; then
        err "Missing required command '${cmd}' for GitHub update."
        exit 1
      fi
    done
    tag="$(resolve_github_tag)"
    version="${tag#v}"
  else
    version="$(read_local_version)"
    tag="v${version}"
  fi

  timestamp="$(date +%Y%m%d%H%M%S)"
  prev_target=""
  prev_tag=""
  db_backup=""

  if [[ -L "$CURRENT_LINK" ]]; then
    prev_target="$(readlink -f "$CURRENT_LINK" || true)"
    if [[ -n "$prev_target" ]]; then
      prev_tag="$(basename "$prev_target")"
    fi
  fi

  if [[ "$FORCE_UPDATE" -eq 0 && -n "$prev_tag" && "$prev_tag" == "$tag" ]]; then
    log "Already up to date (${tag})"
    exit 0
  fi

  mkdir -p "$RELEASES_DIR" "$STATE_DIR"

  if [[ -f "$STATE_DB" ]]; then
    db_backup="${STATE_DIR}/state.db.bak.${timestamp}.$$"
    cp -p "$STATE_DB" "$db_backup"
    log "Backed up state.db to ${db_backup}"
  fi

  new_release_dir="${RELEASES_DIR}/${tag}"
  if [[ -n "$prev_target" && "$new_release_dir" == "$prev_target" ]]; then
    new_release_dir="${RELEASES_DIR}/${tag}-${timestamp}"
  fi

  log "Staging new release at ${new_release_dir} (source=${SOURCE_MODE})"
  stage_release_payload "$tag" "$new_release_dir"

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
      "$py315" -m venv --clear "${new_release_dir}/.venv"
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

  refresh_desktop_icon "$new_release_dir"
  prune_old_releases

  log "Update to ${tag} completed successfully (models, queue state, and final/ preserved)"
}

main
