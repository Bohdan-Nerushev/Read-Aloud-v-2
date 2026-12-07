"""System CPU, RAM, Disk, and GPU resource monitor without ML framework imports or sudo."""

from __future__ import annotations

import os
import shutil
import subprocess
from collections.abc import Sequence
from pathlib import Path

import psutil

from read_aloud.domain.models import RuntimeMetrics, SystemResources

_BYTES_PER_GIB = 1024 * 1024 * 1024
_BYTES_PER_MIB = 1024 * 1024


class ResourceMonitor:
    """MonitorPort implementation using psutil and pynvml with nvidia-smi fallback."""

    def sample(
        self,
        pids: Sequence[int],
        *,
        engine_id: str | None = None,
        device: str | None = None,
        uptime_sec: float = 0.0,
    ) -> RuntimeMetrics:
        alive_pids = _collect_alive_tree_pids(pids)
        if not alive_pids:
            return RuntimeMetrics(
                status="not_active",
                engine_id=None,
                device=None,
                ram_rss_mb=0.0,
                vram_used_mb=0.0,
                active_workers=0,
                uptime_sec=0.0,
            )

        total_rss_bytes = 0
        for pid in alive_pids:
            try:
                total_rss_bytes += psutil.Process(pid).memory_info().rss
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue

        ram_rss_mb = round(total_rss_bytes / (1024 * 1024), 2)
        vram_used_mb = round(self.get_gpu_vram_used_mb(pids=alive_pids), 2)
        return RuntimeMetrics(
            status="active",
            engine_id=engine_id,
            device=device,
            ram_rss_mb=ram_rss_mb,
            vram_used_mb=vram_used_mb,
            active_workers=len(alive_pids),
            uptime_sec=max(0.0, float(uptime_sec)),
        )

    def get_gpu_vram_used_mb(self, *, pids: Sequence[int] | None = None) -> float:
        """Return GPU compute VRAM usage in MiB via pynvml or nvidia-smi fallback."""
        pid_filter = set(pids) if pids is not None else None
        nvml_mb = _query_vram_pynvml(pid_filter)
        if nvml_mb is not None:
            return nvml_mb
        return _query_vram_nvidia_smi(pid_filter)

    def sample_system_resources(self, disk_path: Path | None = None) -> SystemResources:
        """Collect host CPU, RAM, Swap, GPU, Disk, and thermal telemetry without sudo."""
        cpu_percent, cpu_phys, cpu_log, cpu_freq, load_1m, cpu_temp = _sample_cpu_metrics()
        ram_used, ram_total, ram_avail, ram_pct = _sample_ram_metrics()
        swap_used, swap_total, swap_pct = _sample_swap_metrics()
        gpu_name, gpu_util, gpu_vram_used, gpu_vram_total, gpu_temp = _sample_gpu_metrics()
        disk_free, disk_total, disk_pct = _sample_disk_metrics(disk_path)
        return SystemResources(
            cpu_percent=cpu_percent,
            cpu_cores_physical=cpu_phys,
            cpu_cores_logical=cpu_log,
            cpu_freq_mhz=cpu_freq,
            load_avg_1m=load_1m,
            cpu_temp_c=cpu_temp,
            ram_used_gb=ram_used,
            ram_total_gb=ram_total,
            ram_available_gb=ram_avail,
            ram_percent=ram_pct,
            swap_used_gb=swap_used,
            swap_total_gb=swap_total,
            swap_percent=swap_pct,
            gpu_name=gpu_name,
            gpu_util_percent=gpu_util,
            gpu_vram_used_mb=gpu_vram_used,
            gpu_vram_total_mb=gpu_vram_total,
            gpu_temp_c=gpu_temp,
            disk_free_gb=disk_free,
            disk_total_gb=disk_total,
            disk_percent=disk_pct,
        )


def _collect_alive_tree_pids(root_pids: Sequence[int]) -> list[int]:
    seen: set[int] = set()
    for root_pid in root_pids:
        if root_pid <= 0 or root_pid in seen:
            continue
        try:
            proc = psutil.Process(root_pid)
            if not proc.is_running() or proc.status() == psutil.STATUS_ZOMBIE:
                continue
            seen.add(proc.pid)
            for child in proc.children(recursive=True):
                try:
                    if child.is_running() and child.status() != psutil.STATUS_ZOMBIE:
                        seen.add(child.pid)
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    continue
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            continue
    return sorted(seen)


