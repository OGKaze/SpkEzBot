"""Сценарий бронирования: анкета от гостя → заявка в рабочий чат → одобрение/отказ."""

import re
from datetime import date as ddate, datetime, time as dtime

from aiogram import Bot, F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

import repo
from bot.config_ctx import CFG
from bot.kb.keyboards import (
    back_kb, confirm_booking_kb, decide_kb, phone_share_kb, wishes_kb,
)
from bot.states import BookingStates
from bot.texts import t

router = Router()


async def _lang(obj, session: AsyncSession) -> str:
    user = await repo.get_or_create_user(session, obj.from_user.id)
    return user.language.value


@router.callback_query(F.data == "book:start")
async def cb_book_start(cb: CallbackQuery, session: AsyncSession, state: FSMContext) -> None:
    lang = await _lang(cb, session)
    await state.set_state(BookingStates.waiting_date)
    await state.update_data(lang=lang)
    await cb.message.edit_text(t("ask_date", lang), reply_markup=back_kb(lang))
    await cb.answer()


# ---------- Ввод даты ----------

@router.message(BookingStates.waiting_date, F.text)
async def book_date(message: Message, session: AsyncSession, state: FSMContext) -> None:
    lang = (await state.get_data()).get("lang", "ru")
    raw = message.text.strip().replace("-", ".")
    try:
        d = datetime.strptime(raw, "%d.%m.%Y").date()
        if d < ddate.today():
            raise ValueError
    except ValueError:
        await message.answer(t("bad_date", lang))
        return
    await state.update_data(date=d.isoformat())
    await state.set_state(BookingStates.waiting_time)
    await message.answer(t("ask_time", lang))


# ---------- Ввод времени ----------

@router.message(BookingStates.waiting_time, F.text)
async def book_time(message: Message, session: AsyncSession, state: FSMContext) -> None:
    lang = (await state.get_data()).get("lang", "ru")
    raw = message.text.strip()
    m = re.fullmatch(r"(\d{1,2})[:.](\d{2})", raw)
    if not m or int(m.group(1)) > 23 or int(m.group(2)) > 59:
        await message.answer(t("bad_time", lang))
        return
    await state.update_data(time=f"{int(m.group(1)):02d}:{m.group(2)}")
    await state.set_state(BookingStates.waiting_guests)
    await message.answer(t("ask_guests", lang))


# ---------- Количество гостей ----------

@router.message(BookingStates.waiting_guests, F.text)
async def book_guests(message: Message, session: AsyncSession, state: FSMContext) -> None:
    lang = (await state.get_data()).get("lang", "ru")
    txt = message.text.strip()
    if not txt.isdigit() or not (1 <= int(txt) <= 50):
        await message.answer(t("bad_guests", lang))
        return
    await state.update_data(guests=int(txt))
    await state.set_state(BookingStates.waiting_phone)
    await message.answer(t("ask_phone", lang), reply_markup=phone_share_kb(lang))


# ---------- Телефон (текстом или контактом) ----------

@router.message(BookingStates.waiting_phone, F.contact)
async def book_phone_contact(message: Message, session: AsyncSession, state: FSMContext) -> None:
    await state.update_data(phone=message.contact.phone_number.replace(" ", ""))
    await _ask_wishes(message, state)


@router.message(BookingStates.waiting_phone, F.text)
async def book_phone_text(message: Message, session: AsyncSession, state: FSMContext) -> None:
    lang = (await state.get_data()).get("lang", "ru")
    phone = re.sub(r"[^+\d]", "", message.text.strip())
    if len(phone) < 7:
        await message.answer(t("bad_phone", lang))
        return
    await state.update_data(phone=phone)
    await _ask_wishes(message, state)


async def _ask_wishes(message: Message, state: FSMContext) -> None:
    lang = (await state.get_data()).get("lang", "ru")
    await state.set_state(BookingStates.waiting_wishes)
    await message.answer(t("ask_wishes", lang), reply_markup=wishes_kb(lang))


# ---------- Пожелания ----------

@router.message(BookingStates.waiting_wishes, F.text)
async def book_wishes_text(message: Message, session: AsyncSession, state: FSMContext) -> None:
    await state.update_data(wishes=message.text.strip())
    await _show_summary(message, state)


@router.callback_query(BookingStates.waiting_wishes, F.data == "book:wishes:skip")
async def book_wishes_skip(cb: CallbackQuery, session: AsyncSession, state: FSMContext) -> None:
    await state.update_data(wishes="—")
    lang = (await state.get_data()).get("lang", "ru")
    data = await state.get_data()
    await state.set_state(BookingStates.confirming)
    await cb.message.edit_text(
        t("booking_summary", lang, date=data["date"], time=data["time"],
          guests=data["guests"], phone=data["phone"], wishes="—"),
        reply_markup=confirm_booking_kb(lang),
    )
    await cb.answer()


