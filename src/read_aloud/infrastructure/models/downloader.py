"""Secure background model weights downloader from official HuggingFace repos.

Enforces HTTPS-only transfers, a strict trusted-host allowlist on both initial
requests and every HTTP redirect, path confinement inside XdgPaths.models_dir,
optional SHA-256 verification via HuggingFace X-Linked-Etag headers, and atomic
.tmp -> os.replace writes with instant cancellation cleanup.
"""

from __future__ import annotations

import hashlib
import logging
import os
import re
import ssl
import threading
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Final

TRUSTED_EXACT_HOSTS: Final[frozenset[str]] = frozenset(
    {
        "huggingface.co",
        "hf.co",
    }
)
TRUSTED_HOST_SUFFIXES: Final[tuple[str, ...]] = (
    ".huggingface.co",
    ".hf.co",
)

PIPER_HF_BASE: Final[str] = "https://huggingface.co/rhasspy/piper-voices/resolve/main"
CHATTERBOX_HF_BASE: Final[str] = "https://huggingface.co/ResembleAI/chatterbox/resolve/main"

# Official file list required by ChatterboxMultilingualTTS.from_local() (chatterbox-tts 0.1.7).
CHATTERBOX_MODEL_FILES: Final[tuple[str, ...]] = (
    "ve.pt",
    "t3_mtl23ls_v2.safetensors",
    "s3gen.pt",
    "grapheme_mtl_merged_expanded_v1.json",
    "conds.pt",
    "Cangjie5_TC.json",
)

_PIPER_VOICE_RE: Final[re.Pattern[str]] = re.compile(
    r"^(?P<lang>[a-z]{2,3})_(?P<region>[A-Z]{2})-(?P<speaker>[A-Za-z0-9_]+)-(?P<quality>[A-Za-z0-9_]+)$"
)
_SHA256_HEX_RE: Final[re.Pattern[str]] = re.compile(r"^[0-9a-f]{64}$")
_CHUNK_BYTES: Final[int] = 65_536
_USER_AGENT: Final[str] = "Read-Aloud-v2/0.1 (trusted-weights-downloader)"
_logger = logging.getLogger("read_aloud")


class UntrustedSourceError(ValueError):
    """Raised when a download or redirect URL fails HTTPS or host allowlist checks."""


class _DownloadCancelled(Exception):
    """Internal control-flow exception raised when a user cancels an active download."""


@dataclass(frozen=True, slots=True)
class DownloadFileSpec:
    """Single remote file to download into a local filename."""

    url: str
    filename: str
    expected_sha256: str | None = None


def validate_trusted_url(
    url: str,
    *,
    allowed_exact_hosts: frozenset[str] = TRUSTED_EXACT_HOSTS,
    allowed_suffixes: tuple[str, ...] = TRUSTED_HOST_SUFFIXES,
) -> str:
    """Validate that url uses HTTPS and points exclusively to a trusted host."""
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme.lower() != "https":
        raise UntrustedSourceError(f"Only HTTPS downloads are permitted, got scheme '{parsed.scheme}'.")
    host = (parsed.hostname or "").strip().lower()
    if not host:
        raise UntrustedSourceError("Download URL is missing a hostname.")
    if host in allowed_exact_hosts or any(host.endswith(suffix) for suffix in allowed_suffixes):
        return url
    raise UntrustedSourceError(f"Untrusted download host '{host}' is not in the allowlist.")


def build_piper_manifest(voice: str, *, base_url: str = PIPER_HF_BASE) -> tuple[DownloadFileSpec, ...]:
    """Build official rhasspy/piper-voices download manifest for a validated Piper voice ID."""
    clean_voice = voice.strip()
    match = _PIPER_VOICE_RE.match(clean_voice)
    if not match:
        raise ValueError(
            f"Invalid Piper voice identifier '{voice}'. "
            "Expected format '<lang>_<REGION>-<speaker>-<quality>'."
        )
    lang = match.group("lang")
    locale = f"{lang}_{match.group('region')}"
    speaker = match.group("speaker")
    quality = match.group("quality")
    prefix = f"{base_url.rstrip('/')}/{lang}/{locale}/{speaker}/{quality}/{clean_voice}"
    return (
        DownloadFileSpec(url=f"{prefix}.onnx", filename=f"{clean_voice}.onnx"),
        DownloadFileSpec(url=f"{prefix}.onnx.json", filename=f"{clean_voice}.onnx.json"),
    )


