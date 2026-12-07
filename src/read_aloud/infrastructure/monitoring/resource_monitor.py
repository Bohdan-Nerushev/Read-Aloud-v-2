"""System RAM and GPU VRAM resource monitor without ML framework imports."""

from __future__ import annotations

import shutil
import subprocess
from collections.abc import Sequence

import psutil

from read_aloud.domain.models import RuntimeMetrics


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
