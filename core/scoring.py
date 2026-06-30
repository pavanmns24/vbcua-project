from __future__ import annotations

from dataclasses import dataclass


SCORING_WEIGHTS = {
    "semantic": 0.7,
    "pause": 0.15,
    "filler": 0.1,
    "energy": 0.05,
}


@dataclass
class ScoreResult:
    final_score: float
    label: str
    feedback: str


def _bounded(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, value))


def score_understanding(
    semantic_score: float,
    pause_ratio: float,
    filler_rate: float,
    rms_energy: float,
) -> ScoreResult:
    semantic_component = _bounded(semantic_score)
    pause_component = 1.0 - _bounded(pause_ratio)
    filler_component = 1.0 - _bounded(filler_rate * 5)
    energy_component = _bounded(rms_energy / 0.08)

    weighted = (
        semantic_component * SCORING_WEIGHTS["semantic"]
        + pause_component * SCORING_WEIGHTS["pause"]
        + filler_component * SCORING_WEIGHTS["filler"]
        + energy_component * SCORING_WEIGHTS["energy"]
    )
    final_score = round(weighted * 100, 2)

    if final_score >= 75:
        label = "Strong"
        feedback = "Strong understanding: the explanation is conceptually aligned and reasonably fluent."
    elif final_score >= 50:
        label = "Moderate"
        feedback = "Moderate understanding: the answer shows partial understanding but needs clearer coverage or fluency."
    else:
        label = "Poor"
        feedback = "Poor understanding: the explanation needs stronger concept coverage and clearer delivery."

    return ScoreResult(final_score=final_score, label=label, feedback=feedback)
