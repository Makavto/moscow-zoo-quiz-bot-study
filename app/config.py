import os
from dataclasses import dataclass

from dotenv import load_dotenv


load_dotenv()


def get_required_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Не задана обязательная переменная окружения: {name}")
    return value


@dataclass(frozen=True)
class Config:
    bot_token: str
    bot_username: str
    admin_chat_id: int
    database_url: str
    contact_email: str
    zoo_guardian_url: str
    log_level: str


def load_config() -> Config:
    admin_chat_id_raw = get_required_env("ADMIN_CHAT_ID")

    try:
        admin_chat_id = int(admin_chat_id_raw)
    except ValueError as error:
        raise RuntimeError("ADMIN_CHAT_ID должен быть целым числом") from error

    return Config(
        bot_token=get_required_env("BOT_TOKEN"),
        bot_username=get_required_env("BOT_USERNAME").lstrip("@"),
        admin_chat_id=admin_chat_id,
        database_url=get_required_env("DATABASE_URL"),
        contact_email=os.getenv("CONTACT_EMAIL", "example@example.com"),
        zoo_guardian_url=os.getenv(
            "ZOO_GUARDIAN_URL",
            "https://moscowzoo.ru/",
        ),
        log_level=os.getenv("LOG_LEVEL", "INFO").upper(),
    )
