#!/usr/bin/env bash
set -euo pipefail

APP_NAME="read-aloud-v2"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

DRY_RUN=0
SKIP_VENVS=0
SOURCE_MODE="github"
VERSION_OVERRIDE=""

usage() {
  cat <<'EOF'
Usage: scripts/install.sh [OPTIONS]

Install Read-Aloud v2 from GitHub release tags into user-local Ubuntu XDG directories.

Options:
  --dry-run          Verify dependencies and print actions without writing files
  --skip-venvs       Skip provisioning main, Piper (Py 3.14), and Chatterbox (Py 3.12) venvs
  --version <X.Y.Z>  Install a specific release tag (e.g. 0.1.0 or v0.1.0; default: latest GitHub tag)
  --local            Install from the local repository working tree instead of GitHub
  -h, --help         Show this help message
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --dry-run) DRY_RUN=1; shift ;;
    --skip-venvs) SKIP_VENVS=1; shift ;;
    --local) SOURCE_MODE="local"; shift ;;
    --version)
      [[ $# -ge 2 ]] || { echo "Error: --version requires an argument" >&2; exit 2; }
      VERSION_OVERRIDE="$2"
      shift 2
      ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Error: Unknown option: $1" >&2; usage >&2; exit 2 ;;
  esac
done

log() { printf '[install] %s\n' "$*"; }
err() { printf '[install] ERROR: %s\n' "$*" >&2; }

run_cmd() {
  if [[ "$DRY_RUN" -eq 1 ]]; then
    printf '[dry-run] %s\n' "$*"
  else
    "$@"
  fi
}

# XDG & user-local install paths (all overridable via env for sandboxed testing)
XDG_CONFIG_HOME="${XDG_CONFIG_HOME:-$HOME/.config}"
XDG_STATE_HOME="${XDG_STATE_HOME:-$HOME/.local/state}"
XDG_DATA_HOME="${XDG_DATA_HOME:-$HOME/.local/share}"
XDG_CACHE_HOME="${XDG_CACHE_HOME:-$HOME/.cache}"

CONFIG_DIR="${XDG_CONFIG_HOME}/${APP_NAME}"
STATE_DIR="${XDG_STATE_HOME}/${APP_NAME}"
DATA_DIR="${XDG_DATA_HOME}/${APP_NAME}"
CACHE_DIR="${XDG_CACHE_HOME}/${APP_NAME}"
RUNTIMES_DIR="${DATA_DIR}/runtimes"
PYTHON_RUNTIMES_DIR="${RUNTIMES_DIR}/python"
MODELS_DIR="${DATA_DIR}/models"

GITHUB_REPO="${GITHUB_REPO:-Bohdan-Nerushev/Read-Aloud-v-2}"
GITHUB_API_URL="${GITHUB_API_URL:-https://api.github.com/repos/${GITHUB_REPO}/tags?per_page=100}"
GITHUB_ARCHIVE_BASE="${GITHUB_ARCHIVE_BASE:-https://github.com/${GITHUB_REPO}/archive/refs/tags}"

PYTHON_SEARCH_SYSTEM="${PYTHON_SEARCH_SYSTEM:-1}"
PYTHON_STANDALONE_API_URL="${PYTHON_STANDALONE_API_URL:-https://api.github.com/repos/astral-sh/python-build-standalone/releases/latest}"
RELEASE_METADATA_CACHE=""

OPT_DIR="${OPT_DIR:-$HOME/.local/opt/${APP_NAME}}"
RELEASES_DIR="${OPT_DIR}/releases"
CURRENT_LINK="${OPT_DIR}/current"
KEEP_RELEASES="${KEEP_RELEASES:-1}"
BIN_DIR="${BIN_DIR:-$HOME/.local/bin}"
LAUNCHER_PATH="${BIN_DIR}/${APP_NAME}"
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
    err "No version tags (vX.Y.Z) found in GitHub repository ${GITHUB_REPO}. Push a tag (e.g. v0.1.0) or run with --local."
    exit 1
  fi
  printf '%s\n' "$latest_tag"
}

check_python_minor() {
  local bin="$1"
  local expected="$2"
  [[ -x "$bin" ]] || return 1
  local actual
  actual="$("$bin" -c 'import sys, ssl, venv, ensurepip; print(f"{sys.version_info.major}.{sys.version_info.minor}")' 2>/dev/null || true)"
  [[ "$actual" == "$expected" ]]
}

find_python315() {
  local candidate
  if [[ -n "${PYTHON315:-}" ]] && check_python_minor "$PYTHON315" "3.15"; then
    printf '%s\n' "$PYTHON315"; return 0
  fi
  if check_python_minor "${PYTHON_RUNTIMES_DIR}/3.15/bin/python3.15" "3.15"; then
    printf '%s\n' "${PYTHON_RUNTIMES_DIR}/3.15/bin/python3.15"; return 0
  fi
  if [[ "$PYTHON_SEARCH_SYSTEM" -eq 0 ]]; then
    return 1
  fi
  if candidate="$(command -v python3.15 2>/dev/null)" && check_python_minor "$candidate" "3.15"; then
    printf '%s\n' "$candidate"; return 0
  fi
  if [[ -x "${REPO_ROOT}/.venv/bin/python" ]] && check_python_minor "${REPO_ROOT}/.venv/bin/python" "3.15"; then
    printf '%s\n' "${REPO_ROOT}/.venv/bin/python"; return 0
  fi
  for candidate in "$HOME/.local/share/pypoetry/python"/cpython@3.15*/bin/python3.15; do
    if check_python_minor "$candidate" "3.15"; then
      printf '%s\n' "$candidate"; return 0
    fi
  done
  if command -v poetry >/dev/null 2>&1; then
    candidate="$(cd "$REPO_ROOT" && poetry env info -e 2>/dev/null || true)"
    if [[ -n "$candidate" ]] && check_python_minor "$candidate" "3.15"; then
      printf '%s\n' "$candidate"; return 0
    fi
  fi
  return 1
}

find_python314() {
  local candidate
  if [[ -n "${PYTHON314:-}" ]] && check_python_minor "$PYTHON314" "3.14"; then
    printf '%s\n' "$PYTHON314"; return 0
  fi
  if check_python_minor "${PYTHON_RUNTIMES_DIR}/3.14/bin/python3.14" "3.14"; then
    printf '%s\n' "${PYTHON_RUNTIMES_DIR}/3.14/bin/python3.14"; return 0
  fi
  if [[ "$PYTHON_SEARCH_SYSTEM" -eq 0 ]]; then
    return 1
  fi
  for candidate in "/usr/local/bin/python3.14" "$(command -v python3.14 2>/dev/null || true)"; do
    if [[ -n "$candidate" ]] && check_python_minor "$candidate" "3.14"; then
      printf '%s\n' "$candidate"; return 0
    fi
  done
  return 1
}

find_python312() {
  local candidate
  if [[ -n "${PYTHON312:-}" ]] && check_python_minor "$PYTHON312" "3.12"; then
    printf '%s\n' "$PYTHON312"; return 0
  fi
  if check_python_minor "${PYTHON_RUNTIMES_DIR}/3.12/bin/python3.12" "3.12"; then
    printf '%s\n' "${PYTHON_RUNTIMES_DIR}/3.12/bin/python3.12"; return 0
  fi
  if [[ "$PYTHON_SEARCH_SYSTEM" -eq 0 ]]; then
    return 1
  fi
  for candidate in "/usr/bin/python3.12" "$(command -v python3.12 2>/dev/null || true)"; do
    if [[ -n "$candidate" ]] && check_python_minor "$candidate" "3.12"; then
      printf '%s\n' "$candidate"; return 0
    fi
  done
  return 1
}

resolve_standalone_python_url() {
  local minor="$1"
  local arch target_triple
  arch="$(uname -m)"
  case "$arch" in
    x86_64|amd64) target_triple="x86_64-unknown-linux-gnu" ;;
    aarch64|arm64) target_triple="aarch64-unknown-linux-gnu" ;;
    *)
      err "Unsupported CPU architecture for standalone Python download: ${arch}"
      return 1
      ;;
  esac

  if [[ -z "$RELEASE_METADATA_CACHE" ]]; then
    RELEASE_METADATA_CACHE="$(curl -fsSL "$PYTHON_STANDALONE_API_URL")" || {
      err "Failed to fetch standalone Python release metadata from ${PYTHON_STANDALONE_API_URL}"
      return 1
    }
  fi

  local minor_re="${minor//./\\.}"
  local url=""
  url="$(printf '%s\n' "$RELEASE_METADATA_CACHE" \
    | grep -oE "(https?|file)://[^\"]+cpython-${minor_re}\.[0-9]+(%2B|\+)[^\"]*-${target_triple}-install_only_stripped\.tar\.gz" \
    | head -n1 || true)"
  if [[ -z "$url" ]]; then
    url="$(printf '%s\n' "$RELEASE_METADATA_CACHE" \
      | grep -oE "(https?|file)://[^\"]+cpython-${minor_re}\.[0-9]+(%2B|\+)[^\"]*-${target_triple}-install_only\.tar\.gz" \
      | head -n1 || true)"
  fi
  if [[ -z "$url" ]]; then
    err "Could not find standalone Python ${minor} (${target_triple}) asset in release metadata"
    return 1
  fi
  printf '%s\n' "$url"
}

