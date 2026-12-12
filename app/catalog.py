"""Справочники BCC Той: праздники, спецпредложения, города, форматы, оплата.

Это неизменяемые данные дизайна (прототип BCC Той). Заведения, меню с блюдами
и артисты лежат в PostgreSQL (см. seed.py): у них есть фото и id, на них
ссылаются брони.

Каждый текст — на трёх языках: ru, kz, en.
"""

LANGS = ("ru", "kz", "en")

# code, guests, budget (млн ₸), name {ru,kz,en}, caption {ru,kz,en}
KZ_EVENTS = [
    ("kud", 30, 0.8, ("Құдалық", "Құдалық", "Kudalyk"), ("сватовство", "құда түсу", "matchmaking")),
    ("syr", 40, 0.9, ("Сырға салу", "Сырға салу", "Syrga salu"), ("помолвка", "сырға салу", "engagement")),
    ("qyz", 100, 3, ("Қыз ұзату", "Қыз ұзату", "Kyz uzatu"), ("проводы невесты", "қыз ұзату", "bride farewell")),
    ("uil", 130, 6, ("Үйлену тойы", "Үйлену тойы", "Uilenu toiy"), ("свадьба", "үйлену", "wedding")),
    ("bet", 80, 1.5, ("Беташар", "Беташар", "Betashar"), ("открытие лица невесты", "келін беташары", "unveiling the bride")),
    ("shil", 40, 0.7, ("Шілдехана", "Шілдехана", "Shildekhana"), ("рождение ребёнка", "бала туылуы", "baby's birth")),
    ("bes", 40, 0.7, ("Бесік той", "Бесік той", "Besik toi"), ("праздник колыбели", "бесікке салу", "cradle feast")),
    ("tus", 60, 1.5, ("Тұсаукесер", "Тұсаукесер", "Tusaukeser"), ("первые шаги", "алғашқы қадам", "first steps")),
    ("sun", 110, 3, ("Сүндет той", "Сүндет той", "Sundet toi"), ("праздник мальчика", "ұл баланың тойы", "boy's celebration")),
    ("mer", 80, 2.5, ("Мерейтой", "Мерейтой", "Mereitoi"), ("юбилей", "мерейтой", "anniversary")),
]

ALL_EVENTS = [
    ("wed", 100, 4.5, ("Свадьба", "Үйлену тойы", "Wedding")),
    ("eng", 30, 0.8, ("Помолвка", "Құдалық", "Engagement")),
    ("jub", 60, 2, ("Юбилей", "Мерейтой", "Jubilee")),
    ("bd", 30, 0.6, ("День рождения", "Туған күн", "Birthday")),
    ("ann", 20, 0.5, ("Годовщина свадьбы", "Неке мерейтойы", "Wedding anniversary")),
    ("grad", 40, 1.5, ("Выпускной", "Түлектер кеші", "Graduation")),
    ("corp", 60, 2.5, ("Корпоратив", "Корпоратив", "Corporate party")),
    ("stud", 25, 0.3, ("Студенческая вечеринка", "Студенттер кеші", "Student party")),
    ("kids", 20, 0.4, ("Детский праздник", "Балалар мерекесі", "Kids' party")),
]

OFFERS = [
    ("stud", {
        "ru": ("Студентам", "−15% на залы до 30 гостей и рассрочка 0‑0‑3 без переплаты", "с карточкой студента"),
        "kz": ("Студенттерге", "30 қонаққа дейінгі залдарға −15% және 0‑0‑3 бөліп төлеу", "студент билетімен"),
        "en": ("Students", "−15% on venues up to 30 guests and 0‑0‑3 instalments at no extra cost", "with a student ID"),
    }),
    ("grad", {
        "ru": ("Выпускникам", "Выпускной класса под ключ, родители платят частями 0‑0‑6", "школы и колледжи"),
        "kz": ("Түлектерге", "Сыныптың түлектер кеші, ата‑аналар 0‑0‑6 бөліп төлейді", "мектеп пен колледж"),
        "en": ("Graduates", "Turnkey class graduation, parents pay in 0‑0‑6 instalments", "schools and colleges"),
    }),
    ("kids", {
        "ru": ("Школьникам", "День рождения в кафе или парке, кешбэк 5% родителям", "до 17 лет"),
        "kz": ("Оқушыларға", "Кафеде немесе саябақта туған күн, ата‑аналарға 5% кешбэк", "17 жасқа дейін"),
        "en": ("Schoolkids", "Birthday in a café or park, 5% cashback for parents", "up to 17 years"),
    }),
    ("corp", {
        "ru": ("Компаниям", "Корпоратив с оплатой с бизнес‑счёта BCC и закрывающими документами", "для бизнеса"),
        "kz": ("Компанияларға", "BCC бизнес‑шотынан төлеммен корпоратив және құжаттар", "бизнеске"),
        "en": ("Companies", "Corporate party paid from a BCC business account, with closing documents", "for business"),
    }),
]

