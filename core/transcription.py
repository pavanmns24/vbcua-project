from __future__ import annotations

from dataclasses import dataclass
from importlib import import_module
from pathlib import Path


@dataclass
class TranscriptResult:
    text: str
    engine: str


def transcribe_audio(audio_path: str | Path, model_name: str = "tiny") -> TranscriptResult:
    """Transcribe audio with local Whisper-compatible libraries.

    The app first tries faster-whisper, then openai-whisper. Imports are dynamic
    so VS Code does not report missing optional packages before installation.
    """
    path = str(audio_path)

    try:
        faster_whisper = import_module("faster_whisper")
        model = faster_whisper.WhisperModel(model_name, device="cpu", compute_type="int8")
        segments, _info = model.transcribe(path, beam_size=5)
        text = " ".join(segment.text.strip() for segment in segments).strip()
        return TranscriptResult(text=text, engine=f"faster-whisper:{model_name}")
    except ImportError:
        pass

    try:
        whisper = import_module("whisper")
        model = whisper.load_model(model_name)
        result = model.transcribe(path)
        return TranscriptResult(text=str(result.get("text", "")).strip(), engine=f"whisper:{model_name}")
    except ImportError as exc:
        raise RuntimeError(
            "Install faster-whisper or openai-whisper to enable local transcription."
        ) from exc
