"""Unit and UI integration tests for TrustedModelDownloader."""

from __future__ import annotations

import hashlib
import io
import threading
import urllib.request
from pathlib import Path
from typing import Any

import pytest

from read_aloud.infrastructure.models.downloader import (
    CHATTERBOX_MODEL_FILES,
    TRUSTED_EXACT_HOSTS,
    TRUSTED_HOST_SUFFIXES,
    TrustedModelDownloader,
    UntrustedSourceError,
    _TrustedHttpsRedirectHandler,
    build_chatterbox_manifest,
    build_piper_manifest,
    validate_trusted_url,
)


class _FakeResponse:
    def __init__(
        self,
        payload: bytes,
        url: str,
        *,
        etag: str | None = None,
        chunk_delay_event: threading.Event | None = None,
    ) -> None:
        self._buf = io.BytesIO(payload)
        self._url = url
        self._chunk_delay_event = chunk_delay_event
        self.headers: dict[str, str] = {"Content-Length": str(len(payload))}
        if etag is not None:
            self.headers["X-Linked-Etag"] = f'"{etag}"'

    def geturl(self) -> str:
        return self._url

    def read(self, size: int = -1) -> bytes:
        if self._chunk_delay_event is not None:
            self._chunk_delay_event.wait(timeout=2.0)
        return self._buf.read(size)

    def __enter__(self) -> _FakeResponse:
        return self

    def __exit__(self, *_args: object) -> None:
        self._buf.close()


class _FakeOpener:
    def __init__(
        self,
        payloads: dict[str, tuple[bytes, str | None]],
        *,
        final_url_override: str | None = None,
        chunk_delay_event: threading.Event | None = None,
    ) -> None:
        self._payloads = payloads
        self._final_url_override = final_url_override
        self._chunk_delay_event = chunk_delay_event

    def open(self, req: urllib.request.Request, timeout: float = 30.0) -> _FakeResponse:
        del timeout
        url = req.full_url
        data, etag = self._payloads[url]
        return _FakeResponse(
            data,
            self._final_url_override or url,
            etag=etag,
            chunk_delay_event=self._chunk_delay_event,
        )


@pytest.mark.parametrize(
    "url",
    [
        "https://huggingface.co/rhasspy/piper-voices/resolve/main/uk/uk_UA/lada/x_low/uk_UA-lada-x_low.onnx",
        "https://cdn-lfs.huggingface.co/repos/abc/file.bin",
        "https://us.aws.cdn.hf.co/xet-bridge-us/abc/file.onnx",
    ],
)
def test_validate_trusted_url_accepts_official_hf_https(url: str) -> None:
    assert validate_trusted_url(url) == url


@pytest.mark.parametrize(
    "bad_url",
    [
        "http://huggingface.co/rhasspy/piper-voices/resolve/main/a.onnx",
        "file:///etc/passwd",
        "https://evil.example.com/huggingface.co/model.onnx",
        "https://fake-huggingface.co/model.onnx",
        "https://huggingface.co.evil.tld/model.onnx",
    ],
)
def test_validate_trusted_url_rejects_untrusted_or_insecure_urls(bad_url: str) -> None:
    with pytest.raises(UntrustedSourceError):
        validate_trusted_url(bad_url)


def test_redirect_handler_blocks_untrusted_redirect_target() -> None:
    handler = _TrustedHttpsRedirectHandler(
        allowed_exact_hosts=TRUSTED_EXACT_HOSTS,
        allowed_suffixes=TRUSTED_HOST_SUFFIXES,
    )
    req = urllib.request.Request("https://huggingface.co/ResembleAI/chatterbox/resolve/main/ve.pt")
    with pytest.raises(UntrustedSourceError):
        handler.redirect_request(req, None, 302, "Found", {}, "https://evil.example.com/malware.bin")
    with pytest.raises(UntrustedSourceError):
        handler.redirect_request(req, None, 302, "Found", {}, "http://huggingface.co/downgrade.bin")


def test_build_manifests_and_reject_invalid_piper_voice() -> None:
    piper_specs = build_piper_manifest("uk_UA-ukrainian_tts-medium")
    assert [s.filename for s in piper_specs] == [
        "uk_UA-ukrainian_tts-medium.onnx",
        "uk_UA-ukrainian_tts-medium.onnx.json",
    ]
    assert all(s.url.startswith("https://huggingface.co/rhasspy/piper-voices/resolve/main/uk/uk_UA/ukrainian_tts/medium/") for s in piper_specs)

    with pytest.raises(ValueError):
        build_piper_manifest("../etc/passwd")
    with pytest.raises(ValueError):
        build_piper_manifest("uk_UA-bad/voice-medium")

    chatterbox_specs = build_chatterbox_manifest()
    assert tuple(s.filename for s in chatterbox_specs) == CHATTERBOX_MODEL_FILES
    assert all(s.url.startswith("https://huggingface.co/ResembleAI/chatterbox/resolve/main/") for s in chatterbox_specs)


