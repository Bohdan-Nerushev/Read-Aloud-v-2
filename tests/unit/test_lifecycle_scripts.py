"""Unit and sandboxed shell tests for Ubuntu XDG lifecycle scripts."""

from __future__ import annotations

import fcntl
import json
import os
import platform
import subprocess
import sys
import tarfile
import tomllib
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
CURRENT_TAG = f"v{tomllib.loads((REPO_ROOT / 'pyproject.toml').read_text(encoding='utf-8'))['project']['version']}"
SCRIPTS_DIR = REPO_ROOT / "scripts"
ALL_SCRIPTS = (
    SCRIPTS_DIR / "install.sh",
    SCRIPTS_DIR / "update.sh",
    SCRIPTS_DIR / "uninstall.sh",
)


def _make_mock_python(directory: Path, minor: str, *, fail_ssl: bool = False) -> Path:
    """Create a tiny executable wrapper pretending to be Python <minor>."""
    directory.mkdir(parents=True, exist_ok=True)
    script = directory / f"mock_python_{minor}_{'nossl' if fail_ssl else 'ok'}"
    if fail_ssl:
        body = (
            "#!/usr/bin/env bash\n"
            'if [[ "${1:-}" == "-c" && "${2:-}" == *"ssl"* ]]; then\n'
            '  echo "ModuleNotFoundError: No module named \'_ssl\'" >&2\n'
            "  exit 1\n"
            "fi\n"
            f'printf "%s\\n" "{minor}"\n'
        )
    else:
        body = (
            "#!/usr/bin/env bash\n"
            'if [[ "${1:-}" == "-c" && "${2:-}" == *"sys.version_info"* ]]; then\n'
            f'  printf "%s\\n" "{minor}"\n'
            "  exit 0\n"
            "fi\n"
            f'exec "{sys.executable}" "$@"\n'
        )
    script.write_text(body, encoding="utf-8")
    script.chmod(0o755)
    return script


def _sandbox_env(tmp_path: Path) -> dict[str, str]:
    """Build an isolated HOME + XDG environment pointing to tmp_path."""
    home = tmp_path / "home"
    home.mkdir(parents=True, exist_ok=True)
    runtime_dir = tmp_path / "runtime"
    runtime_dir.mkdir(parents=True, exist_ok=True)
    mock_py_dir = tmp_path / "mock_pythons"

    env = os.environ.copy()
    env.update(
        {
            "HOME": str(home),
            "XDG_CONFIG_HOME": str(home / ".config"),
            "XDG_STATE_HOME": str(home / ".local" / "state"),
            "XDG_DATA_HOME": str(home / ".local" / "share"),
            "XDG_CACHE_HOME": str(home / ".cache"),
            "XDG_RUNTIME_DIR": str(runtime_dir),
            "PYTHON315": sys.executable,
            "PYTHON314": str(_make_mock_python(mock_py_dir, "3.14")),
            "PYTHON312": str(_make_mock_python(mock_py_dir, "3.12")),
        }
    )
    env.pop("OPT_DIR", None)
    env.pop("BIN_DIR", None)
    env.pop("SMOKE_TEST_CMD", None)
    env.pop("GITHUB_API_URL", None)
    env.pop("GITHUB_ARCHIVE_BASE", None)
    return env


def _run_script(
    script: Path,
    args: list[str],
    env: dict[str, str],
    *,
    cwd: Path | None = None,
    input_text: str | None = None,
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [str(script), *args],
        cwd=str(cwd or REPO_ROOT),
        env=env,
        input=input_text,
        text=True,
        capture_output=True,
        check=False,
    )


@pytest.mark.parametrize("script", ALL_SCRIPTS, ids=lambda p: p.name)
def test_scripts_executable_and_valid_bash_syntax(script: Path) -> None:
    assert script.is_file(), f"Missing script: {script}"
    assert os.access(script, os.X_OK), f"Script is not executable: {script}"

    result = subprocess.run(
        ["bash", "-n", str(script)],
        text=True,
        capture_output=True,
        check=False,
    )
    assert result.returncode == 0, f"bash -n failed for {script.name}:\n{result.stderr}"