# ru, kz, en
CITIES = [
    ("almaty", "Алматы", "Алматы", "Almaty"),
    ("astana", "Астана", "Астана", "Astana"),
    ("shymkent", "Шымкент", "Шымкент", "Shymkent"),
    ("karaganda", "Караганда", "Қарағанды", "Karaganda"),
    ("aktobe", "Актобе", "Ақтөбе", "Aktobe"),
    ("atyrau", "Атырау", "Атырау", "Atyrau"),
    ("aktau", "Актау", "Ақтау", "Aktau"),
    ("pavlodar", "Павлодар", "Павлодар", "Pavlodar"),
    ("oskemen", "Усть‑Каменогорск", "Өскемен", "Oskemen"),
    ("semey", "Семей", "Семей", "Semey"),
    ("kostanay", "Костанай", "Қостанай", "Kostanay"),
    ("petropavl", "Петропавловск", "Петропавл", "Petropavl"),
    ("kokshetau", "Кокшетау", "Көкшетау", "Kokshetau"),
    ("oral", "Уральск", "Орал", "Oral"),
    ("taraz", "Тараз", "Тараз", "Taraz"),
    ("turkistan", "Туркестан", "Түркістан", "Turkistan"),
    ("kyzylorda", "Кызылорда", "Қызылорда", "Kyzylorda"),
    ("taldykorgan", "Талдыкорган", "Талдықорған", "Taldykorgan"),
]

# code, price multiplier, name {ru,kz,en}, caption {ru,kz,en}
FORMATS = [
    ("hall", 1.0, ("Банкетный зал целиком", "Банкет залы толық", "Whole banquet hall"),
     ("от 80 гостей, сцена и танцпол", "80 қонақтан, сахна және би алаңы", "80+ guests, stage and dance floor")),
    ("vip", 0.95, ("Отдельный зал / VIP", "Жеке зал / VIP", "Private room / VIP"),
     ("до 80 гостей, камерно", "80 қонаққа дейін, жайлы", "up to 80 guests, intimate")),
    ("rest", 0.8, ("Ресторан или кафе", "Мейрамхана немесе кафе", "Restaurant or café"),
     ("до 40 гостей, без аренды зала", "40 қонаққа дейін, зал жалдаусыз", "up to 40 guests, no hall rental")),
    ("yurt", 0.9, ("Юрта или выездной той", "Киіз үй немесе көшпелі той", "Yurt or off-site toi"),
     ("на природе или во дворе", "табиғатта немесе ауламен", "outdoors or in a courtyard")),
    ("country", 1.15, ("Загородный комплекс", "Қала сыртындағы кешен", "Country resort"),
     ("с ночёвкой, до 200 гостей", "түнемелі, 200 қонаққа дейін", "overnight stay, up to 200 guests")),
    ("office", 0.7, ("В офисе или на площадке", "Кеңседе немесе алаңда", "At the office or a venue"),
     ("кейтеринг, для компаний", "кейтеринг, компанияларға", "catering, for companies")),
]

