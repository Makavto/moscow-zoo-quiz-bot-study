import asyncio
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import BotCommand

from app.config import load_config
from app.database import Database
from app.handlers import admin, common, feedback, inline, quiz


def configure_logging(log_level: str) -> None:
    Path("logs").mkdir(exist_ok=True)

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | "
        "%(name)s | %(message)s"
    )

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    file_handler = RotatingFileHandler(
        "logs/bot.log",
        maxBytes=2_000_000,
        backupCount=5,
        encoding="utf-8",
    )
    file_handler.setFormatter(formatter)

    logging.basicConfig(
        level=getattr(logging, log_level, logging.INFO),
        handlers=[
            console_handler,
            file_handler,
        ],
    )


async def set_commands(bot: Bot) -> None:
    commands = [
        BotCommand(
            command="start",
            description="Запустить бота",
        ),
        BotCommand(
            command="quiz",
            description="Начать викторину",
        ),
        BotCommand(
            command="help",
            description="Помощь",
        ),
        BotCommand(
            command="about",
            description="О программе опеки",
        ),
        BotCommand(
            command="feedback",
            description="Оставить отзыв",
        ),
        BotCommand(
            command="privacy",
            description="Конфиденциальность",
        ),
        BotCommand(
            command="cancel",
            description="Отменить действие",
        ),
    ]

    await bot.set_my_commands(commands)


async def main() -> None:
    config = load_config()
    configure_logging(config.log_level)

    logger = logging.getLogger(__name__)
    logger.info("Запуск Telegram-бота")

    database = Database(config)
    await database.init()

    bot = Bot(
        token=config.bot_token,
        default=DefaultBotProperties(
            parse_mode=ParseMode.HTML,
        ),
    )

    dispatcher = Dispatcher(
        storage=MemoryStorage(),
    )

    dispatcher["config"] = config
    dispatcher["database"] = database

    dispatcher.include_router(admin.router)
    dispatcher.include_router(common.router)
    dispatcher.include_router(quiz.router)
    dispatcher.include_router(feedback.router)
    dispatcher.include_router(inline.router)

    await set_commands(bot)

    try:
        await bot.delete_webhook(
            drop_pending_updates=True
        )

        logger.info("Бот запущен и ожидает обновления")

        await dispatcher.start_polling(
            bot,
            allowed_updates=dispatcher.resolve_used_update_types(),
        )
    except Exception:
        logger.exception(
            "Критическая ошибка при работе бота"
        )
        raise
    finally:
        logger.info("Остановка бота")
        await database.close()
        await bot.session.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