def test_install_dry_run_makes_no_filesystem_changes(tmp_path: Path) -> None:
    env = _sandbox_env(tmp_path)
    home = Path(env["HOME"])

    result = _run_script(SCRIPTS_DIR / "install.sh", ["--local", "--dry-run", "--skip-venvs"], env)
    assert result.returncode == 0, f"stderr:\n{result.stderr}\nstdout:\n{result.stdout}"
    assert "[dry-run]" in result.stdout
    assert not (home / ".local" / "opt" / "read-aloud-v2").exists()
    assert not (home / ".local" / "bin" / "read-aloud-v2").exists()
    assert not (home / ".local" / "share" / "applications" / "read-aloud-v2.desktop").exists()


def test_install_sandboxed_skip_venvs(tmp_path: Path) -> None:
    env = _sandbox_env(tmp_path)
    home = Path(env["HOME"])

    result = _run_script(SCRIPTS_DIR / "install.sh", ["--local", "--skip-venvs"], env)
    assert result.returncode == 0, f"stderr:\n{result.stderr}\nstdout:\n{result.stdout}"

    opt_dir = home / ".local" / "opt" / "read-aloud-v2"
    release_dir = opt_dir / "releases" / CURRENT_TAG
    current_link = opt_dir / "current"
    launcher = home / ".local" / "bin" / "read-aloud-v2"
    desktop = home / ".local" / "share" / "applications" / "read-aloud-v2.desktop"

    assert release_dir.is_dir()
    assert (release_dir / "src" / "read_aloud" / "infrastructure" / "xdg.py").is_file()
    assert current_link.is_symlink()
    assert current_link.resolve() == release_dir.resolve()
    assert launcher.is_file() and os.access(launcher, os.X_OK)
    assert desktop.is_file()
    desktop_text = desktop.read_text(encoding="utf-8")
    assert f"Exec={launcher}" in desktop_text
    assert f"Icon={current_link}/src/read_aloud/ui/assets/read-aloud-v2.png" in desktop_text

    for expected_dir in (
        home / ".config" / "read-aloud-v2",
        home / ".local" / "state" / "read-aloud-v2" / "jobs",
        home / ".local" / "state" / "read-aloud-v2" / "logs",
        home / ".local" / "share" / "read-aloud-v2" / "models",
        home / ".local" / "share" / "read-aloud-v2" / "runtimes",
        home / ".cache" / "read-aloud-v2",
    ):
        assert expected_dir.is_dir(), f"Missing XDG dir: {expected_dir}"


def test_update_refuses_while_instance_lock_is_held(tmp_path: Path) -> None:
    env = _sandbox_env(tmp_path)
    install_res = _run_script(SCRIPTS_DIR / "install.sh", ["--local", "--skip-venvs"], env)
    assert install_res.returncode == 0, install_res.stderr

    lock_path = Path(env["XDG_RUNTIME_DIR"]) / "read-aloud-v2.lock"
    with lock_path.open("a+", encoding="utf-8") as handle:
        fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            update_res = _run_script(
                SCRIPTS_DIR / "update.sh",
                ["--local", "--skip-venvs", "--version", "0.2.0"],
                env,
            )
        finally:
            fcntl.flock(handle.fileno(), fcntl.LOCK_UN)

    assert update_res.returncode != 0
    assert "running" in update_res.stderr.lower()