def test_downloader_verifies_sha256_and_writes_atomically(tmp_path: Path) -> None:
    specs = build_piper_manifest("uk_UA-lada-x_low")
    onnx_bytes = b"fake-onnx-model-payload"
    json_bytes = b'{"sample_rate": 22050}'
    payloads = {
        specs[0].url: (onnx_bytes, hashlib.sha256(onnx_bytes).hexdigest()),
        specs[1].url: (json_bytes, hashlib.sha256(json_bytes).hexdigest()),
    }
    downloader = TrustedModelDownloader(
        tmp_path / "models",
        opener=_FakeOpener(payloads),  # type: ignore[arg-type]
    )

    done = threading.Event()
    progress_events: list[tuple[int, str]] = []
    finished_dirs: list[Path] = []
    errors: list[str] = []

    downloader.start_download(
        "piper",
        {"voice": "uk_UA-lada-x_low"},
        on_progress=lambda pct, detail: progress_events.append((pct, detail)),
        on_finished=lambda path: (finished_dirs.append(path), done.set()),
        on_failed=lambda err: (errors.append(err), done.set()),
    )

    assert done.wait(timeout=5.0)
    assert errors == []
    assert finished_dirs == [tmp_path / "models" / "piper"]
    assert (tmp_path / "models" / "piper" / "uk_UA-lada-x_low.onnx").read_bytes() == onnx_bytes
    assert (tmp_path / "models" / "piper" / "uk_UA-lada-x_low.onnx.json").read_bytes() == json_bytes
    assert not list((tmp_path / "models" / "piper").glob("*.tmp"))
    assert progress_events[-1][0] == 100


def test_downloader_rejects_sha256_mismatch_and_cleans_tmp(tmp_path: Path) -> None:
    specs = build_piper_manifest("uk_UA-lada-x_low")
    payloads = {
        specs[0].url: (b"tampered-bytes", "0" * 64),
        specs[1].url: (b"{}", hashlib.sha256(b"{}").hexdigest()),
    }
    downloader = TrustedModelDownloader(
        tmp_path / "models",
        opener=_FakeOpener(payloads),  # type: ignore[arg-type]
    )

    done = threading.Event()
    finished: list[Path] = []
    errors: list[str] = []

    downloader.start_download(
        "piper",
        {"voice": "uk_UA-lada-x_low"},
        on_progress=lambda _p, _d: None,
        on_finished=lambda path: (finished.append(path), done.set()),
        on_failed=lambda err: (errors.append(err), done.set()),
    )

    assert done.wait(timeout=5.0)
    assert finished == []
    assert len(errors) == 1 and "checksum mismatch" in errors[0].lower()
    piper_dir = tmp_path / "models" / "piper"
    assert not (piper_dir / "uk_UA-lada-x_low.onnx").exists()
    assert not list(piper_dir.glob("*.tmp"))


def test_downloader_cancel_stops_transfer_and_cleans_tmp(tmp_path: Path) -> None:
    specs = build_piper_manifest("uk_UA-lada-x_low")
    gate = threading.Event()
    payloads = {
        specs[0].url: (b"x" * 1024, None),
        specs[1].url: (b"{}", None),
    }
    downloader = TrustedModelDownloader(
        tmp_path / "models",
        opener=_FakeOpener(payloads, chunk_delay_event=gate),  # type: ignore[arg-type]
    )

    finished: list[Path] = []
    errors: list[str] = []

    downloader.start_download(
        "piper",
        {"voice": "uk_UA-lada-x_low"},
        on_progress=lambda _p, _d: None,
        on_finished=finished.append,
        on_failed=errors.append,
    )
    downloader.cancel_download("piper")
    gate.set()
    downloader.cancel_all()

    assert finished == []
    assert errors == []
    piper_dir = tmp_path / "models" / "piper"
    assert not (piper_dir / "uk_UA-lada-x_low.onnx").exists()
    assert not list(piper_dir.glob("*.tmp"))


