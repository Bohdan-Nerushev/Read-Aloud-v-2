"""Pluggable TTS engine settings panels and registry."""

from read_aloud.ui.engine_panels.base import EngineSettingsPanel
from read_aloud.ui.engine_panels.chatterbox_panel import (
    CHATTERBOX_LANGUAGES,
    ChatterboxSettingsPanel,
)
from read_aloud.ui.engine_panels.edge_panel import EdgeSettingsPanel
from read_aloud.ui.engine_panels.piper_panel import PiperSettingsPanel
from read_aloud.ui.engine_panels.registry import (
    EngineSettingsRegistry,
    create_default_registry,
)

__all__ = [
    "CHATTERBOX_LANGUAGES",
    "ChatterboxSettingsPanel",
    "EdgeSettingsPanel",
    "EngineSettingsPanel",
    "EngineSettingsRegistry",
    "PiperSettingsPanel",
    "create_default_registry",
]