def test_update_success_and_preserves_state_models_and_final(tmp_path: Path) -> None:
    env = _sandbox_env(tmp_path)
    home = Path(env["HOME"])

    install_res = _run_script(SCRIPTS_DIR / "install.sh", ["--local", "--skip-venvs"], env)
    assert install_res.returncode == 0, install_res.stderr

    state_db = home / ".local" / "state" / "read-aloud-v2" / "state.db"
    state_db.write_bytes(b"sqlite-state-v1")
    model_file = home / ".local" / "share" / "read-aloud-v2" / "models" / "uk_voice.onnx"
    model_file.write_bytes(b"onnx-weights")
    final_dir = tmp_path / "workspace" / "final"
    final_dir.mkdir(parents=True)
    audiobook = final_dir / "chapter1.mp3"
    audiobook.write_bytes(b"mp3-audio-data")

    update_res = _run_script(
        SCRIPTS_DIR / "update.sh",
        ["--local", "--skip-venvs", "--version", "0.2.0"],
        env,
        cwd=final_dir.parent,
    )
    assert update_res.returncode == 0, f"stderr:\n{update_res.stderr}\nstdout:\n{update_res.stdout}"

    opt_dir = home / ".local" / "opt" / "read-aloud-v2"
    assert (opt_dir / "current").resolve() == (opt_dir / "releases" / "v0.2.0").resolve()
    assert state_db.read_bytes() == b"sqlite-state-v1"
    assert model_file.read_bytes() == b"onnx-weights"
    assert audiobook.read_bytes() == b"mp3-audio-data"


def test_update_rolls_back_symlink_and_state_db_on_failed_smoke_test(tmp_path: Path) -> None:
    env = _sandbox_env(tmp_path)
    home = Path(env["HOME"])

    install_res = _run_script(SCRIPTS_DIR / "install.sh", ["--local", "--skip-venvs"], env)
    assert install_res.returncode == 0, install_res.stderr

    opt_dir = home / ".local" / "opt" / "read-aloud-v2"
    original_release = (opt_dir / "releases" / CURRENT_TAG).resolve()

    state_db = home / ".local" / "state" / "read-aloud-v2" / "state.db"
    state_db.write_bytes(b"original-db-bytes")
    model_file = home / ".local" / "share" / "read-aloud-v2" / "models" / "piper.onnx"
    model_file.write_bytes(b"model-bytes")

    # Simulate a broken release that mutates state.db during migration and then fails smoke check.
    failing_env = env.copy()
    failing_env["SMOKE_TEST_CMD"] = 'printf "corrupted-by-bad-migration" > "$STATE_DB"; exit 1'

    update_res = _run_script(
        SCRIPTS_DIR / "update.sh",
        ["--local", "--skip-venvs", "--version", "0.2.0"],
        failing_env,
    )
    assert update_res.returncode != 0
    assert "rolling back" in update_res.stderr.lower()

    assert (opt_dir / "current").resolve() == original_release
    assert state_db.read_bytes() == b"original-db-bytes"
    assert not (opt_dir / "releases" / "v0.2.0").exists()
    assert model_file.read_bytes() == b"model-bytes"


