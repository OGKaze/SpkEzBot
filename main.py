"""Точка входа Telegram-бота бара/ресторана (aiogram 3 + async SQLAlchemy + Postgres)."""

import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.types import BotCommand
from sqlalchemy.ext.asyncio import AsyncSession

from config import load_config
from bot.config_ctx import set_cfg
import repo
from bot.handlers.admin import panel as admin_panel
from bot.handlers import booking, events, menu, start


async def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    cfg = load_config()
    set_cfg(cfg)

    await repo.init_db(cfg)

    bot = Bot(cfg.bot_token, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher()

    # Инъекция сессии БД в каждый хендлер + конфиг в workflow_data
    dp.update.outer_middleware(DbSessionMiddleware(repo.session_factory))
    dp["cfg"] = cfg

    dp.include_router(start.router)
    dp.include_router(menu.router)
    dp.include_router(booking.router)
    dp.include_router(events.router)
    dp.include_router(admin_panel.router)

    await bot.set_my_commands([
        BotCommand("start", "Главное меню / Main menu"),
        BotCommand("help", "Справка / Help"),
        BotCommand("mybookings", "Мои брони / My bookings"),
        BotCommand("admin", "Админ-панель / Admin panel"),
    ])

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
