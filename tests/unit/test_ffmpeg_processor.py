"""Unit and ffprobe integration tests for FfmpegAudioProcessor."""

from __future__ import annotations

import array
import json
import math
import subprocess
import wave
from pathlib import Path

import pytest

from read_aloud.domain.configs import ExportConfig, ExportFormat
from read_aloud.domain.errors import TransientError, ValidationError
from read_aloud.domain.ports import AudioProcessorPort
from read_aloud.infrastructure.audio.ffmpeg_processor import (
    FfmpegAudioProcessor,
    _matches_target_pcm_wav,
)


def _write_tone_wav(
    path: Path,
    *,
    duration_sec: float = 0.5,
    sample_rate: int = 24000,
    channels: int = 1,
    freq_hz: float = 440.0,
    amplitude: float = 0.4,
) -> Path:
    nframes = int(round(duration_sec * sample_rate))
    samples = array.array("h")
    scale = int(32767 * amplitude)
    for i in range(nframes):
        val = int(scale * math.sin(2.0 * math.pi * freq_hz * (i / sample_rate)))
        for _ in range(channels):
            samples.append(val)

    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(channels)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(samples.tobytes())
    return path


def _ffprobe_json(path: Path) -> dict[str, object]:
    proc = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=format_name,duration:format_tags=title:stream=codec_name,sample_rate,channels",
            "-of",
            "json",
            str(path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(proc.stdout)


def test_validate_chunk_audio_accepts_valid_and_rejects_anomalies(tmp_path: Path) -> None:
    processor = FfmpegAudioProcessor()
    assert isinstance(processor, AudioProcessorPort)

    valid_wav = _write_tone_wav(tmp_path / "tone.wav", duration_sec=0.5)
    assert processor.validate_chunk_audio(valid_wav) == pytest.approx(0.5, abs=0.02)

    # Missing file -> ValidationError.
    with pytest.raises(ValidationError):
        processor.validate_chunk_audio(tmp_path / "missing.wav")

    # Empty 0-byte file -> ValidationError.
    empty_wav = tmp_path / "empty.wav"
    empty_wav.write_bytes(b"")
    with pytest.raises(ValidationError):
        processor.validate_chunk_audio(empty_wav)

    # Corrupt non-WAV bytes -> ValidationError.
    corrupt_wav = tmp_path / "corrupt.wav"
    corrupt_wav.write_bytes(b"not a valid wav header")
    with pytest.raises(ValidationError):
        processor.validate_chunk_audio(corrupt_wav)

    # Pure-zero silent WAV -> TransientError.
    silent_wav = _write_tone_wav(tmp_path / "silent.wav", duration_sec=0.4, amplitude=0.0)
    with pytest.raises(TransientError):
        processor.validate_chunk_audio(silent_wav)


def test_post_process_chunk_normalizes_and_appends_sentence_or_paragraph_silence(
    tmp_path: Path,
) -> None:
    processor = FfmpegAudioProcessor(sentence_pause_sec=0.30, paragraph_pause_sec=0.65)
    # Input at 16kHz stereo to confirm resampling + downmix to 24kHz mono.
    raw_in = _write_tone_wav(
        tmp_path / "raw_16k_stereo.wav",
        duration_sec=0.5,
        sample_rate=16000,
        channels=2,
    )

    sent_out = tmp_path / "processed" / "chunk_00001.wav"
    sent_dur = processor.post_process_chunk(raw_in, sent_out, paragraph_end=False)
    assert sent_dur == pytest.approx(0.80, abs=0.03)
    with wave.open(str(sent_out), "rb") as wf:
        assert wf.getframerate() == 24000
        assert wf.getnchannels() == 1
        assert wf.getsampwidth() == 2

    para_out = tmp_path / "processed" / "chunk_00002.wav"
    para_dur = processor.post_process_chunk(raw_in, para_out, paragraph_end=True)
    assert para_dur == pytest.approx(1.15, abs=0.03)
    assert list((tmp_path / "processed").glob("*.tmp")) == []


def test_export_audiobook_mp3_and_wav_with_collision_safe_suffixes(tmp_path: Path) -> None:
    processor = FfmpegAudioProcessor()
    c1 = _write_tone_wav(tmp_path / "chunks" / "chunk_00001.wav", duration_sec=0.4, freq_hz=440.0)
    c2 = _write_tone_wav(tmp_path / "chunks" / "chunk_00002.wav", duration_sec=0.4, freq_hz=660.0)

    out_dir = tmp_path / "final"
    mp3_cfg = ExportConfig(
        format=ExportFormat.MP3,
        output_dir=out_dir,
        output_name="My Book",
        bitrate="128k",
        sample_rate=24000,
        channels=1,
    )

    mp3_1 = processor.export_audiobook([c1, c2], mp3_cfg, title="My Book Title")
    assert mp3_1 == out_dir / "My Book.mp3"
    assert mp3_1.exists()

    probe_mp3 = _ffprobe_json(mp3_1)
    stream = probe_mp3["streams"][0]
    assert stream["codec_name"] == "mp3"
    assert int(stream["sample_rate"]) == 24000
    assert int(stream["channels"]) == 1
    assert float(probe_mp3["format"]["duration"]) == pytest.approx(0.8, abs=0.15)
    assert probe_mp3["format"]["tags"]["title"] == "My Book Title"

    # Exporting again with the same name produces _1 and _2 without overwriting.
    mp3_2 = processor.export_audiobook([c1, c2], mp3_cfg, title="My Book Title")
    mp3_3 = processor.export_audiobook([c1, c2], mp3_cfg, title="My Book Title")
    assert mp3_2 == out_dir / "My Book_1.mp3"
    assert mp3_3 == out_dir / "My Book_2.mp3"
    assert mp3_1.exists() and mp3_2.exists() and mp3_3.exists()

    # WAV export with pcm_s16le.
    wav_cfg = ExportConfig(
        format=ExportFormat.WAV,
        output_dir=out_dir,
        output_name="My Book",
        sample_rate=24000,
        channels=1,
    )
    wav_out = processor.export_audiobook([c1, c2], wav_cfg, title="My Book WAV")
    assert wav_out == out_dir / "My Book.wav"
    probe_wav = _ffprobe_json(wav_out)
    wav_stream = probe_wav["streams"][0]
    assert wav_stream["codec_name"] == "pcm_s16le"
    assert int(wav_stream["sample_rate"]) == 24000
    assert int(wav_stream["channels"]) == 1
    assert float(probe_wav["format"]["duration"]) == pytest.approx(0.8, abs=0.05)

    # No leftover .tmp files in output directory.
    assert list(out_dir.glob("*.tmp")) == []


def test_matches_target_pcm_wav_handles_invalid_and_boundary_inputs(tmp_path: Path) -> None:
    valid_24k = _write_tone_wav(
        tmp_path / "valid_24k.wav",
        duration_sec=0.2,
        sample_rate=24000,
        channels=1,
    )
    assert _matches_target_pcm_wav(valid_24k, 24000, 1) is True

    # Non-matching sample rate or channels.
    wrong_rate = _write_tone_wav(
        tmp_path / "wrong_rate.wav",
        duration_sec=0.2,
        sample_rate=16000,
        channels=1,
    )
    assert _matches_target_pcm_wav(wrong_rate, 24000, 1) is False

    wrong_channels = _write_tone_wav(
        tmp_path / "wrong_channels.wav",
        duration_sec=0.2,
        sample_rate=24000,
        channels=2,
    )
    assert _matches_target_pcm_wav(wrong_channels, 24000, 1) is False

    # Non-16-bit (8-bit PCM) WAV.
    eight_bit = tmp_path / "eight_bit.wav"
    with wave.open(str(eight_bit), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(1)
        wf.setframerate(24000)
        wf.writeframes(b"\x80" * 2400)
    assert _matches_target_pcm_wav(eight_bit, 24000, 1) is False

    # Zero-frame WAV.
    zero_frames = tmp_path / "zero_frames.wav"
    with wave.open(str(zero_frames), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(24000)
        wf.writeframes(b"")
    assert _matches_target_pcm_wav(zero_frames, 24000, 1) is False

    # Missing, 0-byte, and corrupt files.
    assert _matches_target_pcm_wav(tmp_path / "missing.wav", 24000, 1) is False

    empty = tmp_path / "empty.wav"
    empty.write_bytes(b"")
    assert _matches_target_pcm_wav(empty, 24000, 1) is False

    corrupt = tmp_path / "corrupt.wav"
    corrupt.write_bytes(b"not a valid wav")
    assert _matches_target_pcm_wav(corrupt, 24000, 1) is False


def test_post_process_chunk_skips_ffmpeg_for_matching_24k_mono_pcm_wav(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    processor = FfmpegAudioProcessor(sentence_pause_sec=0.30, paragraph_pause_sec=0.65)
    ffmpeg_calls: list[list[str]] = []
    real_run_ffmpeg = processor._run_ffmpeg

    def _spy_run_ffmpeg(args: list[str]) -> None:
        ffmpeg_calls.append(args)
        real_run_ffmpeg(args)

    monkeypatch.setattr(processor, "_run_ffmpeg", _spy_run_ffmpeg)

    raw_in = _write_tone_wav(
        tmp_path / "raw_24k_mono.wav",
        duration_sec=0.5,
        sample_rate=24000,
        channels=1,
    )

    sent_out = tmp_path / "processed" / "chunk_00001.wav"
    sent_dur = processor.post_process_chunk(raw_in, sent_out, paragraph_end=False)
    assert sent_dur == pytest.approx(0.80, abs=0.03)
    assert len(ffmpeg_calls) == 0
    with wave.open(str(sent_out), "rb") as wf:
        assert wf.getframerate() == 24000
        assert wf.getnchannels() == 1
        assert wf.getsampwidth() == 2

    para_out = tmp_path / "processed" / "chunk_00002.wav"
    para_dur = processor.post_process_chunk(raw_in, para_out, paragraph_end=True)
    assert para_dur == pytest.approx(1.15, abs=0.03)
    assert len(ffmpeg_calls) == 0
    assert list((tmp_path / "processed").glob("*.tmp")) == []

    # Silent 24kHz mono WAV still fails RMS validation with TransientError without spawning ffmpeg.
    silent_24k = _write_tone_wav(
        tmp_path / "silent_24k.wav",
        duration_sec=0.3,
        sample_rate=24000,
        channels=1,
        amplitude=0.0,
    )
    with pytest.raises(TransientError):
        processor.post_process_chunk(silent_24k, tmp_path / "processed" / "silent_out.wav")
    assert len(ffmpeg_calls) == 0


def test_post_process_chunk_runs_ffmpeg_for_non_matching_formats(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    processor = FfmpegAudioProcessor(sentence_pause_sec=0.30, paragraph_pause_sec=0.65)
    ffmpeg_calls: list[list[str]] = []
    real_run_ffmpeg = processor._run_ffmpeg

    def _spy_run_ffmpeg(args: list[str]) -> None:
        ffmpeg_calls.append(args)
        real_run_ffmpeg(args)

    monkeypatch.setattr(processor, "_run_ffmpeg", _spy_run_ffmpeg)

    raw_16k = _write_tone_wav(
        tmp_path / "raw_16k_mono.wav",
        duration_sec=0.5,
        sample_rate=16000,
        channels=1,
    )
    out_16k = tmp_path / "processed" / "chunk_16k.wav"
    dur_16k = processor.post_process_chunk(raw_16k, out_16k, paragraph_end=False)
    assert dur_16k == pytest.approx(0.80, abs=0.03)
    assert len(ffmpeg_calls) == 1
    with wave.open(str(out_16k), "rb") as wf:
        assert wf.getframerate() == 24000
        assert wf.getnchannels() == 1
        assert wf.getsampwidth() == 2

    raw_stereo = _write_tone_wav(
        tmp_path / "raw_24k_stereo.wav",
        duration_sec=0.5,
        sample_rate=24000,
        channels=2,
    )
    out_stereo = tmp_path / "processed" / "chunk_stereo.wav"
    dur_stereo = processor.post_process_chunk(raw_stereo, out_stereo, paragraph_end=True)
    assert dur_stereo == pytest.approx(1.15, abs=0.03)
    assert len(ffmpeg_calls) == 2
    assert list((tmp_path / "processed").glob("*.tmp")) == []


def test_post_process_chunk_rejects_zero_frame_wav_without_running_ffmpeg(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    processor = FfmpegAudioProcessor(sentence_pause_sec=0.30, paragraph_pause_sec=0.65)
    ffmpeg_calls: list[list[str]] = []

    def _forbid_ffmpeg(args: list[str]) -> None:
        ffmpeg_calls.append(args)
        raise AssertionError("ffmpeg should not run for a zero-frame input WAV")

    monkeypatch.setattr(processor, "_run_ffmpeg", _forbid_ffmpeg)

    zero_frame_wav = _write_tone_wav(
        tmp_path / "chunk_00603.raw.wav",
        duration_sec=0.0,
        sample_rate=22050,
        channels=1,
    )
    out_wav = tmp_path / "processed" / "chunk_00603.wav"

    with pytest.raises(ValidationError, match="zero duration") as exc_info:
        processor.post_process_chunk(zero_frame_wav, out_wav, paragraph_end=True)

    assert "chunk_00603.raw.wav" in str(exc_info.value)
    assert ".norm.tmp" not in str(exc_info.value)
    assert ffmpeg_calls == []
    assert list((tmp_path / "processed").glob("*.tmp")) == []
