"""Вывод меню: категории → позиции с фото и ценами."""

from aiogram import F, Router
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

import repo
from bot.kb.keyboards import back_kb, categories_kb
from bot.texts import t

router = Router()


def _fmt_price(price: float) -> str:
    return f"{int(price)} ₽" if price == int(price) else f"{price:.2f} ₽"


async def _lang(cb_or_msg, session: AsyncSession) -> str:
    user = await repo.get_or_create_user(session, cb_or_msg.from_user.id)
    return user.language.value


@router.callback_query(F.data == "menu")
async def cb_menu(cb: CallbackQuery, session: AsyncSession) -> None:
    lang = await _lang(cb, session)
    cats = await repo.menu_categories(session)
    if not cats:
        await cb.message.edit_text(t("empty_menu", lang), reply_markup=back_kb(lang))
    else:
        title = "🍸 Меню — выберите категорию:" if lang == "ru" else "🍸 Menu — pick a category:"
        await cb.message.edit_text(title, reply_markup=categories_kb(cats, lang))
    await cb.answer()


@router.callback_query(F.data.startswith("menu:cat:"))
async def cb_category(cb: CallbackQuery, session: AsyncSession) -> None:
    category = cb.data.removeprefix("menu:cat:")
    lang = await _lang(cb, session)
    items = await repo.items_by_category(session, category)
    if not items:
        await cb.answer("—" if lang == "ru" else "empty", show_alert=True)
        return

    item = items[0]
    caption = (
        f"<b>{item.name(lang)}</b>  —  {_fmt_price(item.price)}\n"
        f"<i>{item.description(lang)}</i>" if lang == "ru"
        else f"<b>{item.name(lang)}</b>  —  {_fmt_price(item.price)}\n<i>{item.description(lang)}</i>"
    )
    kb = categories_kb(await repo.menu_categories(session), lang)
    if item.photo_file_id:
        await cb.message.edit_media(
            media={"type": "photo", "media": item.photo_file_id, "caption": caption},
            reply_markup=kb,
        )
    else:
        await cb.message.edit_text(caption, reply_markup=kb, parse_mode="HTML")
    await cb.answer()


@router.message(F.text.lower().in_({"меню", "menu"}))
async def msg_menu(message: Message, session: AsyncSession) -> None:
    lang = await _lang(message, session)
    cats = await repo.menu_categories(session)
    if not cats:
        await message.answer(t("empty_menu", lang), reply_markup=back_kb(lang))
        return
    title = "🍸 Меню — выберите категорию:" if lang == "ru" else "🍸 Menu — pick a category:"
    await message.answer(title, reply_markup=categories_kb(cats, lang))
