"""Application bootstrap and dependency injection entrypoint for Read-Aloud v2."""

from __future__ import annotations

import argparse
from collections import deque
import logging
import sys
import time
from collections.abc import Sequence
from dataclasses import dataclass

from read_aloud.application.event_bus import EventBus
from read_aloud.application.orchestrator import JobOrchestrator
from read_aloud.application.queue_service import QueueService
from read_aloud.application.recovery_service import RecoveryReport, RecoveryService
from read_aloud.application.use_cases.control_job import ControlJobUseCase
from read_aloud.application.use_cases.enqueue_job import EnqueueJobUseCase
from read_aloud.application.use_cases.import_txt import ImportTxtUseCase
from read_aloud.application.use_cases.reorder_queue import ReorderQueueUseCase
from read_aloud.domain.errors import InstanceAlreadyRunningError
from read_aloud.infrastructure.audio.ffmpeg_processor import FfmpegAudioProcessor
from read_aloud.infrastructure.logging.jsonl_logger import configure_jsonl_logger
from read_aloud.infrastructure.models.downloader import TrustedModelDownloader
from read_aloud.infrastructure.monitoring.resource_monitor import ResourceMonitor
from read_aloud.infrastructure.persistence.sqlite_repo import SqliteJobRepository
from read_aloud.infrastructure.persistence.workspace_manager import JobWorkspaceManager
from read_aloud.infrastructure.tts.chatterbox.plugin import ChatterboxPlugin
from read_aloud.infrastructure.tts.edge.plugin import EdgePlugin
from read_aloud.infrastructure.tts.piper.plugin import PiperPlugin
from read_aloud.infrastructure.tts.registry import EngineRegistry
from read_aloud.infrastructure.validation.txt_validator import validate_and_read_txt
from read_aloud.infrastructure.xdg import SingleInstanceLock, XdgPaths


@dataclass(slots=True)
class AppContainer:
    """Assembled core application dependencies."""

    paths: XdgPaths
    logger: logging.Logger
    event_bus: EventBus
    workspace_manager: JobWorkspaceManager
    repo: SqliteJobRepository
    audio_processor: FfmpegAudioProcessor
    monitor: ResourceMonitor
    model_downloader: TrustedModelDownloader
    engine_registry: EngineRegistry
    queue_service: QueueService
    recovery_service: RecoveryService
    orchestrator: JobOrchestrator
    import_use_case: ImportTxtUseCase
    enqueue_use_case: EnqueueJobUseCase
    control_use_case: ControlJobUseCase
    reorder_use_case: ReorderQueueUseCase
    recovery_report: RecoveryReport

    def close(self) -> None:
        """Stop active TTS workers, cancel pending downloads, and close persistence cleanly."""
        try:
            self.model_downloader.cancel_all()
            self.orchestrator.shutdown()
        finally:
            self.repo.close()


def create_engine_registry() -> EngineRegistry:
    """Create EngineRegistry with built-in plugins and entry_points discovery."""
    registry = EngineRegistry()
    registry.register(PiperPlugin())
    registry.register(ChatterboxPlugin())
    registry.register(EdgePlugin())
    registry.discover_entry_points()
    return registry


def build_container(
    paths: XdgPaths | None = None,
    *,
    register_shutdown_hooks: bool = True,
) -> AppContainer:
    """Instantiate and wire all non-UI services and run startup crash reconciliation."""
    resolved_paths = paths if paths is not None else XdgPaths.resolve()
    resolved_paths.ensure_dirs()

    logger = configure_jsonl_logger(resolved_paths.log_file)
    event_bus = EventBus()
    workspace_manager = JobWorkspaceManager(resolved_paths.jobs_dir)
    repo = SqliteJobRepository(resolved_paths.state_db)
    audio_processor = FfmpegAudioProcessor()
    monitor = ResourceMonitor()
    model_downloader = TrustedModelDownloader(resolved_paths.models_dir)
    engine_registry = create_engine_registry()
    queue_service = QueueService(repo, event_bus=event_bus)
    recovery_service = RecoveryService(repo, workspace_manager, event_bus=event_bus)
    orchestrator = JobOrchestrator(
        repo=repo,
        audio_processor=audio_processor,
        monitor=monitor,
        registry=engine_registry,
        event_bus=event_bus,
        workspace_cleaner=workspace_manager.delete_workspace,
    )
    if register_shutdown_hooks:
        orchestrator.register_shutdown_hooks(register_atexit=True, register_signals=True)

    import_uc = ImportTxtUseCase(validate_and_read_txt)
    enqueue_uc = EnqueueJobUseCase(repo, workspace_manager, event_bus=event_bus)
    control_uc = ControlJobUseCase(queue_service, repo, workspace_manager, event_bus=event_bus)
    reorder_uc = ReorderQueueUseCase(queue_service)

    recovery_report = recovery_service.reconcile()
    logger.info(
        "Application container initialized",
        extra={
            "recovered_jobs": len(recovery_report.recovered_job_ids),
            "reset_chunks": recovery_report.reset_chunks,
            "removed_tmp_files": recovery_report.removed_tmp_files,
            "engines": engine_registry.list_engine_ids(),
        },
    )

    return AppContainer(
        paths=resolved_paths,
        logger=logger,
        event_bus=event_bus,
        workspace_manager=workspace_manager,
        repo=repo,
        audio_processor=audio_processor,
        monitor=monitor,
        model_downloader=model_downloader,
        engine_registry=engine_registry,
        queue_service=queue_service,
        recovery_service=recovery_service,
        orchestrator=orchestrator,
        import_use_case=import_uc,
        enqueue_use_case=enqueue_uc,
        control_use_case=control_uc,
        reorder_use_case=reorder_uc,
        recovery_report=recovery_report,
    )


