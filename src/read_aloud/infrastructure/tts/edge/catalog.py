"""Verified Microsoft Edge TTS language and voice catalog for target languages."""

from __future__ import annotations

from typing import Final

# Ordered target languages verified against live edge_tts.list_voices().
EDGE_LANGUAGE_NAMES: Final[dict[str, str]] = {
    "en": "English",
    "uk": "Ukrainian",
    "de": "German",
    "ru": "Russian",
    "fr": "French",
    "es": "Spanish",
    "it": "Italian",
}

EDGE_VOICES_BY_LANGUAGE: Final[dict[str, tuple[str, ...]]] = {
    "en": (
        "en-US-AriaNeural",
        "en-US-GuyNeural",
        "en-US-EmmaMultilingualNeural",
        "en-US-AndrewMultilingualNeural",
        "en-US-AvaMultilingualNeural",
        "en-US-BrianMultilingualNeural",
        "en-AU-NatashaNeural",
        "en-AU-WilliamMultilingualNeural",
        "en-CA-ClaraNeural",
        "en-CA-LiamNeural",
        "en-GB-LibbyNeural",
        "en-GB-MaisieNeural",
        "en-GB-RyanNeural",
        "en-GB-SoniaNeural",
        "en-GB-ThomasNeural",
        "en-HK-SamNeural",
        "en-HK-YanNeural",
        "en-IE-ConnorNeural",
        "en-IE-EmilyNeural",
        "en-IN-NeerjaExpressiveNeural",
        "en-IN-NeerjaNeural",
        "en-IN-PrabhatNeural",
        "en-KE-AsiliaNeural",
        "en-KE-ChilembaNeural",
        "en-NG-AbeoNeural",
        "en-NG-EzinneNeural",
        "en-NZ-MitchellNeural",
        "en-NZ-MollyNeural",
        "en-PH-JamesNeural",
        "en-PH-RosaNeural",
        "en-SG-LunaNeural",
        "en-SG-WayneNeural",
        "en-TZ-ElimuNeural",
        "en-TZ-ImaniNeural",
        "en-US-AnaNeural",
        "en-US-AndrewNeural",
        "en-US-AvaNeural",
        "en-US-BrianNeural",
        "en-US-ChristopherNeural",
        "en-US-EmmaNeural",
        "en-US-EricNeural",
        "en-US-JennyNeural",
        "en-US-MichelleNeural",
        "en-US-RogerNeural",
        "en-US-SteffanNeural",
        "en-ZA-LeahNeural",
        "en-ZA-LukeNeural",
    ),
    "uk": (
        "uk-UA-OstapNeural",
        "uk-UA-PolinaNeural",
    ),
    "de": (
        "de-DE-ChristophNeural",
        "de-DE-TanjaNeural",
        "de-AT-IngridNeural",
        "de-AT-JonasNeural",
        "de-CH-JanNeural",
        "de-CH-LeniNeural",
    ),
    "ru": (
        "ru-RU-DmitryNeural",
        "ru-RU-SvetlanaNeural",
    ),
    "fr": (
        "fr-FR-YvesNeural",
        "fr-FR-YvetteNeural",
        "fr-BE-CharlineNeural",
        "fr-BE-GerardNeural",
        "fr-CA-AntoineNeural",
        "fr-CA-JeanNeural",
        "fr-CA-SylvieNeural",
        "fr-CA-ThierryNeural",
        "fr-CH-ArianeNeural",
        "fr-CH-FabriceNeural",
    ),
    "es": (
        "es-ES-AlvaroNeural",
        "es-ES-ElviraNeural",
        "es-ES-XimenaNeural",
        "es-AR-ElenaNeural",
        "es-AR-TomasNeural",
        "es-BO-MarceloNeural",
        "es-BO-SofiaNeural",
        "es-CL-CatalinaNeural",
        "es-CL-LorenzoNeural",
        "es-CO-GonzaloNeural",
        "es-CO-SalomeNeural",
        "es-CR-JuanNeural",
        "es-CR-MariaNeural",
        "es-CU-BelkysNeural",
        "es-CU-ManuelNeural",
        "es-DO-EmilioNeural",
        "es-DO-RamonaNeural",
        "es-EC-AndreaNeural",
        "es-EC-LuisNeural",
        "es-GQ-JavierNeural",
        "es-GQ-TeresaNeural",
        "es-GT-AndresNeural",
        "es-GT-MartaNeural",
        "es-HN-CarlosNeural",
        "es-HN-KarlaNeural",
        "es-MX-DaliaNeural",
        "es-MX-JorgeNeural",
        "es-NI-FedericoNeural",
        "es-NI-YolandaNeural",
        "es-PA-MargaritaNeural",
        "es-PA-RobertoNeural",
        "es-PE-AlexNeural",
        "es-PE-CamilaNeural",
        "es-PR-KarinaNeural",
        "es-PR-VictorNeural",
        "es-PY-MarioNeural",
        "es-PY-TaniaNeural",
        "es-SV-LorenaNeural",
        "es-SV-RodrigoNeural",
        "es-US-AlonsoNeural",
        "es-US-PalomaNeural",
        "es-UY-MateoNeural",
        "es-UY-ValentinaNeural",
        "es-VE-PaolaNeural",
        "es-VE-SebastianNeural",
    ),
    "it": (
        "it-IT-DiegoNeural",
        "it-IT-ElsaNeural",
        "it-IT-GiuseppeMultilingualNeural",
        "it-IT-IsabellaNeural",
    ),
}

EDGE_SUPPORTED_LANGUAGES: Final[tuple[str, ...]] = tuple(EDGE_LANGUAGE_NAMES.keys())

_VOICE_TO_LANG: Final[dict[str, str]] = {
    voice: lang
    for lang, voices in EDGE_VOICES_BY_LANGUAGE.items()
    for voice in voices
}


def format_edge_voice_label(lang_code: str, voice_id: str) -> str:
    """Format an Edge voice item as '<Language>-(<voice>)'."""
    lang_name = EDGE_LANGUAGE_NAMES.get(lang_code, lang_code)
    return f"{lang_name}-({voice_id})"


def language_for_edge_voice(voice_id: str) -> str | None:
    """Resolve the language code for an Edge TTS voice identifier."""
    clean = voice_id.strip()
    if clean in _VOICE_TO_LANG:
        return _VOICE_TO_LANG[clean]
    prefix = clean.split("-", 1)[0].lower()
    return prefix if prefix in EDGE_VOICES_BY_LANGUAGE else None
