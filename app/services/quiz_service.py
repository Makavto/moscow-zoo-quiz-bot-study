from collections.abc import Mapping

from app.quiz_data import ANIMALS


def create_empty_scores() -> dict[str, int]:
    return {
        animal_key: 0
        for animal_key in ANIMALS
    }


def apply_scores(
    current_scores: Mapping[str, int],
    answer_scores: Mapping[str, int],
) -> dict[str, int]:
    updated_scores = dict(current_scores)

    for animal_key, points in answer_scores.items():
        if animal_key not in updated_scores:
            raise ValueError(
                f"Неизвестное животное в системе баллов: {animal_key}"
            )

        if points < 0:
            raise ValueError("Количество баллов не может быть отрицательным")

        updated_scores[animal_key] += points

    return updated_scores


def determine_result(scores: Mapping[str, int]) -> tuple[str, int]:
    if not scores:
        raise ValueError("Словарь баллов не может быть пустым")

    valid_scores = {
        key: value
        for key, value in scores.items()
        if key in ANIMALS
    }

    if not valid_scores:
        raise ValueError("Не найдено ни одного допустимого животного")

    animal_key = max(
        valid_scores,
        key=lambda key: (
            valid_scores[key],
            key,
        ),
    )

    return animal_key, valid_scores[animal_key]