async def _show_summary(message: Message, state: FSMContext) -> None:
    lang = (await state.get_data()).get("lang", "ru")
    data = await state.get_data()
    await state.set_state(BookingStates.confirming)
    await message.answer(
        t("booking_summary", lang, date=data["date"], time=data["time"],
          guests=data["guests"], phone=data["phone"], wishes=data.get("wishes", "—")),
        reply_markup=confirm_booking_kb(lang),
    )


# ---------- Подтверждение: создаём заявку и шлём в рабочий чат ----------

@router.callback_query(BookingStates.confirming, F.data == "book:confirm")
async def book_confirm(cb: CallbackQuery, session: AsyncSession, state: FSMContext, bot: Bot) -> None:
    data = await state.get_data()
    lang = data.get("lang", "ru")
    booking = await repo.create_booking(session, repo_booking_from(data, cb.from_user.id))

    text = t(
        "work_new_request", "ru",
        bid=booking.id, date=data["date"], time=data["time"],
        guests=data["guests"], phone=data["phone"],
        wishes=data.get("wishes", "—"), uid=cb.from_user.id,
    )
    msg = await bot.send_message(CFG.work_chat_id, text, reply_markup=decide_kb(booking.id), parse_mode="HTML")
    await repo.set_booking_work_msg(session, booking.id, msg.message_id)

    await state.clear()
    await cb.message.edit_text(t("booking_sent", lang, bid=booking.id), reply_markup=back_kb(lang))
    await cb.answer()


def repo_booking_from(data: dict, user_id: int):
    from db import Booking, BookingStatus

    return Booking(
        user_id=user_id,
        booking_date=datetime.fromisoformat(data["date"]).date(),
        booking_time=dtime.fromisoformat(data["time"]),
        guests=data["guests"],
        phone=data["phone"],
        wishes=data.get("wishes", "—"),
        status=BookingStatus.PENDING,
    )


# ---------- Решение сотрудников бара (кнопки в рабочем чате) ----------

@router.callback_query(F.data.startswith("adm:ok:"))
async def adm_ok(cb: CallbackQuery, session: AsyncSession, bot: Bot) -> None:
    await _decide(cb, session, bot, approved=True)


@router.callback_query(F.data.startswith("adm:no:"))
async def adm_no(cb: CallbackQuery, session: AsyncSession, bot: Bot) -> None:
    await _decide(cb, session, bot, approved=False)


async def _decide(cb: CallbackQuery, session: AsyncSession, bot: Bot, approved: bool) -> None:
    from db import BookingStatus

    bid = int(cb.data.split(":")[-1])
    booking = await repo.get_booking(session, bid)
    if booking is None:
        await cb.answer("Not found", show_alert=True)
        return
    if booking.status != BookingStatus.PENDING:
        await cb.answer("Уже обработано ⚠️", show_alert=True)
        return

    status = BookingStatus.APPROVED if approved else BookingStatus.REJECTED
    await repo.set_booking_status(session, bid, status)

    guest_lang = (await repo.get_or_create_user(session, booking.user_id)).language.value
    notify = t(
        "booking_approved" if approved else "booking_rejected", guest_lang,
        bid=bid, date=booking.booking_date.strftime("%d.%m.%Y"),
        time=booking.booking_time.strftime("%H:%M"), venue=CFG.venue_name,
    )
    try:
        await bot.send_message(booking.user_id, notify)
    except Exception:
        pass  # пользователь заблокировал бота

    mark = "✅" if approved else "❌"
    who = cb.from_user.full_name
    new_text = cb.message.text + f"\n\n{mark} Решение принял(а): {who}"
    try:
        await cb.message.edit_text(new_text)
    except Exception:
        pass
    await cb.answer(f"{mark} #{bid}")


# ---------- Отмена своей брони ----------

@router.message(Command("mybookings"))
async def cmd_my_bookings(message: Message, session: AsyncSession) -> None:
    bookings = await repo.user_bookings(session, message.from_user.id)
    if not bookings:
        await message.answer("У вас пока нет заявок.")
        return
    lines = []
    for b in bookings:
        icon = {"pending": "⏳", "approved": "✅", "rejected": "❌", "cancelled": "🗑"}[b.status.value]
        lines.append(f"{icon} #{b.id} — {b.booking_date.strftime('%d.%m.%Y')} {b.booking_time.strftime('%H:%M')}, {b.guests} чел.")
    await message.answer("\n".join(lines))
