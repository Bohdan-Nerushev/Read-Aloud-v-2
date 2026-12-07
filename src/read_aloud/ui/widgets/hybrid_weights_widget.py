"""Local model weights manager widget: download, progress/cancel, and delete."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from read_aloud.ui.widgets.elided_label import ElidedLabel

WeightsValidator = Callable[[Path], tuple[bool, str]]

EMPTY_WEIGHTS_LABEL = "Not downloaded"


def _default_validator(path: Path) -> tuple[bool, str]:
    if not path.exists() or not path.is_dir():
        return False, "Weights directory not found"
    if not any(path.iterdir()):
        return False, "Selected directory is empty"
    return True, "Local weights verified"


class HybridWeightsWidget(QWidget):
    """Manages in-app model weights download (with progress/cancel) and deletion."""

    download_requested = Signal()
    download_cancelled = Signal()
    delete_requested = Signal()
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

        top_row = QHBoxLayout()
        top_row.setContentsMargins(0, 0, 0, 0)
        top_row.setSpacing(6)
        self.path_label = ElidedLabel(EMPTY_WEIGHTS_LABEL)
        self.path_label.setProperty("role", "mono")
        self.download_button = QPushButton("Download Weights")
        self.download_button.setProperty("variant", "compact")
        self.delete_button = QPushButton("Delete Weights")
        self.delete_button.setProperty("variant", "danger")
        self.delete_button.hide()
        self.cancel_download_button = QPushButton("Cancel")
        self.cancel_download_button.setProperty("variant", "danger")
        self.cancel_download_button.hide()

        top_row.addWidget(self.path_label, 1)
        top_row.addWidget(self.download_button)
        top_row.addWidget(self.delete_button)
        top_row.addWidget(self.cancel_download_button)
        root.addLayout(top_row)

        self.progress_bar = QProgressBar()
        self.progress_bar.setObjectName("downloadProgressBar")
        self.progress_bar.setProperty("barVariant", "info")
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.hide()
        root.addWidget(self.progress_bar)

        self.status_label = QLabel("Weights not downloaded")
        self.status_label.setProperty("role", "secondary")
        self.status_label.setWordWrap(True)
        root.addWidget(self.status_label)

        self.download_button.clicked.connect(self._on_download_clicked)
        self.delete_button.clicked.connect(self._on_delete_clicked)
        self.cancel_download_button.clicked.connect(self._on_cancel_clicked)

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
            self.clear_weights()
            return False

        resolved = Path(path)
        self._weights_dir = resolved
        ok, message = self._validator(resolved)
        self.path_label.setText(str(resolved) if ok else EMPTY_WEIGHTS_LABEL)
        self._set_validation_state(ok, message, role="success" if ok else "error")
        self.directory_selected.emit(resolved)
        return ok

    def revalidate(self) -> bool:
        """Re-check current weights_dir (e.g. after switching Piper voice)."""
        if self._weights_dir is None:
            self._sync_action_buttons()
            return False
        ok, message = self._validator(self._weights_dir)
        self.path_label.setText(str(self._weights_dir) if ok else EMPTY_WEIGHTS_LABEL)
        self._set_validation_state(ok, message, role="success" if ok else "secondary")
        return ok

    def clear_weights(self, message: str = "Weights not downloaded") -> None:
        """Reset widget to unloaded state and restore Download Weights button."""
        self._weights_dir = None
        self.path_label.setText(EMPTY_WEIGHTS_LABEL)
        self._set_validation_state(False, message, role="secondary")

    def start_download(self) -> None:
        """Transition widget into active download state."""
        self._is_downloading = True
        self.progress_bar.setValue(0)
        self.progress_bar.show()
        self._sync_action_buttons()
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
        self._sync_action_buttons()

    def _sync_action_buttons(self) -> None:
        if self._is_downloading:
            self.delete_button.hide()
            self.download_button.show()
            self.download_button.setEnabled(False)
            self.cancel_download_button.show()
        elif self._is_valid:
            self.cancel_download_button.hide()
            self.download_button.hide()
            self.delete_button.show()
            self.delete_button.setEnabled(True)
        else:
            self.cancel_download_button.hide()
            self.delete_button.hide()
            self.download_button.show()
            self.download_button.setEnabled(True)

    def _on_download_clicked(self) -> None:
        self.start_download()
        self.download_requested.emit()

    def _on_delete_clicked(self) -> None:
        self.delete_requested.emit()

    def _on_cancel_clicked(self) -> None:
        self._end_download_ui()
        self._set_status_text("Download cancelled", role="secondary")
        self.download_cancelled.emit()

    def _set_validation_state(self, valid: bool, message: str, *, role: str) -> None:
        changed = valid != self._is_valid
        self._is_valid = valid
        self._sync_action_buttons()
        self._set_status_text(message, role=role)
        if changed:
            self.validity_changed.emit(valid)

    def _set_status_text(self, text: str, *, role: str) -> None:
        self.status_label.setText(text)
        self.status_label.setProperty("role", role)
        self.status_label.style().unpolish(self.status_label)
        self.status_label.style().polish(self.status_label)
