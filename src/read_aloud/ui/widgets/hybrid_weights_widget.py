"""Local model weights manager widget: status indicator, download/cancel, and delete."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Literal

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from read_aloud.ui.widgets.elided_label import ElidedLabel

WeightsValidator = Callable[[Path], tuple[bool, str]]
IndicatorState = Literal["empty", "success", "error"]

INDICATOR_SUCCESS = "✓"
INDICATOR_ERROR = "✗"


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
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        self._validator: WeightsValidator = validator or _default_validator
        self._dialog_title = dialog_title
        self._weights_dir: Path | None = None
        self._is_valid = False
        self._is_downloading = False
        self._indicator_state: IndicatorState = "empty"

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(6)

        top_row = QHBoxLayout()
        top_row.setContentsMargins(0, 0, 0, 0)
        top_row.setSpacing(8)

        self.status_indicator = QLabel("")
        self.status_indicator.setObjectName("weightsStatusIndicator")
        self.status_indicator.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_indicator.setFixedWidth(22)
        self.status_indicator.setProperty("role", "secondary")

        self._idle_spacer = QWidget()
        self._idle_spacer.setObjectName("weightsIdleSpacer")
        self._idle_spacer.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Preferred,
        )

        self.progress_bar = QProgressBar()
        self.progress_bar.setObjectName("downloadProgressBar")
        self.progress_bar.setProperty("barVariant", "info")
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setFixedHeight(14)
        self.progress_bar.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed,
        )
        self.progress_bar.hide()

        self.download_button = QPushButton("Download Weights")
        self.download_button.setProperty("variant", "compact")
        self.delete_button = QPushButton("Delete Weights")
        self.delete_button.setProperty("variant", "danger")
        self.delete_button.hide()
        self.cancel_download_button = QPushButton("Cancel")
        self.cancel_download_button.setProperty("variant", "danger")
        self.cancel_download_button.hide()

        top_row.addWidget(self.status_indicator, 0)
        top_row.addWidget(self._idle_spacer, 1)
        top_row.addWidget(self.progress_bar, 1, Qt.AlignmentFlag.AlignVCenter)
        top_row.addWidget(self.download_button, 0)
        top_row.addWidget(self.delete_button, 0)
        top_row.addWidget(self.cancel_download_button, 0)
        root.addLayout(top_row)

        self.status_label = ElidedLabel("")
        self.status_label.setProperty("role", "secondary")
        self.status_label.setMinimumHeight(18)
        self.status_label.hide()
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

    @property
    def indicator_state(self) -> IndicatorState:
        return self._indicator_state

    def set_weights_dir(self, path: Path | str | None, *, report_missing_as_error: bool = True) -> bool:
        """Set and validate a local weights directory."""
        if not path:
            self.clear_weights()
            return False

        resolved = Path(path)
        self._weights_dir = resolved
        ok, message = self._validator(resolved)
        if ok:
            self._set_validation_state(True, "success", tooltip=message)
        elif report_missing_as_error:
            self._set_validation_state(False, "error", tooltip=message)
        else:
            self._set_validation_state(False, "empty", tooltip=message)
        self.directory_selected.emit(resolved)
        return ok

    def revalidate(self) -> bool:
        """Re-check current weights_dir (e.g. after switching Piper voice)."""
        if self._weights_dir is None:
            self._set_validation_state(False, "empty", tooltip="")
            return False
        ok, message = self._validator(self._weights_dir)
        state: IndicatorState = "success" if ok else "empty"
        self._set_validation_state(ok, state, tooltip=message if ok else "")
        return ok

    def clear_weights(self, message: str = "") -> None:
        """Reset widget to not-downloaded state and restore Download Weights button."""
        self._weights_dir = None
        self._set_validation_state(False, "empty", tooltip=message)

    def start_download(self) -> None:
        """Transition widget into active download state."""
        self._is_downloading = True
        self._set_indicator("empty", tooltip="")
        self.progress_bar.setValue(0)
        self.progress_bar.show()
        self._set_download_detail("Downloading model weights...")
        self._sync_action_buttons()
        self.updateGeometry()

    def set_download_progress(self, percent: int, detail: str = "") -> None:
        """Update download progress bar (0..100) and single-line elided detail."""
        if not self._is_downloading:
            self.start_download()
        clamped = max(0, min(100, int(percent)))
        self.progress_bar.setValue(clamped)
        label = detail.strip() or f"Downloading model weights... {clamped}%"
        self._set_download_detail(label)

    def finish_download(self, target_dir: Path | str) -> bool:
        """Complete download, hide progress bar, and validate downloaded directory."""
        self._end_download_ui()
        return self.set_weights_dir(target_dir, report_missing_as_error=True)

    def fail_download(self, reason: str) -> None:
        """Abort download UI and display error indicator."""
        self._end_download_ui()
        self._set_validation_state(False, "error", tooltip=reason)

    def _end_download_ui(self) -> None:
        self._is_downloading = False
        self.progress_bar.hide()
        self.status_label.hide()
        self.status_label.setText("")
        self._sync_action_buttons()
        self.updateGeometry()

    def _sync_action_buttons(self) -> None:
        if self._is_downloading:
            self.status_indicator.hide()
            self._idle_spacer.hide()
            self.progress_bar.show()
            self.delete_button.hide()
            self.download_button.hide()
            self.cancel_download_button.show()
            self.cancel_download_button.setEnabled(True)
        elif self._is_valid:
            self.status_indicator.show()
            self._idle_spacer.show()
            self.progress_bar.hide()
            self.cancel_download_button.hide()
            self.download_button.hide()
            self.delete_button.show()
            self.delete_button.setEnabled(True)
        else:
            self.status_indicator.show()
            self._idle_spacer.show()
            self.progress_bar.hide()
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
        self._set_indicator("empty", tooltip="")
        self.download_cancelled.emit()

    def _set_validation_state(
        self,
        valid: bool,
        indicator: IndicatorState,
        *,
        tooltip: str = "",
    ) -> None:
        changed = valid != self._is_valid
        self._is_valid = valid
        self._set_indicator(indicator, tooltip=tooltip)
        self._sync_action_buttons()
        self.updateGeometry()
        if changed:
            self.validity_changed.emit(valid)

    def _set_indicator(self, state: IndicatorState, *, tooltip: str = "") -> None:
        self._indicator_state = state
        if state == "success":
            symbol, role = INDICATOR_SUCCESS, "success"
        elif state == "error":
            symbol, role = INDICATOR_ERROR, "error"
        else:
            symbol, role = "", "secondary"
        self.status_indicator.setText(symbol)
        self.status_indicator.setToolTip(tooltip)
        self.status_indicator.setProperty("role", role)
        self.status_indicator.style().unpolish(self.status_indicator)
        self.status_indicator.style().polish(self.status_indicator)

    def _set_download_detail(self, text: str) -> None:
        self.status_label.setText(text)
        self.status_label.show()
