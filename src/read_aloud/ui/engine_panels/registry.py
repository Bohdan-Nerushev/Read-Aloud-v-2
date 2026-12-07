"""Open/Closed registry mapping engine_id to EngineSettingsPanel factories."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from PySide6.QtWidgets import QWidget

from read_aloud.ui.engine_panels.base import EngineSettingsPanel
from read_aloud.ui.engine_panels.chatterbox_panel import ChatterboxSettingsPanel
from read_aloud.ui.engine_panels.edge_panel import EdgeSettingsPanel
from read_aloud.ui.engine_panels.piper_panel import PiperSettingsPanel

PanelFactory = Callable[[QWidget | None], EngineSettingsPanel]


@dataclass(frozen=True, slots=True)
class RegisteredEnginePanel:
    """Metadata and factory for a registered engine settings panel."""

    engine_id: str
    display_name: str
    factory: PanelFactory


class EngineSettingsRegistry:
    """Registry allowing new TTS engine panels to be added without editing MainWindow."""

    def __init__(self) -> None:
        self._entries: dict[str, RegisteredEnginePanel] = {}

    def register(
        self,
        engine_id: str,
        display_name: str,
        factory: PanelFactory,
    ) -> None:
        """Register or replace an engine settings panel factory by engine_id."""
        if not engine_id.strip():
            raise ValueError("engine_id must be a non-empty string")
        self._entries[engine_id] = RegisteredEnginePanel(
            engine_id=engine_id,
            display_name=display_name,
            factory=factory,
        )

    def has_engine(self, engine_id: str) -> bool:
        return engine_id in self._entries

    def registered_engines(self) -> list[tuple[str, str]]:
        """Return ordered (engine_id, display_name) pairs."""
        return [(e.engine_id, e.display_name) for e in self._entries.values()]

    def create_panel(
        self,
        engine_id: str,
        parent: QWidget | None = None,
    ) -> EngineSettingsPanel:
        if engine_id not in self._entries:
            raise KeyError(f"Unknown engine panel: {engine_id!r}")
        return self._entries[engine_id].factory(parent)


def create_default_registry() -> EngineSettingsRegistry:
    """Create the default registry with Piper, Chatterbox, and Edge panels."""
    registry = EngineSettingsRegistry()
    registry.register(
        PiperSettingsPanel.engine_id,
        PiperSettingsPanel.display_name,
        PiperSettingsPanel,
    )
    registry.register(
        ChatterboxSettingsPanel.engine_id,
        ChatterboxSettingsPanel.display_name,
        ChatterboxSettingsPanel,
    )
    registry.register(
        EdgeSettingsPanel.engine_id,
        EdgeSettingsPanel.display_name,
        EdgeSettingsPanel,
    )
    return registry