install_standalone_python() {
  local minor="$1"
  local target_dir="${PYTHON_RUNTIMES_DIR}/${minor}"
  local target_bin="${target_dir}/bin/python${minor}"

  if [[ "$DRY_RUN" -eq 1 ]]; then
    printf '[dry-run] download standalone Python %s into %s (app-local, does not alter system Python)\n' \
      "$minor" "$target_dir" >&2
    printf '%s\n' "$target_bin"
    return 0
  fi

  local download_url
  download_url="$(resolve_standalone_python_url "$minor")" || return 1

  mkdir -p "$PYTHON_RUNTIMES_DIR" "$CACHE_DIR"
  local tmp_archive="${CACHE_DIR}/cpython-${minor}.tar.gz.tmp.$$"
  local tmp_dir="${PYTHON_RUNTIMES_DIR}/.${minor}.tmp.$$"

  log "Python ${minor} not found or incomplete (missing ssl/venv) — downloading app-local standalone runtime into ${target_dir}" >&2
  rm -rf "$tmp_dir" "$tmp_archive"
  mkdir -p "$tmp_dir"

  if ! curl -fsSL "$download_url" -o "$tmp_archive"; then
    rm -rf "$tmp_dir" "$tmp_archive"
    err "Failed to download standalone Python ${minor} from ${download_url}"
    return 1
  fi

  if ! tar -xzf "$tmp_archive" -C "$tmp_dir" --strip-components=1; then
    rm -rf "$tmp_dir" "$tmp_archive"
    err "Failed to extract standalone Python ${minor} archive"
    return 1
  fi
  rm -f "$tmp_archive"

  if ! check_python_minor "${tmp_dir}/bin/python${minor}" "$minor"; then
    rm -rf "$tmp_dir"
    err "Downloaded Python ${minor} binary failed verification: ${tmp_dir}/bin/python${minor}"
    return 1
  fi

  rm -rf "$target_dir"
  mv "$tmp_dir" "$target_dir"
  log "Installed app-local Python ${minor} at ${target_bin} (system Python unchanged)" >&2
  printf '%s\n' "$target_bin"
}

