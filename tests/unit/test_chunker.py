"""Unit tests for deterministic fixed 200-250 char TextChunker."""

from __future__ import annotations

import inspect

import pytest

from read_aloud.domain.chunker import TextChunker
from read_aloud.domain.configs import CHUNK_MAX_CHARS, CHUNK_MIN_CHARS


def test_chunker_bounds_are_locked_without_override() -> None:
    chunker = TextChunker()
    assert chunker.min_chars == CHUNK_MIN_CHARS == 200
    assert chunker.max_chars == CHUNK_MAX_CHARS == 250
    assert list(inspect.signature(TextChunker.__init__).parameters) == ["self"]
    assert list(inspect.signature(TextChunker.chunk).parameters) == ["self", "text"]


@pytest.mark.parametrize(
    ("lang", "text"),
    [
        (
            "uk",
            (
                "Сонце повільно піднімалося над тихим Дніпром у м. Київ, розсипаючи золоті іскри по воді. "
                "Птахи прокинулися у парках і наповнили ранкове повітря дзвінким співом. "
                "Люди поспішали на роботу, тримаючи в руках теплу каву. "
                "Місто жило своїм звичним ритмом, сповненим надій і планів на новий день! "
                "На старій площі годинник пробив восьму годину ранку. "
                "Вітер легенько торкався листя каштанів уздовж широкого бульвару."
            ),
        ),
        (
            "ru",
            (
                "Утро началось с лёгкого тумана над рекой и тихого шелеста листвы. "
                "Вдалеке уже слышались первые голоса прохожих и редкий шум машин. "
                "Старый фонарь на углу улицы наконец погас, уступив место дневному свету. "
                "В маленькой пекарне открылись двери, и по кварталу поплыл аромат свежего хлеба. "
                "День обещал быть ясным, тёплым и удивительно спокойным для середины осени. "
                "Над крышами домов медленно проплывали белые облака."
            ),
        ),
        (
            "en",
            (
                "The morning train glided smoothly along the coastal railway as the fog began to lift. "
                "Passengers looked out toward the harbor, watching fishing boats leave the quiet pier. "
                "A conductor walked down the aisle checking tickets with a calm and practiced smile. "
                "Coffee steamed in paper cups while laptops opened across the folding wooden tables. "
                "By the time the city skyline appeared ahead, the sun had warmed the glass windows. "
                "Everyone gathered their coats before the final announcement echoed through the car."
            ),
        ),
        (
            "de",
            (
                "Der frühe Zug rollte ruhig durch das grüne Tal, während sich der Nebel verzog. "
                "In den kleinen Dörfern öffneten die ersten Bäckereien ihre Türen. "
                "Am Fenster saß eine junge Ingenieurin und las ihre Notizen. "
                "Die Sonne tauchte die alten Kirchtürme in ein warmes goldenes Licht. "
                "Kurz vor dem Hauptbahnhof bremste die Lokomotive über die breite Brücke. "
                "Viele Reisende standen bereits im Gang und bereiteten sich auf den Ausstieg vor."
            ),
        ),
    ],
)
def test_multilingual_prose_preserves_sentences_and_window(lang: str, text: str) -> None:
    chunker = TextChunker()
    first_run = chunker.chunk(text)
    second_run = chunker.chunk(text)

    assert first_run == second_run
    assert len(first_run) >= 2
    for idx, chunk in enumerate(first_run):
        assert chunk.index == idx
        assert len(chunk.text) <= CHUNK_MAX_CHARS
        assert chunk.text[-1] in {".", "!", "?", "…"}
    # Non-final chunks in multi-sentence prose should land near or inside the target window.
    assert any(CHUNK_MIN_CHARS <= len(c.text) <= CHUNK_MAX_CHARS for c in first_run[:-1])
    assert first_run[-1].paragraph_end is True
    assert all(not c.paragraph_end for c in first_run[:-1])


