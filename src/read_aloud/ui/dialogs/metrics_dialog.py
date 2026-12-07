"""Live local model RAM/VRAM telemetry dialog with manual unload action."""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QDialog,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from read_aloud.domain.models import RuntimeMetrics


class LocalModelMetricsDialog(QDialog):
    """Displays live local TTS worker telemetry and manual memory unload control."""

    unload_requested = Signal()

    def __init__(
        self,
        metrics: RuntimeMetrics | None = None,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("Local Model Metrics")
        self.setMinimumWidth(420)

        root = QVBoxLayout(self)
        root.setContentsMargins(16, 14, 16, 14)
        root.setSpacing(12)

        heading = QLabel("Local model runtime telemetry")
        heading.setProperty("role", "paneHeading")
        root.addWidget(heading)

        card = QFrame()
        card.setObjectName("metricsCard")
        form = QFormLayout(card)
        form.setContentsMargins(12, 10, 12, 10)
        form.setHorizontalSpacing(16)
        form.setVerticalSpacing(8)
        form.setLabelAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

        self.status_value = QLabel()
        self.status_value.setProperty("role", "monoPrimary")
        self.engine_value = QLabel()
        self.engine_value.setProperty("role", "monoPrimary")
        self.device_value = QLabel()
        self.device_value.setProperty("role", "monoPrimary")
        self.ram_value = QLabel()
        self.ram_value.setProperty("role", "monoPrimary")
        self.vram_value = QLabel()
        self.vram_value.setProperty("role", "monoPrimary")
        self.workers_value = QLabel()
        self.workers_value.setProperty("role", "monoPrimary")
        self.uptime_value = QLabel()
        self.uptime_value.setProperty("role", "monoPrimary")
        self.policy_value = QLabel()
        self.policy_value.setProperty("role", "mono")

        form.addRow("Status:", self.status_value)
        form.addRow("Engine:", self.engine_value)
        form.addRow("Device:", self.device_value)
        form.addRow("RAM (RSS):", self.ram_value)
        form.addRow("GPU VRAM:", self.vram_value)
        form.addRow("Active workers:", self.workers_value)
        form.addRow("Uptime:", self.uptime_value)
        form.addRow("Idle policy:", self.policy_value)
        root.addWidget(card)

        actions = QHBoxLayout()
        actions.setSpacing(8)
        # Escaped && so Qt renders a literal ampersand instead of a mnemonic shortcut.
        self.unload_button = QPushButton("Unload Model && Free Memory")
        self.unload_button.setProperty("variant", "danger")
        self.close_button = QPushButton("Close")
        self.close_button.setDefault(True)

        actions.addWidget(self.unload_button)
        actions.addStretch(1)
        actions.addWidget(self.close_button)
        root.addLayout(actions)

        self.unload_button.clicked.connect(self.unload_requested.emit)
        self.close_button.clicked.connect(self.accept)

        self.update_metrics(metrics or RuntimeMetrics())

    def update_metrics(self, metrics: RuntimeMetrics) -> None:
        """Refresh displayed telemetry fields from a RuntimeMetrics snapshot."""
        active = metrics.status == "active"
        self.status_value.setText("Active" if active else "Not active")
        self.engine_value.setText(metrics.engine_id or "none")
        self.device_value.setText(metrics.device or "none")
        self.ram_value.setText(f"{metrics.ram_rss_mb:.1f} MB")
        self.vram_value.setText(f"{metrics.vram_used_mb:.0f} MiB")
        self.workers_value.setText(str(metrics.active_workers))
        self.uptime_value.setText(f"{metrics.uptime_sec:.1f} s")
        self.policy_value.setText(metrics.idle_policy)
        self.unload_button.setEnabled(active)
