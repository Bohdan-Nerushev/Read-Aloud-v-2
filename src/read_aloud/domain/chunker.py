"""Pure deterministic sentence-preserving text chunker locked to 200-250 chars."""

from __future__ import annotations

import re
from typing import Final

from read_aloud.domain.configs import CHUNK_MAX_CHARS, CHUNK_MIN_CHARS
from read_aloud.domain.models import Chunk

_PARAGRAPH_SPLIT_RE: Final[re.Pattern[str]] = re.compile(r"\n\s*\n+")
_WHITESPACE_RE: Final[re.Pattern[str]] = re.compile(r"\s+")
_CLOSING_CHARS: Final[frozenset[str]] = frozenset({'"', "'", "»", "”", "’", ")", "]"})
_SENTENCE_END_CHARS: Final[frozenset[str]] = frozenset({".", "!", "?", "…"})
_DIALOGUE_DASHES: Final[frozenset[str]] = frozenset({"—", "–", "-"})
_CLAUSE_PUNCT: Final[frozenset[str]] = frozenset({",", ";", ":", "—", "–"})

# Common Ukrainian, Russian, English, and German abbreviations (lowercase, trailing dot included).
_ABBREVIATIONS: Final[frozenset[str]] = frozenset(
    {
        # Ukrainian / Russian
        "м.",
        "с.",
        "вул.",
        "просп.",
        "буд.",
        "кв.",
        "р.",
        "рр.",
        "ст.",
        "т.",
        "т.д.",
        "т.п.",
        "т.ін.",
        "т.ч.",
        "н.е.",
        "див.",
        "пор.",
        "напр.",
        "прим.",
        "проф.",
        "акад.",
        "доц.",
        "ім.",
        "млн.",
        "млрд.",
        "тис.",
        "грн.",
        "коп.",
        "г.",
        "кг.",
        "см.",
        "мм.",
        "км.",
        "сек.",
        "хв.",
        "год.",
        "обл.",
        "п.",
        "д-р.",
        # English
        "mr.",
        "mrs.",
        "ms.",
        "dr.",
        "prof.",
        "sr.",
        "jr.",
        "st.",
        "vs.",
        "etc.",
        "e.g.",
        "i.e.",
        "fig.",
        "no.",
        "vol.",
        "pp.",
        "inc.",
        "ltd.",
        "co.",
        "corp.",
        # German
        "hr.",
        "fr.",
        "z.b.",
        "u.a.",
        "d.h.",
        "bzw.",
        "usw.",
        "ca.",
        "nr.",
        "str.",
        "abs.",
        "vgl.",
        "mio.",
        "mrd.",
        "tel.",
        "geb.",
        "gest.",
    }
)


def has_speakable_text(text: str) -> bool:
    """Return True if text contains at least one alphanumeric character for TTS synthesis."""
    return any(ch.isalnum() for ch in text)


class TextChunker:
    """Deterministic sentence-preserving chunker locked to CHUNK_MIN_CHARS..CHUNK_MAX_CHARS."""

    min_chars: Final[int] = CHUNK_MIN_CHARS
    max_chars: Final[int] = CHUNK_MAX_CHARS

    def __init__(self) -> None:
        pass

    def chunk(self, text: str) -> list[Chunk]:
        """Split validated text into deterministic chunks preserving sentences and paragraphs."""
        normalized = text.replace("\r\n", "\n").replace("\r", "\n").strip()
        if not normalized:
            return []

        raw_paragraphs = _PARAGRAPH_SPLIT_RE.split(normalized)
        chunks: list[Chunk] = []

        for raw_para in raw_paragraphs:
            para = _WHITESPACE_RE.sub(" ", raw_para).strip()
            if not para or not has_speakable_text(para):
                continue

            para_texts = self._chunk_paragraph(para)
            for idx_in_para, chunk_text in enumerate(para_texts):
                is_para_end = idx_in_para == len(para_texts) - 1
                chunks.append(
                    Chunk(
                        index=len(chunks),
                        text=chunk_text,
                        paragraph_end=is_para_end,
                    )
                )

        return chunks

    def _chunk_paragraph(self, paragraph: str) -> list[str]:
        sentences = _split_sentences(paragraph)
        segments: list[str] = []
        for sentence in sentences:
            if not has_speakable_text(sentence):
                continue
            if len(sentence) <= self.max_chars:
                segments.append(sentence)
            else:
                segments.extend(
                    part
                    for part in _split_oversized_sentence(sentence, self.max_chars)
                    if has_speakable_text(part)
                )

        packed: list[str] = []
        current = ""
        for seg in segments:
            if not current:
                current = seg
                continue
            if len(current) + 1 + len(seg) <= self.max_chars:
                current = f"{current} {seg}"
            else:
                packed.append(current)
                current = seg

        if current:
            packed.append(current)
        return packed