def test_main_window_download_button_wires_to_trusted_downloader(
    qtbot: Any,
    tmp_path: Path,
) -> None:
    from read_aloud.ui.main_window import MainWindow
    from read_aloud.ui.presenter import AppPresenter

    specs = build_piper_manifest("uk_UA-ukrainian_tts-medium")
    onnx_bytes = b"valid-onnx-bytes"
    json_bytes = b'{"audio": {"sample_rate": 22050}}'
    payloads = {
        specs[0].url: (onnx_bytes, hashlib.sha256(onnx_bytes).hexdigest()),
        specs[1].url: (json_bytes, hashlib.sha256(json_bytes).hexdigest()),
    }
    downloader = TrustedModelDownloader(
        tmp_path / "models",
        opener=_FakeOpener(payloads),  # type: ignore[arg-type]
    )
    presenter = AppPresenter(model_downloader=downloader)
    window = MainWindow(presenter=presenter)
    qtbot.addWidget(window)

    window.select_engine("piper")
    panel = window.current_engine_panel()
    assert panel is not None
    weights_widget = getattr(panel, "weights_widget")

    weights_widget.download_button.click()
    qtbot.waitUntil(lambda: weights_widget.is_valid and not weights_widget.is_downloading, timeout=5000)

    assert weights_widget.weights_dir == tmp_path / "models" / "piper"
    assert (tmp_path / "models" / "piper" / "uk_UA-ukrainian_tts-medium.onnx").is_file()


def test_redirect_handler_captures_x_linked_etag_and_ignores_cdn_etag() -> None:
    from read_aloud.infrastructure.models.downloader import _extract_sha256_header

    real_sha = hashlib.sha256(b"real-onnx-payload").hexdigest()
    xet_cas_hash = "6" * 64
    handler = _TrustedHttpsRedirectHandler(
        allowed_exact_hosts=TRUSTED_EXACT_HOSTS,
        allowed_suffixes=TRUSTED_HOST_SUFFIXES,
    )
    handler.reset_linked_sha256()
    req = urllib.request.Request(
        "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/amy/low/en_US-amy-low.onnx"
    )
    handler.redirect_request(
        req,
        None,
        302,
        "Found",
        {"X-Linked-Etag": f'"{real_sha}"'},
        "https://us.aws.cdn.hf.co/xet-bridge-us/abc/file",
    )
    assert handler.get_linked_sha256() == real_sha
    # Final CDN response ETag (XetHub CAS hash) must NOT be treated as file SHA-256.
    assert _extract_sha256_header({"ETag": f'"{xet_cas_hash}"'}) is None


@pytest.mark.parametrize("engine_id", ["piper", "chatterbox"])
def test_main_window_download_and_delete_weights_flow_for_piper_and_chatterbox(
    qtbot: Any,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    engine_id: str,
) -> None:
    from read_aloud.ui.dialogs.delete_weights_dialog import DeleteWeightsDialog
    from read_aloud.ui.main_window import MainWindow
    from read_aloud.ui.presenter import AppPresenter

    if engine_id == "piper":
        specs = build_piper_manifest("uk_UA-ukrainian_tts-medium")
    else:
        specs = build_chatterbox_manifest()

    payloads = {
        spec.url: (
            f"payload-{idx}".encode(),
            hashlib.sha256(f"payload-{idx}".encode()).hexdigest(),
        )
        for idx, spec in enumerate(specs)
    }
    downloader = TrustedModelDownloader(
        tmp_path / "models",
        opener=_FakeOpener(payloads),  # type: ignore[arg-type]
    )
    presenter = AppPresenter(model_downloader=downloader)
    window = MainWindow(presenter=presenter)
    qtbot.addWidget(window)
    window.show()

    window.select_engine(engine_id)
    panel = window.current_engine_panel()
    assert panel is not None
    weights_widget = getattr(panel, "weights_widget")

    # Initial state: short label + Download Weights visible, Delete Weights hidden
    assert weights_widget.path_label.full_text() == "Not downloaded"
    assert weights_widget.download_button.isVisible()
    assert not weights_widget.delete_button.isVisible()

    # Download weights -> button switches to Delete Weights
    weights_widget.download_button.click()
    qtbot.waitUntil(
        lambda: weights_widget.is_valid and not weights_widget.is_downloading,
        timeout=5000,
    )
    assert not weights_widget.download_button.isVisible()
    assert weights_widget.delete_button.isVisible()
    target_dir = tmp_path / "models" / engine_id
    for spec in specs:
        assert (target_dir / spec.filename).is_file()

    # Cancelling warning dialog keeps weights and Delete Weights button
    monkeypatch.setattr(
        DeleteWeightsDialog,
        "exec",
        lambda self: DeleteWeightsDialog.DialogCode.Rejected,
    )
    weights_widget.delete_button.click()
    assert weights_widget.is_valid
    assert weights_widget.delete_button.isVisible()
    for spec in specs:
        assert (target_dir / spec.filename).is_file()

    # Confirming warning dialog removes files and restores Download Weights button
    monkeypatch.setattr(
        DeleteWeightsDialog,
        "exec",
        lambda self: DeleteWeightsDialog.DialogCode.Accepted,
    )
    weights_widget.delete_button.click()
    assert not weights_widget.is_valid
    assert weights_widget.download_button.isVisible()
    assert not weights_widget.delete_button.isVisible()
    assert weights_widget.path_label.full_text() == "Not downloaded"
    for spec in specs:
        assert not (target_dir / spec.filename).exists()
