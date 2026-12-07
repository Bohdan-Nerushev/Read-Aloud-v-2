"""Verified Piper TTS language and voice catalog from official rhasspy/piper-voices."""

from __future__ import annotations

from typing import Final

# Ordered target languages verified against rhasspy/piper-voices voices.json.
PIPER_LANGUAGE_NAMES: Final[dict[str, str]] = {
    "en": "English",
    "uk": "Ukrainian",
    "de": "German",
    "ru": "Russian",
    "fr": "French",
    "es": "Spanish",
    "it": "Italian",
}

PIPER_VOICES_BY_LANGUAGE: Final[dict[str, tuple[str, ...]]] = {
    "en": (
        "en_US-lessac-medium",
        "en_US-lessac-high",
        "en_US-lessac-low",
        "en_US-amy-medium",
        "en_US-amy-low",
        "en_US-ryan-high",
        "en_US-ryan-medium",
        "en_US-ryan-low",
        "en_GB-alan-medium",
        "en_GB-alan-low",
        "en_GB-alba-medium",
        "en_GB-aru-medium",
        "en_GB-cori-high",
        "en_GB-cori-medium",
        "en_GB-jenny_dioco-medium",
        "en_GB-northern_english_male-medium",
        "en_GB-semaine-medium",
        "en_GB-southern_english_female-low",
        "en_GB-vctk-medium",
        "en_US-arctic-medium",
        "en_US-bryce-medium",
        "en_US-danny-low",
        "en_US-hfc_female-medium",
        "en_US-hfc_male-medium",
        "en_US-hifi_tts_92-medium",
        "en_US-joe-medium",
        "en_US-john-medium",
        "en_US-kathleen-low",
        "en_US-kathleen-medium",
        "en_US-kristin-medium",
        "en_US-kusal-medium",
        "en_US-l2arctic-medium",
        "en_US-libritts-high",
        "en_US-libritts_r-medium",
        "en_US-ljspeech-high",
        "en_US-ljspeech-medium",
        "en_US-mike-medium",
        "en_US-norman-medium",
        "en_US-reza_ibrahim-medium",
        "en_US-sam-medium",
    ),
    "uk": (
        "uk_UA-ukrainian_tts-medium",
        "uk_UA-lada-medium",
        "uk_UA-lada-x_low",
        "uk_UA-mykyta-high",
        "uk_UA-oleksa-high",
        "uk_UA-tetiana-high",
    ),
    "de": (
        "de_DE-thorsten-medium",
        "de_DE-thorsten-high",
        "de_DE-thorsten-low",
        "de_DE-thorsten_emotional-medium",
        "de_DE-eva_k-x_low",
        "de_DE-karlsson-low",
        "de_DE-kerstin-low",
        "de_DE-kerstin-medium",
        "de_DE-mls-medium",
        "de_DE-pavoque-low",
        "de_DE-ramona-low",
    ),
    "ru": (
        "ru_RU-denis-medium",
        "ru_RU-dmitri-medium",
        "ru_RU-irina-medium",
        "ru_RU-ruslan-medium",
    ),
    "fr": (
        "fr_FR-siwis-medium",
        "fr_FR-siwis-low",
        "fr_FR-tom-medium",
        "fr_FR-gilles-low",
        "fr_FR-mls-medium",
        "fr_FR-mls_1840-low",
        "fr_FR-upmc-medium",
    ),
    "es": (
        "es_ES-davefx-medium",
        "es_ES-carlfm-x_low",
        "es_ES-mls_10246-low",
        "es_ES-mls_9972-low",
        "es_ES-sharvard-medium",
        "es_AR-daniela-high",
        "es_MX-ald-medium",
        "es_MX-ald-x_low",
        "es_MX-claude-high",
    ),
    "it": (
        "it_IT-paola-medium",
        "it_IT-riccardo-x_low",
        "it_IT-serena-high",
        "it_IT-serena-medium",
    ),
}

PIPER_SUPPORTED_LANGUAGES: Final[tuple[str, ...]] = tuple(PIPER_LANGUAGE_NAMES.keys())

_VOICE_TO_LANG: Final[dict[str, str]] = {
    voice: lang
    for lang, voices in PIPER_VOICES_BY_LANGUAGE.items()
    for voice in voices
}


def format_piper_voice_label(lang_code: str, voice_id: str) -> str:
    """Format a Piper voice item as '<Language>-(<voice>)'."""
    lang_name = PIPER_LANGUAGE_NAMES.get(lang_code, lang_code)
    return f"{lang_name}-({voice_id})"


def language_for_piper_voice(voice_id: str) -> str | None:
    """Resolve the language code for a Piper voice identifier."""
    clean = voice_id.strip()
    if clean in _VOICE_TO_LANG:
        return _VOICE_TO_LANG[clean]
    prefix = clean.split("_", 1)[0].lower()
    return prefix if prefix in PIPER_VOICES_BY_LANGUAGE else None
