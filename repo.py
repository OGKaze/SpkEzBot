"""Доступ к БД: движок, сессии и CRUD-функции."""

from datetime import date as ddate
from typing import AsyncGenerator

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from config import Config
from db import Base, Booking, BookingStatus, Event, Language, MenuItem, User

engine = None
session_factory: async_sessionmaker[AsyncSession] | None = None


async def init_db(cfg: Config) -> None:
    global engine, session_factory
    engine = create_async_engine(cfg.database_url, echo=False, pool_pre_ping=True)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with session_factory() as session:
        yield session


# ----------------------------- Users -----------------------------

async def get_or_create_user(session: AsyncSession, tg_id: int) -> User:
    user = await session.get(User, tg_id)
    if user is None:
        user = User(id=tg_id, language=Language.RU, subscribed=True)
        session.add(user)
        await session.commit()
    return user


async def set_language(session: AsyncSession, tg_id: int, lang: str) -> None:
    await session.execute(update(User).where(User.id == tg_id).values(language=Language(lang)))
    await session.commit()


async def set_subscribed(session: AsyncSession, tg_id: int, value: bool) -> None:
    await session.execute(update(User).where(User.id == tg_id).values(subscribed=value))
    await session.commit()


async def subscriber_ids(session: AsyncSession) -> list[int]:
    res = await session.execute(select(User.id).where(User.subscribed.is_(True)))
    return [row[0] for row in res.all()]


# ----------------------------- Menu -----------------------------

async def menu_categories(session: AsyncSession) -> list[str]:
    res = await session.execute(
        select(MenuItem.category).where(MenuItem.is_active.is_(True)).distinct()
    )
    return [row[0] for row in res.all()]


async def items_by_category(session: AsyncSession, category: str) -> list[MenuItem]:
    res = await session.execute(
        select(MenuItem).where(MenuItem.category == category, MenuItem.is_active.is_(True))
    )
    return list(res.scalars().all())


async def add_menu_item(session: AsyncSession, item: MenuItem) -> MenuItem:
    session.add(item)
    await session.commit()
    await session.refresh(item)
    return item


async def toggle_menu_item(session: AsyncSession, item_id: int) -> None:
    item = await session.get(MenuItem, item_id)
    if item:
        item.is_active = not item.is_active
        await session.commit()


# ----------------------------- Bookings -----------------------------

async def create_booking(session: AsyncSession, booking: Booking) -> Booking:
    session.add(booking)
    await session.commit()
    await session.refresh(booking)
    return booking


async def get_booking(session: AsyncSession, booking_id: int) -> Booking | None:
    return await session.get(Booking, booking_id)


async def set_booking_status(session: AsyncSession, booking_id: int, status: BookingStatus) -> None:
    await session.execute(
        update(Booking).where(Booking.id == booking_id).values(status=status)
    )
    await session.commit()


async def set_booking_work_msg(session: AsyncSession, booking_id: int, message_id: int) -> None:
    await session.execute(
        update(Booking).where(Booking.id == booking_id).values(message_id_work_chat=message_id)
    )
    await session.commit()


async def pending_bookings(session: AsyncSession) -> list[Booking]:
    res = await session.execute(
        select(Booking).where(Booking.status == BookingStatus.PENDING).order_by(Booking.booking_date)
    )
    return list(res.scalars().all())


async def user_bookings(session: AsyncSession, tg_id: int) -> list[Booking]:
    res = await session.execute(
        select(Booking).where(Booking.user_id == tg_id).order_by(Booking.booking_date.desc()).limit(10)
    )
    return list(res.scalars().all())


# ----------------------------- Events -----------------------------

async def add_event(session: AsyncSession, event: Event) -> Event:
    session.add(event)
    await session.commit()
    await session.refresh(event)
    return event


async def unsent_events(session: AsyncSession) -> list[Event]:
    res = await session.execute(select(Event).where(Event.sent.is_(False)))
    return list(res.scalars().all())


async def upcoming_events(session: AsyncSession) -> list[Event]:
    res = await session.execute(
        select(Event).where(Event.event_date >= ddate.today()).order_by(Event.event_date)
    )
    return list(res.scalars().all())


async def mark_event_sent(session: AsyncSession, event_id: int) -> None:
    await session.execute(update(Event).where(Event.id == event_id).values(sent=True))
    await session.commit()
