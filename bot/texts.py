"""Двуязычные строки интерфейса (RU/EN)."""

STRINGS = {
    "greeting": {
        "ru": "👋 Добро пожаловать в {venue}!\n\nВыберите действие:",
        "en": "👋 Welcome to {venue}!\n\nChoose an action:",
    },
    "btn_menu": {"ru": "🍸 Меню", "en": "🍸 Menu"},
    "btn_booking": {"ru": "📅 Забронировать стол", "en": "📅 Book a table"},
    "btn_events": {"ru": "🎉 Мероприятия", "en": "🎉 Events"},
    "btn_lang": {"ru": "🌐 Language", "en": "🌐 Язык"},
    "btn_back": {"ru": "⬅️ Назад", "en": "⬅️ Back"},
    "btn_yes": {"ru": "✅ Одобрить", "en": "✅ Approve"},
    "btn_no": {"ru": "❌ Отклонить", "en": "❌ Reject"},
    "btn_cancel_my": {"ru": "🗑 Отменить бронь", "en": "🗑 Cancel booking"},
    "empty_menu": {"ru": "Меню пока пусто.", "en": "Menu is empty for now."},
    "no_events": {"ru": "Ближайших мероприятий нет.", "en": "No upcoming events."},
    "ask_date": {
        "ru": "Введите дату в формате ДД.ММ.ГГГГ:",
        "en": "Enter date in DD.MM.YYYY format:",
    },
    "ask_time": {
        "ru": "Введите время в формате ЧЧ:ММ:",
        "en": "Enter time in HH:MM format:",
    },
    "ask_guests": {
        "ru": "Сколько гостей?",
        "en": "How many guests?",
    },
    "ask_phone": {
        "ru": "Введите номер телефона (или отправьте контактом 👇):",
        "en": "Enter your phone number (or share contact 👇):",
    },
    "ask_wishes": {
        "ru": "Особые пожелания? Отправьте текст или нажмите «Пропустить».",
        "en": "Any special requests? Send text or press 'Skip'.",
    },
    "btn_skip": {"ru": "Пропустить", "en": "Skip"},
    "booking_summary": {
        "ru": "Проверьте заявку:\n\n📅 {date} ⏰ {time}\n👥 Гостей: {guests}\n📞 {phone}\n💬 {wishes}\n\nПодтвердить?",
        "en": "Review request:\n\n📅 {date} ⏰ {time}\n👥 Guests: {guests}\n📞 {phone}\n💬 {wishes}\n\nConfirm?",
    },
    "btn_confirm": {"ru": "✅ Подтвердить", "en": "✅ Confirm"},
    "booking_sent": {
        "ru": "Заявка #{bid} отправлена, ожидайте подтверждения от бара. ⏳",
        "en": "Request #{bid} sent, waiting for the bar's confirmation. ⏳",
    },
    "booking_approved": {
        "ru": "✅ Ваша бронь #{bid} на {date} {time} подтверждена! Ждём вас в {venue}.",
        "en": "✅ Your booking #{bid} on {date} {time} is confirmed! See you at {venue}.",
    },
    "booking_rejected": {
        "ru": "❌ К сожалению, бронь #{bid} на {date} {time} отклонена. Позвоните нам для подбора альтернативы.",
        "en": "❌ Sorry, booking #{bid} on {date} {time} was rejected. Call us to find an alternative.",
    },
    "bad_date": {"ru": "Некорректная дата. Попробуйте ещё раз (ДД.ММ.ГГГГ):",
                 "en": "Invalid date. Try again (DD.MM.YYYY):"},
    "bad_time": {"ru": "Некорректное время. Попробуйте ещё раз (ЧЧ:ММ):",
                 "en": "Invalid time. Try again (HH:MM):"},
    "bad_guests": {"ru": "Введите число гостей (1–50):", "en": "Enter guest count (1-50):"},
    "bad_phone": {"ru": "Введите корректный номер телефона:", "en": "Enter a valid phone number:"},
    "subscribe_on": {"ru": "🔔 Вы подписаны на уведомления о мероприятиях.",
                     "en": "🔔 You are subscribed to event notifications."},
    "subscribe_off": {"ru": "🔕 Подписка отключена.", "en": "🔕 Subscription disabled."},
    "btn_sub_on": {"ru": "🔔 Отписаться", "en": "🔔 Unsubscribe"},
    "btn_sub_off": {"ru": "🔕 Подписаться", "en": "🔕 Subscribe"},
    "work_new_request": {
        "ru": "🆕 <b>НОВАЯ ЗАЯВКА #{bid}</b>\n📅 {date} {time}\n👥 Гостей: {guests}\n📞 {phone}\n👤 User: <code>{uid}</code>\n💬 {wishes}",
        "en": "🆕 <b>NEW REQUEST #{bid}</b>\n📅 {date} {time}\n👥 Guests: {guests}\n📞 {phone}\n👤 User: <code>{uid}</code>\n💬 {wishes}",
    },
    "admin_menu_title": {"ru": "🛠 Админ-панель", "en": "🛠 Admin panel"},
    "btn_add_item": {"ru": "➕ Добавить позицию меню", "en": "➕ Add menu item"},
    "btn_add_event": {"ru": "📢 Создать мероприятие", "en": "📢 Create event"},
    "btn_broadcast": {"ru": "📡 Разослать события", "en": "📡 Broadcast events"},
    "btn_pending": {"ru": "📋 Ожидающие брони", "en": "📋 Pending bookings"},
    "broadcast_done": {"ru": "Рассылка завершена: ✅ {ok}, ❌ {fail}", "en": "Broadcast done: ✅ {ok}, ❌ {fail}"},
}


def t(key: str, lang: str = "ru", **kwargs) -> str:
    entry = STRINGS.get(key, {})
    text = entry.get(lang) or entry.get("ru") or key
    return text.format(**kwargs) if kwargs else text
