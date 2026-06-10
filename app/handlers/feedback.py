from aiogram import Bot, F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from app.config import Config
from app.database import Database
from app.keyboards import (
    cancel_keyboard,
    main_menu_keyboard,
    rating_keyboard,
)
from app.quiz_data import ANIMALS
from app.states import FeedbackStates


router = Router(name="feedback")


GUARDIAN_TEXT = """
💚 <b>Что такое программа опеки?</b>

Опека — это возможность регулярно поддерживать содержание животного в зоопарке.

Помощь может быть направлена на:

• питание животного;
• уход и ветеринарное сопровождение;
• улучшение условий содержания;
• обогащение среды;
• природоохранные и просветительские проекты.

Важно: опека не означает передачу животного в собственность. Животное продолжает жить в зоопарке под наблюдением специалистов.

Условия участия, доступных животных и актуальную стоимость необходимо проверять на официальной странице программы.
""".strip()


@router.message(Command("about"))
async def about_command(
    message: Message,
    config: Config,
) -> None:
    await message.answer(
        GUARDIAN_TEXT
        + f"\n\nОфициальная страница:\n{config.zoo_guardian_url}"
    )


@router.callback_query(F.data == "guardian:about")
async def guardian_callback(
    callback: CallbackQuery,
    config: Config,
) -> None:
    await callback.answer()

    if callback.message is not None:
        await callback.message.answer(
            GUARDIAN_TEXT
            + f"\n\nОфициальная страница:\n{config.zoo_guardian_url}"
        )


@router.callback_query(F.data == "contact:send")
async def contact_callback(
    callback: CallbackQuery,
    bot: Bot,
    database: Database,
    config: Config,
) -> None:
    latest_result = await database.get_latest_result(
        callback.from_user.id
    )

    if latest_result is None:
        await callback.answer(
            "Сначала пройди викторину",
            show_alert=True,
        )
        return

    animal = ANIMALS.get(latest_result.animal_key)

    if animal is None:
        await callback.answer(
            "Результат не найден",
            show_alert=True,
        )
        return

    username = (
        f"@{callback.from_user.username}"
        if callback.from_user.username
        else "не указан"
    )

    employee_message = (
        "📨 <b>Новое обращение по программе опеки</b>\n\n"
        f"Имя: {callback.from_user.full_name}\n"
        f"Username: {username}\n"
        f"Telegram ID: <code>{callback.from_user.id}</code>\n"
        f"Результат викторины: "
        f"{animal['emoji']} {animal['name']}\n"
        f"Баллы результата: {latest_result.score}\n\n"
        "Пользователь просит связаться с ним и рассказать "
        "о программе опеки."
    )

    try:
        await bot.send_message(
            chat_id=config.admin_chat_id,
            text=employee_message,
        )
    except Exception:
        await callback.answer(
            "Не удалось отправить обращение. "
            f"Напиши на {config.contact_email}",
            show_alert=True,
        )
        return

    await callback.answer(
        "Обращение отправлено",
        show_alert=True,
    )

    if callback.message is not None:
        await callback.message.answer(
            "✅ Я передал сотруднику твой результат и просьбу "
            "связаться.\n\n"
            f"Дополнительный контакт: {config.contact_email}"
        )


@router.message(Command("feedback"))
async def feedback_command(
    message: Message,
    state: FSMContext,
) -> None:
    await state.set_state(
        FeedbackStates.waiting_for_rating
    )

    await message.answer(
        "Оцени работу бота от 1 до 5:",
        reply_markup=rating_keyboard(),
    )


@router.callback_query(F.data == "feedback:start")
async def feedback_start_callback(
    callback: CallbackQuery,
    state: FSMContext,
) -> None:
    await callback.answer()

    await state.set_state(
        FeedbackStates.waiting_for_rating
    )

    if callback.message is not None:
        await callback.message.answer(
            "Оцени работу бота от 1 до 5:",
            reply_markup=rating_keyboard(),
        )


@router.callback_query(
    FeedbackStates.waiting_for_rating,
    F.data.startswith("feedback:rating:"),
)
async def feedback_rating_callback(
    callback: CallbackQuery,
    state: FSMContext,
) -> None:
    try:
        rating = int(callback.data.rsplit(":", 1)[1])
    except ValueError:
        await callback.answer(
            "Некорректная оценка",
            show_alert=True,
        )
        return

    if rating not in range(1, 6):
        await callback.answer(
            "Оценка должна быть от 1 до 5",
            show_alert=True,
        )
        return

    await state.update_data(rating=rating)
    await state.set_state(
        FeedbackStates.waiting_for_text
    )

    await callback.answer("Оценка сохранена")

    if callback.message is not None:
        await callback.message.answer(
            "Теперь напиши отзыв одним сообщением.\n\n"
            "Например: что понравилось или что можно улучшить.",
            reply_markup=cancel_keyboard(),
        )


@router.message(FeedbackStates.waiting_for_text)
async def feedback_text_message(
    message: Message,
    state: FSMContext,
    database: Database,
    bot: Bot,
    config: Config,
) -> None:
    if message.text is None:
        await message.answer(
            "Пожалуйста, отправь отзыв обычным текстом."
        )
        return

    text = message.text.strip()

    if len(text) < 3:
        await message.answer(
            "Отзыв слишком короткий. Напиши хотя бы несколько слов."
        )
        return

    if len(text) > 2000:
        await message.answer(
            "Отзыв слишком длинный. Максимум — 2000 символов."
        )
        return

    state_data = await state.get_data()
    rating = state_data.get("rating")

    if message.from_user is not None:
        await database.upsert_user(message.from_user)

        await database.save_feedback(
            user_id=message.from_user.id,
            text=text,
            rating=rating,
        )

        username = (
            f"@{message.from_user.username}"
            if message.from_user.username
            else "не указан"
        )

        try:
            await bot.send_message(
                chat_id=config.admin_chat_id,
                text=(
                    "💬 <b>Новый отзыв</b>\n\n"
                    f"Пользователь: {message.from_user.full_name}\n"
                    f"Username: {username}\n"
                    f"Telegram ID: "
                    f"<code>{message.from_user.id}</code>\n"
                    f"Оценка: {rating}/5\n\n"
                    f"{text}"
                ),
            )
        except Exception:
            pass

    await state.clear()

    await message.answer(
        "Спасибо! Отзыв сохранён. 💚",
        reply_markup=main_menu_keyboard(),
    )
