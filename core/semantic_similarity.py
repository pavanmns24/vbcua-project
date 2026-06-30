from __future__ import annotations

from dataclasses import dataclass

import numpy as np


DEFAULT_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


@dataclass
class SimilarityResult:
    similarity: float
    feedback: str


def _cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    denominator = float(np.linalg.norm(a) * np.linalg.norm(b))
    if denominator == 0:
        return 0.0
    return float(np.dot(a, b) / denominator)


def compare_with_reference(
    reference_text: str,
    transcript_text: str,
    model_name: str = DEFAULT_MODEL,
) -> SimilarityResult:
    if not transcript_text.strip():
        return SimilarityResult(0.0, "No transcript was available for semantic comparison.")

    try:
        from sentence_transformers import SentenceTransformer
    except ImportError as exc:
        raise RuntimeError("Install sentence-transformers to compute semantic similarity.") from exc

    model = SentenceTransformer(model_name)
    reference_embedding, transcript_embedding = model.encode([reference_text, transcript_text])
    similarity = max(0.0, min(1.0, _cosine_similarity(reference_embedding, transcript_embedding)))

    if similarity >= 0.75:
        feedback = "The explanation closely matches the reference concept."
    elif similarity >= 0.5:
        feedback = "The explanation covers some important ideas but misses or weakens key details."
    else:
        feedback = "The explanation has low conceptual overlap with the reference."

    return SimilarityResult(similarity=similarity, feedback=feedback)
