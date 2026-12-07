"""Chatterbox Multilingual TTS plugin and isolated Python 3.12 GPU pipeline."""

from read_aloud.infrastructure.tts.chatterbox.pipeline import ChatterboxPipeline
from read_aloud.infrastructure.tts.chatterbox.plugin import (
    CHATTERBOX_SUPPORTED_LANGUAGES,
    ChatterboxPlugin,
)

__all__ = ["CHATTERBOX_SUPPORTED_LANGUAGES", "ChatterboxPipeline", "ChatterboxPlugin"]