def _query_vram_pynvml(pid_filter: set[int] | None) -> float | None:
    try:
        import pynvml  # type: ignore[import-untyped]
    except ImportError:
        return None

    initialized = False
    try:
        pynvml.nvmlInit()
        initialized = True
        total_bytes = 0
        for index in range(pynvml.nvmlDeviceGetCount()):
            handle = pynvml.nvmlDeviceGetHandleByIndex(index)
            try:
                procs = pynvml.nvmlDeviceGetComputeRunningProcesses(handle)
            except Exception:
                continue
            for proc_info in procs:
                if pid_filter is not None and proc_info.pid not in pid_filter:
                    continue
                used = getattr(proc_info, "usedGpuMemory", 0) or 0
                if used > 0:
                    total_bytes += int(used)
        return total_bytes / (1024 * 1024)
    except Exception:
        return None
    finally:
        if initialized:
            try:
                pynvml.nvmlShutdown()
            except Exception:
                pass


def _query_vram_nvidia_smi(pid_filter: set[int] | None) -> float:
    nvidia_smi = shutil.which("nvidia-smi")
    if not nvidia_smi:
        return 0.0
    try:
        result = subprocess.run(
            [
                nvidia_smi,
                "--query-compute-apps=pid,used_memory",
                "--format=csv,noheader,nounits",
            ],
            capture_output=True,
            text=True,
            timeout=2.0,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return 0.0

    if result.returncode != 0 or not result.stdout.strip():
        return 0.0

    total_mib = 0.0
    for line in result.stdout.splitlines():
        parts = [part.strip() for part in line.split(",")]
        if len(parts) < 2:
            continue
        try:
            pid = int(parts[0])
            mem_mib = float(parts[1])
        except ValueError:
            continue
        if pid_filter is not None and pid not in pid_filter:
            continue
        total_mib += max(0.0, mem_mib)
    return total_mib


def _sample_cpu_metrics() -> tuple[
    float | None, int | None, int | None, float | None, float | None, float | None
]:
    cpu_percent: float | None = None
    try:
        cpu_percent = round(float(psutil.cpu_percent(interval=None)), 1)
    except Exception:
        pass

    cpu_phys: int | None = None
    cpu_log: int | None = None
    try:
        cpu_phys = psutil.cpu_count(logical=False)
        cpu_log = psutil.cpu_count(logical=True)
    except Exception:
        pass

    cpu_freq: float | None = None
    try:
        freq = psutil.cpu_freq()
        if freq is not None and freq.current > 0:
            cpu_freq = round(float(freq.current), 0)
    except Exception:
        pass

    load_1m: float | None = None
    try:
        if hasattr(os, "getloadavg"):
            load_1m = round(float(os.getloadavg()[0]), 2)
    except OSError:
        pass

    cpu_temp = _sample_cpu_temp_c()
    return cpu_percent, cpu_phys, cpu_log, cpu_freq, load_1m, cpu_temp


def _sample_cpu_temp_c() -> float | None:
    if not hasattr(psutil, "sensors_temperatures"):
        return None
    try:
        temps = psutil.sensors_temperatures()
    except Exception:
        return None
    if not temps:
        return None
    preferred_keys = ("coretemp", "k10temp", "zenpower", "cpu_thermal", "x86_pkg_temp", "acpitz")
    for key in preferred_keys:
        entries = temps.get(key)
        if entries:
            valid = [e.current for e in entries if e.current is not None and e.current > 0]
            if valid:
                return round(float(max(valid)), 1)
    for entries in temps.values():
        valid = [e.current for e in entries if e.current is not None and e.current > 0]
        if valid:
            return round(float(max(valid)), 1)
    return None


def _sample_ram_metrics() -> tuple[float | None, float | None, float | None, float | None]:
    try:
        vm = psutil.virtual_memory()
        return (
            round(vm.used / _BYTES_PER_GIB, 2),
            round(vm.total / _BYTES_PER_GIB, 2),
            round(vm.available / _BYTES_PER_GIB, 2),
            round(float(vm.percent), 1),
        )
    except Exception:
        return None, None, None, None


def _sample_swap_metrics() -> tuple[float | None, float | None, float | None]:
    try:
        sw = psutil.swap_memory()
        return (
            round(sw.used / _BYTES_PER_GIB, 2),
            round(sw.total / _BYTES_PER_GIB, 2),
            round(float(sw.percent), 1),
        )
    except Exception:
        return None, None, None


def _sample_disk_metrics(
    disk_path: Path | None,
) -> tuple[float | None, float | None, float | None]:
    target = disk_path if disk_path is not None else Path.home()
    while not target.exists() and target.parent != target:
        target = target.parent
    try:
        du = psutil.disk_usage(str(target))
        return (
            round(du.free / _BYTES_PER_GIB, 2),
            round(du.total / _BYTES_PER_GIB, 2),
            round(float(du.percent), 1),
        )
    except Exception:
        return None, None, None


def _sample_gpu_metrics() -> tuple[
    str | None, float | None, float | None, float | None, float | None
]:
    nvml_result = _query_gpu_summary_pynvml()
    if nvml_result is not None:
        return nvml_result
    return _query_gpu_summary_nvidia_smi()


def _query_gpu_summary_pynvml() -> (
    tuple[str | None, float | None, float | None, float | None, float | None] | None
):
    try:
        import pynvml  # type: ignore[import-untyped]
    except ImportError:
        return None

    initialized = False
    try:
        pynvml.nvmlInit()
        initialized = True
        if pynvml.nvmlDeviceGetCount() < 1:
            return None
        handle = pynvml.nvmlDeviceGetHandleByIndex(0)

        name: str | None = None
        try:
            raw_name = pynvml.nvmlDeviceGetName(handle)
            name = raw_name.decode("utf-8", errors="replace") if isinstance(raw_name, bytes) else str(raw_name)
        except Exception:
            pass

        util_pct: float | None = None
        try:
            util_pct = round(float(pynvml.nvmlDeviceGetUtilizationRates(handle).gpu), 1)
        except Exception:
            pass

        vram_used: float | None = None
        vram_total: float | None = None
        try:
            mem = pynvml.nvmlDeviceGetMemoryInfo(handle)
            vram_used = round(mem.used / _BYTES_PER_MIB, 1)
            vram_total = round(mem.total / _BYTES_PER_MIB, 1)
        except Exception:
            pass

        temp_c: float | None = None
        try:
            temp_c = round(
                float(pynvml.nvmlDeviceGetTemperature(handle, pynvml.NVML_TEMPERATURE_GPU)), 1
            )
        except Exception:
            pass

        return name, util_pct, vram_used, vram_total, temp_c
    except Exception:
        return None
    finally:
        if initialized:
            try:
                pynvml.nvmlShutdown()
            except Exception:
                pass


def _query_gpu_summary_nvidia_smi() -> tuple[
    str | None, float | None, float | None, float | None, float | None
]:
    nvidia_smi = shutil.which("nvidia-smi")
    if not nvidia_smi:
        return None, None, None, None, None
    try:
        result = subprocess.run(
            [
                nvidia_smi,
                "--query-gpu=name,utilization.gpu,memory.used,memory.total,temperature.gpu",
                "--format=csv,noheader,nounits",
            ],
            capture_output=True,
            text=True,
            timeout=2.0,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None, None, None, None, None

    if result.returncode != 0 or not result.stdout.strip():
        return None, None, None, None, None

    first_line = result.stdout.splitlines()[0]
    parts = [part.strip() for part in first_line.split(",")]
    if len(parts) < 5:
        return None, None, None, None, None

    def _parse_float(raw: str) -> float | None:
        try:
            return round(float(raw), 1)
        except ValueError:
            return None

    name = parts[0] or None
    return (
        name,
        _parse_float(parts[1]),
        _parse_float(parts[2]),
        _parse_float(parts[3]),
        _parse_float(parts[4]),
    )
