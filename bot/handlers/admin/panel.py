"""Админ-панель: добавление позиций меню, мероприятий и рассылка подписчикам."""

import asyncio
import logging
from datetime import datetime, time as dtime

from aiogram import Bot, F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

import repo
from bot.config_ctx import CFG
from bot.kb.keyboards import admin_kb, back_kb
from bot.states import AddEventStates, AddItemStates
from db import Event, MenuItem
from bot.texts import t

log = logging.getLogger(__name__)
router = Router()


def is_admin(user_id: int) -> bool:
    return user_id in CFG.admin_ids


# ---------- Вход в админ-панель ----------

@router.message(Command("admin"))
async def cmd_admin(message: Message, session: AsyncSession) -> None:
    if not is_admin(message.from_user.id):
        await message.answer("⛔ У вас нет прав.")
        return
    lang = (await repo.get_or_create_user(session, message.from_user.id)).language.value
    await message.answer(t("admin_menu_title", lang), reply_markup=admin_kb(lang))


@router.callback_query(F.data == "admui")
async def cb_admin_home(cb: CallbackQuery, session: AsyncSession) -> None:
    if not is_admin(cb.from_user.id):
        return await cb.answer("⛔", show_alert=True)
    lang = (await repo.get_or_create_user(session, cb.from_user.id)).language.value
    await cb.message.edit_text(t("admin_menu_title", lang), reply_markup=admin_kb(lang))
    await cb.answer()


# ---------- Добавление позиции меню ----------

@router.callback_query(F.data == "admui:additem")
async def adm_add_item_start(cb: CallbackQuery, state: FSMContext) -> None:
    if not is_admin(cb.from_user.id):
        return await cb.answer("⛔", show_alert=True)
    await state.set_state(AddItemStates.category)
    await cb.message.edit_text("Категория (например: Закуски, Напитки):")
    await cb.answer()


@router.message(AddItemStates.category, F.text)
async def adm_item_category(message: Message, state: FSMContext) -> None:
    await state.update_data(category=message.text.strip())
    await state.set_state(AddItemStates.name_ru)
    await message.answer("Название (RU):")


@router.message(AddItemStates.name_ru, F.text)
async def adm_item_name_ru(message: Message, state: FSMContext) -> None:
    await state.update_data(name_ru=message.text.strip())
    await state.set_state(AddItemStates.name_en)
    await message.answer("Название (EN) или «-»:")


@router.message(AddItemStates.name_en, F.text)
async def adm_item_name_en(message: Message, state: FSMContext) -> None:
    v = "" if message.text.strip() == "-" else message.text.strip()
    await state.update_data(name_en=v)
    await state.set_state(AddItemStates.description)
    await message.answer("Описание (одна строка, RU; EN можно через « / ») или «-»:")


@router.message(AddItemStates.description, F.text)
async def adm_item_desc(message: Message, state: FSMContext) -> None:
    raw = "" if message.text.strip() == "-" else message.text.strip()
    parts = [p.strip() for p in raw.split(" / ")]
    desc_ru = parts[0] if parts else ""
    desc_en = parts[1] if len(parts) > 1 else ""
    await state.update_data(description_ru=desc_ru, description_en=desc_en)
    await state.set_state(AddItemStates.price)
    await message.answer("Цена (число):")


@router.message(AddItemStates.price, F.text)
async def adm_item_price(message: Message, state: FSMContext) -> None:
    try:
        price = float(message.text.replace(",", ".").strip())
    except ValueError:
        await message.answer("Введите число:")
        return
    await state.update_data(price=price)
    await state.set_state(AddItemStates.photo)
    await message.answer("Отправьте фото позиции (или «-», если без фото):")


@router.message(AddItemStates.photo, F.photo)
async def adm_item_photo(message: Message, state: FSMContext, session: AsyncSession) -> None:
    file_id = message.photo[-1].file_id
    await _save_item(state, session, message, file_id)


@router.message(AddItemStates.photo, F.text)
async def adm_item_no_photo(message: Message, state: FSMContext, session: AsyncSession) -> None:
    await _save_item(state, session, message, None)


async def _save_item(state: FSMContext, session: AsyncSession, message: Message, photo_file_id: str | None) -> None:
    data = await state.get_data()
    await state.clear()
    item = MenuItem(
        category=data["category"],
        name_ru=data["name_ru"],
        name_en=data.get("name_en", ""),
        description_ru=data.get("description_ru", ""),
        description_en=data.get("description_en", ""),
        price=data["price"],
        photo_file_id=photo_file_id,
    )
    await repo.add_menu_item(session, item)
    await message.answer(f"✅ Позиция «{item.name_ru}» ({item.category}) добавлена.", reply_markup=admin_kb("ru"))


# ---------- Создание мероприятия ----------

@router.callback_query(F.data == "admui:addevent")
async def adm_add_event_start(cb: CallbackQuery, state: FSMContext) -> None:
    if not is_admin(cb.from_user.id):
        return await cb.answer("⛔", show_alert=True)
    await state.set_state(AddEventStates.title_ru)
    await cb.message.edit_text("Название мероприятия (RU):")
    await cb.answer()


@router.message(AddEventStates.title_ru, F.text)
async def adm_ev_title_ru(message: Message, state: FSMContext) -> None:
    await state.update_data(title_ru=message.text.strip())
    await state.set_state(AddEventStates.title_en)
    await message.answer("Название (EN) или «-»:")


