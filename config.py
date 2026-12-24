"""Конфигурация бота. Все секреты берутся из переменных окружения (.env)."""

import os
from dataclasses import dataclass, field


@dataclass
class Config:
    bot_token: str = field(default_factory=lambda: os.environ["BOT_TOKEN"])
    # ID рабочего чата бара (число, может быть отрицательным для супергрупп)
    work_chat_id: int = field(default_factory=lambda: int(os.environ["WORK_CHAT_ID"]))
    # CSV-список Telegram user_id администраторов, например: "123,456"
    admin_ids: list[int] = field(
        default_factory=lambda: [int(x) for x in os.environ.get("ADMIN_IDS", "").split(",") if x.strip()]
    )
    database_url: str = field(
        default_factory=lambda: os.environ.get(
            "DATABASE_URL", "postgresql+asyncpg://bot:bot@localhost:5432/bar_bot"
        )
    )
    # Название заведения для шапок/текстов
    venue_name: str = field(default_factory=lambda: os.environ.get("VENUE_NAME", "Наш бар"))


def load_config() -> Config:
    try:
        from dotenv import load_dotenv

        load_dotenv()
    except ImportError:
        pass
    return Config()
