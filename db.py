"""Модели SQLAlchemy (async) для меню, бронирований, мероприятий и пользователей."""

import enum
from datetime import datetime, date, time as dtime

from sqlalchemy import (
    BigInteger, Boolean, Date, Enum, Float, ForeignKey, Integer, String, Text, Time, DateTime,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


# ----------------------------- Язык пользователя -----------------------------

class Language(str, enum.Enum):
    RU = "ru"
    EN = "en"


class User(Base):
    """Гость бота: язык интерфейса и подписка на рассылку мероприятий."""
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)  # telegram user_id
    language: Mapped[Language] = mapped_column(
        Enum(Language), default=Language.RU, server_default=Language.RU.value
    )
    subscribed: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


# ----------------------------- Меню -----------------------------

class MenuItem(Base):
    __tablename__ = "menu_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    category: Mapped[str] = mapped_column(String(64), index=True)          # "Закуски" / "Drinks"
    name_ru: Mapped[str] = mapped_column(String(128))
    name_en: Mapped[str] = mapped_column(String(128), default="")
    description_ru: Mapped[str] = mapped_column(Text, default="")
    description_en: Mapped[str] = mapped_column(Text, default="")
    price: Mapped[float] = mapped_column(Float)
    photo_file_id: Mapped[str | None] = mapped_column(String(256), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    def name(self, lang: str) -> str:
        return self.name_ru if lang == "ru" else (self.name_en or self.name_ru)

    def description(self, lang: str) -> str:
        return self.description_ru if lang == "ru" else (self.description_en or self.description_ru)


# ----------------------------- Бронирования -----------------------------

class BookingStatus(str, enum.Enum):
    PENDING = "pending"      # ожидает решения бара
    APPROVED = "approved"    # одобрено
    REJECTED = "rejected"    # отказ
    CANCELLED = "cancelled"  # отменено гостем


class Booking(Base):
    __tablename__ = "bookings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, index=True)
    booking_date: Mapped[date] = mapped_column(Date)
    booking_time: Mapped[dtime] = mapped_column(Time)
    guests: Mapped[int] = mapped_column(Integer)
    phone: Mapped[str] = mapped_column(String(32))
    wishes: Mapped[str] = mapped_column(Text, default="")
    status: Mapped[BookingStatus] = mapped_column(
        Enum(BookingStatus), default=BookingStatus.PENDING, index=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    message_id_work_chat: Mapped[int | None] = mapped_column(BigInteger, nullable=True)


# ----------------------------- Мероприятия / рассылка -----------------------------

class Event(Base):
    __tablename__ = "events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title_ru: Mapped[str] = mapped_column(String(256))
    title_en: Mapped[str] = mapped_column(String(256), default="")
    description_ru: Mapped[str] = mapped_column(Text, default="")
    description_en: Mapped[str] = mapped_column(Text, default="")
    event_date: Mapped[date] = mapped_column(Date)
    event_time: Mapped[dtime | None] = mapped_column(Time, nullable=True)
    photo_file_id: Mapped[str | None] = mapped_column(String(256), nullable=True)
    sent: Mapped[bool] = mapped_column(Boolean, default=False)
    created_by: Mapped[int] = mapped_column(BigInteger)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
