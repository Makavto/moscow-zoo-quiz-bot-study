import pytest

from app.services.quiz_service import (
    apply_scores,
    create_empty_scores,
    determine_result,
)


def test_create_empty_scores() -> None:
    scores = create_empty_scores()

    assert scores
    assert all(score == 0 for score in scores.values())
    assert "manul" in scores
    assert "capybara" in scores


def test_apply_scores() -> None:
    scores = create_empty_scores()

    updated = apply_scores(
        scores,
        {
            "manul": 3,
            "capybara": 1,
        },
    )

    assert updated["manul"] == 3
    assert updated["capybara"] == 1

    assert scores["manul"] == 0


def test_determine_result() -> None:
    scores = create_empty_scores()
    scores["otter"] = 10
    scores["lion"] = 4

    animal_key, score = determine_result(scores)

    assert animal_key == "otter"
    assert score == 10


def test_unknown_animal_raises_error() -> None:
    scores = create_empty_scores()

    with pytest.raises(ValueError):
        apply_scores(
            scores,
            {"dragon": 100},
        )


def test_negative_score_raises_error() -> None:
    scores = create_empty_scores()

    with pytest.raises(ValueError):
        apply_scores(
            scores,
            {"manul": -1},
        )


def test_empty_scores_raise_error() -> None:
    with pytest.raises(ValueError):
        determine_result({})
