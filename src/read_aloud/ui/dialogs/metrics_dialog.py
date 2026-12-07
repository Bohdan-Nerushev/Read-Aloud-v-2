"""Live local model & host resource telemetry dialog with manual unload action."""

from __future__ import annotations

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QCloseEvent
from PySide6.QtWidgets import (
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from read_aloud.domain.models import RuntimeMetrics, SystemResources
from read_aloud.ui.dialogs.base import RoundedDialog


class LocalModelMetricsDialog(RoundedDialog):
    """Displays live local TTS worker telemetry, system resources, and unload control."""

    unload_requested = Signal()
    refresh_resources_requested = Signal()

    def __init__(
        self,
        metrics: RuntimeMetrics | None = None,
        system_resources: SystemResources | None = None,
        *,
        refresh_interval_ms: int = 1500,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("Local Model Settings & System Monitor")
        self.setMinimumSize(680, 590)
        self.resize(740, 640)

        root = QVBoxLayout(self.content_widget)
        root.setContentsMargins(18, 14, 18, 18)
        root.setSpacing(12)

        # Section 1: Local Model Runtime Telemetry
        heading = QLabel("Local model runtime telemetry")
        heading.setProperty("role", "paneHeading")
        root.addWidget(heading)

        model_card = QFrame()
        model_card.setObjectName("metricsCard")
        form = QFormLayout(model_card)
        form.setContentsMargins(14, 12, 14, 12)
        form.setHorizontalSpacing(18)
        form.setVerticalSpacing(7)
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
        root.addWidget(model_card)

        # Section 2: System Resources (Live, no sudo)
        sys_heading = QLabel("System resources (live)")
        sys_heading.setProperty("role", "paneHeading")
        root.addWidget(sys_heading)

        sys_card = QFrame()
        sys_card.setObjectName("metricsCard")
        sys_form = QFormLayout(sys_card)
        sys_form.setContentsMargins(14, 12, 14, 12)
        sys_form.setHorizontalSpacing(18)
        sys_form.setVerticalSpacing(7)
        sys_form.setLabelAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

        self.sys_cpu_value = QLabel()
        self.sys_cpu_value.setProperty("role", "monoPrimary")
        self.sys_ram_value = QLabel()
        self.sys_ram_value.setProperty("role", "monoPrimary")
        self.sys_swap_value = QLabel()
        self.sys_swap_value.setProperty("role", "monoPrimary")
        self.sys_gpu_value = QLabel()
        self.sys_gpu_value.setProperty("role", "monoPrimary")
        self.sys_gpu_vram_value = QLabel()
        self.sys_gpu_vram_value.setProperty("role", "monoPrimary")
        self.sys_disk_value = QLabel()
        self.sys_disk_value.setProperty("role", "monoPrimary")
        self.sys_temp_value = QLabel()
        self.sys_temp_value.setProperty("role", "monoPrimary")

        sys_form.addRow("CPU:", self.sys_cpu_value)
        sys_form.addRow("System RAM:", self.sys_ram_value)
        sys_form.addRow("Swap:", self.sys_swap_value)
        sys_form.addRow("GPU:", self.sys_gpu_value)
        sys_form.addRow("GPU VRAM (total):", self.sys_gpu_vram_value)
        sys_form.addRow("Disk (models):", self.sys_disk_value)
        sys_form.addRow("Temperatures:", self.sys_temp_value)
        root.addWidget(sys_card)

        root.addStretch(1)

        actions = QHBoxLayout()
        actions.setSpacing(10)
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

        self._refresh_timer = QTimer(self)
        self._refresh_timer.setInterval(max(500, int(refresh_interval_ms)))
        self._refresh_timer.timeout.connect(self.refresh_resources_requested.emit)
        self.finished.connect(self._refresh_timer.stop)

        self.update_metrics(metrics or RuntimeMetrics())
        self.update_system_resources(system_resources or SystemResources())

    def showEvent(self, event: object) -> None:
        super().showEvent(event)  # type: ignore[arg-type]
        self.refresh_resources_requested.emit()
        self._refresh_timer.start()

    def closeEvent(self, event: QCloseEvent) -> None:
        self._refresh_timer.stop()
        super().closeEvent(event)

    def update_metrics(self, metrics: RuntimeMetrics) -> None:
        """Refresh displayed local model telemetry fields from a RuntimeMetrics snapshot."""
        active = metrics.status == "active"
        self.status_value.setText("Active" if active else "Not active")
        self.engine_value.setText(metrics.engine_id or "none")
        self.device_value.setText(metrics.device or "none")
        self.ram_value.setText(f"{metrics.ram_rss_mb:.1f} MB")
        self.vram_value.setText(f"{metrics.vram_used_mb:.0f} MiB")
        self.workers_value.setText(str(metrics.active_workers))
        self.uptime_value.setText(f"{metrics.uptime_sec:.1f} s")
        self.policy_value.setText(metrics.idle_policy)
        self.unload_button.setVisible(active)
        self.unload_button.setEnabled(active)

    def update_system_resources(self, resources: SystemResources) -> None:
        """Refresh host resource telemetry, rendering unavailable metrics cleanly as N/A."""
        self.sys_cpu_value.setText(_format_cpu(resources))
        self.sys_ram_value.setText(_format_ram(resources))
        self.sys_swap_value.setText(_format_swap(resources))
        self.sys_gpu_value.setText(_format_gpu(resources))
        self.sys_gpu_vram_value.setText(_format_gpu_vram(resources))
        self.sys_disk_value.setText(_format_disk(resources))
        self.sys_temp_value.setText(_format_temps(resources))


def _format_cpu(res: SystemResources) -> str:
    parts: list[str] = []
    if res.cpu_percent is not None:
        parts.append(f"{res.cpu_percent:.1f}%")
    if res.cpu_cores_physical is not None and res.cpu_cores_logical is not None:
        parts.append(f"{res.cpu_cores_physical}C/{res.cpu_cores_logical}T")
    elif res.cpu_cores_logical is not None:
        parts.append(f"{res.cpu_cores_logical}T")
    if res.cpu_freq_mhz is not None:
        parts.append(f"{res.cpu_freq_mhz:.0f} MHz")
    if res.load_avg_1m is not None:
        parts.append(f"load {res.load_avg_1m:.2f}")
    return " · ".join(parts) if parts else "N/A"


def _format_ram(res: SystemResources) -> str:
    if res.ram_used_gb is None or res.ram_total_gb is None:
        return "N/A"
    pct = f" ({res.ram_percent:.1f}%)" if res.ram_percent is not None else ""
    avail = f" · {res.ram_available_gb:.1f} GB free" if res.ram_available_gb is not None else ""
    return f"{res.ram_used_gb:.1f} / {res.ram_total_gb:.1f} GB{pct}{avail}"


def _format_swap(res: SystemResources) -> str:
    if res.swap_used_gb is None or res.swap_total_gb is None:
        return "N/A"
    if res.swap_total_gb <= 0:
        return "0.0 / 0.0 GB (disabled)"
    pct = f" ({res.swap_percent:.1f}%)" if res.swap_percent is not None else ""
    return f"{res.swap_used_gb:.1f} / {res.swap_total_gb:.1f} GB{pct}"


def _format_gpu(res: SystemResources) -> str:
    if res.gpu_name is None and res.gpu_util_percent is None:
        return "N/A (no supported GPU detected)"
    name = res.gpu_name or "GPU"
    if res.gpu_util_percent is not None:
        return f"{name} · {res.gpu_util_percent:.0f}%"
    return name


def _format_gpu_vram(res: SystemResources) -> str:
    if res.gpu_vram_used_mb is None or res.gpu_vram_total_mb is None:
        return "N/A"
    pct = (
        f" ({(res.gpu_vram_used_mb / res.gpu_vram_total_mb) * 100.0:.1f}%)"
        if res.gpu_vram_total_mb > 0
        else ""
    )
    return f"{res.gpu_vram_used_mb:.0f} / {res.gpu_vram_total_mb:.0f} MiB{pct}"


def _format_disk(res: SystemResources) -> str:
    if res.disk_free_gb is None or res.disk_total_gb is None:
        return "N/A"
    pct = f" ({res.disk_percent:.1f}% used)" if res.disk_percent is not None else ""
    return f"{res.disk_free_gb:.1f} GB free / {res.disk_total_gb:.1f} GB{pct}"


def _format_temps(res: SystemResources) -> str:
    parts: list[str] = []
    if res.cpu_temp_c is not None:
        parts.append(f"CPU {res.cpu_temp_c:.0f} °C")
    if res.gpu_temp_c is not None:
        parts.append(f"GPU {res.gpu_temp_c:.0f} °C")
    return " · ".join(parts) if parts else "N/A"
