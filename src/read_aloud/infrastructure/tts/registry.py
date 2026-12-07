"""Open/Closed TTS engine plugin registry with entry_points discovery."""

from __future__ import annotations

from importlib import metadata
from typing import Final

from read_aloud.domain.ports import TtsEnginePlugin

ENTRY_POINT_GROUP: Final[str] = "read_aloud.tts_engines"


class EngineRegistry:
    """Registry for built-in and externally discovered TTS engine plugins."""

    def __init__(self) -> None:
        self._plugins: dict[str, TtsEnginePlugin] = {}

    def register(self, plugin: TtsEnginePlugin) -> None:
        if isinstance(plugin, type) or not isinstance(plugin, TtsEnginePlugin):
            raise TypeError(f"Plugin {plugin!r} does not implement TtsEnginePlugin.")
        engine_id = plugin.engine_id.strip()
        if not engine_id:
            raise ValueError("Plugin engine_id must be a non-empty string.")
        self._plugins[engine_id] = plugin

    def unregister(self, engine_id: str) -> None:
        self._plugins.pop(engine_id, None)

    def has(self, engine_id: str) -> bool:
        return engine_id in self._plugins

    def get(self, engine_id: str) -> TtsEnginePlugin:
        try:
            return self._plugins[engine_id]
        except KeyError as exc:
            raise KeyError(f"Unknown TTS engine: {engine_id}") from exc

    def list_plugins(self) -> list[TtsEnginePlugin]:
        return list(self._plugins.values())

    def list_engine_ids(self) -> list[str]:
        return list(self._plugins.keys())

    def discover_entry_points(self, group: str = ENTRY_POINT_GROUP) -> list[TtsEnginePlugin]:
        """Discover and register plugins advertised via importlib.metadata entry_points."""
        discovered: list[TtsEnginePlugin] = []
        for entry_point in metadata.entry_points(group=group):
            loaded = entry_point.load()
            plugin = loaded() if isinstance(loaded, type) or (callable(loaded) and not isinstance(loaded, TtsEnginePlugin)) else loaded
            self.register(plugin)
            discovered.append(plugin)
        return discovered
