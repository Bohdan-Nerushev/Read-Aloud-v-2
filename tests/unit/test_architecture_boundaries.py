"""AST architecture boundary tests for domain/ and application/ layers."""

from __future__ import annotations

import ast
from dataclasses import fields
from pathlib import Path

from read_aloud.domain.configs import CHUNK_MAX_CHARS, CHUNK_MIN_CHARS, AppConfig, ExportConfig
from read_aloud.domain.models import JobStatus

SRC_ROOT = Path(__file__).resolve().parents[2] / "src" / "read_aloud"

FORBIDDEN_IMPORTS = frozenset(
    {
        "PySide6",
        "shiboken6",
        "torch",
        "torchaudio",
        "piper",
        "onnxruntime",
        "chatterbox",
        "edge_tts",
        "pynvml",
        "pydub",
    }
)


def _iter_imported_modules(py_file: Path) -> set[str]:
    tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
    imported: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imported.add(alias.name)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported.add(node.module)
    return imported


def test_domain_and_application_have_zero_ui_or_tts_sdk_imports() -> None:
    for layer in ("domain", "application"):
        layer_dir = SRC_ROOT / layer
        assert layer_dir.is_dir()
        for py_file in sorted(layer_dir.rglob("*.py")):
            imported = _iter_imported_modules(py_file)
            for mod in imported:
                top_level = mod.split(".")[0]
                assert top_level not in FORBIDDEN_IMPORTS, (
                    f"{py_file} imports forbidden module '{mod}'"
                )
                assert not mod.startswith("read_aloud.ui"), (
                    f"{py_file} violates Hexagonal boundary by importing '{mod}'"
                )
                assert not mod.startswith("read_aloud.infrastructure"), (
                    f"{py_file} violates Hexagonal boundary by importing '{mod}'"
                )


def test_domain_configs_lock_chunk_bounds_without_override() -> None:
    assert CHUNK_MIN_CHARS == 200
    assert CHUNK_MAX_CHARS == 250

    for cfg_cls in (AppConfig, ExportConfig):
        field_names = {f.name.lower() for f in fields(cfg_cls)}
        assert not any("chunk" in name for name in field_names), (
            f"{cfg_cls.__name__} must not expose chunk-size overrides: {field_names}"
        )


def test_job_status_contains_all_required_states() -> None:
    expected = {
        "QUEUED",
        "RUNNING",
        "PAUSED",
        "POST_PROCESSING",
        "CANCELLING",
        "COMPLETED",
        "CANCELLED",
        "FAILED",
    }
    assert {status.value for status in JobStatus} == expected
