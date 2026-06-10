from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder


def main_menu_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    builder.button(
        text="🐾 Узнать своё тотемное животное",
        callback_data="quiz:start",
    )
    builder.button(
        text="💚 О программе опеки",
        callback_data="guardian:about",
    )
    builder.button(
        text="💬 Оставить отзыв",
        callback_data="feedback:start",
    )

    builder.adjust(1)

    return builder.as_markup()


def question_keyboard(
    question_index: int,
    answers: list[dict],
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    for answer_index, answer in enumerate(answers):
        builder.button(
            text=answer["text"],
            callback_data=(
                f"quiz:answer:{question_index}:{answer_index}"
            ),
        )

    builder.adjust(1)

    return builder.as_markup()


def result_keyboard(
    animal_key: str,
    guardian_url: str,
) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="💚 Узнать больше об опеке",
                    callback_data="guardian:about",
                ),
            ],
            [
                InlineKeyboardButton(
                    text="📨 Связаться с сотрудником",
                    callback_data="contact:send",
                ),
            ],
            [
                InlineKeyboardButton(
                    text="📢 Поделиться результатом",
                    switch_inline_query=animal_key,
                ),
            ],
            [
                InlineKeyboardButton(
                    text="🌐 Официальная страница",
                    url=guardian_url,
                ),
            ],
            [
                InlineKeyboardButton(
                    text="🔄 Попробовать ещё раз",
                    callback_data="quiz:restart",
                ),
            ],
            [
                InlineKeyboardButton(
                    text="💬 Оставить отзыв",
                    callback_data="feedback:start",
                ),
            ],
        ],
    )


def rating_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    for rating in range(1, 6):
        builder.button(
            text=f"{rating} ⭐",
            callback_data=f"feedback:rating:{rating}",
        )

    builder.adjust(5)

    return builder.as_markup()


def cancel_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="❌ Отменить",
                    callback_data="action:cancel",
                ),
            ],
        ],
    )