def _extract_logs_subcommand_args(argv: Sequence[str] | None) -> list[str] | None:
    """Return arguments after the 'logs' subcommand if invoked, otherwise None."""
    args = list(sys.argv[1:]) if argv is None else list(argv)
    if args and args[0] == "logs":
        return args[1:]
    if len(args) >= 2 and args[1] == "logs":
        return args[2:]
    return None


def _run_logs_cli(args: Sequence[str], paths: XdgPaths) -> int:
    """Print or follow the JSONL application log without acquiring the instance lock."""
    parser = argparse.ArgumentParser(
        prog="read-aloud-v2 logs",
        description="View Read-Aloud v2 JSONL application logs.",
    )
    parser.add_argument(
        "-f",
        "--follow",
        action="store_true",
        help="Follow log output as new entries are written.",
    )
    parser.add_argument(
        "-n",
        "--lines",
        type=int,
        default=50,
        help="Number of trailing lines to show (default: 50).",
    )
    parsed = parser.parse_args(list(args))

    log_file = paths.log_file
    print(f"Log file: {log_file}")
    if not log_file.is_file():
        print("Log file does not exist yet.")
        return 0

    line_limit = max(0, int(parsed.lines))
    with log_file.open("r", encoding="utf-8", errors="replace") as handle:
        tail = deque(handle, maxlen=line_limit)
        for line in tail:
            sys.stdout.write(line)
        sys.stdout.flush()

        if parsed.follow:
            try:
                while True:
                    line = handle.readline()
                    if line:
                        sys.stdout.write(line)
                        sys.stdout.flush()
                    else:
                        time.sleep(0.25)
            except KeyboardInterrupt:
                return 0
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    """Launch Read-Aloud v2 desktop studio with single-instance lock protection."""
    paths = XdgPaths.resolve()
    logs_args = _extract_logs_subcommand_args(argv)
    if logs_args is not None:
        return _run_logs_cli(logs_args, paths)

    paths.ensure_dirs()
    lock = SingleInstanceLock(paths.runtime_lock_file)

    try:
        lock.acquire(raise_on_conflict=True)
    except InstanceAlreadyRunningError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    container: AppContainer | None = None
    try:
        from PySide6.QtWidgets import QApplication

        from read_aloud.ui.engine_panels.registry import create_default_registry
        from read_aloud.ui.main_window import MainWindow, get_app_icon
        from read_aloud.ui.presenter import AppPresenter

        app = QApplication(list(argv) if argv is not None else sys.argv)
        app.setApplicationName("Read-Aloud v2")
        app_icon = get_app_icon()
        if not app_icon.isNull():
            app.setWindowIcon(app_icon)

        container = build_container(paths=paths, register_shutdown_hooks=True)
        ui_registry = create_default_registry()

        presenter = AppPresenter(
            event_bus=container.event_bus,
            orchestrator=container.orchestrator,
            queue_service=container.queue_service,
            import_use_case=container.import_use_case,
            enqueue_use_case=container.enqueue_use_case,
            control_use_case=container.control_use_case,
            reorder_use_case=container.reorder_use_case,
            model_downloader=container.model_downloader,
            monitor=container.monitor,
            log_file=container.paths.log_file,
            default_output_dir=container.paths.default_output_dir,
        )
        window = MainWindow(
            presenter=presenter,
            registry=ui_registry,
            default_output_dir=container.paths.default_output_dir,
        )
        app.aboutToQuit.connect(container.close)

        presenter.refresh_jobs()
        if container.recovery_report.recovered_job_ids:
            presenter.emit_crash_recovered(len(container.recovery_report.recovered_job_ids))

        container.orchestrator.start_background_runner()
        window.show()
        return int(app.exec())
    finally:
        if container is not None:
            container.close()
        lock.release()


if __name__ == "__main__":
    raise SystemExit(main())