def test_uninstall_keep_data_and_purge_preserve_final_outputs(tmp_path: Path) -> None:
    env = _sandbox_env(tmp_path)
    home = Path(env["HOME"])

    # Install and populate user config, state, models, runtimes, cache, and final/ outputs.
    install_res = _run_script(SCRIPTS_DIR / "install.sh", ["--local", "--skip-venvs"], env)
    assert install_res.returncode == 0, install_res.stderr

    config_file = home / ".config" / "read-aloud-v2" / "settings.json"
    config_file.write_text('{"theme":"dark"}', encoding="utf-8")
    state_db = home / ".local" / "state" / "read-aloud-v2" / "state.db"
    state_db.write_bytes(b"queue-state")
    model_file = home / ".local" / "share" / "read-aloud-v2" / "models" / "voice.onnx"
    model_file.write_bytes(b"voice-weights")
    cache_file = home / ".cache" / "read-aloud-v2" / "cache.bin"
    cache_file.write_bytes(b"cached")

    # Place final/ both inside cwd and inside HOME to verify neither is ever touched.
    work_dir = tmp_path / "work"
    cwd_final_book = work_dir / "final" / "audiobook_cwd.mp3"
    cwd_final_book.parent.mkdir(parents=True)
    cwd_final_book.write_bytes(b"cwd-audiobook")

    home_final_book = home / "final" / "audiobook_home.mp3"
    home_final_book.parent.mkdir(parents=True)
    home_final_book.write_bytes(b"home-audiobook")

    # 1. Default (--keep-data) removes binaries/releases but keeps config, state, models, cache, final/.
    keep_res = _run_script(SCRIPTS_DIR / "uninstall.sh", [], env, cwd=work_dir)
    assert keep_res.returncode == 0, keep_res.stderr
    assert not (home / ".local" / "bin" / "read-aloud-v2").exists()
    assert not (home / ".local" / "share" / "applications" / "read-aloud-v2.desktop").exists()
    assert not (home / ".local" / "opt" / "read-aloud-v2").exists()
    assert config_file.is_file()
    assert state_db.is_file()
    assert model_file.is_file()
    assert cache_file.is_file()
    assert cwd_final_book.read_bytes() == b"cwd-audiobook"
    assert home_final_book.read_bytes() == b"home-audiobook"


def _create_fake_python_tarball(tmp_path: Path, minor: str) -> Path:
    """Build a minimal python-build-standalone-style tar.gz archive for offline tests."""
    arch = platform.machine()
    triple = "aarch64-unknown-linux-gnu" if arch in ("aarch64", "arm64") else "x86_64-unknown-linux-gnu"
    stage = tmp_path / f"stage_{minor}"
    bin_dir = stage / "python" / "bin"
    bin_dir.mkdir(parents=True, exist_ok=True)
    py_script = bin_dir / f"python{minor}"
    py_script.write_text(
        f"#!/usr/bin/env bash\n"
        f'if [[ "${{1:-}}" == "-c" && "${{2:-}}" == *"sys.version_info"* ]]; then\n'
        f'  printf "%s\\n" "{minor}"\n'
        f"  exit 0\n"
        f"fi\n"
        f'exec "{sys.executable}" "$@"\n',
        encoding="utf-8",
    )
    py_script.chmod(0o755)

    archive_name = f"cpython-{minor}.99+20261201-{triple}-install_only_stripped.tar.gz"
    archive_path = tmp_path / archive_name
    with tarfile.open(archive_path, "w:gz") as tf:
        tf.add(stage / "python", arcname="python")
    return archive_path


def test_install_dry_run_missing_python_reports_local_download_without_changes(
    tmp_path: Path,
) -> None:
    env = _sandbox_env(tmp_path)
    env.pop("PYTHON315", None)
    env.pop("PYTHON314", None)
    env.pop("PYTHON312", None)
    env["PYTHON_SEARCH_SYSTEM"] = "0"
    home = Path(env["HOME"])

    result = _run_script(SCRIPTS_DIR / "install.sh", ["--local", "--dry-run", "--skip-venvs"], env)
    assert result.returncode == 0, f"stderr:\n{result.stderr}\nstdout:\n{result.stdout}"
    for minor in ("3.15", "3.14", "3.12"):
        assert f"[dry-run] download standalone Python {minor}" in result.stderr
    assert not (home / ".local" / "share" / "read-aloud-v2" / "runtimes" / "python").exists()
    assert not (home / ".local" / "bin").exists()