ensure_python_runtime() {
  local minor="$1"
  local current_bin="$2"
  if [[ -n "$current_bin" ]]; then
    printf '%s\n' "$current_bin"
    return 0
  fi
  install_standalone_python "$minor"
}

check_dependencies() {
  local missing_cmds=()
  local missing_pkgs=()

  local required_cmds=(ffmpeg ffprobe)
  if [[ "$SOURCE_MODE" == "github" ]]; then
    required_cmds+=(curl tar)
  fi

  for cmd in "${required_cmds[@]}"; do
    if ! command -v "$cmd" >/dev/null 2>&1; then
      missing_cmds+=("$cmd")
    fi
  done

  if command -v dpkg-query >/dev/null 2>&1; then
    local required_pkgs=(
      libespeak-ng1
      libxcb-cursor0
      libegl1
      libgl1
      libxkbcommon-x11-0
      libdbus-1-3
    )
    local pkg status
    for pkg in "${required_pkgs[@]}"; do
      status="$(dpkg-query -W -f='${Status}' "$pkg" 2>/dev/null || true)"
      if [[ "$status" != "install ok installed" ]]; then
        missing_pkgs+=("$pkg")
      fi
    done
  else
    log "dpkg-query not found; skipping apt package verification."
  fi

  local has_error=0
  if [[ ${#missing_cmds[@]} -gt 0 ]]; then
    err "Missing required commands: ${missing_cmds[*]}"
    has_error=1
  fi
  if [[ ${#missing_pkgs[@]} -gt 0 ]]; then
    err "Missing required Ubuntu packages: ${missing_pkgs[*]}"
    err "Install with: sudo apt update && sudo apt install -y ffmpeg ${missing_pkgs[*]}"
    has_error=1
  fi

  if [[ "$has_error" -ne 0 ]]; then
    exit 1
  fi

  PY315_BIN="$(find_python315 || true)"
  PY314_BIN="$(find_python314 || true)"
  PY312_BIN="$(find_python312 || true)"

  if [[ -z "$PY315_BIN" || -z "$PY314_BIN" || -z "$PY312_BIN" ]]; then
    for cmd in curl tar; do
      if ! command -v "$cmd" >/dev/null 2>&1; then
        err "Missing required command '${cmd}' needed to download app-local Python runtime(s)."
        exit 1
      fi
    done
    if [[ "$DRY_RUN" -eq 0 && -z "$RELEASE_METADATA_CACHE" ]]; then
      RELEASE_METADATA_CACHE="$(curl -fsSL "$PYTHON_STANDALONE_API_URL")" || {
        err "Failed to fetch standalone Python release metadata from ${PYTHON_STANDALONE_API_URL}"
        exit 1
      }
    fi
    PY315_BIN="$(ensure_python_runtime "3.15" "$PY315_BIN")"
    PY314_BIN="$(ensure_python_runtime "3.14" "$PY314_BIN")"
    PY312_BIN="$(ensure_python_runtime "3.12" "$PY312_BIN")"
  fi

  log "Verified dependencies: ffmpeg, ffprobe, Qt/XCB & espeak-ng libs"
  log "Verified runtimes: Py3.15=${PY315_BIN}, Py3.14=${PY314_BIN}, Py3.12=${PY312_BIN}"
}

install_release_files() {
  local release_dir="$1"
  local tag="$2"

  run_cmd mkdir -p \
    "$CONFIG_DIR" \
    "$STATE_DIR/jobs" \
    "$STATE_DIR/logs" \
    "$MODELS_DIR" \
    "$RUNTIMES_DIR" \
    "$CACHE_DIR" \
    "$RELEASES_DIR" \
    "$BIN_DIR" \
    "$APPS_DIR"

  if [[ "$SOURCE_MODE" == "github" ]]; then
    local archive_url="${GITHUB_ARCHIVE_BASE}/${tag}.tar.gz"
    log "Installing release ${tag} from GitHub (${archive_url}) into ${release_dir}"
    if [[ "$DRY_RUN" -eq 1 ]]; then
      printf '[dry-run] download and extract %s into %s\n' "$archive_url" "$release_dir"
      return
    fi

    local tmp_archive="${CACHE_DIR}/${APP_NAME}-${tag}.tar.gz.tmp.$$"
    local tmp_stage="${RELEASES_DIR}/.${tag}.tmp.$$"
    rm -rf "$tmp_archive" "$tmp_stage"
    mkdir -p "$tmp_stage"

    if ! curl -fsSL "$archive_url" -o "$tmp_archive"; then
      rm -rf "$tmp_archive" "$tmp_stage"
      err "Failed to download GitHub release archive: ${archive_url}"
      exit 1
    fi

    if ! tar -xzf "$tmp_archive" -C "$tmp_stage" --strip-components=1; then
      rm -rf "$tmp_archive" "$tmp_stage"
      err "Failed to extract GitHub release archive: ${archive_url}"
      exit 1
    fi
    rm -f "$tmp_archive"

    rm -rf "$release_dir"
    mkdir -p "$release_dir"
    local item
    for item in src pyproject.toml poetry.lock poetry.toml scripts README.md; do
      if [[ -e "${tmp_stage}/${item}" ]]; then
        cp -a "${tmp_stage}/${item}" "${release_dir}/"
      fi
    done
    rm -rf "$tmp_stage"
    return
  fi

  log "Installing local release payload into ${release_dir}"
  run_cmd rm -rf "$release_dir"
  run_cmd mkdir -p "$release_dir"

  local item
  for item in src pyproject.toml poetry.lock poetry.toml scripts README.md; do
    if [[ -e "${REPO_ROOT}/${item}" ]]; then
      run_cmd cp -a "${REPO_ROOT}/${item}" "${release_dir}/"
    fi
  done
}

provision_venvs() {
  local release_dir="$1"
  if [[ "$SKIP_VENVS" -eq 1 ]]; then
    log "Skipping virtualenv provisioning (--skip-venvs)"
    return
  fi

  log "Provisioning main Python 3.15 environment in ${release_dir}/.venv"
  if command -v poetry >/dev/null 2>&1; then
    run_cmd bash -c "cd $(printf '%q' "$release_dir") && POETRY_VIRTUALENVS_IN_PROJECT=true poetry env use $(printf '%q' "$PY315_BIN") && POETRY_VIRTUALENVS_IN_PROJECT=true poetry install --only main --no-interaction"
  else
    run_cmd "$PY315_BIN" -m venv --clear "${release_dir}/.venv"
    run_cmd "${release_dir}/.venv/bin/pip" install --upgrade pip
    run_cmd "${release_dir}/.venv/bin/pip" install "$release_dir"
  fi

  local piper_venv="${RUNTIMES_DIR}/piper/venv"
  log "Provisioning isolated Piper worker venv (Python 3.14) at ${piper_venv}"
  run_cmd mkdir -p "${RUNTIMES_DIR}/piper"
  run_cmd "$PY314_BIN" -m venv --clear "$piper_venv"
  run_cmd "${piper_venv}/bin/pip" install --upgrade pip
  run_cmd "${piper_venv}/bin/pip" install "piper-tts==1.9.0" "onnxruntime==1.32.0"

  local chatterbox_venv="${RUNTIMES_DIR}/chatterbox/venv"
  log "Provisioning isolated Chatterbox worker venv (Python 3.12) at ${chatterbox_venv}"
  run_cmd mkdir -p "${RUNTIMES_DIR}/chatterbox"
  run_cmd "$PY312_BIN" -m venv --clear "$chatterbox_venv"
  run_cmd "${chatterbox_venv}/bin/pip" install --upgrade pip
  run_cmd "${chatterbox_venv}/bin/pip" install "chatterbox-tts==0.1.7"
}

swap_current_symlink() {
  local release_dir="$1"
  log "Linking ${CURRENT_LINK} -> ${release_dir}"
  if [[ "$DRY_RUN" -eq 1 ]]; then
    printf '[dry-run] ln -sfn %s %s && mv -Tf %s %s\n' \
      "$release_dir" "${OPT_DIR}/.current.tmp.$$" "${OPT_DIR}/.current.tmp.$$" "$CURRENT_LINK"
    return
  fi
  local tmp_link="${OPT_DIR}/.current.tmp.$$"
  ln -sfn "$release_dir" "$tmp_link"
  mv -Tf "$tmp_link" "$CURRENT_LINK"
}

install_launcher_and_desktop() {
  log "Installing launcher ${LAUNCHER_PATH}"
  if [[ "$DRY_RUN" -eq 1 ]]; then
    printf '[dry-run] write %s (chmod +x)\n' "$LAUNCHER_PATH"
    printf '[dry-run] write %s (with Icon=%s)\n' "$DESKTOP_PATH" "$ICON_PATH"
    return
  fi

  cat >"$LAUNCHER_PATH" <<EOF
#!/usr/bin/env bash
set -euo pipefail
OPT_DIR="\${OPT_DIR:-$OPT_DIR}"
CURRENT_DIR="\${OPT_DIR}/current"
if [[ -x "\${CURRENT_DIR}/.venv/bin/python" ]]; then
  PYTHON_BIN="\${CURRENT_DIR}/.venv/bin/python"
else
  PYTHON_BIN="\${PYTHON315:-$PY315_BIN}"
fi
export PYTHONPATH="\${CURRENT_DIR}/src\${PYTHONPATH:+:\$PYTHONPATH}"
exec "\$PYTHON_BIN" -m read_aloud.main "\$@"
EOF
  chmod +x "$LAUNCHER_PATH"

  log "Installing desktop entry ${DESKTOP_PATH}"
  cat >"$DESKTOP_PATH" <<EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=Read-Aloud v2
Comment=Crash-recoverable Linux desktop audiobook generator
Exec=${LAUNCHER_PATH}
Icon=${ICON_PATH}
Terminal=false
Categories=AudioVideo;Audio;Utility;
StartupWMClass=read-aloud-v2
EOF
  if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database "$APPS_DIR" 2>/dev/null || true
  fi
}

run_smoke_check() {
  log "Running startup smoke check"
  if [[ "$DRY_RUN" -eq 1 ]]; then
    printf '[dry-run] smoke check against %s\n' "$CURRENT_LINK"
    return
  fi

  if [[ -n "${SMOKE_TEST_CMD:-}" ]]; then
    RELEASE_DIR="$RELEASE_DIR" CURRENT_LINK="$CURRENT_LINK" bash -c "$SMOKE_TEST_CMD"
    return
  fi

  local py_bin
  if [[ -x "${CURRENT_LINK}/.venv/bin/python" ]]; then
    py_bin="${CURRENT_LINK}/.venv/bin/python"
  else
    py_bin="$PY315_BIN"
  fi

  [[ -x "$LAUNCHER_PATH" ]] || { err "Launcher not executable: ${LAUNCHER_PATH}"; exit 1; }
  [[ -f "$DESKTOP_PATH" ]] || { err "Desktop entry missing: ${DESKTOP_PATH}"; exit 1; }
  [[ -f "$ICON_PATH" ]] || { err "App icon missing: ${ICON_PATH}"; exit 1; }
  PYTHONPATH="${CURRENT_LINK}/src" "$py_bin" -c "import read_aloud, read_aloud.infrastructure.xdg"
}

prune_old_releases() {
  local keep="$KEEP_RELEASES"
  if ! [[ "$keep" =~ ^[0-9]+$ ]] || [[ "$keep" -lt 1 ]]; then
    keep=1
  fi
  if [[ "$DRY_RUN" -eq 1 ]]; then
    printf '[dry-run] prune old releases in %s (keep=%s)\n' "$RELEASES_DIR" "$keep"
    return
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

main() {
  check_dependencies

  if [[ "$SOURCE_MODE" == "github" ]]; then
    TAG="$(resolve_github_tag)"
    VERSION="${TAG#v}"
  else
    VERSION="$(read_local_version)"
    TAG="v${VERSION}"
  fi
  RELEASE_DIR="${RELEASES_DIR}/${TAG}"
  ICON_PATH="${RELEASE_DIR}/src/read_aloud/ui/assets/read-aloud-v2.png"

  install_release_files "$RELEASE_DIR" "$TAG"
  provision_venvs "$RELEASE_DIR"
  swap_current_symlink "$RELEASE_DIR"
  install_launcher_and_desktop
  run_smoke_check
  prune_old_releases

  log "Successfully installed ${APP_NAME} ${TAG} (source=${SOURCE_MODE})"
}

main
