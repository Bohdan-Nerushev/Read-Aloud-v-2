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
from read_aloud.infrastructure.audio.ffmpeg_processor import FfmpegAudioProcessor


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