# code, months, annual rate, name {ru,kz,en}, caption {ru,kz,en}
PAY_OPTIONS = [
    ("now", 0, 0.0, ("Оплатить сразу", "Бірден төлеу", "Pay now"),
     ("кешбэк 3% бонусами", "3% кешбэк бонуспен", "3% cashback in bonuses")),
    ("i3", 3, 0.0, ("Рассрочка BCC 0‑0‑3", "BCC 0‑0‑3 бөліп төлеу", "BCC instalments 0‑0‑3"),
     ("без переплаты, комиссию платит заведение", "үстеме ақысыз, комиссияны мекеме төлейді", "no overpayment, the venue pays the fee")),
    ("i6", 6, 0.0, ("Рассрочка BCC 0‑0‑6", "BCC 0‑0‑6 бөліп төлеу", "BCC instalments 0‑0‑6"),
     ("без переплаты, комиссию платит заведение", "үстеме ақысыз, комиссияны мекеме төлейді", "no overpayment, the venue pays the fee")),
    ("gift", 3, 0.30, ("Кредит под подарки", "Сыйлыққа несие", "Gift-backed loan"),
     ("3 месяца, 30% годовых, гасится подарками гостей", "3 ай, жылдық 30%, қонақтар сыйлығымен өтеледі", "3 months, 30% p.a., repaid by guests' gifts")),
    ("loan", 24, 0.18, ("Кредит BCC на 24 месяца", "BCC несиесі 24 айға", "BCC loan for 24 months"),
     ("от 18% годовых, ГЭСВ от 30,1%", "жылдық 18%-дан, ЖТСМ 30,1%-дан", "from 18% p.a., APR from 30.1%")),
    ("biz", 0, 0.0, ("Оплата с бизнес‑счёта BCC", "BCC бизнес‑шотынан төлеу", "Pay from a BCC business account"),
     ("для компаний, с закрывающими документами", "компанияларға, құжаттармен", "for companies, with closing documents")),
]

STUDENT_DISCOUNT = 0.15


def ix(lang: str) -> int:
    return LANGS.index(lang) if lang in LANGS else 0


def city_name(code: str, lang: str) -> str:
    for c in CITIES:
        if c[0] == code:
            return c[1 + ix(lang)]
    return code


def fmt_by_code(code: str):
    return next((f for f in FORMATS if f[0] == code), None)


def pay_by_code(code: str):
    return next((p for p in PAY_OPTIONS if p[0] == code), None)


def event_name(code: str, lang: str) -> str:
    i = ix(lang)
    for e in KZ_EVENTS:
        if e[0] == code:
            return e[3][i] if lang != "ru" else f"{e[3][0]} · {e[4][0]}"
    for e in ALL_EVENTS:
        if e[0] == code:
            return e[3][i]
    return code


def pays_for_event(code: str):
    """Компании платят сразу, рассрочкой 0‑0‑3 или с бизнес‑счёта; остальные — всё, кроме бизнес‑счёта."""
    if code == "corp":
        return [p for p in PAY_OPTIONS if p[0] in ("now", "i3", "biz")]
    return [p for p in PAY_OPTIONS if p[0] != "biz"]


def catalog(lang: str) -> dict:
    i = ix(lang)
    per_guest = lambda guests, budget: round(budget * 1000 / guests)
    return {
        "lang": lang,
        "kzEvents": [
            {"code": c, "name": n[i], "caption": cap[i], "guests": g, "budget": b, "perGuestK": per_guest(g, b)}
            for c, g, b, n, cap in KZ_EVENTS
        ],
        "allEvents": [
            {"code": c, "name": n[i], "guests": g, "budget": b, "perGuestK": per_guest(g, b)}
            for c, g, b, n in ALL_EVENTS
        ],
        "offers": [
            {"code": c, "title": t[lang][0], "text": t[lang][1], "note": t[lang][2]} for c, t in OFFERS
        ],
        "cities": [{"code": c[0], "name": c[1 + i]} for c in CITIES],
        "formats": [{"code": c, "name": n[i], "caption": cap[i]} for c, _, n, cap in FORMATS],
        "payOptions": [
            {"code": c, "months": m, "rate": r, "name": n[i], "caption": cap[i]} for c, m, r, n, cap in PAY_OPTIONS
        ],
    }
