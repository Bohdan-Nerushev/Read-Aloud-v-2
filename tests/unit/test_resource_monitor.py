"""Unit tests for non-sudo SystemResources monitoring and graceful N/A fallbacks."""

from __future__ import annotations

from pathlib import Path
import sys

import psutil
import pytest

from read_aloud.infrastructure.monitoring import resource_monitor as rm
from read_aloud.infrastructure.monitoring.resource_monitor import ResourceMonitor


def test_sample_system_resources_collects_host_metrics_without_sudo(tmp_path: Path) -> None:
    monitor = ResourceMonitor()
    res = monitor.sample_system_resources(disk_path=tmp_path)

    assert res.cpu_percent is not None and 0.0 <= res.cpu_percent <= 100.0
    assert res.cpu_cores_logical is not None and res.cpu_cores_logical >= 1
    assert res.ram_total_gb is not None and res.ram_total_gb > 0.0
    assert res.ram_used_gb is not None and res.ram_used_gb >= 0.0
    assert res.ram_available_gb is not None and res.ram_available_gb >= 0.0
    assert res.ram_percent is not None and 0.0 <= res.ram_percent <= 100.0
    assert res.disk_total_gb is not None and res.disk_total_gb > 0.0
    assert res.disk_free_gb is not None and res.disk_free_gb >= 0.0


def test_sample_system_resources_handles_unavailable_gpu_and_sensors_gracefully(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    monkeypatch.setattr(rm, "_query_gpu_summary_pynvml", lambda: None)
    monkeypatch.setattr(rm.shutil, "which", lambda _cmd: None)
    monkeypatch.setattr(psutil, "sensors_temperatures", lambda: (_ for _ in ()).throw(OSError("no sensors")))
    monkeypatch.setattr(psutil, "cpu_freq", lambda: None)

    monitor = ResourceMonitor()
    res = monitor.sample_system_resources(disk_path=tmp_path)

    # Unavailable probes must return None without crashing or breaking other metrics
    assert res.gpu_name is None
    assert res.gpu_util_percent is None
    assert res.gpu_vram_used_mb is None
    assert res.gpu_vram_total_mb is None
    assert res.gpu_temp_c is None
    assert res.cpu_temp_c is None
    assert res.cpu_freq_mhz is None

    # Available metrics remain populated
    assert res.ram_total_gb is not None and res.ram_total_gb > 0.0
    assert res.disk_total_gb is not None and res.disk_total_gb > 0.0
    assert sys.platform == "linux"
