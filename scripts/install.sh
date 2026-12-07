#!/usr/bin/env bash
set -euo pipefail

APP_NAME="read-aloud-v2"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

DRY_RUN=0
SKIP_VENVS=0
VERSION_OVERRIDE=""

usage() {
  cat <<'EOF'
Usage: scripts/install.sh [OPTIONS]

Install Read-Aloud v2 into user-local Ubuntu XDG directories.

Options:
  --dry-run          Verify dependencies and print actions without writing files
  --skip-venvs       Skip provisioning main, Piper (Py 3.14), and Chatterbox (Py 3.12) venvs
  --version <X.Y.Z>  Override release version (default: read from pyproject.toml)
  -h, --help         Show this help message
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --dry-run) DRY_RUN=1; shift ;;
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
MODELS_DIR="${DATA_DIR}/models"

OPT_DIR="${OPT_DIR:-$HOME/.local/opt/${APP_NAME}}"
RELEASES_DIR="${OPT_DIR}/releases"
CURRENT_LINK="${OPT_DIR}/current"
BIN_DIR="${BIN_DIR:-$HOME/.local/bin}"
LAUNCHER_PATH="${BIN_DIR}/${APP_NAME}"
APPS_DIR="${XDG_DATA_HOME}/applications"
DESKTOP_PATH="${APPS_DIR}/${APP_NAME}.desktop"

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

check_python_minor() {
  local bin="$1"
  local expected="$2"
  [[ -x "$bin" ]] || return 1
  local actual
  actual="$("$bin" -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")' 2>/dev/null || true)"
  [[ "$actual" == "$expected" ]]
}

find_python315() {
  local candidate
  if [[ -n "${PYTHON315:-}" ]] && check_python_minor "$PYTHON315" "3.15"; then
    printf '%s\n' "$PYTHON315"; return 0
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
  for candidate in "${PYTHON314:-}" "/usr/local/bin/python3.14" "$(command -v python3.14 2>/dev/null || true)"; do
    if [[ -n "$candidate" ]] && check_python_minor "$candidate" "3.14"; then
      printf '%s\n' "$candidate"; return 0
    fi
  done
  return 1
}

find_python312() {
  local candidate
  for candidate in "${PYTHON312:-}" "/usr/bin/python3.12" "$(command -v python3.12 2>/dev/null || true)"; do
    if [[ -n "$candidate" ]] && check_python_minor "$candidate" "3.12"; then
      printf '%s\n' "$candidate"; return 0
    fi
  done
  return 1
}

check_dependencies() {
  local missing_cmds=()
  local missing_pkgs=()
  local missing_pythons=()

  for cmd in ffmpeg ffprobe; do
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

  PY315_BIN="$(find_python315 || true)"
  PY314_BIN="$(find_python314 || true)"
  PY312_BIN="$(find_python312 || true)"

  [[ -n "$PY315_BIN" ]] || missing_pythons+=("Python 3.15 (set PYTHON315 or install via Poetry)")
  [[ -n "$PY314_BIN" ]] || missing_pythons+=("Python 3.14 (/usr/local/bin/python3.14 or python3.14)")
  [[ -n "$PY312_BIN" ]] || missing_pythons+=("Python 3.12 (/usr/bin/python3.12 or python3.12)")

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
  if [[ ${#missing_pythons[@]} -gt 0 ]]; then
    err "Missing required Python runtimes:"
    for item in "${missing_pythons[@]}"; do
      err "  - $item"
    done
    has_error=1
  fi

  if [[ "$has_error" -ne 0 ]]; then
    exit 1
  fi

  log "Verified dependencies: ffmpeg, ffprobe, Qt/XCB & espeak-ng libs"
  log "Verified runtimes: Py3.15=${PY315_BIN}, Py3.14=${PY314_BIN}, Py3.12=${PY312_BIN}"
}

install_release_files() {
  local release_dir="$1"
  log "Installing release payload into ${release_dir}"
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
    run_cmd "$PY315_BIN" -m venv "${release_dir}/.venv"
    run_cmd "${release_dir}/.venv/bin/pip" install --upgrade pip
    run_cmd "${release_dir}/.venv/bin/pip" install "$release_dir"
  fi

  local piper_venv="${RUNTIMES_DIR}/piper/venv"
  log "Provisioning isolated Piper worker venv (Python 3.14) at ${piper_venv}"
  run_cmd mkdir -p "${RUNTIMES_DIR}/piper"
  run_cmd "$PY314_BIN" -m venv "$piper_venv"
  run_cmd "${piper_venv}/bin/pip" install --upgrade pip
  run_cmd "${piper_venv}/bin/pip" install "piper-tts==1.9.0" "onnxruntime==1.32.0"

  local chatterbox_venv="${RUNTIMES_DIR}/chatterbox/venv"
  log "Provisioning isolated Chatterbox worker venv (Python 3.12) at ${chatterbox_venv}"
  run_cmd mkdir -p "${RUNTIMES_DIR}/chatterbox"
  run_cmd "$PY312_BIN" -m venv "$chatterbox_venv"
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
    printf '[dry-run] write %s\n' "$DESKTOP_PATH"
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
Type=Application
Name=Read-Aloud v2
Comment=Crash-recoverable Linux desktop audiobook generator
Exec=${LAUNCHER_PATH}
Terminal=false
Categories=AudioVideo;Audio;Utility;
StartupWMClass=read-aloud-v2
EOF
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
  PYTHONPATH="${CURRENT_LINK}/src" "$py_bin" -c "import read_aloud, read_aloud.infrastructure.xdg"
}

main() {
  check_dependencies
  VERSION="$(read_version)"
  RELEASE_DIR="${RELEASES_DIR}/v${VERSION}"

  install_release_files "$RELEASE_DIR"
  provision_venvs "$RELEASE_DIR"
  swap_current_symlink "$RELEASE_DIR"
  install_launcher_and_desktop
  run_smoke_check

  log "Successfully installed ${APP_NAME} v${VERSION}"
}

main
