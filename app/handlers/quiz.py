from pathlib import Path

from aiogram import Bot, F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, FSInputFile, Message

from app.config import Config
from app.database import Database
from app.keyboards import question_keyboard, result_keyboard
from app.quiz_data import ANIMALS, QUESTIONS
from app.services.quiz_service import (
    apply_scores,
    create_empty_scores,
    determine_result,
)
from app.states import QuizStates


router = Router(name="quiz")


async def send_question(
    message: Message,
    question_index: int,
) -> None:
    question = QUESTIONS[question_index]

    progress = (
        f"Вопрос {question_index + 1} из {len(QUESTIONS)}"
    )

    await message.answer(
        f"<b>{progress}</b>\n\n{question['text']}",
        reply_markup=question_keyboard(
            question_index,
            question["answers"],
        ),
    )


async def begin_quiz(
    message: Message,
    state: FSMContext,
) -> None:
    await state.clear()

    await state.set_state(QuizStates.answering)
    await state.update_data(
        question_index=0,
        scores=create_empty_scores(),
        answers=[],
    )

    await message.answer(
        "Отлично! Начинаем. Выбирай по одному ответу на каждый вопрос."
    )
    await send_question(message, 0)


@router.message(Command("quiz"))
async def quiz_command(
    message: Message,
    state: FSMContext,
    database: Database,
) -> None:
    if message.from_user is not None:
        await database.upsert_user(message.from_user)

    await begin_quiz(message, state)


@router.callback_query(F.data.in_({"quiz:start", "quiz:restart"}))
async def quiz_start_callback(
    callback: CallbackQuery,
    state: FSMContext,
    database: Database,
) -> None:
    await callback.answer()

    if callback.from_user is not None:
        await database.upsert_user(callback.from_user)

    if callback.message is not None:
        await begin_quiz(callback.message, state)


@router.callback_query(
    QuizStates.answering,
    F.data.startswith("quiz:answer:"),
)
async def process_answer(
    callback: CallbackQuery,
    state: FSMContext,
    database: Database,
    config: Config,
) -> None:
    if callback.message is None:
        await callback.answer()
        return

    callback_parts = callback.data.split(":")

    if len(callback_parts) != 4:
        await callback.answer(
            "Некорректный ответ",
            show_alert=True,
        )
        return

    try:
        callback_question_index = int(callback_parts[2])
        answer_index = int(callback_parts[3])
    except ValueError:
        await callback.answer(
            "Некорректный номер ответа",
            show_alert=True,
        )
        return

    state_data = await state.get_data()
    current_question_index = state_data.get("question_index")

    if current_question_index != callback_question_index:
        await callback.answer(
            "Этот вопрос уже обработан",
            show_alert=False,
        )
        return

    if not 0 <= current_question_index < len(QUESTIONS):
        await callback.answer(
            "Викторина уже завершена",
            show_alert=True,
        )
        return

    question = QUESTIONS[current_question_index]

    if not 0 <= answer_index < len(question["answers"]):
        await callback.answer(
            "Такого варианта ответа нет",
            show_alert=True,
        )
        return

    answer = question["answers"][answer_index]

    current_scores = state_data.get(
        "scores",
        create_empty_scores(),
    )
    updated_scores = apply_scores(
        current_scores,
        answer["scores"],
    )

    answers = state_data.get("answers", [])
    answers.append(
        {
            "question_index": current_question_index,
            "question": question["text"],
            "answer_index": answer_index,
            "answer": answer["text"],
        }
    )

    next_question_index = current_question_index + 1

    await state.update_data(
        question_index=next_question_index,
        scores=updated_scores,
        answers=answers,
    )

    await callback.answer("Ответ принят")

    try:
        await callback.message.edit_reply_markup(
            reply_markup=None
        )
    except Exception:
        pass

    if next_question_index < len(QUESTIONS):
        await send_question(
            callback.message,
            next_question_index,
        )
        return

    animal_key, score = determine_result(updated_scores)
    animal = ANIMALS[animal_key]

    await database.save_quiz_result(
        user_id=callback.from_user.id,
        animal_key=animal_key,
        score=score,
        answers=answers,
    )

    result_text = (
        f"{animal['emoji']} <b>Твоё тотемное животное — "
        f"{animal['name']}!</b>\n\n"
        f"{animal['short_description']}\n\n"
        f"{animal['full_description']}\n\n"
        "💚 <b>А теперь серьёзная часть.</b>\n"
        "Московский зоопарк развивает программу опеки над животными. "
        "Опекун помогает поддерживать содержание выбранного животного "
        "и участвует в важном деле сохранения и благополучия животных.\n\n"
        "Нажми кнопку ниже, чтобы узнать больше."
    )

    image_path = Path(animal["image"])

    if image_path.exists():
        await callback.message.answer_photo(
            photo=FSInputFile(image_path),
            caption=result_text,
            reply_markup=result_keyboard(
                animal_key,
                config.zoo_guardian_url,
            ),
        )
    else:
        await callback.message.answer(
            result_text
            + "\n\n⚠️ Фотография пока не добавлена в проект.",
            reply_markup=result_keyboard(
                animal_key,
                config.zoo_guardian_url,
            ),
        )

    await state.clear()