def _split_sentences(paragraph: str) -> list[str]:
    """Split a paragraph into complete sentences without breaking abbreviations, numbers, or quotes."""
    sentences: list[str] = []
    start = 0
    length = len(paragraph)
    i = 0

    while i < length:
        ch = paragraph[i]
        if ch not in _SENTENCE_END_CHARS:
            i += 1
            continue

        # Consume consecutive sentence punctuation (e.g., "...", "?!", "!!").
        punct_end = i
        while punct_end + 1 < length and paragraph[punct_end + 1] in _SENTENCE_END_CHARS:
            punct_end += 1

        # Consume closing quotes/brackets attached to the sentence.
        end = punct_end
        while end + 1 < length and paragraph[end + 1] in _CLOSING_CHARS:
            end += 1

        next_idx = end + 1
        # A sentence boundary requires end-of-paragraph or whitespace after the punctuation/quote.
        if next_idx < length and not paragraph[next_idx].isspace():
            i = next_idx
            continue

        if _should_keep_together(paragraph, i, punct_end, end):
            i = next_idx
            continue

        sentence = paragraph[start : end + 1].strip()
        if sentence:
            sentences.append(sentence)

        while next_idx < length and paragraph[next_idx].isspace():
            next_idx += 1
        start = next_idx
        i = next_idx

    tail = paragraph[start:].strip()
    if tail:
        sentences.append(tail)
    return sentences


def _should_keep_together(paragraph: str, punct_start: int, punct_end: int, end: int) -> bool:
    """Return True if the punctuation at punct_start..punct_end should NOT end a sentence."""
    length = len(paragraph)
    next_non_space = _next_non_space_index(paragraph, end + 1)
    if next_non_space is None:
        return False

    # Keep quoted dialogue attached to dialogue tag: «Привіт!» — сказав він.
    if end > punct_end and paragraph[next_non_space] in _DIALOGUE_DASHES:
        return True

    # Only a single period can be an abbreviation or initial.
    if paragraph[punct_start : punct_end + 1] != ".":
        return False

    token = _extract_preceding_token(paragraph, punct_end)
    lower_token = token.lower()

    if lower_token in _ABBREVIATIONS:
        return True

    # Single-letter initial like "Т." or "J." (uppercase letter + dot).
    if len(token) == 2 and token[0].isalpha() and token[0].isupper():
        return True

    # Dotted multi-part abbreviation like "т.д.", "e.g.", "z.B.".
    if token.count(".") >= 2 and all(len(part) <= 3 for part in token.rstrip(".").split(".")):
        return True

    # If the very next word starts with a lowercase letter after a period, it is unlikely a new sentence.
    if next_non_space < length and paragraph[next_non_space].islower():
        return True

    return False


def _next_non_space_index(text: str, index: int) -> int | None:
    length = len(text)
    while index < length and text[index].isspace():
        index += 1
    return index if index < length else None


def _extract_preceding_token(text: str, dot_index: int) -> str:
    start = dot_index
    while start > 0 and not text[start - 1].isspace():
        start -= 1
    return text[start : dot_index + 1].lstrip('("\'«“‘[')


def _split_oversized_sentence(sentence: str, max_chars: int) -> list[str]:
    """Split a sentence > max_chars on clause punctuation first, then word boundaries."""
    parts: list[str] = []
    remaining = sentence.strip()

    while len(remaining) > max_chars:
        split_at = _find_clause_split(remaining, max_chars)
        if split_at is None:
            split_at = _find_word_split(remaining, max_chars)
        if split_at is None:
            # Single token longer than max_chars: never split inside a word.
            break

        head = remaining[:split_at].strip()
        tail = remaining[split_at:].strip()
        if not head or not tail:
            break
        parts.append(head)
        remaining = tail

    if remaining:
        parts.append(remaining)
    return parts


def _find_clause_split(text: str, max_chars: int) -> int | None:
    """Find rightmost clause boundary (, ; : — –) within max_chars followed by whitespace."""
    for idx in range(min(max_chars, len(text)) - 1, 0, -1):
        ch = text[idx]
        if ch in _CLAUSE_PUNCT and idx + 1 < len(text) and text[idx + 1].isspace():
            return idx + 1
    return None


def _find_word_split(text: str, max_chars: int) -> int | None:
    """Find rightmost whitespace boundary within max_chars."""
    idx = text.rfind(" ", 0, max_chars + 1)
    if idx > 0:
        return idx
    # If the first word itself exceeds max_chars, split after that word rather than inside it.
    first_space = text.find(" ")
    return first_space if first_space > 0 else None