def test_install_downloads_missing_python_locally_without_touching_system_bin(
    tmp_path: Path,
) -> None:
    env = _sandbox_env(tmp_path)
    home = Path(env["HOME"])

    tar_314 = _create_fake_python_tarball(tmp_path, "3.14")
    tar_312 = _create_fake_python_tarball(tmp_path, "3.12")
    release_json = tmp_path / "release.json"
    release_json.write_text(
        json.dumps(
            {
                "assets": [
                    {"browser_download_url": tar_314.as_uri()},
                    {"browser_download_url": tar_312.as_uri()},
                ]
            }
        ),
        encoding="utf-8",
    )

    env["PYTHON_SEARCH_SYSTEM"] = "0"
    env.pop("PYTHON314", None)
    env.pop("PYTHON312", None)
    env["PYTHON_STANDALONE_API_URL"] = release_json.as_uri()

    result = _run_script(SCRIPTS_DIR / "install.sh", ["--local", "--skip-venvs"], env)
    assert result.returncode == 0, f"stderr:\n{result.stderr}\nstdout:\n{result.stdout}"

    py314_local = home / ".local" / "share" / "read-aloud-v2" / "runtimes" / "python" / "3.14" / "bin" / "python3.14"
    py312_local = home / ".local" / "share" / "read-aloud-v2" / "runtimes" / "python" / "3.12" / "bin" / "python3.12"
    assert py314_local.is_file() and os.access(py314_local, os.X_OK)
    assert py312_local.is_file() and os.access(py312_local, os.X_OK)

    # Ensure ~/.local/bin contains ONLY the app launcher and never shadows python/python3.
    bin_entries = sorted(p.name for p in (home / ".local" / "bin").iterdir())
    assert bin_entries == ["read-aloud-v2"]

    # Second run must reuse the app-local Pythons without touching the API URL.
    env["PYTHON_STANDALONE_API_URL"] = "file:///nonexistent/should-not-be-fetched.json"
    rerun = _run_script(SCRIPTS_DIR / "install.sh", ["--local", "--skip-venvs"], env)
    assert rerun.returncode == 0, f"stderr:\n{rerun.stderr}\nstdout:\n{rerun.stdout}"


def _create_fake_github_release_tarball(archive_dir: Path, tag: str) -> Path:
    """Create a GitHub-style tag tarball (<repo>-<ver>/...) from the current repo files."""
    archive_dir.mkdir(parents=True, exist_ok=True)
    archive_path = archive_dir / f"{tag}.tar.gz"
    prefix = f"Read-Aloud-v-2-{tag.lstrip('v')}"
    with tarfile.open(archive_path, "w:gz") as tf:
        for item in ("src", "pyproject.toml", "poetry.lock", "poetry.toml", "scripts", "README.md"):
            full = REPO_ROOT / item
            if full.exists():
                tf.add(full, arcname=f"{prefix}/{item}")
    return archive_path


def test_install_and_update_from_github_tags_and_already_up_to_date(tmp_path: Path) -> None:
    env = _sandbox_env(tmp_path)
    home = Path(env["HOME"])
    gh_archives = tmp_path / "gh_tags"
    _create_fake_github_release_tarball(gh_archives, "v0.1.0")
    _create_fake_github_release_tarball(gh_archives, "v0.2.0")

    tags_json = tmp_path / "tags.json"
    tags_json.write_text(json.dumps([{"name": "v0.1.0"}, {"name": "v0.2.0"}]), encoding="utf-8")

    env["GITHUB_API_URL"] = tags_json.as_uri()
    env["GITHUB_ARCHIVE_BASE"] = gh_archives.as_uri()

    # 1. Install pinned v0.1.0 directly from GitHub archive.
    inst = _run_script(SCRIPTS_DIR / "install.sh", ["--version", "0.1.0", "--skip-venvs"], env)
    assert inst.returncode == 0, f"stderr:\n{inst.stderr}\nstdout:\n{inst.stdout}"
    opt_dir = home / ".local" / "opt" / "read-aloud-v2"
    assert (opt_dir / "current").resolve() == (opt_dir / "releases" / "v0.1.0").resolve()

    # 2. Update without --version picks latest GitHub tag (v0.2.0).
    upd = _run_script(SCRIPTS_DIR / "update.sh", ["--skip-venvs"], env)
    assert upd.returncode == 0, f"stderr:\n{upd.stderr}\nstdout:\n{upd.stdout}"
    assert (opt_dir / "current").resolve() == (opt_dir / "releases" / "v0.2.0").resolve()

    # 3. Second update skips with "Already up to date (v0.2.0)".
    upd2 = _run_script(SCRIPTS_DIR / "update.sh", ["--skip-venvs"], env)
    assert upd2.returncode == 0, f"stderr:\n{upd2.stderr}\nstdout:\n{upd2.stdout}"
    assert "already up to date (v0.2.0)" in upd2.stdout.lower()