@router.message(AddEventStates.title_en, F.text)
async def adm_ev_title_en(message: Message, state: FSMContext) -> None:
    v = "" if message.text.strip() == "-" else message.text.strip()
    await state.update_data(title_en=v)
    await state.set_state(AddEventStates.description)
    await message.answer("Описание (RU / EN) или «-»:")


@router.message(AddEventStates.description, F.text)
async def adm_ev_desc(message: Message, state: FSMContext) -> None:
    raw = "" if message.text.strip() == "-" else message.text.strip()
    parts = [p.strip() for p in raw.split(" / ")]
    await state.update_data(
        description_ru=parts[0], description_en=parts[1] if len(parts) > 1 else ""
    )
    await state.set_state(AddEventStates.date)
    await message.answer("Дата (ДД.ММ.ГГГГ):")


@router.message(AddEventStates.date, F.text)
async def adm_ev_date(message: Message, state: FSMContext) -> None:
    try:
        d = datetime.strptime(message.text.strip(), "%d.%m.%Y").date()
    except ValueError:
        await message.answer("Некорректная дата. ДД.ММ.ГГГГ:")
        return
    await state.update_data(event_date=d.isoformat())
    await state.set_state(AddEventStates.time)
    await message.answer("Время (ЧЧ:ММ) или «-»:")


@router.message(AddEventStates.time, F.text)
async def adm_ev_time(message: Message, state: FSMContext) -> None:
    raw = message.text.strip()
    if raw == "-":
        await state.update_data(event_time=None)
    else:
        try:
            dtime.fromisoformat(raw)
        except ValueError:
            await message.answer("Некорректное время. ЧЧ:ММ или «-»:")
            return
        await state.update_data(event_time=raw)
    await state.set_state(AddEventStates.photo)
    await message.answer("Фото мероприятия (или «-»):")


@router.message(AddEventStates.photo, F.photo)
async def adm_ev_photo(message: Message, state: FSMContext, session: AsyncSession) -> None:
    await _save_event(state, session, message, message.photo[-1].file_id)


@router.message(AddEventStates.photo, F.text)
async def adm_ev_no_photo(message: Message, state: FSMContext, session: AsyncSession) -> None:
    await _save_event(state, session, message, None)


async def _save_event(state: FSMContext, session: AsyncSession, message: Message, photo_file_id: str | None) -> None:
    data = await state.get_data()
    await state.clear()
    ev = Event(
        title_ru=data["title_ru"],
        title_en=data.get("title_en", ""),
        description_ru=data.get("description_ru", ""),
        description_en=data.get("description_en", ""),
        event_date=datetime.fromisoformat(data["event_date"]).date(),
        event_time=dtime.fromisoformat(data["event_time"]) if data.get("event_time") else None,
        photo_file_id=photo_file_id,
        created_by=message.from_user.id,
    )
    ev = await repo.add_event(session, ev)
    await message.answer(
        f"✅ Мероприятие #{ev.id} создано. Нажмите «📡 Разослать события», чтобы отправить его подписчикам.",
        reply_markup=admin_kb("ru"),
    )


# ---------- Рассылка ----------

@router.callback_query(F.data == "admui:broadcast")
async def adm_broadcast(cb: CallbackQuery, session: AsyncSession, bot: Bot) -> None:
    if not is_admin(cb.from_user.id):
        return await cb.answer("⛔", show_alert=True)
    await cb.answer()
    events = await repo.unsent_events(session)
    subs = await repo.subscriber_ids(session)
    if not events:
        return await cb.message.answer("Нет новых событий для рассылки.")
    ok = fail = 0
    await cb.message.answer(f"📡 Рассылка {len(events)} событ. для {len(subs)} подписчиков…")
    for ev in events:
        caption = (
            f"🎉 <b>{ev.title_ru}</b>\n📅 {ev.event_date.strftime('%d.%m.%Y')}"
            + (f" ⏰ {ev.event_time.strftime('%H:%M')}" if ev.event_time else "")
            + (f"\n{ev.description_ru}" if ev.description_ru else "")
        )
        for uid in subs:
            try:
                if ev.photo_file_id:
                    await bot.send_photo(uid, ev.photo_file_id, caption=caption, parse_mode="HTML")
                else:
                    await bot.send_message(uid, caption, parse_mode="HTML")
                ok += 1
            except Exception:
                fail += 1
            await asyncio.sleep(0.05)  # антифлуд Telegram (~20 msg/s global, 1/сек на юзера)
        await repo.mark_event_sent(session, ev.id)
    await cb.message.answer(t("broadcast_done", "ru", ok=ok, fail=fail))


# ---------- Ожидающие брони ----------

@router.callback_query(F.data == "admui:pending")
async def adm_pending(cb: CallbackQuery, session: AsyncSession) -> None:
    if not is_admin(cb.from_user.id):
        return await cb.answer("⛔", show_alert=True)
    bookings = await repo.pending_bookings(session)
    if not bookings:
        await cb.message.answer("Нет ожидающих заявок ✅")
    else:
        lines = [
            f"⏳ #{b.id} — {b.booking_date.strftime('%d.%m')} {b.booking_time.strftime('%H:%M')}, "
            f"{b.guests} чел., {b.phone}"
            for b in bookings
        ]
        await cb.message.answer("Ожидают решения:\n" + "\n".join(lines))
    await cb.answer()
