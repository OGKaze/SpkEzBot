"""Просмотр ближайших мероприятий гостем."""

from aiogram import F, Router
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

import repo
from bot.kb.keyboards import back_kb
from bot.texts import t

router = Router()


def _fmt_event(ev, lang: str) -> str:
    title = ev.title_ru if lang == "ru" else (ev.title_en or ev.title_ru)
    desc = ev.description_ru if lang == "ru" else (ev.description_en or ev.description_ru)
    when = ev.event_date.strftime("%d.%m.%Y")
    if ev.event_time:
        when += f" ⏰ {ev.event_time.strftime('%H:%M')}"
    return f"🎉 <b>{title}</b>\n📅 {when}\n{desc}".strip()


@router.callback_query(F.data == "events")
async def cb_events(cb: CallbackQuery, session: AsyncSession) -> None:
    user = await repo.get_or_create_user(session, cb.from_user.id)
    lang = user.language.value
    events = await repo.upcoming_events(session)
    if not events:
        await cb.message.edit_text(t("no_events", lang), reply_markup=back_kb(lang))
        await cb.answer()
        return
    ev = events[0]
    if ev.photo_file_id:
        await cb.message.edit_media(
            media={"type": "photo", "media": ev.photo_file_id, "caption": _fmt_event(ev, lang)},
            reply_markup=back_kb(lang),
        )
    else:
        await cb.message.edit_text(_fmt_event(ev, lang), reply_markup=back_kb(lang), parse_mode="HTML")
    # остальные события списком
    for extra in events[1:4]:
        await cb.message.answer(_fmt_event(extra, lang), parse_mode="HTML")
    await cb.answer()


@router.message(F.text.lower().in_({"мероприятия", "события", "events"}))
async def msg_events(message: Message, session: AsyncSession) -> None:
    user = await repo.get_or_create_user(session, message.from_user.id)
    lang = user.language.value
    events = await repo.upcoming_events(session)
    if not events:
        await message.answer(t("no_events", lang), reply_markup=back_kb(lang))
        return
    for ev in events[:5]:
        text = _fmt_event(ev, lang)
        if ev.photo_file_id:
            await message.answer_photo(ev.photo_file_id, caption=text)
        else:
            await message.answer(text, parse_mode="HTML")
