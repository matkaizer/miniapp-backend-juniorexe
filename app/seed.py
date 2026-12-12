"""Начальные данные: заведения по городам, меню с блюдами, артисты.

Запускается при старте, если таблицы пустые. Фото лежат в static/photos
(лицензии — static/photos/CREDITS.md).
"""

from datetime import date, timedelta

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from .catalog import CITIES
from .models import Artist, Dish, Invitation, Menu, Venue

VENUE_NAMES = ["Достар", "Шаңырақ", "Алтын Орда", "Grand Palace", "Bereke", "Арман", "Сарай", "Nomad", "Жұлдыз", "Royal"]
VENUE_PHOTOS = ["venue_hall", "venue_rest", "venue_hall2", "venue_vip", "venue_cafe", "venue_country", "venue_yurt", "venue_hall", "venue_rest", "venue_hall2"]
CAPS = [60, 120, 250, 400, 40, 180, 90, 300, 150, 500]

# (code, price, name, description, [(dish name, photo)])
MENUS = [
    ("nat", 14000, ("Национальное", "Ұлттық", "Kazakh national"),
     ("бешбармак, қазы‑қарта, баурсаки, сорпа", "бешбармақ, қазы‑қарта, бауырсақ, сорпа", "beshbarmak, kazy‑karta, baursaks, sorpa"),
     [(("Бешбармак", "Бешбармақ", "Beshbarmak"), "beshbarmak"), (("Қазы‑қарта", "Қазы‑қарта", "Kazy‑karta"), "kazy"),
      (("Баурсаки", "Бауырсақ", "Baursaks"), "baursak"), (("Сорпа", "Сорпа", "Sorpa broth"), "sorpa")]),
    ("mix", 15000, ("Смешанное", "Аралас", "Mixed"),
     ("национальные блюда, европейские салаты, горячее на выбор", "ұлттық тағамдар, еуропалық салаттар, ыстық тағам", "national dishes, European salads, choice of mains"),
     [(("Бешбармак", "Бешбармақ", "Beshbarmak"), "beshbarmak"), (("Плов", "Палау", "Plov"), "plov"),
      (("Шашлык", "Кәуап", "Shashlik"), "shashlik"), (("Баурсаки", "Бауырсақ", "Baursaks"), "baursak")]),
    ("eu", 17000, ("Европейское", "Еуропалық", "European"),
     ("салаты, стейк или рыба, десерты", "салаттар, стейк немесе балық, десерттер", "salads, steak or fish, desserts"),
     [(("Стейк", "Стейк", "Steak"), "steak"), (("Рыба на гриле", "Грильдегі балық", "Grilled fish"), "fish"),
      (("Канапе", "Канапе", "Canapés"), "canape"), (("Десерт", "Десерт", "Dessert"), "dessert")]),
    ("halal", 9000, ("Халал‑фуршет", "Халал фуршет", "Halal buffet"),
     ("канапе, шашлык, выпечка", "канапе, кәуап, тоқаш", "canapés, shashlik, pastries"),
     [(("Канапе", "Канапе", "Canapés"), "canape"), (("Шашлык", "Кәуап", "Shashlik"), "shashlik"),
      (("Самса", "Самса", "Samsa"), "samsa")]),
    ("young", 6000, ("Молодёжное", "Жастар мәзірі", "Youth"),
     ("пицца, бургеры, лимонады", "пицца, бургерлер, лимонадтар", "pizza, burgers, lemonades"),
     [(("Пицца", "Пицца", "Pizza"), "pizza"), (("Бургер", "Бургер", "Burger"), "burger"),
      (("Лимонад", "Лимонад", "Lemonade"), "lemonade")]),
    ("kid", 4500, ("Детское", "Балалар мәзірі", "Kids"),
     ("мини‑порции, сладкий стол", "шағын порциялар, тәтті үстел", "mini portions, sweet table"),
     [(("Блинчики", "Құймақ", "Pancakes"), "kids"), (("Шак‑шак", "Шақ‑шақ", "Chak‑chak"), "sweets"),
      (("Торт", "Торт", "Cake"), "dessert")]),
]

