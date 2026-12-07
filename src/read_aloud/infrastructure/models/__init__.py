"""Trusted local TTS model weights downloader package."""

from read_aloud.infrastructure.models.downloader import (
    CHATTERBOX_MODEL_FILES,
    TRUSTED_HOST_SUFFIXES,
    DownloadFileSpec,
    TrustedModelDownloader,
    UntrustedSourceError,
    build_chatterbox_manifest,
    build_piper_manifest,
    validate_trusted_url,
)

__all__ = [
    "CHATTERBOX_MODEL_FILES",
    "TRUSTED_HOST_SUFFIXES",
    "DownloadFileSpec",
    "TrustedModelDownloader",
    "UntrustedSourceError",
    "build_chatterbox_manifest",
    "build_piper_manifest",
    "validate_trusted_url",
]