def build_chatterbox_manifest(
    *,
    base_url: str = CHATTERBOX_HF_BASE,
) -> tuple[DownloadFileSpec, ...]:
    """Build official ResembleAI/chatterbox download manifest for multilingual weights."""
    root = base_url.rstrip("/")
    return tuple(
        DownloadFileSpec(url=f"{root}/{fname}", filename=fname)
        for fname in CHATTERBOX_MODEL_FILES
    )


def missing_piper_voice_files(target_dir: Path, voice: str) -> tuple[str, ...]:
    """Return required Piper voice filenames missing or empty in target_dir."""
    clean_voice = voice.strip()
    if not clean_voice:
        return ()
    required = (f"{clean_voice}.onnx", f"{clean_voice}.onnx.json")
    if not target_dir.is_dir():
        return required
    missing: list[str] = []
    for fname in required:
        candidate = target_dir / fname
        if not candidate.is_file() or candidate.stat().st_size <= 0:
            missing.append(fname)
    return tuple(missing)


def missing_chatterbox_files(target_dir: Path) -> tuple[str, ...]:
    """Return required Chatterbox shared multilingual filenames missing or empty in target_dir."""
    if not target_dir.is_dir():
        return CHATTERBOX_MODEL_FILES
    missing: list[str] = []
    for fname in CHATTERBOX_MODEL_FILES:
        candidate = target_dir / fname
        if not candidate.is_file() or candidate.stat().st_size <= 0:
            missing.append(fname)
    return tuple(missing)


def _safe_target_path(target_dir: Path, filename: str) -> Path:
    """Resolve filename strictly inside target_dir, rejecting traversal or subdirectories."""
    if not filename or "/" in filename or "\\" in filename or filename in {".", ".."}:
        raise ValueError(f"Invalid target filename: '{filename}'")
    root = target_dir.resolve()
    dest = (root / filename).resolve()
    if not dest.is_relative_to(root):
        raise ValueError(f"Target path escapes models directory: '{filename}'")
    return dest


def _extract_sha256_header(headers: Any) -> str | None:
    """Extract 64-char SHA-256 digest from HuggingFace X-Linked-Etag header.

    Note: CDN ETag headers after redirect (e.g. XetHub CAS hashes) are NOT file SHA-256
    digests and must not be treated as SHA-256 checksums.
    """
    if headers is None:
        return None
    for header_name in ("X-Linked-Etag", "x-linked-etag"):
        raw = headers.get(header_name)
        if not raw:
            continue
        cleaned = str(raw).strip().strip('"').strip("'").lower()
        if cleaned.startswith("w/"):
            cleaned = cleaned[2:].strip().strip('"')
        if _SHA256_HEX_RE.match(cleaned):
            return cleaned
    return None