def test_preserves_abbreviations_decimals_dates_and_quoted_dialogue() -> None:
    text = (
        "Зустріч у м. Київ відбулася 10.05.2026 р. о дев'ятій годині ранку, і т.д. за планом. "
        "Dr. Weber measured exactly 3.14 liters, e.g. from the calibrated vessel. "
        "«Привіт!» — сказав він. «Як справи?» Вона усміхнулася…"
    )
    chunker = TextChunker()
    chunks = chunker.chunk(text)
    joined = " ".join(c.text for c in chunks)

    assert "м. Київ" in joined
    assert "10.05.2026" in joined
    assert "3.14" in joined
    assert "Dr. Weber" in joined
    assert "e.g. from" in joined
    assert "«Привіт!» — сказав він." in joined

    # Verify none of these protected tokens were split across chunk boundaries.
    for token in ("м. Київ", "10.05.2026", "3.14", "Dr. Weber", "«Привіт!» — сказав він.", "«Як справи?»"):
        assert any(token in c.text for c in chunks), f"Token was split across chunks: {token}"


def test_oversized_sentence_splits_on_clause_then_word_boundary() -> None:
    clause_sentence = (
        "When the long autumn rain finally settled over the quiet mountain valley, "
        "the travelers gathered inside the warm timber lodge; "
        "they dried their heavy wool coats near the glowing hearth, "
        "shared stories from the northern pass: and planned the route for tomorrow morning — "
        "hoping the mist would clear before sunrise."
    )
    assert len(clause_sentence) > CHUNK_MAX_CHARS

    chunker = TextChunker()
    chunks = chunker.chunk(clause_sentence)
    assert len(chunks) >= 2
    assert all(len(c.text) <= CHUNK_MAX_CHARS for c in chunks)
    # First split should land on a clause punctuation mark.
    assert chunks[0].text[-1] in {",", ";", ":", "—", "–"}

    # Sentence with no clause punctuation must split on word boundaries without cutting words.
    words = [f"word{i:03d}" for i in range(60)]
    no_punct_sentence = " ".join(words) + "."
    assert len(no_punct_sentence) > CHUNK_MAX_CHARS

    word_chunks = chunker.chunk(no_punct_sentence)
    assert len(word_chunks) >= 2
    assert all(len(c.text) <= CHUNK_MAX_CHARS for c in word_chunks)
    reconstructed_words = " ".join(c.text for c in word_chunks).rstrip(".").split()
    assert reconstructed_words == words


def test_paragraph_end_metadata_marks_each_paragraph_boundary() -> None:
    text = (
        "Перший абзац має одне коротке речення.\n\n"
        "Другий абзац теж короткий.\n   \n"
        "Третій абзац завершує текст!"
    )
    chunks = TextChunker().chunk(text)
    assert len(chunks) == 3
    assert [c.paragraph_end for c in chunks] == [True, True, True]
    assert [c.index for c in chunks] == [0, 1, 2]


def test_skips_punctuation_only_chunks_and_preserves_paragraph_end() -> None:
    text = (
        "— Ну ты даёшь, подруга!\n\n"
        "— …\n\n"
        "***\n\n"
        "---\n\n"
        "Я шла, заплетаясь в собственных ногах. «…»\n\n"
        "«…»"
    )
    chunks = TextChunker().chunk(text)
    assert [c.text for c in chunks] == [
        "— Ну ты даёшь, подруга!",
        "Я шла, заплетаясь в собственных ногах.",
    ]
    assert [c.index for c in chunks] == [0, 1]
    assert [c.paragraph_end for c in chunks] == [True, True]


def test_chunker_returns_empty_for_only_punctuation_and_symbols() -> None:
    text = "— …\n\n***\n\n--- !!! ??? «…»"
    assert TextChunker().chunk(text) == []


def test_chunker_preserves_regular_sentence_punctuation_with_words() -> None:
    text = "— Привіт… — сказав він! Ціна: 10.50 грн, чи 100%?"
    chunks = TextChunker().chunk(text)
    assert len(chunks) == 1
    assert chunks[0].text == text
