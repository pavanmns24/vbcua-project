from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re

import librosa
import numpy as np


FILLER_WORDS = {
    "um",
    "uh",
    "erm",
    "ah",
    "like",
    "basically",
    "actually",
    "you know",
    "sort of",
    "kind of",
}


@dataclass
class AudioFeatureResult:
    duration_seconds: float
    pause_ratio: float
    rms_energy: float
    filler_count: int
    filler_rate: float
    words_per_minute: float
    sample_rate: int
    samples: np.ndarray

    def as_dict(self) -> dict:
        return {
            "duration_seconds": round(self.duration_seconds, 2),
            "pause_ratio": round(self.pause_ratio, 3),
            "rms_energy": round(self.rms_energy, 4),
            "filler_count": self.filler_count,
            "filler_rate": round(self.filler_rate, 3),
            "words_per_minute": round(self.words_per_minute, 1),
        }


def count_filler_words(transcript: str) -> int:
    text = transcript.lower()
    count = 0
    for filler in FILLER_WORDS:
        pattern = r"\b" + re.escape(filler) + r"\b"
        count += len(re.findall(pattern, text))
    return count


def analyze_audio(audio_path: str | Path, transcript: str) -> AudioFeatureResult:
    samples, sample_rate = librosa.load(str(audio_path), sr=None, mono=True)
    duration = librosa.get_duration(y=samples, sr=sample_rate)

    frame_length = 2048
    hop_length = 512
    rms = librosa.feature.rms(y=samples, frame_length=frame_length, hop_length=hop_length)[0]
    rms_energy = float(np.mean(rms)) if rms.size else 0.0

    silence_threshold = max(0.01, rms_energy * 0.45)
    silent_frames = rms < silence_threshold
    pause_ratio = float(np.mean(silent_frames)) if silent_frames.size else 0.0

    words = re.findall(r"\b[\w']+\b", transcript)
    filler_count = count_filler_words(transcript)
    minutes = max(duration / 60, 1 / 60)
    words_per_minute = len(words) / minutes
    filler_rate = filler_count / max(len(words), 1)

    return AudioFeatureResult(
        duration_seconds=float(duration),
        pause_ratio=pause_ratio,
        rms_energy=rms_energy,
        filler_count=filler_count,
        filler_rate=filler_rate,
        words_per_minute=words_per_minute,
        sample_rate=sample_rate,
        samples=samples,
    )
