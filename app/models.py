from datetime import date, datetime

from sqlalchemy import JSON, Date, DateTime, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import Base


class User(Base):
    """Пользователь супераппа: id — bankUserId из getUser() мини-приложения."""

    __tablename__ = "users"
    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    first_name: Mapped[str] = mapped_column(String(80), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class Venue(Base):
    __tablename__ = "venues"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    city: Mapped[str] = mapped_column(String(32), index=True)
    name: Mapped[str] = mapped_column(String(80))
    capacity: Mapped[int] = mapped_column(Integer)
    base_price: Mapped[int] = mapped_column(Integer)  # ₸ на гостя для формата «зал целиком»
    rating: Mapped[float] = mapped_column(Float)
    tags: Mapped[list] = mapped_column(JSON)  # коды тегов: halal, kitchen, stage, cozy, parking, center
    photo: Mapped[str] = mapped_column(String(120))


class Menu(Base):
    __tablename__ = "menus"
    code: Mapped[str] = mapped_column(String(16), primary_key=True)
    sort: Mapped[int] = mapped_column(Integer)
    price: Mapped[int] = mapped_column(Integer)  # ₸ на гостя
    name: Mapped[dict] = mapped_column(JSON)  # {ru, kz, en}
    description: Mapped[dict] = mapped_column(JSON)
    dishes: Mapped[list["Dish"]] = relationship(order_by="Dish.id", lazy="selectin")


class Dish(Base):
    __tablename__ = "dishes"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    menu_code: Mapped[str] = mapped_column(ForeignKey("menus.code"))
    name: Mapped[dict] = mapped_column(JSON)
    photo: Mapped[str] = mapped_column(String(120))


class Artist(Base):
    __tablename__ = "artists"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    category: Mapped[str] = mapped_column(String(16))  # host, sing, dj, show, photo
    name: Mapped[dict] = mapped_column(JSON)
    caption: Mapped[dict] = mapped_column(JSON)
    price: Mapped[int] = mapped_column(Integer)


class Booking(Base):
    __tablename__ = "bookings"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    code: Mapped[str] = mapped_column(String(12), unique=True, index=True)  # для QR гостей
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    event_code: Mapped[str] = mapped_column(String(16))
    offer: Mapped[str | None] = mapped_column(String(16), nullable=True)
    city: Mapped[str] = mapped_column(String(32))
    event_date: Mapped[date] = mapped_column(Date)
    guests: Mapped[int] = mapped_column(Integer)
    budget: Mapped[float] = mapped_column(Float)  # млн ₸
    format: Mapped[str] = mapped_column(String(16))
    venue_id: Mapped[int] = mapped_column(ForeignKey("venues.id"))
    menu_code: Mapped[str] = mapped_column(ForeignKey("menus.code"))
    artist_ids: Mapped[list] = mapped_column(JSON)
    pay: Mapped[str] = mapped_column(String(16))
    total: Mapped[int] = mapped_column(Integer)
    first_payment: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(16), default="pending")  # pending → confirmed
    hold_id: Mapped[str | None] = mapped_column(String(80), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class Gift(Base):
    """Подарок гостя по QR: имя, сумма, пожелание. Деньги — холд песочницы, не реальный платёж."""

    __tablename__ = "gifts"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    booking_id: Mapped[int] = mapped_column(ForeignKey("bookings.id"), index=True)
    guest_name: Mapped[str] = mapped_column(String(40))
    amount: Mapped[int] = mapped_column(Integer)
    wish: Mapped[str] = mapped_column(String(120))
    hold_id: Mapped[str | None] = mapped_column(String(80), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class Invitation(Base):
    """Той‑дәптер: на чьих праздниках вы были и сколько вам подарили эти люди."""

    __tablename__ = "invitations"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    host_name: Mapped[dict] = mapped_column(JSON)
    occasion: Mapped[dict] = mapped_column(JSON)
    event_date: Mapped[date] = mapped_column(Date)
    amount: Mapped[int] = mapped_column(Integer)


class PiggyBank(Base):
    """Копилка на той: одна цель на пользователя. Деньги — холды песочницы BCC."""

    __tablename__ = "piggy_banks"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), unique=True, index=True)
    title: Mapped[str] = mapped_column(String(60))
    target: Mapped[int] = mapped_column(Integer)
    deadline: Mapped[date] = mapped_column(Date)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class PiggyTopup(Base):
    """Пополнение копилки: сумма и holdId холда песочницы."""

    __tablename__ = "piggy_topups"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    piggy_id: Mapped[int] = mapped_column(ForeignKey("piggy_banks.id"), index=True)
    amount: Mapped[int] = mapped_column(Integer)
    hold_id: Mapped[str | None] = mapped_column(String(80), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