class _TrustedHttpsRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Redirect handler that validates redirect targets and captures X-Linked-Etag SHA-256."""

    def __init__(
        self,
        *,
        allowed_exact_hosts: frozenset[str],
        allowed_suffixes: tuple[str, ...],
    ) -> None:
        super().__init__()
        self._allowed_exact_hosts = allowed_exact_hosts
        self._allowed_suffixes = allowed_suffixes
        self._tls = threading.local()

    def reset_linked_sha256(self) -> None:
        self._tls.linked_sha256 = None

    def get_linked_sha256(self) -> str | None:
        return getattr(self._tls, "linked_sha256", None)

    def redirect_request(
        self,
        req: urllib.request.Request,
        fp: Any,
        code: int,
        msg: str,
        headers: Any,
        newurl: str,
    ) -> urllib.request.Request | None:
        resolved = urllib.parse.urljoin(req.full_url, newurl)
        validate_trusted_url(
            resolved,
            allowed_exact_hosts=self._allowed_exact_hosts,
            allowed_suffixes=self._allowed_suffixes,
        )
        linked_sha = _extract_sha256_header(headers)
        if linked_sha is not None:
            self._tls.linked_sha256 = linked_sha
        return super().redirect_request(req, fp, code, msg, headers, resolved)


class TrustedModelDownloader:
    """Downloads Piper and Chatterbox weights into ~/.local/share/read-aloud-v2/models/."""

    def __init__(
        self,
        models_dir: Path,
        *,
        timeout_sec: float = 30.0,
        opener: urllib.request.OpenerDirector | None = None,
        allowed_exact_hosts: frozenset[str] = TRUSTED_EXACT_HOSTS,
        allowed_suffixes: tuple[str, ...] = TRUSTED_HOST_SUFFIXES,
    ) -> None:
        self._models_dir = models_dir
        self._timeout_sec = timeout_sec
        self._allowed_exact_hosts = allowed_exact_hosts
        self._allowed_suffixes = allowed_suffixes
        self._redirect_handler: _TrustedHttpsRedirectHandler | None = None
        self._opener = opener or self._build_secure_opener()
        self._lock = threading.Lock()
        self._cancel_events: dict[str, threading.Event] = {}
        self._threads: dict[str, threading.Thread] = {}
        self._active_targets: dict[str, str] = {}

    @property
    def models_dir(self) -> Path:
        return self._models_dir

    def _build_secure_opener(self) -> urllib.request.OpenerDirector:
        ssl_context = ssl.create_default_context()
        self._redirect_handler = _TrustedHttpsRedirectHandler(
            allowed_exact_hosts=self._allowed_exact_hosts,
            allowed_suffixes=self._allowed_suffixes,
        )
        return urllib.request.build_opener(
            urllib.request.HTTPSHandler(context=ssl_context),
            self._redirect_handler,
        )

    def delete_weights(self, engine_id: str, options: dict[str, Any]) -> None:
        """Delete downloaded weight files for the given engine/voice strictly within models_dir."""
        self.cancel_download(engine_id)
        target_dir, files = self._resolve_plan(engine_id, options)
        if not target_dir.exists() or not target_dir.is_dir():
            return
        for spec in files:
            dest = _safe_target_path(target_dir, spec.filename)
            dest.unlink(missing_ok=True)
            dest.with_name(f"{dest.name}.tmp").unlink(missing_ok=True)

    def is_downloading(self, engine_id: str) -> bool:
        with self._lock:
            thread = self._threads.get(engine_id)
            return thread is not None and thread.is_alive()

    def active_download_target(self, engine_id: str) -> str | None:
        with self._lock:
            thread = self._threads.get(engine_id)
            if thread is None or not thread.is_alive():
                return None
            return self._active_targets.get(engine_id)

    def cancel_download(self, engine_id: str) -> None:
        with self._lock:
            event = self._cancel_events.get(engine_id)
            if event is not None:
                event.set()

    def cancel_all(self) -> None:
        with self._lock:
            for event in self._cancel_events.values():
                event.set()
            threads = list(self._threads.values())
        for thread in threads:
            thread.join(timeout=2.0)

    def start_download(
        self,
        engine_id: str,
        options: dict[str, Any],
        *,
        on_progress: Callable[[int, str], None],
        on_finished: Callable[[Path], None],
        on_failed: Callable[[str], None],
    ) -> None:
        if self.is_downloading(engine_id):
            return

        try:
            target_dir, files = self._resolve_plan(engine_id, options)
        except Exception as exc:
            _logger.error(
                "Model download plan failed",
                extra={"engine_id": engine_id, "error": str(exc)},
            )
            on_failed(str(exc))
            return

        cancel_event = threading.Event()
        target_label = str(options.get("voice", "")).strip() if engine_id == "piper" else "shared"
        thread = threading.Thread(
            target=self._run_download,
            args=(engine_id, target_dir, files, cancel_event, on_progress, on_finished, on_failed),
            name=f"weights-download-{engine_id}",
            daemon=True,
        )
        with self._lock:
            self._cancel_events[engine_id] = cancel_event
            self._threads[engine_id] = thread
            self._active_targets[engine_id] = target_label
        thread.start()

    def _resolve_plan(
        self,
        engine_id: str,
        options: dict[str, Any],
    ) -> tuple[Path, tuple[DownloadFileSpec, ...]]:
        if engine_id == "piper":
            voice = str(options.get("voice", "")).strip()
            if not voice:
                raise ValueError("Select a Piper voice before downloading weights.")
            return self._models_dir / "piper", build_piper_manifest(voice)

        if engine_id == "chatterbox":
            return self._models_dir / "chatterbox", build_chatterbox_manifest()

        raise ValueError(f"Automatic weight download is not supported for engine '{engine_id}'.")

    def _run_download(
        self,
        engine_id: str,
        target_dir: Path,
        files: Sequence[DownloadFileSpec],
        cancel_event: threading.Event,
        on_progress: Callable[[int, str], None],
        on_finished: Callable[[Path], None],
        on_failed: Callable[[str], None],
    ) -> None:
        try:
            target_dir.mkdir(parents=True, exist_ok=True)
            total_files = max(1, len(files))
            _logger.info(
                "Model download started",
                extra={"engine_id": engine_id, "file_count": len(files)},
            )

            for idx, spec in enumerate(files):
                if cancel_event.is_set():
                    raise _DownloadCancelled()

                validate_trusted_url(
                    spec.url,
                    allowed_exact_hosts=self._allowed_exact_hosts,
                    allowed_suffixes=self._allowed_suffixes,
                )
                dest = _safe_target_path(target_dir, spec.filename)
                if dest.is_file() and dest.stat().st_size > 0:
                    pct = int(((idx + 1) / total_files) * 100)
                    on_progress(pct, f"Verified existing {spec.filename} ({idx + 1}/{total_files})")
                    continue

                self._download_single_file(
                    spec=spec,
                    dest=dest,
                    file_index=idx,
                    total_files=total_files,
                    cancel_event=cancel_event,
                    on_progress=on_progress,
                )

            if cancel_event.is_set():
                raise _DownloadCancelled()

            _logger.info(
                "Model download completed",
                extra={"engine_id": engine_id, "file_count": len(files)},
            )
            on_progress(100, "Model weights downloaded and verified")
            on_finished(target_dir)
        except _DownloadCancelled:
            _logger.info("Model download cancelled", extra={"engine_id": engine_id})
            return
        except Exception as exc:
            _logger.error(
                "Model download failed",
                extra={"engine_id": engine_id, "error": str(exc)},
            )
            on_failed(f"Download failed: {exc}")
        finally:
            with self._lock:
                if self._cancel_events.get(engine_id) is cancel_event:
                    self._cancel_events.pop(engine_id, None)
                    self._threads.pop(engine_id, None)
                    self._active_targets.pop(engine_id, None)

    def _download_single_file(
        self,
        *,
        spec: DownloadFileSpec,
        dest: Path,
        file_index: int,
        total_files: int,
        cancel_event: threading.Event,
        on_progress: Callable[[int, str], None],
    ) -> None:
        req = urllib.request.Request(
            spec.url,
            headers={"User-Agent": _USER_AGENT},
        )
        tmp_path = dest.with_name(f"{dest.name}.tmp")
        hasher = hashlib.sha256()

        try:
            if self._redirect_handler is not None:
                self._redirect_handler.reset_linked_sha256()
            with self._opener.open(req, timeout=self._timeout_sec) as response:
                final_url = getattr(response, "geturl", lambda: spec.url)()
                validate_trusted_url(
                    final_url,
                    allowed_exact_hosts=self._allowed_exact_hosts,
                    allowed_suffixes=self._allowed_suffixes,
                )
                expected_sha = (
                    spec.expected_sha256
                    or _extract_sha256_header(getattr(response, "headers", None))
                    or (
                        self._redirect_handler.get_linked_sha256()
                        if self._redirect_handler is not None
                        else None
                    )
                )
                content_length_raw = (
                    response.headers.get("Content-Length")
                    if getattr(response, "headers", None) is not None
                    else None
                )
                total_bytes = (
                    int(content_length_raw)
                    if content_length_raw and str(content_length_raw).isdigit()
                    else 0
                )

                downloaded = 0
                base_pct = (file_index / total_files) * 100.0
                span_pct = 100.0 / total_files

                with tmp_path.open("wb") as handle:
                    while True:
                        if cancel_event.is_set():
                            raise _DownloadCancelled()
                        chunk = response.read(_CHUNK_BYTES)
                        if not chunk:
                            break
                        handle.write(chunk)
                        hasher.update(chunk)
                        downloaded += len(chunk)

                        if total_bytes > 0:
                            file_frac = min(1.0, downloaded / total_bytes)
                            pct = int(base_pct + file_frac * span_pct)
                            mb_done = downloaded / (1024 * 1024)
                            mb_total = total_bytes / (1024 * 1024)
                            detail = (
                                f"Downloading {spec.filename} "
                                f"({file_index + 1}/{total_files}) — "
                                f"{mb_done:.1f}/{mb_total:.1f} MB"
                            )
                        else:
                            pct = int(base_pct)
                            detail = f"Downloading {spec.filename} ({file_index + 1}/{total_files})..."
                        on_progress(min(99, pct), detail)

                    handle.flush()
                    os.fsync(handle.fileno())

                if downloaded == 0:
                    raise ValueError(f"Downloaded empty file for {spec.filename}.")

                if expected_sha is not None:
                    actual_sha = hasher.hexdigest().lower()
                    if actual_sha != expected_sha.lower():
                        raise ValueError(
                            f"SHA-256 checksum mismatch for {spec.filename} "
                            f"(expected {expected_sha[:12]}..., got {actual_sha[:12]}...)."
                        )

                os.replace(tmp_path, dest)
        except Exception:
            if tmp_path.exists():
                tmp_path.unlink(missing_ok=True)
            raise