def test_install_rejects_python_missing_ssl_and_downloads_standalone(tmp_path: Path) -> None:
    env = _sandbox_env(tmp_path)
    home = Path(env["HOME"])

    broken_py314 = _make_mock_python(tmp_path / "broken", "3.14", fail_ssl=True)
    tar_314 = _create_fake_python_tarball(tmp_path, "3.14")
    release_json = tmp_path / "release.json"
    release_json.write_text(
        json.dumps({"assets": [{"browser_download_url": tar_314.as_uri()}]}),
        encoding="utf-8",
    )

    env["PYTHON314"] = str(broken_py314)
    env["PYTHON_SEARCH_SYSTEM"] = "0"
    env["PYTHON_STANDALONE_API_URL"] = release_json.as_uri()

    result = _run_script(SCRIPTS_DIR / "install.sh", ["--local", "--skip-venvs"], env)
    assert result.returncode == 0, f"stderr:\n{result.stderr}\nstdout:\n{result.stdout}"

    py314_local = home / ".local" / "share" / "read-aloud-v2" / "runtimes" / "python" / "3.14" / "bin" / "python3.14"
    assert py314_local.is_file() and os.access(py314_local, os.X_OK)

    # 2. Re-install, then verify --purge without 'yes' aborts without deleting anything.
    reinstall_res = _run_script(SCRIPTS_DIR / "install.sh", ["--local", "--skip-venvs"], env)
    assert reinstall_res.returncode == 0, reinstall_res.stderr

    declined_res = _run_script(
        SCRIPTS_DIR / "uninstall.sh",
        ["--purge"],
        env,
        cwd=work_dir,
        input_text="no\n",
    )
    assert declined_res.returncode != 0
    assert (home / ".local" / "bin" / "read-aloud-v2").exists()
    assert config_file.is_file()

    # 3. --purge --yes removes all app XDG directories while NEVER touching final/.
    purge_res = _run_script(
        SCRIPTS_DIR / "uninstall.sh",
        ["--purge", "--yes"],
        env,
        cwd=work_dir,
    )
    assert purge_res.returncode == 0, purge_res.stderr
    assert not (home / ".local" / "bin" / "read-aloud-v2").exists()
    assert not (home / ".local" / "share" / "applications" / "read-aloud-v2.desktop").exists()
    assert not (home / ".local" / "opt" / "read-aloud-v2").exists()
    assert not (home / ".config" / "read-aloud-v2").exists()
    assert not (home / ".local" / "state" / "read-aloud-v2").exists()
    assert not (home / ".local" / "share" / "read-aloud-v2").exists()
    assert not (home / ".cache" / "read-aloud-v2").exists()
    assert cwd_final_book.read_bytes() == b"cwd-audiobook"
    assert home_final_book.read_bytes() == b"home-audiobook"


