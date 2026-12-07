"""Dark Audio Workstation QSS loader and theme tokens."""

from __future__ import annotations

from pathlib import Path
from typing import Final

STYLES_DIR: Final[Path] = Path(__file__).resolve().parent
QSS_PATH: Final[Path] = STYLES_DIR / "dark_workstation.qss"
ICONS_DIR: Final[Path] = STYLES_DIR / "icons"

THEME_TOKENS: Final[dict[str, str]] = {
    "bg.canvas": "#141619",
    "bg.surface": "#1C1F24",
    "bg.elevated": "#252A32",
    "border.subtle": "#323843",
    "ink.primary": "#EDF0F5",
    "ink.secondary": "#98A2B3",
    "accent.primary": "#E5A00D",
    "status.active": "#22C55E",
    "status.paused": "#F59E0B",
    "status.danger": "#EF4444",
    "status.info": "#38BDF8",
}


def load_dark_workstation_qss() -> str:
    """Load the Dark Audio Workstation QSS with resolved absolute icon URLs."""
    raw = QSS_PATH.read_text(encoding="utf-8")
    icons_posix = ICONS_DIR.as_posix()
    return raw.replace("url(icons/", f"url({icons_posix}/")
