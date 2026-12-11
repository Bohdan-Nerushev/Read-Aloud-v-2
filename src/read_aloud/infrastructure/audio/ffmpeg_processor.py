"""FFmpeg/ffprobe + stdlib wave audio validation, post-processing, and export."""

from __future__ import annotations

import array
import json
import logging
import math
import os
import re
import subprocess
import tempfile
import wave
from collections.abc import Sequence
from pathlib import Path
from typing import Final

from read_aloud.domain.configs import ExportConfig, ExportFormat
from read_aloud.domain.errors import FatalError, StorageError, TransientError, ValidationError

_logger = logging.getLogger("read_aloud")
_MIN_RMS_THRESHOLD: Final[float] = 1e-5
_UNSAFE_FILENAME_RE: Final[re.Pattern[str]] = re.compile(r'[<>:"/\\|?*\x00-\x1f]')


class FfmpegAudioProcessor:
    """AudioProcessorPort implementation using ffmpeg/ffprobe and stdlib wave (no pydub)."""

    def __init__(
        self,
        *,
        sentence_pause_sec: float = 0.30,
        paragraph_pause_sec: float = 0.65,
        target_sample_rate: int = 24000,
        target_channels: int = 1,
        ffmpeg_bin: str = "ffmpeg",
        ffprobe_bin: str = "ffprobe",
    ) -> None:
        self._sentence_pause_sec = sentence_pause_sec
        self._paragraph_pause_sec = paragraph_pause_sec
        self._target_sample_rate = target_sample_rate
        self._target_channels = target_channels
        self._ffmpeg_bin = ffmpeg_bin
        self._ffprobe_bin = ffprobe_bin

    def validate_chunk_audio(self, wav_path: Path) -> float:
        """Verify WAV exists, has positive duration, and non-zero RMS energy."""
        if not wav_path.exists() or not wav_path.is_file():
            raise ValidationError(f"Chunk audio file not found: '{wav_path}'")
        if wav_path.stat().st_size <= 0:
            raise ValidationError(f"Chunk audio file is empty: '{wav_path}'")

        try:
            with wave.open(str(wav_path), "rb") as wf:
                nchannels = wf.getnchannels()
                sampwidth = wf.getsampwidth()
                framerate = wf.getframerate()
                nframes = wf.getnframes()
                raw = wf.readframes(nframes)
        except (wave.Error, EOFError, OSError) as exc:
            raise ValidationError(f"Corrupt or unreadable WAV file '{wav_path}': {exc}") from exc

        if nchannels <= 0 or framerate <= 0 or nframes <= 0 or not raw:
            raise ValidationError(f"Chunk audio has zero duration: '{wav_path}'")

        rms = _compute_pcm_rms(raw, sampwidth)
        if rms < _MIN_RMS_THRESHOLD:
            raise TransientError(
                f"Chunk audio '{wav_path.name}' is silent or pure-zero (RMS={rms:.2e})."
            )

        return nframes / framerate

    def post_process_chunk(
        self,
        input_path: Path,
        output_path: Path,
        *,
        paragraph_end: bool = False,
    ) -> float:
        """Normalize chunk to 24kHz mono PCM WAV, append sentence/paragraph silence, write atomically."""
        if not input_path.exists() or not input_path.is_file() or input_path.stat().st_size <= 0:
            raise ValidationError(f"Invalid input chunk audio: '{input_path}'")

        output_path.parent.mkdir(parents=True, exist_ok=True)
        pause_sec = self._paragraph_pause_sec if paragraph_end else self._sentence_pause_sec
        norm_tmp = output_path.with_name(f".{output_path.name}.norm.tmp")
        out_tmp = output_path.with_name(f"{output_path.name}.tmp")

        try:
            _logger.info(
                "FFmpeg post_process_chunk started",
                extra={"output_file": output_path.name, "paragraph_end": paragraph_end},
            )
            if _is_zero_frame_wav(input_path):
                raise ValidationError(f"Chunk audio has zero duration: '{input_path}'")
            if _matches_target_pcm_wav(
                input_path, self._target_sample_rate, self._target_channels
            ):
                source_for_silence = input_path
            else:
                self._run_ffmpeg(
                    [
                        "-y",
                        "-v",
                        "error",
                        "-i",
                        str(input_path),
                        "-vn",
                        "-ar",
                        str(self._target_sample_rate),
                        "-ac",
                        str(self._target_channels),
                        "-c:a",
                        "pcm_s16le",
                        "-f",
                        "wav",
                        str(norm_tmp),
                    ]
                )
                source_for_silence = norm_tmp
            self.validate_chunk_audio(source_for_silence)
            total_duration = _append_silence_wav_atomic(
                source_wav=source_for_silence,
                tmp_output_wav=out_tmp,
                final_output_wav=output_path,
                pause_sec=pause_sec,
            )
            _logger.info(
                "FFmpeg post_process_chunk completed",
                extra={"output_file": output_path.name, "duration_sec": round(total_duration, 3)},
            )
            return total_duration
        except Exception as exc:
            _logger.error(
                "FFmpeg post_process_chunk failed",
                extra={"output_file": output_path.name, "error": str(exc)},
            )
            raise
        finally:
            norm_tmp.unlink(missing_ok=True)
            out_tmp.unlink(missing_ok=True)

    def export_audiobook(
        self,
        chunk_paths: Sequence[Path],
        export_config: ExportConfig,
        *,
        title: str | None = None,
    ) -> Path:
        """Concatenate chunks via ffmpeg concat demuxer, encode to MP3/WAV, validate via ffprobe, replace atomically."""
        if not chunk_paths:
            raise ValidationError("Cannot export audiobook: no audio chunks provided.")

        resolved_chunks: list[Path] = []
        for path in chunk_paths:
            if not path.exists() or not path.is_file() or path.stat().st_size <= 0:
                raise ValidationError(f"Missing or empty chunk audio for export: '{path}'")
            resolved_chunks.append(path.resolve())

        output_dir = export_config.output_dir
        output_dir.mkdir(parents=True, exist_ok=True)

        ext = ".mp3" if export_config.format == ExportFormat.MP3 else ".wav"
        raw_name = export_config.output_name.strip() or (title or "").strip() or "audiobook"
        stem = _sanitize_stem(raw_name, ext)
        target_path = _resolve_collision_safe_path(output_dir, stem, ext)
        tmp_output = target_path.with_name(f".{target_path.name}.tmp")

        metadata_title = (title or stem).strip()
        concat_fd, concat_name = tempfile.mkstemp(prefix="read_aloud_concat_", suffix=".txt")
        concat_file = Path(concat_name)

        try:
            _logger.info(
                "FFmpeg export_audiobook started",
                extra={
                    "output_file": target_path.name,
                    "format": export_config.format.value,
                    "chunk_count": len(resolved_chunks),
                },
            )
            with os.fdopen(concat_fd, "w", encoding="utf-8") as handle:
                for chunk_path in resolved_chunks:
                    escaped = str(chunk_path).replace("'", "'\\''")
                    handle.write(f"file '{escaped}'\n")

            args = [
                "-y",
                "-v",
                "error",
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                str(concat_file),
                "-vn",
                "-ar",
                str(export_config.sample_rate),
                "-ac",
                str(export_config.channels),
            ]

            if export_config.format == ExportFormat.MP3:
                args.extend(["-c:a", "libmp3lame", "-b:a", export_config.bitrate])
                if metadata_title:
                    args.extend(["-metadata", f"title={metadata_title}"])
                args.extend(["-f", "mp3", str(tmp_output)])
            else:
                args.extend(["-c:a", "pcm_s16le"])
                if metadata_title:
                    args.extend(["-metadata", f"title={metadata_title}"])
                args.extend(["-f", "wav", str(tmp_output)])

            self._run_ffmpeg(args)
            _fsync_file(tmp_output)

            duration = self.probe_duration(tmp_output)
            if duration <= 0.0:
                raise FatalError(f"Exported audio failed ffprobe duration validation: '{target_path.name}'")

            os.replace(tmp_output, target_path)
            _logger.info(
                "FFmpeg export_audiobook completed",
                extra={
                    "output_file": target_path.name,
                    "format": export_config.format.value,
                    "duration_sec": round(duration, 3),
                },
            )
            return target_path
        except OSError as exc:
            _logger.error(
                "FFmpeg export_audiobook failed",
                extra={"output_file": target_path.name, "error": str(exc)},
            )
            raise StorageError(f"Failed to finalize exported file '{target_path}': {exc}") from exc
        except Exception as exc:
            _logger.error(
                "FFmpeg export_audiobook failed",
                extra={"output_file": target_path.name, "error": str(exc)},
            )
            raise
        finally:
            concat_file.unlink(missing_ok=True)
            tmp_output.unlink(missing_ok=True)

    def probe_duration(self, media_path: Path) -> float:
        """Return audio duration in seconds via ffprobe, raising ValidationError on invalid media."""
        try:
            proc = subprocess.run(
                [
                    self._ffprobe_bin,
                    "-v",
                    "error",
                    "-select_streams",
                    "a:0",
                    "-show_entries",
                    "format=duration:stream=codec_name,sample_rate,channels",
                    "-of",
                    "json",
                    str(media_path),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
        except OSError as exc:
            raise FatalError(f"Failed to execute ffprobe: {exc}") from exc

        if proc.returncode != 0:
            raise ValidationError(
                f"ffprobe rejected '{media_path.name}': {proc.stderr.strip() or 'unknown error'}"
            )

        try:
            data = json.loads(proc.stdout)
            streams = data.get("streams", [])
            duration = float(data.get("format", {}).get("duration", 0.0))
        except (ValueError, TypeError, json.JSONDecodeError) as exc:
            raise ValidationError(f"Invalid ffprobe output for '{media_path.name}': {exc}") from exc

        if not streams or duration <= 0.0:
            raise ValidationError(f"No valid audio stream found in '{media_path.name}'.")
        return duration

    def _run_ffmpeg(self, args: list[str]) -> None:
        try:
            proc = subprocess.run(
                [self._ffmpeg_bin, *args],
                capture_output=True,
                text=True,
                check=False,
            )
        except OSError as exc:
            raise FatalError(f"Failed to execute ffmpeg: {exc}") from exc

        if proc.returncode != 0:
            raise FatalError(
                f"ffmpeg failed (exit {proc.returncode}): {proc.stderr.strip() or 'unknown error'}"
            )


def _is_zero_frame_wav(wav_path: Path) -> bool:
    """Return True when wav_path is a readable WAV container with zero audio frames."""
    try:
        with wave.open(str(wav_path), "rb") as wf:
            return wf.getnchannels() <= 0 or wf.getframerate() <= 0 or wf.getnframes() <= 0
    except (wave.Error, EOFError, OSError):
        return False


def _matches_target_pcm_wav(wav_path: Path, sample_rate: int, channels: int) -> bool:
    """Return True if wav_path is a non-empty 16-bit PCM WAV matching target rate and channels."""
    try:
        with wave.open(str(wav_path), "rb") as wf:
            return (
                wf.getnchannels() == channels
                and wf.getframerate() == sample_rate
                and wf.getsampwidth() == 2
                and wf.getnframes() > 0
            )
    except (wave.Error, EOFError, OSError):
        return False


def _compute_pcm_rms(raw: bytes, sampwidth: int) -> float:
    """Compute normalized RMS energy (0.0..1.0) for 8/16/24/32-bit PCM bytes."""
    if sampwidth == 2:
        samples = array.array("h")
        samples.frombytes(raw[: len(raw) - (len(raw) % 2)])
        if not samples:
            return 0.0
        mean_sq = sum(s * s for s in samples) / len(samples)
        return math.sqrt(mean_sq) / 32768.0

    if sampwidth == 1:
        if not raw:
            return 0.0
        mean_sq = sum((b - 128) * (b - 128) for b in raw) / len(raw)
        return math.sqrt(mean_sq) / 128.0

    if sampwidth == 4:
        samples = array.array("i")
        samples.frombytes(raw[: len(raw) - (len(raw) % 4)])
        if not samples:
            return 0.0
        mean_sq = sum(s * s for s in samples) / len(samples)
        return math.sqrt(mean_sq) / 2147483648.0

    if sampwidth == 3:
        count = len(raw) // 3
        if count == 0:
            return 0.0
        total_sq = 0
        for offset in range(0, count * 3, 3):
            val = int.from_bytes(raw[offset : offset + 3], byteorder="little", signed=True)
            total_sq += val * val
        return math.sqrt(total_sq / count) / 8388608.0

    raise ValidationError(f"Unsupported WAV sample width: {sampwidth} bytes")


def _append_silence_wav_atomic(
    *,
    source_wav: Path,
    tmp_output_wav: Path,
    final_output_wav: Path,
    pause_sec: float,
) -> float:
    """Copy PCM frames from source_wav, append silence frames, fsync, and os.replace."""
    with wave.open(str(source_wav), "rb") as src:
        params = src.getparams()
        frames = src.readframes(params.nframes)

    silence_frames = max(0, int(round(pause_sec * params.framerate)))
    silence_bytes = b"\x00" * (silence_frames * params.nchannels * params.sampwidth)

    with tmp_output_wav.open("wb") as raw_handle:
        with wave.open(raw_handle, "wb") as dst:
            dst.setnchannels(params.nchannels)
            dst.setsampwidth(params.sampwidth)
            dst.setframerate(params.framerate)
            dst.writeframes(frames)
            if silence_bytes:
                dst.writeframes(silence_bytes)
        raw_handle.flush()
        os.fsync(raw_handle.fileno())

    os.replace(tmp_output_wav, final_output_wav)
    return (params.nframes + silence_frames) / params.framerate


def _sanitize_stem(raw_name: str, expected_ext: str) -> str:
    name = raw_name.strip()
    if name.lower().endswith(expected_ext.lower()):
        name = name[: -len(expected_ext)]
    cleaned = _UNSAFE_FILENAME_RE.sub("_", name).strip(" .")
    return cleaned or "audiobook"


def _resolve_collision_safe_path(output_dir: Path, stem: str, ext: str) -> Path:
    candidate = output_dir / f"{stem}{ext}"
    if not candidate.exists():
        return candidate

    suffix = 1
    while True:
        candidate = output_dir / f"{stem}_{suffix}{ext}"
        if not candidate.exists():
            return candidate
        suffix += 1


def _fsync_file(path: Path) -> None:
    with path.open("rb+") as handle:
        handle.flush()
        os.fsync(handle.fileno())
