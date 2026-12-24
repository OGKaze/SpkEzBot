"""FSM-состояния для сценариев бронирования и админ-панели."""

from aiogram.fsm.state import State, StatesGroup


class BookingStates(StatesGroup):
    waiting_date = State()
    waiting_time = State()
    waiting_guests = State()
    waiting_phone = State()
    waiting_wishes = State()
    confirming = State()


class AddItemStates(StatesGroup):
    category = State()
    name_ru = State()
    name_en = State()
    description = State()
    price = State()
    photo = State()


class AddEventStates(StatesGroup):
    title_ru = State()
    title_en = State()
    description = State()
    date = State()
    time = State()
    photo = State()
