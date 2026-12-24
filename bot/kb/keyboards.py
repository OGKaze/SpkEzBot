"""Клавиатуры (inline) для гостя, рабочего чата и админ-панели."""

from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from bot.texts import t


def main_menu_kb(lang: str, subscribed: bool) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text=t("btn_menu", lang), callback_data="menu")
    b.button(text=t("btn_booking", lang), callback_data="book:start")
    b.button(text=t("btn_events", lang), callback_data="events")
    b.button(text=t("btn_lang", lang), callback_data="lang")
    b.button(
        text=t("btn_sub_on" if subscribed else "btn_sub_off", lang),
        callback_data=f"sub:{'off' if subscribed else 'on'}",
    )
    b.adjust(1)
    return b.as_markup()


def lang_kb() -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text="🇷🇺 Русский", callback_data="lang:set:ru")
    b.button(text="🇬🇧 English", callback_data="lang:set:en")
    b.adjust(2)
    return b.as_markup()


def categories_kb(categories: list[str], lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for cat in categories:
        b.button(text=cat, callback_data=f"menu:cat:{cat}")
    b.button(text=t("btn_back", lang), callback_data="start")
    b.adjust(2)
    return b.as_markup()


def item_kb(item_id: int, lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text="⬅️", callback_data=f"menu:item:{item_id}:prev")
    b.button(text="➡️", callback_data=f"menu:item:{item_id}:next")
    b.adjust(2)
    return b.as_markup()


def back_kb(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text=t("btn_back", lang), callback_data="start")
    return b.as_markup()


# ------------------------- Бронирование -------------------------

def phone_share_kb(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text="📱 " + ("Отправить контакт" if lang == "ru" else "Share contact"),
             request_contact=True, callback_data="book:contact_placeholder")
    b.button(text="✖️ " + ("Отмена" if lang == "ru" else "Cancel"), callback_data="start")
    b.adjust(1)
    return b.as_markup()


def wishes_kb(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text=t("btn_skip", lang), callback_data="book:wishes:skip")
    b.button(text="✖️ " + ("Отмена" if lang == "ru" else "Cancel"), callback_data="start")
    b.adjust(2)
    return b.as_markup()


def confirm_booking_kb(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text=t("btn_confirm", lang), callback_data="book:confirm")
    b.button(text="✖️ " + ("Отмена" if lang == "ru" else "Cancel"), callback_data="start")
    b.adjust(1)
    return b.as_markup()


# ------------------------- Рабочий чат -------------------------

def decide_kb(booking_id: int) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text="✅ Одобрить", callback_data=f"adm:ok:{booking_id}")
    b.button(text="❌ Отклонить", callback_data=f"adm:no:{booking_id}")
    b.adjust(2)
    return b.as_markup()


# ------------------------- Админ-панель -------------------------

def admin_kb(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text=t("btn_add_item", lang), callback_data="admui:additem")
    b.button(text=t("btn_add_event", lang), callback_data="admui:addevent")
    b.button(text=t("btn_broadcast", lang), callback_data="admui:broadcast")
    b.button(text=t("btn_pending", lang), callback_data="admui:pending")
    b.adjust(1)
    return b.as_markup()
