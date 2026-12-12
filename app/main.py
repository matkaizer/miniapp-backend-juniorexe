"""BCC Той — бэкенд мини-приложения.

Только API, которые нужны экранам: справочники, заведения, расчёт и бронь тоя,
подарки гостей по QR, той‑дәптер и копилка на той. Пользователь — bankUserId из getUser()
мини-приложения в заголовке X-User-Id. Реальных платежей нет: оплата — холд
песочницы BCC на стороне мини-приложения, сюда приходит только его holdId.
"""

import io
import math
import os
import secrets
from urllib.parse import unquote
from datetime import date

import segno
from fastapi import Depends, FastAPI, Header, HTTPException, Query
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from . import catalog as C
from .db import Base, SessionLocal, engine, get_db
from .models import Artist, Booking, Gift, Invitation, Menu, PiggyBank, PiggyTopup, User, Venue
from .seed import ARTIST_CATEGORIES, seed, seed_user_book

app = FastAPI(title="BCC Той API", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

STATIC_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.on_event("startup")
def startup() -> None:
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        seed(db)


@app.exception_handler(HTTPException)
def http_error(_, exc: HTTPException):
    # В BCC KZ ответ не 2xx приходит в мини-приложение как error 19 без статуса —
    # поэтому текст ошибки всегда в теле: { "message": "…" }.
    return JSONResponse(status_code=exc.status_code, content={"message": exc.detail})


@app.exception_handler(RequestValidationError)
def validation_error(_, exc: RequestValidationError):
    first = exc.errors()[0] if exc.errors() else {}
    where = ".".join(str(x) for x in first.get("loc", []))
    return JSONResponse(status_code=422, content={"message": f"Неверный запрос: {where}", "errors": exc.errors()})


# ---------- общее ----------

Lang = Query("ru", pattern="^(ru|kz|en)$")


def photo_url(name: str) -> str:
    return f"/static/photos/{name}.jpg"


def current_user(
    x_user_id: str = Header(..., alias="X-User-Id", min_length=1, max_length=64),
    x_user_name: str = Header("", alias="X-User-Name", max_length=80),
    db: Session = Depends(get_db),
) -> User:
    user = db.get(User, x_user_id)
    if user is None:
        user = User(id=x_user_id, first_name=unquote(x_user_name)[:80])
        db.add(user)
        db.flush()
        seed_user_book(db, user.id)
        db.commit()
    return user


@app.get("/health")
def health(db: Session = Depends(get_db)):
    db.execute(select(1))
    return {"status": "ok"}


# ---------- справочники ----------

def menu_dto(m: Menu, lang: str) -> dict:
    return {
        "code": m.code,
        "name": m.name[lang],
        "description": m.description[lang],
        "price": m.price,
        "dishes": [{"id": d.id, "name": d.name[lang], "photo": photo_url(d.photo)} for d in m.dishes],
    }


@app.get("/api/catalog")
def get_catalog(lang: str = Lang, db: Session = Depends(get_db)):
    """Всё для главной и шагов «Формат», «Меню», «Артисты», «Оплата» — одним запросом."""
    data = C.catalog(lang)
    data["menus"] = [menu_dto(m, lang) for m in db.scalars(select(Menu).order_by(Menu.sort))]
    groups = []
    for cat, names in ARTIST_CATEGORIES.items():
        items = db.scalars(select(Artist).where(Artist.category == cat).order_by(Artist.id)).all()
        groups.append({
            "code": cat,
            "name": names[C.ix(lang)],
            "artists": [{"id": a.id, "name": a.name[lang], "caption": a.caption[lang], "price": a.price} for a in items],
        })
    data["artistGroups"] = groups
    return data


TAGS = {
    "halal": ("халал", "халал", "halal"),
    "kitchen": ("своя кухня", "өз асханасы", "own kitchen"),
    "stage": ("сцена", "сахна", "stage"),
    "cozy": ("уютно", "жайлы", "cozy"),
    "parking": ("парковка", "тұрақ", "parking"),
    "center": ("центр", "орталық", "city centre"),
}


def venue_price(v: Venue, fmt_code: str) -> int:
    f = C.fmt_by_code(fmt_code) or C.FORMATS[0]
    return int(round(v.base_price * f[1] / 500) * 500)


@app.get("/api/venues")
def get_venues(
    city: str = Query(...),
    format: str = Query("hall"),
    guests: int = Query(..., ge=1, le=2000),
    lang: str = Lang,
    db: Session = Depends(get_db),
):
    """Заведения города, которые вмещают гостей. Цена на гостя зависит от формата."""
    rows = db.scalars(
        select(Venue).where(Venue.city == city, Venue.capacity >= guests).order_by(Venue.id).limit(5)
    ).all()
    i = C.ix(lang)
    return [
        {
            "id": v.id,
            "name": v.name,
            "capacity": v.capacity,
            "pricePerGuest": venue_price(v, format),
            "rating": v.rating,
            "tags": [TAGS[t][i] for t in v.tags if t in TAGS],
            "photo": photo_url(v.photo),
        }
        for v in rows
    ]


# ---------- расчёт и бронь ----------

class Plan(BaseModel):
    eventCode: str = Field(..., max_length=16)
    offer: str | None = Field(None, max_length=16)
    city: str = Field(..., max_length=32)
    date: date
    guests: int = Field(..., ge=1, le=2000)
    budget: float = Field(..., ge=0, le=1000)
    format: str = Field(..., max_length=16)
    venueId: int
    menuCode: str = Field(..., max_length=16)
    artistIds: list[int] = Field(default_factory=list, max_length=10)
    pay: str = Field("i6", max_length=16)


def monthly(total: int, pay) -> int:
    code, months, rate = pay[0], pay[1], pay[2]
    if not months:
        return 0
    if not rate:
        return round(total / months)
    r = rate / 12
    return round(total * r / (1 - (1 + r) ** -months))


def quote_plan(p: Plan, db: Session, lang: str) -> dict:
    venue = db.get(Venue, p.venueId)
    if venue is None or venue.city != p.city:
        raise HTTPException(400, "Заведение не найдено")
    if venue.capacity < p.guests:
        raise HTTPException(400, "Заведение не вмещает столько гостей")
    menu = db.get(Menu, p.menuCode)
    if menu is None:
        raise HTTPException(400, "Меню не найдено")
    if C.fmt_by_code(p.format) is None:
        raise HTTPException(400, "Неизвестный формат")
    artists = db.scalars(select(Artist).where(Artist.id.in_(p.artistIds))).all() if p.artistIds else []
    i = C.ix(lang)

    vp = venue_price(venue, p.format)
    lines = [
        {"title": venue.name, "note": f"{p.guests} × {vp}", "amount": vp * p.guests},
        {"title": {"ru": f"Меню «{menu.name['ru']}»", "kz": f"{menu.name['kz']} мәзір", "en": f"{menu.name['en']} menu"}[lang],
         "note": f"{p.guests} × {menu.price}", "amount": menu.price * p.guests},
    ]
    for a in artists:
        lines.append({"title": a.name[lang], "note": ARTIST_CATEGORIES[a.category][i], "amount": a.price})
    total = sum(x["amount"] for x in lines)
    if p.offer == "stud" and p.guests <= 30:
        d = round(total * C.STUDENT_DISCOUNT)
        lines.append({"title": ("Скидка студентам", "Студенттерге жеңілдік", "Student discount")[i], "note": "−15%", "amount": -d})
        total -= d

    pays = [
        {"code": c[0], "name": c[3][i], "caption": c[4][i], "months": c[1], "monthly": monthly(total, c)}
        for c in C.pays_for_event(p.eventCode)
    ]
    return {"lines": lines, "total": total, "budget": round(p.budget * 1_000_000), "pays": pays}


@app.post("/api/quote")
def post_quote(p: Plan, lang: str = Lang, db: Session = Depends(get_db)):
    """Итог на шаге «Оплата»: строки, сумма, бюджет и платёж в месяц по каждому способу."""
    return quote_plan(p, db, lang)


def booking_dto(b: Booking, db: Session, lang: str) -> dict:
    q = quote_plan(Plan(eventCode=b.event_code, offer=b.offer, city=b.city, date=b.event_date, guests=b.guests,
                        budget=b.budget, format=b.format, venueId=b.venue_id, menuCode=b.menu_code,
                        artistIds=b.artist_ids, pay=b.pay), db, lang)
    pay = C.pay_by_code(b.pay)
    return {
        "id": b.id,
        "code": b.code,
        "status": b.status,
        "eventName": C.event_name(b.event_code, lang),
        "city": C.city_name(b.city, lang),
        "date": b.event_date.isoformat(),
        "guests": b.guests,
        "lines": q["lines"],
        "total": b.total,
        "payName": pay[3][C.ix(lang)] if pay else b.pay,
        "firstPayment": b.first_payment,
        "qr": f"/api/bookings/{b.code}/qr.png",
    }


@app.post("/api/bookings")
def create_booking(p: Plan, lang: str = Lang, user: User = Depends(current_user), db: Session = Depends(get_db)):
    """Черновик брони. Подтверждается после холда первого платежа в песочнице BCC."""
    pay = C.pay_by_code(p.pay)
    if pay is None or pay not in C.pays_for_event(p.eventCode):
        raise HTTPException(400, "Способ оплаты недоступен")
    q = quote_plan(p, db, lang)
    first = monthly(q["total"], pay) or q["total"]
    b = Booking(
        code=secrets.token_hex(4).upper(), user_id=user.id, event_code=p.eventCode, offer=p.offer, city=p.city,
        event_date=p.date, guests=p.guests, budget=p.budget, format=p.format, venue_id=p.venueId,
        menu_code=p.menuCode, artist_ids=p.artistIds, pay=p.pay, total=q["total"], first_payment=first,
    )
    db.add(b)
    db.commit()
    return booking_dto(b, db, lang)


class Confirm(BaseModel):
    holdId: str = Field("", max_length=80)


def own_booking(booking_id: int, user: User, db: Session) -> Booking:
    b = db.get(Booking, booking_id)
    if b is None or b.user_id != user.id:
        raise HTTPException(404, "Бронь не найдена")
    return b


@app.post("/api/bookings/{booking_id}/confirm")
def confirm_booking(booking_id: int, body: Confirm, lang: str = Lang, user: User = Depends(current_user),
                    db: Session = Depends(get_db)):
    b = own_booking(booking_id, user, db)
    b.status = "confirmed"
    b.hold_id = body.holdId or None
    db.commit()
    return booking_dto(b, db, lang)


@app.get("/api/bookings/current")
def current_booking(lang: str = Lang, user: User = Depends(current_user), db: Session = Depends(get_db)):
    """Последний подтверждённый той пользователя — вкладки «Мой той» и «Подарки». Нет брони — null."""
    b = db.scalars(
        select(Booking).where(Booking.user_id == user.id, Booking.status == "confirmed").order_by(Booking.id.desc()).limit(1)
    ).first()
    return booking_dto(b, db, lang) if b else None


@app.get("/api/bookings/{code}/qr.png")
def booking_qr(code: str, db: Session = Depends(get_db)):
    """QR для гостей: на приглашении или столе. Внутри — код тоя."""
    if db.scalar(select(Booking.id).where(Booking.code == code)) is None:
        raise HTTPException(404, "Той не найден")
    buf = io.BytesIO()
    segno.make(f"BCCTOI:{code}", error="m").save(buf, kind="png", scale=8, border=2)
    return Response(buf.getvalue(), media_type="image/png", headers={"Cache-Control": "public, max-age=86400"})


# ---------- подарки ----------

class GiftIn(BaseModel):
    name: str = Field("", max_length=30)
    wish: str = Field("", max_length=90)
    amount: int = Field(..., ge=1000, le=5_000_000)
    holdId: str = Field("", max_length=80)


def gifts_dto(b: Booking, db: Session) -> dict:
    gifts = db.scalars(select(Gift).where(Gift.booking_id == b.id).order_by(Gift.id.desc())).all()
    return {
        "items": [{"id": g.id, "name": g.guest_name, "amount": g.amount, "wish": g.wish} for g in gifts],
        "total": sum(g.amount for g in gifts),
    }


@app.get("/api/bookings/{booking_id}/gifts")
def list_gifts(booking_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    """Стена пожеланий. Суммы и итог видит только хозяин тоя."""
    return gifts_dto(own_booking(booking_id, user, db), db)


@app.post("/api/toi/{code}/gifts")
def add_gift(code: str, body: GiftIn, lang: str = Lang, user: User = Depends(current_user),
             db: Session = Depends(get_db)):
    """Подарок гостя по коду из QR. Подарить может любой пользователь супераппа."""
    b = db.scalars(select(Booking).where(Booking.code == code, Booking.status == "confirmed")).first()
    if b is None:
        raise HTTPException(404, "Той не найден")
    i = C.ix(lang)
    db.add(Gift(
        booking_id=b.id,
        guest_name=body.name.strip() or ("Гость", "Қонақ", "Guest")[i],
        wish=body.wish.strip() or ("Счастья вам!", "Бақытты болыңдар!", "Wishing you happiness!")[i],
        amount=body.amount,
        hold_id=body.holdId or None,
    ))
    db.commit()
    return {"ok": True}


# ---------- той‑дәптер ----------

@app.get("/api/book")
def get_book(lang: str = Lang, user: User = Depends(current_user), db: Session = Depends(get_db)):
    """Вам подарили (подарки на ваши тои) и Вы приглашены (кому вы должны ответный подарок)."""
    got = db.execute(
        select(Gift.guest_name, func.sum(Gift.amount))
        .join(Booking, Booking.id == Gift.booking_id)
        .where(Booking.user_id == user.id)
        .group_by(Gift.guest_name)
        .order_by(func.sum(Gift.amount).desc())
    ).all()
    inv = db.scalars(select(Invitation).where(Invitation.user_id == user.id).order_by(Invitation.event_date)).all()
    today = date.today()
    invited = [
        {"id": x.id, "name": x.host_name[lang], "occasion": x.occasion[lang], "date": x.event_date.isoformat(),
         "daysLeft": (x.event_date - today).days, "amount": x.amount}
        for x in inv
    ]
    upcoming = [x for x in invited if x["daysLeft"] >= 0]
    return {
        "got": [{"name": n, "amount": int(s)} for n, s in got],
        "invited": invited,
        "reminder": upcoming[0] if upcoming else None,
    }


# ---------- копилка ----------

class PiggyIn(BaseModel):
    title: str = Field(..., min_length=1, max_length=60)
    target: int = Field(..., ge=1000, le=50_000_000)
    deadline: date


class TopupIn(BaseModel):
    amount: int = Field(..., ge=500, le=5_000_000)
    holdId: str = Field("", max_length=80)


def piggy_dto(p: PiggyBank, db: Session) -> dict:
    tops = db.scalars(select(PiggyTopup).where(PiggyTopup.piggy_id == p.id).order_by(PiggyTopup.id.desc())).all()
    saved = sum(t.amount for t in tops)
    days_left = (p.deadline - date.today()).days
    left = max(p.target - saved, 0)
    weeks = max(math.ceil(max(days_left, 0) / 7), 1)
    return {
        "id": p.id,
        "title": p.title,
        "target": p.target,
        "deadline": p.deadline.isoformat(),
        "daysLeft": days_left,
        "saved": saved,
        "left": left,
        "progress": min(100, round(saved * 100 / p.target)) if p.target else 0,
        "perWeek": math.ceil(left / weeks) if left else 0,
        "items": [{"id": t.id, "amount": t.amount, "date": t.created_at.isoformat() if t.created_at else ""} for t in tops],
    }


def own_piggy(user: User, db: Session) -> PiggyBank | None:
    return db.scalars(select(PiggyBank).where(PiggyBank.user_id == user.id)).first()


@app.get("/api/piggy")
def get_piggy(user: User = Depends(current_user), db: Session = Depends(get_db)):
    """Копилка пользователя: цель, накоплено, сколько откладывать в неделю, пополнения. Нет — null."""
    p = own_piggy(user, db)
    return piggy_dto(p, db) if p else None


@app.post("/api/piggy")
def save_piggy(body: PiggyIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    """Создать копилку или изменить цель. Накопленное сохраняется."""
    if body.deadline <= date.today():
        raise HTTPException(400, "Дата цели должна быть в будущем")
    p = own_piggy(user, db)
    if p is None:
        p = PiggyBank(user_id=user.id, title=body.title.strip(), target=body.target, deadline=body.deadline)
        db.add(p)
    else:
        p.title, p.target, p.deadline = body.title.strip(), body.target, body.deadline
    db.commit()
    return piggy_dto(p, db)


@app.post("/api/piggy/topups")
def topup_piggy(body: TopupIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    """Пополнение после холда в песочнице BCC: сюда приходит только holdId."""
    p = own_piggy(user, db)
    if p is None:
        raise HTTPException(404, "Копилка не найдена")
    db.add(PiggyTopup(piggy_id=p.id, amount=body.amount, hold_id=body.holdId or None))
    db.commit()
    return piggy_dto(p, db)