def _create_fake_python_tarball(tmp_path: Path, minor: str) -> Path:
    """Build a minimal python-build-standalone-style tar.gz archive for offline tests."""
    arch = platform.machine()
    triple = "aarch64-unknown-linux-gnu" if arch in ("aarch64", "arm64") else "x86_64-unknown-linux-gnu"
    stage = tmp_path / f"stage_{minor}"
    bin_dir = stage / "python" / "bin"
    bin_dir.mkdir(parents=True, exist_ok=True)
    py_script = bin_dir / f"python{minor}"
    py_script.write_text(
        f"#!/usr/bin/env bash\n"
        f'if [[ "${{1:-}}" == "-c" && "${{2:-}}" == *"sys.version_info"* ]]; then\n'
        f'  printf "%s\\n" "{minor}"\n'
        f"  exit 0\n"
        f"fi\n"
        f'exec "{sys.executable}" "$@"\n',
        encoding="utf-8",
    )
    py_script.chmod(0o755)

    archive_name = f"cpython-{minor}.99+20261201-{triple}-install_only_stripped.tar.gz"
    archive_path = tmp_path / archive_name
    with tarfile.open(archive_path, "w:gz") as tf:
        tf.add(stage / "python", arcname="python")
    return archive_path


def test_install_dry_run_missing_python_reports_local_download_without_changes(
    tmp_path: Path,
) -> None:
    env = _sandbox_env(tmp_path)
    env.pop("PYTHON315", None)
    env.pop("PYTHON314", None)
    env.pop("PYTHON312", None)
    env["PYTHON_SEARCH_SYSTEM"] = "0"
    home = Path(env["HOME"])

    result = _run_script(SCRIPTS_DIR / "install.sh", ["--local", "--dry-run", "--skip-venvs"], env)
    assert result.returncode == 0, f"stderr:\n{result.stderr}\nstdout:\n{result.stdout}"
    for minor in ("3.15", "3.14", "3.12"):
        assert f"[dry-run] download standalone Python {minor}" in result.stderr
    assert not (home / ".local" / "share" / "read-aloud-v2" / "runtimes" / "python").exists()
    assert not (home / ".local" / "bin").exists()


def test_install_downloads_missing_python_locally_without_touching_system_bin(
    tmp_path: Path,
) -> None:
    env = _sandbox_env(tmp_path)
    home = Path(env["HOME"])

    tar_314 = _create_fake_python_tarball(tmp_path, "3.14")
    tar_312 = _create_fake_python_tarball(tmp_path, "3.12")
    release_json = tmp_path / "release.json"
    release_json.write_text(
        json.dumps(
            {
                "assets": [
                    {"browser_download_url": tar_314.as_uri()},
                    {"browser_download_url": tar_312.as_uri()},
                ]
            }
        ),
        encoding="utf-8",
    )

    env["PYTHON_SEARCH_SYSTEM"] = "0"
    env.pop("PYTHON314", None)
    env.pop("PYTHON312", None)
    env["PYTHON_STANDALONE_API_URL"] = release_json.as_uri()

    result = _run_script(SCRIPTS_DIR / "install.sh", ["--local", "--skip-venvs"], env)
    assert result.returncode == 0, f"stderr:\n{result.stderr}\nstdout:\n{result.stdout}"

    py314_local = home / ".local" / "share" / "read-aloud-v2" / "runtimes" / "python" / "3.14" / "bin" / "python3.14"
    py312_local = home / ".local" / "share" / "read-aloud-v2" / "runtimes" / "python" / "3.12" / "bin" / "python3.12"
    assert py314_local.is_file() and os.access(py314_local, os.X_OK)
    assert py312_local.is_file() and os.access(py312_local, os.X_OK)

    # Ensure ~/.local/bin contains ONLY the app launcher and never shadows python/python3.
    bin_entries = sorted(p.name for p in (home / ".local" / "bin").iterdir())
    assert bin_entries == ["read-aloud-v2"]

    # Second run must reuse the app-local Pythons without touching the API URL.
    env["PYTHON_STANDALONE_API_URL"] = "file:///nonexistent/should-not-be-fetched.json"
    rerun = _run_script(SCRIPTS_DIR / "install.sh", ["--local", "--skip-venvs"], env)
    assert rerun.returncode == 0, f"stderr:\n{rerun.stderr}\nstdout:\n{rerun.stdout}"


