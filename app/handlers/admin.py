from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from app.config import Config
from app.database import Database


router = Router(name="admin")


@router.message(Command("stats"))
async def stats_command(
    message: Message,
    database: Database,
    config: Config,
) -> None:
    if message.from_user is None:
        return

    if message.from_user.id != config.admin_chat_id:
        await message.answer(
            "У тебя нет доступа к этой команде."
        )
        return

    statistics = await database.get_statistics()

    await message.answer(
        "📊 <b>Статистика бота</b>\n\n"
        f"Пользователей: {statistics['users']}\n"
        f"Завершённых викторин: {statistics['results']}\n"
        f"Отзывов: {statistics['feedback']}"
    )