ARTISTS = [
    ("host", [(("Ерболат Нұр", "Ерболат Нұр", "Yerbolat Nur"), ("топ‑ведущий, два языка", "үздік асаба, екі тілде", "top host, two languages"), 450000),
              (("Анна Ким", "Анна Ким", "Anna Kim"), ("ведущая на русском и казахском", "орыс және қазақ тілінде", "hosts in Russian and Kazakh"), 300000),
              (("Даурен", "Дәурен", "Dauren"), ("ведущий и DJ", "асаба және DJ", "host and DJ"), 180000)]),
    ("sing", [(("Эстрадная звезда", "Эстрада жұлдызы", "Pop star"), ("2 песни", "2 ән", "2 songs"), 900000),
              (("Дуэт «Сазген»", "«Сазген» дуэті", "Sazgen duo"), ("живой вокал, 3 часа", "тірі дауыс, 3 сағат", "live vocals, 3 hours"), 350000),
              (("Кавер‑группа", "Кавер‑топ", "Cover band"), ("русские и казахские хиты", "орыс және қазақ хиттері", "Russian and Kazakh hits"), 250000)]),
    ("dj", [(("DJ Aru", "DJ Aru", "DJ Aru"), ("до 5 часов", "5 сағатқа дейін", "up to 5 hours"), 150000),
            (("DJ Max", "DJ Max", "DJ Max"), ("до 3 часов", "3 сағатқа дейін", "up to 3 hours"), 90000)]),
    ("show", [(("Ансамбль «Дала»", "«Дала» ансамблі", "Dala ensemble"), ("народный танец", "халық биі", "folk dance"), 220000),
              (("Домбра‑трио", "Домбыра үштігі", "Dombra trio"), ("күй и терме", "күй және терме", "kui and terme"), 150000),
              (("Фокусник и аниматор", "Сиқыршы және аниматор", "Magician and animator"), ("для детей", "балаларға", "for kids"), 60000)]),
    ("photo", [(("Студия Frame", "Frame студиясы", "Frame studio"), ("фото + видео, 8 часов", "фото + видео, 8 сағат", "photo + video, 8 hours"), 350000),
               (("Фотограф Айгуль", "Фотограф Айгүл", "Photographer Aigul"), ("фото, 4 часа", "фото, 4 сағат", "photo, 4 hours"), 120000)]),
]

# Той‑дәптер нового пользователя: демо-записи, как в прототипе.
INVITATIONS = [
    (("Сергей Петров", "Сергей Петров", "Sergey Petrov"), ("юбилей 50 лет", "50 жас мерейтойы", "50th jubilee"), 92, 20000),
    (("Ерлан и Динара", "Ерлан мен Динара", "Yerlan and Dinara"), ("тұсаукесер", "тұсаукесер", "tusaukeser"), 111, 30000),
    (("Коллеги из офиса", "Кеңсе әріптестері", "Office colleagues"), ("свадьба Тимура", "Тимурдың үйлену тойы", "Timur's wedding"), 159, 15000),
    (("Күләш әже", "Күләш әже", "Kulash apa"), ("қыз ұзату", "қыз ұзату", "kyz uzatu"), 178, 50000),
]

ARTIST_CATEGORIES = {
    "host": ("Ведущий / асаба", "Асаба", "Host / MC"),
    "sing": ("Певцы", "Әншілер", "Singers"),
    "dj": ("DJ", "DJ", "DJ"),
    "show": ("Шоу", "Шоу", "Show"),
    "photo": ("Фото и видео", "Фото және видео", "Photo and video"),
}


def tri(t) -> dict:
    return {"ru": t[0], "kz": t[1], "en": t[2]}


def seed(db: Session) -> None:
    if db.scalar(select(Venue.id).limit(1)) is None:
        for ci, city in enumerate(CITIES):
            s = ci + 1
            for i, name in enumerate(VENUE_NAMES):
                db.add(Venue(
                    city=city[0],
                    name=name + (" Hall" if i % 3 == 0 else ""),
                    capacity=CAPS[(i + s) % 10],
                    base_price=9000 + ((i * 7 + s * 3) % 9) * 1500,
                    rating=round(4.3 + ((i + s) % 7) / 10, 1),
                    tags=["halal" if i % 2 else "kitchen", "stage" if CAPS[(i + s) % 10] >= 200 else "cozy", "parking" if i % 3 else "center"],
                    photo=VENUE_PHOTOS[(i + s) % len(VENUE_PHOTOS)],
                ))
    # Меню и блюда синхронизируются с кодом при каждом старте: на них не ссылаются брони.
    for sort, (code, price, name, desc, dishes) in enumerate(MENUS):
        menu = db.get(Menu, code)
        if menu is None:
            menu = Menu(code=code, sort=sort, price=price, name=tri(name), description=tri(desc))
            db.add(menu)
            db.flush()
        if [(d.name, d.photo) for d in menu.dishes] != [(tri(dn), ph) for dn, ph in dishes]:
            db.execute(delete(Dish).where(Dish.menu_code == code))
            for dn, photo in dishes:
                db.add(Dish(menu_code=code, name=tri(dn), photo=photo))
    if db.scalar(select(Artist.id).limit(1)) is None:
        for cat, items in ARTISTS:
            for name, cap, price in items:
                db.add(Artist(category=cat, name=tri(name), caption=tri(cap), price=price))
    db.commit()


def seed_user_book(db: Session, user_id: str) -> None:
    today = date.today()
    for host, occasion, days, amount in INVITATIONS:
        db.add(Invitation(user_id=user_id, host_name=tri(host), occasion=tri(occasion),
                          event_date=today + timedelta(days=days), amount=amount))
