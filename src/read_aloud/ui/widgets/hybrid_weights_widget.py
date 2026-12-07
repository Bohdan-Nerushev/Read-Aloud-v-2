"""Hybrid local weights manager widget: in-app download + local directory picker."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from read_aloud.ui.widgets.elided_label import ElidedLabel

WeightsValidator = Callable[[Path], tuple[bool, str]]


def _default_validator(path: Path) -> tuple[bool, str]:
    if not path.exists() or not path.is_dir():
        return False, "Weights directory not found"
    if not any(path.iterdir()):
        return False, "Selected directory is empty"
    return True, "Local weights verified"


class HybridWeightsWidget(QWidget):
    """Supports both in-app weight download (with progress/cancel) and local dir selection."""

    download_requested = Signal()
    download_cancelled = Signal()
    directory_selected = Signal(object)
    validity_changed = Signal(bool)

    def __init__(
        self,
        parent: QWidget | None = None,
        *,
        validator: WeightsValidator | None = None,
        dialog_title: str = "Select Local Weights Directory",
    ) -> None:
        super().__init__(parent)
        self.setObjectName("hybridWeightsWidget")
        self._validator: WeightsValidator = validator or _default_validator
        self._dialog_title = dialog_title
        self._weights_dir: Path | None = None
        self._is_valid = False
        self._is_downloading = False

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(6)

        buttons = QHBoxLayout()
        buttons.setSpacing(6)
        self.download_button = QPushButton("Download Weights")
        self.download_button.setProperty("variant", "compact")
        self.cancel_download_button = QPushButton("Cancel")
        self.cancel_download_button.setProperty("variant", "danger")
        self.cancel_download_button.hide()
        self.select_dir_button = QPushButton("Select Local Dir...")
        self.select_dir_button.setProperty("variant", "compact")

        buttons.addWidget(self.download_button, 1)
        buttons.addWidget(self.cancel_download_button)
        buttons.addWidget(self.select_dir_button, 1)
        root.addLayout(buttons)

        self.progress_bar = QProgressBar()
        self.progress_bar.setObjectName("downloadProgressBar")
        self.progress_bar.setProperty("barVariant", "info")
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.hide()
        root.addWidget(self.progress_bar)

        self.path_label = ElidedLabel("No weights directory selected")
        self.path_label.setProperty("role", "mono")
        root.addWidget(self.path_label)

        self.status_label = QLabel("Weights not configured")
        self.status_label.setProperty("role", "secondary")
        self.status_label.setWordWrap(True)
        root.addWidget(self.status_label)

        self.download_button.clicked.connect(self._on_download_clicked)
        self.cancel_download_button.clicked.connect(self._on_cancel_clicked)
        self.select_dir_button.clicked.connect(self._on_select_dir_clicked)

    @property
    def weights_dir(self) -> Path | None:
        return self._weights_dir

    @property
    def is_valid(self) -> bool:
        return self._is_valid

    @property
    def is_downloading(self) -> bool:
        return self._is_downloading

    def set_weights_dir(self, path: Path | str | None) -> bool:
        """Set and validate a local weights directory."""
        if not path:
            self._weights_dir = None
            self.path_label.setText("No weights directory selected")
            self._set_validation_state(False, "Weights not configured", role="secondary")
            return False

        resolved = Path(path)
        self._weights_dir = resolved
        self.path_label.setText(str(resolved))
        ok, message = self._validator(resolved)
        self._set_validation_state(ok, message, role="success" if ok else "error")
        self.directory_selected.emit(resolved)
        return ok

    def start_download(self) -> None:
        """Transition widget into active download state."""
        self._is_downloading = True
        self.progress_bar.setValue(0)
        self.progress_bar.show()
        self.download_button.setEnabled(False)
        self.select_dir_button.setEnabled(False)
        self.cancel_download_button.show()
        self._set_status_text("Downloading model weights...", role="secondary")

    def set_download_progress(self, percent: int, detail: str = "") -> None:
        """Update download progress bar (0..100)."""
        if not self._is_downloading:
            self.start_download()
        clamped = max(0, min(100, int(percent)))
        self.progress_bar.setValue(clamped)
        label = detail.strip() or f"Downloading model weights... {clamped}%"
        self._set_status_text(label, role="secondary")

    def finish_download(self, target_dir: Path | str) -> bool:
        """Complete download, hide progress bar, and validate downloaded directory."""
        self._end_download_ui()
        return self.set_weights_dir(target_dir)

    def fail_download(self, reason: str) -> None:
        """Abort download UI and display failure reason."""
        self._end_download_ui()
        self._set_validation_state(False, reason, role="error")

    def _end_download_ui(self) -> None:
        self._is_downloading = False
        self.progress_bar.hide()
        self.cancel_download_button.hide()
        self.download_button.setEnabled(True)
        self.select_dir_button.setEnabled(True)

    def _on_download_clicked(self) -> None:
        self.start_download()
        self.download_requested.emit()

    def _on_cancel_clicked(self) -> None:
        self._end_download_ui()
        self._set_status_text("Download cancelled", role="secondary")
        self.download_cancelled.emit()

    def _on_select_dir_clicked(self) -> None:
        start_dir = str(self._weights_dir) if self._weights_dir else ""
        chosen = QFileDialog.getExistingDirectory(self, self._dialog_title, start_dir)
        if chosen:
            self.set_weights_dir(Path(chosen))

    def _set_validation_state(self, valid: bool, message: str, *, role: str) -> None:
        changed = valid != self._is_valid
        self._is_valid = valid
        self._set_status_text(message, role=role)
        if changed:
            self.validity_changed.emit(valid)

    def _set_status_text(self, text: str, *, role: str) -> None:
        self.status_label.setText(text)
        self.status_label.setProperty("role", role)
        self.status_label.style().unpolish(self.status_label)
        self.status_label.style().polish(self.status_label)
