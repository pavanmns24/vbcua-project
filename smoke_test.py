from core.scoring import score_understanding


def main() -> None:
    result = score_understanding(
        semantic_score=0.82,
        pause_ratio=0.18,
        filler_rate=0.03,
        rms_energy=0.05,
    )
    assert 0 <= result.final_score <= 100
    assert result.label in {"Strong", "Moderate", "Poor"}
    print(f"Smoke test passed: {result.final_score}/100 ({result.label})")


if __name__ == "__main__":
    main()
