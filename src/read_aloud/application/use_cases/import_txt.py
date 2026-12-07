"""Use case for validating, decoding, and deterministically chunking a TXT file."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from read_aloud.domain.chunker import TextChunker
from read_aloud.domain.errors import ValidationError
from read_aloud.domain.models import Chunk


class ValidatedTextLike(Protocol):
    """Structural contract for validated text returned by an injected TXT reader."""

    @property
    def path(self) -> Path: ...

    @property
    def encoding(self) -> str: ...

    @property
    def text(self) -> str: ...


@dataclass(frozen=True, slots=True)
class ImportedText:
    """Validated TXT content paired with its deterministic 200-250 char chunks."""

    source_path: Path
    source_name: str
    encoding: str
    text: str
    chunks: list[Chunk]


class ImportTxtUseCase:
    """Validates a plain-text file and produces deterministic chunks without modifying state."""

    def __init__(
        self,
        txt_reader: Callable[[Path], ValidatedTextLike],
        chunker: TextChunker | None = None,
    ) -> None:
        self._txt_reader = txt_reader
        self._chunker = chunker if chunker is not None else TextChunker()

    def execute(self, path: Path) -> ImportedText:
        validated = self._txt_reader(path)
        chunks = self._chunker.chunk(validated.text)
        if not chunks:
            raise ValidationError(f"File '{path.name}' produced no speakable text chunks.")

        return ImportedText(
            source_path=validated.path,
            source_name=validated.path.name,
            encoding=validated.encoding,
            text=validated.text,
            chunks=chunks,
        )
