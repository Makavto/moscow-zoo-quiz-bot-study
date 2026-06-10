import hashlib

from aiogram import Router
from aiogram.types import (
    InlineQuery,
    InlineQueryResultArticle,
    InputTextMessageContent,
)

from app.config import Config
from app.quiz_data import ANIMALS


router = Router(name="inline")


@router.inline_query()
async def share_result(
    inline_query: InlineQuery,
    config: Config,
) -> None:
    requested_key = inline_query.query.strip().lower()

    if requested_key not in ANIMALS:
        requested_key = "capybara"

    animal = ANIMALS[requested_key]
    bot_link = f"https://t.me/{config.bot_username}"

    message_text = (
        f"{animal['emoji']} <b>Моё тотемное животное "
        f"в Московском зоопарке — {animal['name']}!</b>\n\n"
        f"{animal['short_description']}\n\n"
        "Узнай своё тотемное животное и познакомься "
        "с программой опеки:\n"
        f"{bot_link}"
    )

    stable_id = hashlib.sha256(
        requested_key.encode("utf-8")
    ).hexdigest()[:32]

    result = InlineQueryResultArticle(
        id=stable_id,
        title=f"{animal['emoji']} Мой результат: {animal['name']}",
        description="Опубликовать результат викторины",
        input_message_content=InputTextMessageContent(
            message_text=message_text,
            parse_mode="HTML",
        ),
    )

    await inline_query.answer(
        results=[result],
        cache_time=1,
        is_personal=True,
    )
