"""Команды /start, /help и переключение языка."""

from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

import repo
from bot.config_ctx import CFG
from bot.kb.keyboards import lang_kb, main_menu_kb
from bot.texts import t

router = Router()


async def _lang(message_or_cb, session: AsyncSession) -> str:
    user_id = message_or_cb.from_user.id
    user = await repo.get_or_create_user(session, user_id)
    return user.language.value


@router.message(CommandStart())
async def cmd_start(message: Message, session: AsyncSession, state: FSMContext) -> None:
    await state.clear()
    lang = await _lang(message, session)
    user = await repo.get_or_create_user(session, message.from_user.id)

    await message.answer(
        t("greeting", lang, venue=CFG.venue_name),
        reply_markup=main_menu_kb(lang, user.subscribed),
    )


@router.message(Command("help"))
async def cmd_help(message: Message, session: AsyncSession) -> None:
    lang = await _lang(message, session)
    text = (
        "🍸 Меню — категории и позиции бара\n"
        "📅 Бронирование — заявка на стол с подтверждением от бара\n"
        "🎉 Мероприятия — афиша и подписка на уведомления\n\n"
        "Menu — bar categories & items\n"
        "Book a table — request with bar approval\n"
        "Events — listings & notifications"
    ) if lang == "ru" else (
        "🍸 Menu — bar categories & items\n"
        "📅 Booking — table request with bar approval\n"
        "🎉 Events — listings & notification subscription"
    )
    await message.answer(text, reply_markup=main_menu_kb(lang, True))


@router.callback_query(F.data == "start")
async def cb_start(cb: CallbackQuery, session: AsyncSession, state: FSMContext) -> None:
    await state.clear()
    lang = await _lang(cb, session)
    user = await repo.get_or_create_user(session, cb.from_user.id)
    

    await cb.message.edit_text(t("greeting", lang, venue=CFG.venue_name), reply_markup=main_menu_kb(lang, user.subscribed))
    await cb.answer()


@router.callback_query(F.data == "lang")
async def cb_lang(cb: CallbackQuery) -> None:
    await cb.message.edit_text("Выберите язык / Choose language:", reply_markup=lang_kb())
    await cb.answer()


@router.callback_query(F.data.startswith("lang:set:"))
async def cb_lang_set(cb: CallbackQuery, session: AsyncSession) -> None:
    lang = cb.data.split(":")[-1]
    await repo.set_language(session, cb.from_user.id, lang)
    user = await repo.get_or_create_user(session, cb.from_user.id)
    

    await cb.message.edit_text(t("greeting", lang, venue=CFG.venue_name), reply_markup=main_menu_kb(lang, user.subscribed))
    await cb.answer()


@router.callback_query(F.data.startswith("sub:"))
async def cb_subscribe(cb: CallbackQuery, session: AsyncSession) -> None:
    action = cb.data.split(":")[-1]  # on/off
    value = action == "on"
    await repo.set_subscribed(session, cb.from_user.id, value)
    lang = (await repo.get_or_create_user(session, cb.from_user.id)).language.value
    

    await cb.message.edit_text(t("greeting", lang, venue=CFG.venue_name), reply_markup=main_menu_kb(lang, value))
    await cb.answer(t("subscribe_on" if value else "subscribe_off", lang))