def _create_fake_github_release_tarball(archive_dir: Path, tag: str) -> Path:
    """Create a GitHub-style tag tarball (<repo>-<ver>/...) from the current repo files."""
    archive_dir.mkdir(parents=True, exist_ok=True)
    archive_path = archive_dir / f"{tag}.tar.gz"
    prefix = f"Read-Aloud-v-2-{tag.lstrip('v')}"
    with tarfile.open(archive_path, "w:gz") as tf:
        for item in ("src", "pyproject.toml", "poetry.lock", "poetry.toml", "scripts", "README.md"):
            full = REPO_ROOT / item
            if full.exists():
                tf.add(full, arcname=f"{prefix}/{item}")
    return archive_path


def test_install_and_update_from_github_tags_and_already_up_to_date(tmp_path: Path) -> None:
    env = _sandbox_env(tmp_path)
    home = Path(env["HOME"])
    gh_archives = tmp_path / "gh_tags"
    _create_fake_github_release_tarball(gh_archives, "v0.1.0")
    _create_fake_github_release_tarball(gh_archives, "v0.2.0")

    tags_json = tmp_path / "tags.json"
    tags_json.write_text(json.dumps([{"name": "v0.1.0"}, {"name": "v0.2.0"}]), encoding="utf-8")

    env["GITHUB_API_URL"] = tags_json.as_uri()
    env["GITHUB_ARCHIVE_BASE"] = gh_archives.as_uri()

    # 1. Install pinned v0.1.0 directly from GitHub archive.
    inst = _run_script(SCRIPTS_DIR / "install.sh", ["--version", "0.1.0", "--skip-venvs"], env)
    assert inst.returncode == 0, f"stderr:\n{inst.stderr}\nstdout:\n{inst.stdout}"
    opt_dir = home / ".local" / "opt" / "read-aloud-v2"
    assert (opt_dir / "current").resolve() == (opt_dir / "releases" / "v0.1.0").resolve()

    # 2. Update without --version picks latest GitHub tag (v0.2.0).
    upd = _run_script(SCRIPTS_DIR / "update.sh", ["--skip-venvs"], env)
    assert upd.returncode == 0, f"stderr:\n{upd.stderr}\nstdout:\n{upd.stdout}"
    assert (opt_dir / "current").resolve() == (opt_dir / "releases" / "v0.2.0").resolve()

    # 3. Second update skips with "Already up to date (v0.2.0)".
    upd2 = _run_script(SCRIPTS_DIR / "update.sh", ["--skip-venvs"], env)
    assert upd2.returncode == 0, f"stderr:\n{upd2.stderr}\nstdout:\n{upd2.stdout}"
    assert "already up to date (v0.2.0)" in upd2.stdout.lower()


def test_install_rejects_python_missing_ssl_and_downloads_standalone(tmp_path: Path) -> None:
    env = _sandbox_env(tmp_path)
    home = Path(env["HOME"])

    broken_py314 = _make_mock_python(tmp_path / "broken", "3.14", fail_ssl=True)
    tar_314 = _create_fake_python_tarball(tmp_path, "3.14")
    release_json = tmp_path / "release.json"
    release_json.write_text(
        json.dumps({"assets": [{"browser_download_url": tar_314.as_uri()}]}),
        encoding="utf-8",
    )

    env["PYTHON314"] = str(broken_py314)
    env["PYTHON_SEARCH_SYSTEM"] = "0"
    env["PYTHON_STANDALONE_API_URL"] = release_json.as_uri()

    result = _run_script(SCRIPTS_DIR / "install.sh", ["--local", "--skip-venvs"], env)
    assert result.returncode == 0, f"stderr:\n{result.stderr}\nstdout:\n{result.stdout}"

    py314_local = home / ".local" / "share" / "read-aloud-v2" / "runtimes" / "python" / "3.14" / "bin" / "python3.14"
    assert py314_local.is_file() and os.access(py314_local, os.X_OK)
