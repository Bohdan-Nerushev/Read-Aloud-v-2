"""Microsoft Edge TTS plugin and daemon asyncio pipeline."""

from read_aloud.infrastructure.tts.edge.pipeline import EdgePipeline, classify_edge_error
from read_aloud.infrastructure.tts.edge.plugin import EDGE_SUPPORTED_LANGUAGES, EdgePlugin

__all__ = ["EDGE_SUPPORTED_LANGUAGES", "EdgePipeline", "EdgePlugin", "classify_edge_error"]
