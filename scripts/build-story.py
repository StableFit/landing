#!/usr/bin/env python3
"""Coach landing «День тренера» (story C): builds /index.html, /en/index.html, /pl/index.html.

One source for the site and for the design prototype: all paths are relative, so the same files
open on stable-fit.com and in a preview. Copy: docs/marketing/proposals/landing-story-copy.md (workspace).
Screens: assets/story/*.webp (UA site = app in UA, EN/PL = app in EN; owner 07.12).
Re-run after editing:  python3 scripts/build-story.py
"""
import html, json, re, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://stable-fit.com"
V = "20261214y"
# owner 13.12: winter look (hat logo from the app icon, snow) - set False after ~10.01 like the app icon
WINTER = True
LOGO = ('<img class="ny" src="{up}assets/images/Logo-ny.svg" alt="StableFit" width="129" height="39"' if WINTER else '<img src="{up}assets/images/Logo.svg" alt="StableFit" width="129" height="27"')
e = html.escape
CHECK = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 6 9 17l-5-5"/></svg>'
DOWN = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>'
IOS = "https://apps.apple.com/app/stable-fit-pro-crm-%D1%82%D1%80%D0%B5%D0%BD%D0%B5%D1%80%D0%B0/id6755842178"
AND = "https://play.google.com/store/apps/details?id=com.fit.stable.pro"
PLAY_RATING = None  # (average, count) from Play Console by hand; Play has no public API. None = App Store only


def store_rating():
    """Real store ratings for aggregateRating (owner 13.12): App Store via the public iTunes Lookup API + PLAY_RATING.
    Network failure or no ratings -> None, and the block is left out."""
    parts = [PLAY_RATING] if PLAY_RATING else []
    for cc in ("ua", "pl", "us", "gb"):
        try:
            with urllib.request.urlopen(f"https://itunes.apple.com/lookup?id=6755842178&country={cc}", timeout=10) as r:
                res = json.load(r)["results"]
        except Exception:
            continue
        if res and res[0].get("userRatingCount"):
            parts.append((res[0]["averageUserRating"], res[0]["userRatingCount"]))
    n = sum(c for _, c in parts)
    if not n:
        return None
    return {"@type": "AggregateRating", "ratingValue": round(sum(a * c for a, c in parts) / n, 1), "ratingCount": n,
            "bestRating": 5, "worstRating": 1}
SVG = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
SEND = SVG + '<path d="M14.536 21.686a.5.5 0 0 0 .937-.024l6.5-19a.496.496 0 0 0-.635-.635l-19 6.5a.5.5 0 0 0-.024.937l7.93 3.18a2 2 0 0 1 1.112 1.11z"/><path d="m21.854 2.147-10.94 10.939"/></svg>'
MAIL = SVG + '<path d="m22 7-8.991 5.727a2 2 0 0 1-2.009 0L2 7"/><rect x="2" y="4" width="20" height="16" rx="2"/></svg>'
# owner 13.12: FAQ icons (Lucide), one per question, same order in every language
FAQ_ICONS = [
    '<rect width="14" height="20" x="5" y="2" rx="2" ry="2"/><path d="M12 18h.01"/>',  # smartphone
    '<path d="M19 7V4a1 1 0 0 0-1-1H5a2 2 0 0 0 0 4h15a1 1 0 0 1 1 1v4h-3a2 2 0 0 0 0 4h3a1 1 0 0 0 1-1v-2a1 1 0 0 0-1-1"/><path d="M3 5v14a2 2 0 0 0 2 2h15a1 1 0 0 0 1-1v-4"/>',  # wallet
    '<rect width="18" height="11" x="3" y="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>',  # lock
    '<path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/><path d="M3 3v5h5"/>',  # rotate-ccw
    '<path d="M20 10c0 4.993-5.539 10.193-7.399 11.799a1 1 0 0 1-1.202 0C9.539 20.193 4 14.993 4 10a8 8 0 0 1 16 0"/><circle cx="12" cy="10" r="3"/>',  # map-pin
    '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m7 10 5 5 5-5"/><path d="M12 15V3"/>',  # download
    '<path d="m16 3 4 4-4 4"/><path d="M20 7H4"/><path d="m8 21-4-4 4-4"/><path d="M4 17h16"/>',  # arrow-right-left
    '<circle cx="12" cy="12" r="10"/><path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"/><path d="M12 17h.01"/>',  # circle-help
]
QO = {"ua": ("«", "»"), "en": ("“", "”"), "pl": ("„", "”"), "ru": ("«", "»")}
PLUS = '<span class="plus"><span>PLUS</span></span>'

# Screens per chapter, the same in every language: id, sky, [(coach screen, client screen, who acts, pulse, extra screens)]
SCREENS = [
    ("c1", "#4a3aa8", [("digest", None, "t", None, []), ("now", None, "t", None, [])]),
    ("c1b", "#4d38b8", [("newclient", "invite", "t", "tk", ["newsurvey", "join"])]),
    ("c2", "#5037c8", [("lib", None, "t", None, ["exvideo"]), ("newex", None, "t", None, []),
                       ("builder", None, "t", None, ["addmenu", "addpick", "addsets", "addset", "adddone", "tabata"])]),
    ("c3", "#5a3fd6", [("run", None, "t", None, [])]),
    ("c4", "#46309e", [("stats", "crun", "t", None, ["exstats", "overview"]), ("workouts", "crun", "k", "tk", ["crest"])]),  # owner 12.12: trainer first
    ("c4b", "#402d92", [("chat", "cchat", "t", "tk", ["chatmedia"]), ("chat", "cchat", "k", "kt", [])]),
    ("c5", "#3a2a86", [("cnutri", None, "t", None, ["cnorm", "nmeals", "chatq", "nstats"]), ("cnutri", "cnut", "k", "tk", ["cmeals"])]),  # owner 12.12: trainer first
    ("c6", "#2f226e", [("measure", "cprog", "t", None, ["mbody", "mremind"]), ("measure", "cprog", "k", "tk", ["before"])]),  # owner 12.12: trainer first
    ("c7", "#22194f", [("finance", None, "t", None, ["premind"]), ("cfin", "tariff", "k", "tk", ["myplan"])]),
]

T = {
 "ua": dict(
  dir="", html_lang="uk", og="uk_UA", schema="uk-UA", page_url=f"{ORIGIN}/",
  cta="Спробувати безкоштовно", you="Ти бачиш", cl="Клієнт бачить", startl="Старт", clock="Час дня", instead="Замість:",
  review=("Що кажуть тренери", "2 000+ тренерів · ★ 5.0 в App Store", "Не міг вести більше 20 клієнтів у Телеграм і таблицях, постійно щось губив. Зараз тренування, заміри, фото, харчування - все в StableFit! Дуже зручно, рекомендую", "Роман Коростенський", "тренер, Варшава", "Фото Романа Коростенського"),
  title="StableFit - додаток і CRM для персонального тренера",
  desc="Додаток для персонального тренера: усі клієнти в одному місці, а не в 30 чатах. Тренування, їжа, заміри й оплати. До 3 клієнтів - безкоштовно, назавжди і без картки.",
  offer="До 3 клієнтів - безкоштовно, назавжди і без картки",
  hero=("Перший український додаток для тренерів і клієнтів", "Усі клієнти&nbsp;- в одному застосунку, а не в 30&nbsp;чатах",
        "Тренування, їжа, заміри й оплати - там, де ти все бачиш.", "До 3 клієнтів - безкоштовно, без картки · клієнту застосунок не обовʼязковий",
        "Список клієнтів у додатку для тренера StableFit"),
  after=("Тепер усе - в одному місці.", "Подивись, як минає твій день, коли все в StableFit."),
  junk=("Іра - присід 40×8?? не забути!", ("Клієнт", "Оплата", "Олена", "1500", "Андрій", "?", "Макс", "борг"),
        "Дарина", ("скинула фото обіду", "а вага сьогодні?", "забула зважитись"), "Нагадати про оплату<br>(незручно)"),
  ch=[
   ("c1", "09:30", "Ранок", "Ранок - з підсумку, а не з чатів", "гортати чати, щоб зрозуміти, хто що їв і хто пропав",
    [[("О 9:30 - підсумок:", "хто що вніс за вчора", 0)],
     [("Дзвіночок:", "оплати, заміри, анкети і хто пропав", 0), ("«Зараз тренуються»:", "хто з клієнтів у залі прямо зараз", 0),
      ("Важливі клієнти", "нагорі, решта - по папках", 1)]], [None, None]),
   ("c1b", "10:00", "Новий клієнт", "Новий клієнт - за хвилину", "записати в нотатки, скинути анкету в Telegram і чекати",
    [[("Ти:", "імʼя і формат як у минулого клієнта - запрошення готове", 0), ("Клієнт:", "відкриває посилання - код підставляється сам", 0),
      ("Своя анкета:", "потрібна додаткова інформація - створи опитування, клієнт заповнить у застосунку", 0), ("Клієнту - безкоштовно.", "Не хоче ставити - веди його сам", 0)]], [None]),
   ("c2", "10:30", "Програма", "Програма - за кілька хвилин", "вечір у нотатках - окремо для кожного клієнта",
    [[("База вправ StableFit", "з відео - знайди за назвою", 0)], [("Своя вправа", "з власним відео - лишиться в «Моїх»", 0)],
     [("Конструктор:", "звичайні вправи, суперсети, табата і секції", 0), ("Вправа з бази", "- одразу підходи, вага й RIR", 0),
      ("Шаблон", "- і признач його наступному клієнту", 0)]], [None, None, None]),
   ("c3", "12:00", "Зал", "Вага з минулого разу - біля підходу", "«скільки ми жали минулого тижня?» і пошук у блокноті",
    [[("План і факт поруч,", "підхід - одним тапом", 0), ("«Минулого разу»", "підказує вагу і повтори", 1),
      ("Кілька клієнтів одночасно", "- перемикаєшся між ними", 0)]], [None]),
   ("c4", "15:00", "Клієнт сам", "Клієнт тренується сам - ти бачиш одразу", "«скинь, що зробив» і фото з зали в Telegram",
    [[("Статистика тренувань:", "кількість, тоннаж і навантаження на мʼязи - за тиждень, місяць або весь час", 0),
      ("Кожна вправа:", "рекорд, графік ваги й повторів і оцінки «легко / важко»", 0), ("«Огляд» клієнта:", "кожен підхід одразу після тренування", 0), ("Кроки і сон", "з Health", 0)],
     [("Тренування від тебе", "у його застосунку", 0), ("Таймер відпочинку", "навіть на заблокованому екрані", 0),
      ("Без інтернету", "теж працює - підходи відправляться самі", 0)]], ["Ти", "Клієнт"]),
   ("c4b", "16:30", "Чат", "Чат, де видно, про що мова", "«це ти про яке тренування?» і пошук у листуванні",
    [[("Голосові й відеокружечки", "- як у месенджері", 0), ("Коментар до страви чи техніки вправи", "- картка прямо в повідомленні", 0), ("Медіа чату:", "фото, відео, голосові й файли - в одному місці", 0)],
     [("Клієнт пише", "зі свого застосунку - історія не губиться", 0)]], ["Ти", "Клієнт"]),
   ("c5", "18:00", "Їжа", "Клієнт фотографує тарілку - ти бачиш калорії", "фото страв у чаті і «я їв нормально»",
    [[("Норму КБЖВ і води", "задаєш сам - для кожного клієнта", 0), ("День клієнта", "проти його норми", 0), ("Коментар до страви", "прямо в чаті", 0),
      ("Статистика харчування", "- середні КБЖВ за тиждень", 0)],
     [("Фото, штрихкод або голос", "- КБЖВ рахуються самі", 0)]], ["Ти", "Клієнт"]),
   ("c6", "19:00", "Прогрес", "Прогрес видно, навіть коли вага стоїть", "«вага та сама» - і клієнт думає кинути",
    [[("Статистика замірів:", "графік кожного заміру і різниця від старту та з минулого разу", 0), ("Які заміри і як часто", "- вирішуєш ти, застосунок сам нагадає клієнту", 0), ("Прогноз,", "коли клієнт дійде до цілі", 1)],
     [("Підказка «як міряти»", "перед замірами", 0), ("Камера з силуетом", "- фото щоразу в одній позі", 0),
      ("До / після", "- поруч на одному екрані", 0)]], ["Ти", "Клієнт"]),
   ("c7", "20:00", "Оплати", "Хто має заплатити - видно без таблиці", "таблиця «хто кому винен» і незручні нагадування",
    [[("Дохід і борги", "за місяць", 0), ("Залишок тренувань", "у пакеті кожного клієнта", 0), ("Нагадування про оплату", "застосунок надсилає сам - тобі й клієнту", 0)],
     [("«Мій тариф»:", "скільки тренувань лишилось і коли платити", 0)]], ["Ти", "Клієнт"]),
  ],
  strip="Спробуй на демо-клієнті - він уже чекає в застосунку.",
  more=("І ще в StableFit", [("Анкети в PDF і CSV", "- відповіді клієнта одним файлом", 1), ("RIR і темп", "- у конструкторі тренувань", 0),
        ("Відсоток жиру", "рахується із замірів", 1), ("Українська й англійська", "- для тебе і для клієнта", 0)]),
  start=("Завтра так само. Тільки без блокнота.", "Почни з демо-клієнта - за хвилину зрозумієш, як усе працює.",
         (("Скачай StableFit", "iPhone або Android."), ("Відкрий демо-клієнта", "Гайд покаже, що де."),
          ("Додай свого клієнта", "Надішли запрошення або веди сам."))),
  prices=("Почни безкоштовно. Plus - коли клієнтів стане більше.",
          ("Безкоштовно", "$0", "назавжди", ("До 3 клієнтів", "Клієнту застосунок - безкоштовно", "Клієнта можна вести самому", "Без картки"), "Почати безкоштовно", "Для старту і перших клієнтів"),
          ("Plus", ("від", "$8,33", "/ міс", "$99,99 за рік або $19,99 щомісяця"),
           "14 днів Plus безкоштовно",
           ("Клієнти без ліміту", "«Минулого разу» - вага з минулого тренування біля кожного підходу", "Прогноз, коли клієнт дійде до цілі", "Відсоток жиру із замірів", "Анкети в PDF і CSV"),
           "14 днів - при оплаті за рік, 7 - щомісяця. Скасуй будь-коли в App Store чи Google Play."),
          "Ціна в сторі у твоїй валюті може відрізнятися."),
  faq=("Питання", (
       ("Клієнту обовʼязково ставити застосунок?", "Ні. Можеш вести клієнта сам: тренування, їжа і заміри - у твоїй картці. Якщо поставить - вноситиме все сам, безкоштовно."),
       ("Скільки це коштує?", "До 3 клієнтів - безкоштовно назавжди. Більше - Plus: від $8,33 на місяць при оплаті за рік ($99,99) або $19,99 щомісяця, з пробним періодом."),
       ("Хто бачить дані моїх клієнтів?", "Тільки ти і сам клієнт, якщо в нього є акаунт. Дані видаляються разом з акаунтом."),
       ("Що буде, якщо не продовжу Plus?", "Клієнти стають доступні тільки для перегляду, поки їх більше 3 і немає підписки. Додати більше 3 клієнтів без Plus не можна."),
       ("Підходить для онлайну і для залу?", "Так. У залі ведеш тренування з клієнтом, онлайн - клієнт тренується сам, а ти бачиш результат."),
       ("Працює на iPhone і Android?", "Так, і в тебе, і в клієнта. Можна по-різному: ти на iPhone, клієнт на Android."),
       ("Як перенести клієнтів з Telegram і таблиць?", "Додай клієнта за хвилину: імʼя і формат роботи. Історію не обовʼязково переносити - почни з наступного тренування."),
       ("Якщо щось не зрозуміло?", "Пиши в чат комʼюніті тренерів у Telegram або на support@stable-fit.com - відповідаємо українською."))),
  support=("Підтримка українською", "Чат тренерів у Telegram", "Поради для тренерів - у нашому Telegram-каналі"),
  final="Твій наступний робочий день - уже в StableFit",
  qr=("QR-код StableFit в App Store", "QR-код StableFit у Google Play"),
  more_n="Ще {}",
  qrhint="Наведи камеру телефона - відкриється стор",
 ),
 "en": dict(
  dir="en/", html_lang="en", og="en_US", schema="en-US", page_url=f"{ORIGIN}/en/",
  cta="Try it free", you="You see", cl="Your client sees", startl="Start", clock="Time of day", instead="Instead of:",
  review=("What trainers say", "2,000+ trainers · ★ 5.0 on the App Store", "I couldn't handle more than 20 clients in Telegram and spreadsheets, I kept losing things. Now workouts, measurements, photos, nutrition - it's all in StableFit! Very convenient, I recommend it", "Roman Korostenskyi", "personal trainer, Warsaw · translated from Ukrainian", "Photo of Roman Korostenskyi"),
  title="StableFit - app & CRM for personal trainers",
  desc="All your clients in one app, not in 30 chats: workouts, food, measurements and payments. Up to 3 clients free forever, no card needed.",
  offer="Up to 3 clients - free forever, no card needed",
  hero=("Personal trainer app", "All your clients in one app, not in 30&nbsp;chats",
        "Workouts, food, measurements and payments - all in one place.", "Up to 3 clients free, no card · your client doesn't need the app",
        "The client list in the StableFit personal trainer app"),
  after=("Now it's all in one place.", "See how your day goes when everything is in StableFit."),
  junk=("Ira - squat 40×8?? don't forget!", ("Client", "Paid", "Emma", "120", "James", "?", "Max", "owes"),
        "Sophie", ("sent a photo of lunch", "and your weight today?", "forgot to weigh in"), "Remind about payment<br>(awkward)"),
  ch=[
   ("c1", "09:30", "Morning", "Your morning starts with a summary, not 30 chats", "scrolling chats to see who ate what and who went quiet",
    [[("At 9:30 - a summary:", "what everyone logged yesterday", 0)],
     [("Notifications:", "payments, measurements, surveys and who went quiet", 0), ("“Training now”:", "which clients are at the gym right now", 0),
      ("Key clients", "on top, the rest in folders", 1)]], [None, None]),
   ("c1b", "10:00", "New client", "A new client in a minute", "notes, a form sent in Telegram, and waiting",
    [[("You:", "name and format like your last client - the invite is ready", 0), ("Your client:", "opens the link - the code fills in by itself", 0),
      ("Your own survey:", "need more info - build a questionnaire, the client fills it in the app", 0), ("Free for your client.", "Client doesn't want the app? Track them yourself", 0)]], [None]),
   ("c2", "10:30", "Program", "A program in a few minutes", "an evening in notes - for every client separately",
    [[("StableFit exercise library", "with videos - search by name", 0)], [("Your own exercise", "with your video - saved in “Mine”", 0)],
     [("Builder:", "regular exercises, supersets, tabata and sections", 0), ("Pick from the library", "- then sets, weight and RIR", 0),
      ("Save as a template", "- and assign it to the next client", 0)]], [None, None, None]),
   ("c3", "12:00", "Gym", "Last time's weight - right by the set", "“what did we press last week?” and digging through a notebook",
    [[("Plan and actual side by side,", "a set in one tap", 0), ("“Last time”", "suggests the weight and reps", 1),
      ("Several clients at once", "- switch between them", 0)]], [None]),
   ("c4", "15:00", "On their own", "Your client trains alone - you see it right away", "“send me what you did” and gym photos in Telegram",
    [[("Workout stats:", "count, tonnage and load per muscle - by week, month or all time", 0),
      ("Every exercise:", "personal best, weight and reps chart and “easy / hard” ratings", 0), ("Client “Overview”:", "every set right after the workout", 0), ("Steps and sleep", "from Health", 0)],
     [("Workouts from you", "in their own app", 0), ("Rest timer", "even on a locked screen", 0), ("No internet?", "Still works - sets send themselves later", 0)]], ["You", "Your client"]),
   ("c4b", "16:30", "Chat", "A chat where you see what it's about", "“which workout do you mean?” and scrolling back through messages",
    [[("Voice messages and video notes", "- like in a messenger", 0), ("Comment on a meal or an exercise's technique", "- the card sits right in the message", 0), ("Chat media:", "photos, videos, voice notes and files - all in one place", 0)],
     [("Your client writes", "from their own app - the history never gets lost", 0)]], ["You", "Your client"]),
   ("c5", "18:00", "Food", "Your client snaps the plate - you see the calories", "food photos in chat and “I ate fine”",
    [[("Calorie, macro and water targets", "- you set them for each client", 0), ("The client's day", "against their target", 0), ("Comment on a meal", "right in the chat", 0), ("Nutrition stats", "- average macros for the week", 0)]],
    ["You", "Your client"]),
   ("c6", "19:00", "Progress", "Progress you can see - even when the scale doesn't move", "“same weight again” - and the client thinks of quitting",
    [[("Measurement stats:", "a chart for every measurement and the change since the start and since last time", 0), ("Which measurements and how often", "- you decide, the app reminds the client", 0), ("A forecast", "of when the client reaches the goal", 1)],
     [("Photo, barcode or voice", "- macros count themselves", 0)],
     [("A “how to measure” hint", "before measuring", 0), ("Camera with a silhouette", "- every photo in the same pose", 0),
      ("Before / after", "- side by side on one screen", 0)]], ["Your client", "You"]),
   ("c7", "20:00", "Payments", "Who owes you - visible without a spreadsheet", "a “who owes what” sheet and awkward reminders",
    [[("Income and unpaid sessions", "this month", 0), ("Sessions left", "in each client's package", 0), ("Payment reminders", "- the app sends them itself, to you and the client", 0)],
     [("“My plan”:", "sessions left and when to pay", 0)]], ["You", "Your client"]),
  ],
  strip="Try it on the demo client - it's already waiting in the app.",
  more=("And there's more in StableFit", [("Surveys to PDF and CSV", "- the client's answers in one file", 1),
        ("RIR and tempo", "- in the workout builder", 0), ("Body fat %", "calculated from measurements", 1),
        ("English and Ukrainian", "- for you and your client", 0)]),
  start=("Tomorrow, the same. Just without the notebook.", "Start with the demo client - you'll get it in a minute.",
         (("Download StableFit", "iPhone or Android."), ("Open the demo client", "A short guide shows what's where."),
          ("Add your client", "Send an invite or track them yourself."))),
  prices=("Start free. Plus - when you have more clients.",
          ("Free", "$0", "forever", ("Up to 3 clients", "Free app for your clients", "Track a client yourself, no invite needed", "No card"), "Start free", "To start with your first clients"),
          ("Plus", ("from", "$8.33", "/ mo", "$99.99 a year or $19.99 monthly"),
           "14 days of Plus free",
           ("Unlimited clients", "“Last time” - last session's weight next to every set", "A forecast of when your client hits the goal", "Body fat % from measurements", "Questionnaires as PDF and CSV"),
           "14 days on the yearly plan, 7 on monthly. Cancel anytime in the App Store or Google Play."),
          "The store price in your currency may differ."),
  faq=("Questions", (
       ("Does my client have to install the app?", "No. You can track a client yourself: workouts, food and measurements live in your client card. If they install it, they log everything themselves, for free."),
       ("How much does it cost?", "Up to 3 clients - free forever. More - Plus: from $8.33 a month billed yearly ($99.99) or $19.99 monthly, with a free trial."),
       ("Who can see my clients' data?", "Only you and the client, if they have an account. The data is deleted together with the account."),
       ("What if I don't renew Plus?", "Your clients become read-only while you have more than 3 and no subscription. Without Plus you can't add more than 3 clients."),
       ("Does it work for online and in-person training?", "Yes. In the gym you run the workout with your client; online your client trains alone and you see the result."),
       ("Does it work on iPhone and Android?", "Yes, for you and your client. You can mix: you on iPhone, your client on Android."),
       ("How do I move clients from Telegram and spreadsheets?", "Add a client in a minute: a name and how you work together. No need to move the history - start with the next workout."),
       ("What if something is unclear?", "Email us at support@stable-fit.com - a real person answers."))),
  final="Your next working day - already in StableFit",
  qr=("StableFit QR code in the App Store", "StableFit QR code on Google Play"),
  more_n="{} more",
  qrhint="Point your phone camera - the store opens",
  support=("Need help?", None, None),
 ),
 "pl": dict(
  dir="pl/", html_lang="pl", og="pl_PL", schema="pl-PL", page_url=f"{ORIGIN}/pl/",
  cta="Wypróbuj za darmo", you="Ty widzisz", cl="Klient widzi", startl="Start", clock="Pora dnia", instead="Zamiast:",
  review=("Co mówią trenerzy", "2 000+ trenerów · ★ 5.0 w App Store", "Nie dawałem rady prowadzić więcej niż 20 klientów w Telegramie i arkuszach, ciągle coś gubiłem. Teraz treningi, pomiary, zdjęcia, żywienie - wszystko w StableFit! Bardzo wygodne, polecam", "Roman Korostenskyi", "trener, Warszawa · tłumaczenie z ukraińskiego", "Zdjęcie Romana Korostenskyiego"),
  title="StableFit - aplikacja i CRM dla trenera personalnego",
  desc="Wszyscy klienci w jednej aplikacji, a nie w 30 czatach: treningi, jedzenie, pomiary i płatności. Do 3 klientów za darmo, na zawsze i bez karty.",
  offer="Do 3 klientów - za darmo, na zawsze i bez karty",
  hero=("Aplikacja dla trenerów personalnych", "Wszyscy klienci w jednej aplikacji, a nie w 30&nbsp;czatach",
        "Treningi, jedzenie, pomiary i płatności - wszystko w jednym miejscu.", "Do 3 klientów za darmo, bez karty · klient nie musi mieć aplikacji",
        "Lista klientów w aplikacji dla trenera StableFit"),
  after=("Teraz wszystko w jednym miejscu.", "Zobacz, jak mija twój dzień, gdy wszystko jest w StableFit."),
  junk=("Ira - przysiad 40×8?? nie zapomnieć!", ("Klient", "Płatność", "Ola", "150", "Kuba", "?", "Marek", "dług"),
        "Kasia", ("wysłała zdjęcie obiadu", "a waga dzisiaj?", "zapomniałam się zważyć"), "Przypomnieć o płatności<br>(niezręcznie)"),
  ch=[
   ("c1", "09:30", "Rano", "Poranek zaczyna się od podsumowania, nie od 30 czatów", "przewijanie czatów, żeby sprawdzić, kto co jadł i kto zniknął",
    [[("O 9:30 - podsumowanie:", "kto co wpisał wczoraj", 0)],
     [("Dzwonek:", "płatności, pomiary, ankiety i kto zniknął", 0), ("„Teraz trenują”:", "kto z klientów jest teraz na siłowni", 0),
      ("Ważni klienci", "na górze, reszta w folderach", 1)]], [None, None]),
   ("c1b", "10:00", "Nowy klient", "Nowy klient w minutę", "notatki, ankieta wysłana na Telegramie i czekanie",
    [[("Ty:", "imię i format jak u poprzedniego klienta - zaproszenie gotowe", 0), ("Klient:", "otwiera link - kod wpisuje się sam", 0),
      ("Własna ankieta:", "potrzebujesz więcej informacji - stwórz ankietę, klient wypełni ją w aplikacji", 0), ("Dla klienta - za darmo.", "Nie chce aplikacji? Prowadź go sam", 0)]], [None]),
   ("c2", "10:30", "Plan", "Plan treningowy w kilka minut", "wieczór w notatkach - osobno dla każdego klienta",
    [[("Baza ćwiczeń StableFit", "z wideo - szukaj po nazwie", 0)], [("Własne ćwiczenie", "z twoim wideo - zostaje w „Moich”", 0)],
     [("Kreator:", "zwykłe ćwiczenia, superserie, tabata i sekcje", 0), ("Ćwiczenie z bazy", "- od razu serie, ciężar i RIR", 0),
      ("Zapisz jako szablon", "- i przypisz kolejnemu klientowi", 0)]], [None, None, None]),
   ("c3", "12:00", "Siłownia", "Ciężar z ostatniego razu - przy serii", "„ile wyciskaliśmy w zeszłym tygodniu?” i szukanie w notesie",
    [[("Plan i wykonanie obok siebie,", "seria jednym dotknięciem", 0), ("„Ostatnio”", "podpowiada ciężar i powtórzenia", 1),
      ("Kilku klientów naraz", "- przełączasz się między nimi", 0)]], [None]),
   ("c4", "15:00", "Klient sam", "Klient trenuje sam - ty widzisz to od razu", "„wyślij, co zrobiłeś” i zdjęcia z siłowni na Telegramie",
    [[("Statystyki treningów:", "liczba, tonaż i obciążenie mięśni - za tydzień, miesiąc lub cały okres", 0),
      ("Każde ćwiczenie:", "rekord, wykres ciężaru i powtórzeń oraz oceny „łatwo / ciężko”", 0), ("„Przegląd” klienta:", "każda seria zaraz po treningu", 0), ("Kroki i sen", "z Health", 0)],
     [("Treningi od ciebie", "w jego aplikacji", 0), ("Timer odpoczynku", "nawet na zablokowanym ekranie", 0), ("Bez internetu", "też działa - serie wyślą się same", 0)]], ["Ty", "Klient"]),
   ("c4b", "16:30", "Czat", "Czat, w którym widać, o co chodzi", "„o który trening ci chodzi?” i szukanie w wiadomościach",
    [[("Głosówki i wiadomości wideo", "- jak w komunikatorze", 0), ("Komentarz do posiłku lub techniki ćwiczenia", "- karta prosto w wiadomości", 0), ("Media czatu:", "zdjęcia, wideo, głosówki i pliki - w jednym miejscu", 0)],
     [("Klient pisze", "ze swojej aplikacji - historia się nie gubi", 0)]], ["Ty", "Klient"]),
   ("c5", "18:00", "Jedzenie", "Klient robi zdjęcie talerza - ty widzisz kalorie", "zdjęcia jedzenia na czacie i „jadłem normalnie”",
    [[("Normę kalorii, makro i wody", "ustalasz sam - dla każdego klienta", 0), ("Dzień klienta", "na tle jego normy", 0), ("Komentarz do posiłku", "prosto w czacie", 0), ("Statystyki żywienia", "- średnie makro z tygodnia", 0)]],
    ["Ty", "Klient"]),
   ("c6", "19:00", "Postęp", "Postęp widać - nawet gdy waga stoi", "„waga ta sama” - i klient myśli o rezygnacji",
    [[("Statystyki pomiarów:", "wykres każdego pomiaru i zmiana od startu i od ostatniego razu", 0), ("Jakie pomiary i jak często", "- decydujesz ty, aplikacja sama przypomni klientowi", 0), ("Prognoza,", "kiedy klient dojdzie do celu", 1)],
     [("Zdjęcie, kod kreskowy lub głos", "- makro liczy się samo", 0)],
     [("Podpowiedź „jak mierzyć”", "przed pomiarem", 0), ("Aparat z sylwetką", "- zdjęcia zawsze w tej samej pozie", 0),
      ("Przed / po", "- obok siebie na jednym ekranie", 0)]], ["Klient", "Ty"]),
   ("c7", "20:00", "Płatności", "Kto ma zapłacić - widać bez arkusza", "arkusz „kto ile wisi” i niezręczne przypomnienia",
    [[("Przychód i długi", "za miesiąc", 0), ("Ile treningów zostało", "w pakiecie każdego klienta", 0), ("Przypomnienia o płatności", "aplikacja wysyła sama - tobie i klientowi", 0)],
     [("„Mój pakiet”:", "ile treningów zostało i kiedy zapłacić", 0)]], ["Ty", "Klient"]),
  ],
  strip="Wypróbuj na kliencie demo - już czeka w aplikacji.",
  more=("A w StableFit jest jeszcze", [("Ankiety do PDF i CSV", "- odpowiedzi klienta w jednym pliku", 1),
        ("RIR i tempo", "- w kreatorze treningów", 0), ("Procent tkanki tłuszczowej", "liczony z pomiarów", 1),
        ("Angielski i ukraiński", "- dla ciebie i klienta", 0)]),
  start=("Jutro tak samo. Tylko bez notesu.", "Zacznij od klienta demo - w minutę zrozumiesz, jak to działa.",
         (("Pobierz StableFit", "iPhone lub Android."), ("Otwórz klienta demo", "Krótki przewodnik pokaże, co gdzie jest."),
          ("Dodaj swojego klienta", "Wyślij zaproszenie albo prowadź go sam."))),
  prices=("Zacznij za darmo. Plus - gdy klientów będzie więcej.",
          ("Za darmo", "$0", "na zawsze", ("Do 3 klientów", "Dla klienta aplikacja za darmo", "Możesz prowadzić klienta sam", "Bez karty"), "Zacznij za darmo", "Na start, dla pierwszych klientów"),
          ("Plus", ("od", "$8,33", "/ mies.", "$99,99 rocznie lub $19,99 miesięcznie"),
           "14 dni Plus za darmo",
           ("Klienci bez limitu", "„Ostatnio” - ciężar z poprzedniego treningu przy każdej serii", "Prognoza, kiedy klient osiągnie cel", "Procent tkanki tłuszczowej z pomiarów", "Ankiety w PDF i CSV"),
           "14 dni przy płatności rocznej, 7 - miesięcznej. Anuluj w dowolnej chwili w App Store lub Google Play."),
          "Cena w sklepie w twojej walucie może się różnić."),
  faq=("Pytania", (
       ("Czy klient musi instalować aplikację?", "Nie. Możesz prowadzić klienta sam: treningi, jedzenie i pomiary są w twojej karcie klienta. Jeśli zainstaluje - wpisuje wszystko sam, za darmo."),
       ("Ile to kosztuje?", "Do 3 klientów - za darmo na zawsze. Więcej - Plus: od $8,33 miesięcznie przy płatności rocznej ($99,99) lub $19,99 co miesiąc, z okresem próbnym."),
       ("Kto widzi dane moich klientów?", "Tylko ty i klient, jeśli ma konto. Dane są usuwane razem z kontem."),
       ("Co się stanie, jeśli nie przedłużę Plus?", "Klienci są dostępni tylko do odczytu, dopóki jest ich więcej niż 3, a ty nie masz subskrypcji. Bez Plus nie dodasz więcej niż 3 klientów."),
       ("Czy działa online i na siłowni?", "Tak. Na siłowni prowadzisz trening z klientem, online klient trenuje sam, a ty widzisz wynik."),
       ("Czy działa na iPhonie i Androidzie?", "Tak, u ciebie i u klienta. Można mieszać: ty na iPhonie, klient na Androidzie."),
       ("Jak przenieść klientów z Telegrama i arkuszy?", "Dodaj klienta w minutę: imię i forma współpracy. Historii nie trzeba przenosić - zacznij od następnego treningu."),
       ("Co jeśli coś jest niejasne?", "Napisz na support@stable-fit.com - odpowiada prawdziwy człowiek."))),
  final="Twój następny dzień pracy - już w StableFit",
  qr=("Kod QR StableFit w App Store", "Kod QR StableFit w Google Play"),
  more_n="Jeszcze {}",
  qrhint="Skieruj aparat telefonu - otworzy się sklep",
  support=("Potrzebujesz pomocy?", None, None),
 ),
}

# The client list opens the page on phones (design review 12.12: the first phone screen must show the app)
# Footer and QR cards as on the live site (owner 12.12), without the client-page link
# /ru/ (owner 13.12, SEO): one commercial page in Russian, indexed, no language switcher, no menu links.
# Text: docs/marketing/seo/ru/landing.ru.md. Lighter than the story pages: no "day" story. Review left in Ukrainian (option A).
T["ru"] = dict(
  ru=True, dir="ru/", html_lang="ru", og="ru_UA", schema="ru-UA", page_url=f"{ORIGIN}/ru/",
  cta="Попробовать бесплатно", you="Ты видишь", cl="Клиент видит", startl="Старт", clock="Время дня", instead="Вместо:",
  review=("Что говорят тренеры", "2 000+ тренеров · ★ 5.0 в App Store", T["ua"]["review"][2], "Роман Коростенский", "тренер, Варшава · отзыв на украинском", "Фото Романа Коростенского"),
  title="Программа и CRM для персонального тренера - StableFit",
  desc="Приложение для тренера: все клиенты в одном месте, а не в 30 чатах. Тренировки, питание, замеры и оплаты. До 3 клиентов - бесплатно, навсегда и без карты.",
  offer="До 3 клиентов - бесплатно, навсегда и без карты",
  hero=("Первое украинское приложение для тренеров и клиентов", "Все клиенты&nbsp;- в одном приложении, а не в 30&nbsp;чатах",
        "Тренировки, питание, замеры и оплаты - там, где ты всё видишь.", "До 3 клиентов - бесплатно, без карты · клиенту приложение не обязательно",
        "Приложение для персонального тренера StableFit: список клиентов"),
  after=("Теперь всё - в одном месте.", "Посмотри, как проходит твой день, когда всё в StableFit."),
  junk=("Ира - присед 40×8?? не забыть!", ("Клиент", "Оплата", "Лена", "1500", "Андрей", "?", "Макс", "долг"),
        "Дарина", ("скинула фото обеда", "а вес сегодня?", "забыла взвеситься"), "Напомнить про оплату<br>(неудобно)"),
  ch=[
   ("c1", "09:30", "Утро", "Утро - с итогов, а не с чатов", "листать чаты, чтобы понять, кто что ел и кто пропал",
    [[("В 9:30 - итоги:", "кто что внёс за вчера", 0)],
     [("Колокольчик:", "оплаты, замеры, анкеты и кто пропал", 0), ("«Сейчас тренируются»:", "кто из клиентов в зале прямо сейчас", 0),
      ("Важные клиенты", "наверху, остальные - по папкам", 1)]], [None, None]),
   ("c1b", "10:00", "Новый клиент", "Новый клиент - за минуту", "записать в заметки, скинуть анкету в Telegram и ждать",
    [[("Ты:", "имя и формат как у прошлого клиента - приглашение готово", 0), ("Клиент:", "открывает ссылку - код подставляется сам", 0),
      ("Своя анкета:", "нужна дополнительная информация - создай опрос, клиент заполнит в приложении", 0), ("Клиенту - бесплатно.", "Не хочет ставить - веди его сам", 0)]], [None]),
   ("c2", "10:30", "Программа", "Программа - за несколько минут", "вечер в заметках - отдельно для каждого клиента",
    [[("База упражнений StableFit", "с видео - найди по названию", 0)], [("Своё упражнение", "с собственным видео - останется в «Моих»", 0)],
     [("Конструктор:", "обычные упражнения, суперсеты, табата и секции", 0), ("Упражнение из базы", "- сразу подходы, вес и RIR", 0),
      ("Шаблон", "- и назначь его следующему клиенту", 0)]], [None, None, None]),
   ("c3", "12:00", "Зал", "Вес с прошлого раза - возле подхода", "«сколько мы жали на прошлой неделе?» и поиск в блокноте",
    [[("План и факт рядом,", "подход - одним тапом", 0), ("«Прошлый раз»", "подсказывает вес и повторы", 1),
      ("Несколько клиентов одновременно", "- переключаешься между ними", 0)]], [None]),
   ("c4", "15:00", "Клиент сам", "Клиент тренируется сам - ты видишь сразу", "«скинь, что сделал» и фото из зала в Telegram",
    [[("Статистика тренировок:", "количество, тоннаж и нагрузка на мышцы - за неделю, месяц или всё время", 0),
      ("Каждое упражнение:", "рекорд, график веса и повторов и оценки «легко / тяжело»", 0), ("«Обзор» клиента:", "каждый подход сразу после тренировки", 0), ("Шаги и сон", "из Health", 0)],
     [("Тренировка от тебя", "в его приложении", 0), ("Таймер отдыха", "даже на заблокированном экране", 0),
      ("Без интернета", "тоже работает - подходы отправятся сами", 0)]], ["Ты", "Клиент"]),
   ("c4b", "16:30", "Чат", "Чат, где видно, о чём речь", "«это ты про какую тренировку?» и поиск в переписке",
    [[("Голосовые и видеокружочки", "- как в мессенджере", 0), ("Комментарий к блюду или технике упражнения", "- карточка прямо в сообщении", 0), ("Медиа чата:", "фото, видео, голосовые и файлы - в одном месте", 0)],
     [("Клиент пишет", "из своего приложения - история не теряется", 0)]], ["Ты", "Клиент"]),
   ("c5", "18:00", "Еда", "Клиент фотографирует тарелку - ты видишь калории", "фото блюд в чате и «я ел нормально»",
    [[("Норму КБЖУ и воды", "задаёшь сам - для каждого клиента", 0), ("День клиента", "против его нормы", 0), ("Комментарий к блюду", "прямо в чате", 0),
      ("Статистика питания", "- средние КБЖУ за неделю", 0)],
     [("Фото, штрихкод или голос", "- КБЖУ считаются сами", 0)]], ["Ты", "Клиент"]),
   ("c6", "19:00", "Прогресс", "Прогресс видно, даже когда вес стоит", "«вес тот же» - и клиент думает бросить",
    [[("Статистика замеров:", "график каждого замера и разница от старта и с прошлого раза", 0), ("Какие замеры и как часто", "- решаешь ты, приложение само напомнит клиенту", 0), ("Прогноз,", "когда клиент дойдёт до цели", 1)],
     [("Подсказка «как мерить»", "перед замерами", 0), ("Камера с силуэтом", "- фото каждый раз в одной позе", 0),
      ("До / после", "- рядом на одном экране", 0)]], ["Ты", "Клиент"]),
   ("c7", "20:00", "Оплаты", "Кто должен заплатить - видно без таблицы", "таблица «кто кому должен» и неудобные напоминания",
    [[("Доход и долги", "за месяц", 0), ("Остаток тренировок", "в пакете каждого клиента", 0), ("Напоминание об оплате", "приложение отправляет само - тебе и клиенту", 0)],
     [("«Мой тариф»:", "сколько тренировок осталось и когда платить", 0)]], ["Ты", "Клиент"]),
  ],
  strip="Попробуй на демо-клиенте - он уже ждёт в приложении.",
  more=("И ещё в StableFit", [("Анкеты в PDF и CSV", "- ответы клиента одним файлом", 1), ("RIR и темп", "- в конструкторе тренировок", 0),
        ("Процент жира", "считается из замеров", 1), ("Украинский и английский", "- для тебя и для клиента", 0)]),
  crm=("Чем это отличается от обычной CRM", "Обычная CRM для тренера - это база клиентов, записи и оплаты. В StableFit это тоже есть, но главное другое: программа тренировок, питание и прогресс клиента живут в той же карточке, а клиент видит своё в своём приложении. Рабочее место соло-тренера - в зале и онлайн."),
  start=("Завтра так же. Только без блокнота.", "Начни с демо-клиента - за минуту поймёшь, как всё работает.",
         (("Скачай StableFit", "iPhone или Android."), ("Открой демо-клиента", "Гайд покажет, что где."),
          ("Добавь своего клиента", "Отправь приглашение или веди сам."))),
  prices=("Начни бесплатно. Plus - когда клиентов станет больше.",
          ("Бесплатно", "$0", "навсегда", ("До 3 клиентов", "Клиенту приложение - бесплатно", "Клиента можно вести самому", "Без карты"), "Начать бесплатно", "Для старта и первых клиентов"),
          ("Plus", ("от", "$8,33", "/ мес", "$99,99 за год или $19,99 в месяц"),
           "14 дней Plus бесплатно",
           ("Клиенты без лимита", "«Прошлый раз» - вес с прошлой тренировки возле каждого подхода", "Прогноз, когда клиент дойдёт до цели", "Процент жира из замеров", "Анкеты в PDF и CSV"),
           "14 дней при оплате за год, 7 - помесячно. Отмени в любой момент в App Store или Google Play."),
          "Цена в сторе в твоей валюте может отличаться. Интерфейс приложения и поддержка - на украинском и английском."),
  faq=("Вопросы", (
       ("Сколько стоит программа для тренера StableFit?", "До 3 клиентов - бесплатно навсегда. Больше - Plus: от $8,33 в месяц при оплате за год ($99,99) или $19,99 ежемесячно, с пробным периодом до 14 дней."),
       ("Клиенту обязательно ставить приложение?", "Нет. Можешь вести клиента сам: тренировки, питание и замеры - в твоей карточке. Если поставит - будет вносить всё сам, бесплатно."),
       ("Можно ли вести оплаты и абонементы?", "Да. Видно доход и долги за месяц и сколько тренировок осталось в пакете у каждого клиента. Напоминание об оплате приложение отправляет само."),
       ("Кто видит данные моих клиентов?", "Только ты и сам клиент, если у него есть аккаунт. Данные удаляются вместе с аккаунтом."),
       ("Что будет, если не продлю Plus?", "Клиенты становятся доступны только для просмотра, пока их больше 3 и нет подписки. Добавить больше 3 клиентов без Plus нельзя."),
       ("Подходит для онлайна и для зала?", "Да. В зале ведёшь тренировку с клиентом, онлайн - клиент тренируется сам, а ты видишь результат. Работает на iPhone и Android, у тебя и у клиента."),
       ("Как перенести клиентов из Telegram и таблиц?", "Добавь клиента за минуту: имя и формат работы. Историю переносить не обязательно - начни со следующей тренировки."),
       ("Есть ли приложение на русском?", "Интерфейс - на украинском и английском, для тебя и для клиента. Поддержка тоже отвечает на украинском и английском: чат тренеров в Telegram или support@stable-fit.com."))),
  support=("Поддержка на украинском и английском", "Чат тренеров в Telegram", "Советы для тренеров - в нашем Telegram-канале"),
  final="Твой следующий рабочий день - уже в StableFit",
  qr=("QR-код StableFit в App Store", "QR-код StableFit в Google Play"),
  more_n="Ещё {}",
  qrhint="Наведи камеру телефона - откроется стор",
)

FOOT = {
    "ua": dict(desc="Платформа, що обʼєднує фітнес-тренерів та їхніх клієнтів для досягнення видатних результатів.",
               platform="Платформа", coaches="Для тренерів", support="Підтримка", blog="Блог", contacts="Контакти",
               company="Деталі компанії", privacy="Політика конфіденційності", terms="Умови використання", scan="скануй, щоб завантажити"),
    "en": dict(desc="A platform that unites fitness trainers and their clients to achieve outstanding results.",
               platform="Platform", coaches="For trainers", support="Support", blog="Blog", contacts="Contacts",
               company="Company details", privacy="Privacy Policy", terms="Terms of Use", scan="scan to download"),
    "pl": dict(desc="Platforma, która łączy trenerów fitness i ich klientów, aby osiągać wyjątkowe wyniki.",
               platform="Platforma", coaches="Dla trenerów", support="Wsparcie", blog="Blog", contacts="Kontakt",
               company="Dane firmy", privacy="Polityka prywatności", terms="Warunki korzystania", scan="zeskanuj, aby pobrać"),
    "ru": dict(desc="Платформа, которая объединяет фитнес-тренеров и их клиентов для выдающихся результатов.",
               platform="Платформа", coaches="Для тренеров", support="Поддержка", blog="Блог", contacts="Контакты",
               company="Данные компании", privacy="Политика конфиденциальности", terms="Условия использования", scan="сканируй, чтобы скачать"),
}
CONTACTS = (("mail", "mailto:support@stable-fit.com", "support@stable-fit.com"), ("tg", "https://t.me/stable_fit", "Telegram"),
            ("instagram", "https://www.instagram.com/stablefit.app/", "Instagram"),
            ("threads", "https://www.threads.com/@stablefit.app", "Threads"),
            ("linkedin", "https://www.linkedin.com/company/stablefit", "LinkedIn"))  # owner 13.12: short names, full URLs broke mid-word


VS_IN_PRICING = {  # SEO 13.12: the pricing article links to the comparison hub
    "ua": 'Ціни інших додатків поруч: <a href="/vs/">StableFit, Trainerize, TrueCoach і Everfit - порівняння</a>.',
    "en": 'Other apps\' prices side by side: <a href="/en/vs/">StableFit, Trainerize, TrueCoach and Everfit compared</a>.',
    "pl": 'Ceny innych aplikacji obok siebie: <a href="/pl/vs/">StableFit, Trainerize, TrueCoach i Everfit - porównanie</a>.'}
VS_IN_ARTICLE = {  # owner 13.12: articles about choosing an app link to the comparisons
    "ua": 'Конкретні додатки поруч: <a href="/vs/">StableFit, Trainerize, TrueCoach і Everfit - порівняння</a>.',
    "en": 'Specific apps side by side: <a href="/en/vs/">StableFit, Trainerize, TrueCoach and Everfit compared</a>.',
    "pl": 'Konkretne aplikacje obok siebie: <a href="/pl/vs/">StableFit, Trainerize, TrueCoach i Everfit - porównanie</a>.'}
VS_LINKED = {"blog/personal-trainer-app-pricing/", "blog/app-for-personal-trainers/", "blog/crm-for-personal-trainers/"}
USEFUL = {  # SEO audit 13.12 (M1) + owner 13.12: short one-line labels; paths from the language root
    "ua": ("Корисне", (("blog/crm-for-personal-trainers/", "CRM для тренера"), ("blog/app-for-personal-trainers/", "Що має бути в додатку"),
                       ("blog/how-trainers-track-client-progress/", "Прогрес клієнтів"), ("pricing/", "Ціни"), ("vs/", "Порівняння"))),
    "en": ("Useful", (("blog/crm-for-personal-trainers/", "CRM for trainers"), ("blog/app-for-personal-trainers/", "What an app needs"),
                      ("blog/how-trainers-track-client-progress/", "Client progress"), ("pricing/", "Pricing"), ("vs/", "Comparisons"))),
    "pl": ("Przydatne", (("blog/crm-for-personal-trainers/", "CRM dla trenera"), ("blog/app-for-personal-trainers/", "Co ma mieć aplikacja"),
                         ("blog/how-trainers-track-client-progress/", "Postępy klientów"), ("pricing/", "Cennik"), ("vs/", "Porównania"))),
    "ru": ("Полезное", (("blog/crm-for-personal-trainers/", "CRM для тренера"), ("blog/app-for-personal-trainers/", "Что нужно в приложении"),
                        ("blog/how-trainers-track-client-progress/", "Прогресс клиентов"), ("pricing/", "Цены"), ("vs/", "Сравнение"))),
}


def site_footer(lang, up, d, switch, cls=""):
    """The site footer; also stamped on the secondary pages by restyle_pages (up="/")."""
    F = FOOT[lang]; home = (up + d) or "./"
    return (f'<footer{cls}><div class="wrap foot"><div class="foot-brand"><a class="logo" href="{home}">' + LOGO.format(up=up) + f' loading="lazy"></a>'
            f'<p class="mute">{e(F["desc"])}</p><div class="lang">{switch}</div>'
            f'<a href="https://censuus.com/a/stablefit-pro-00c5?utm_source=badge&amp;utm_medium=badge" rel="noopener"><img src="https://censuus.com/badge/stablefit-pro-00c5.svg?theme=dark&amp;accent=violet&amp;radius=20" alt="StableFit PRO ranked on Censuus" width="200" height="60" loading="lazy"></a></div>'
            f'<div class="foot-col"><p class="foot-h">{e(F["platform"])}</p><a href="{home}">{e(F["coaches"])}</a><a href="{up}{d}support/">{e(F["support"])}</a><a href="{up}{d}blog/">{e(F["blog"])}</a></div>'
            f'<div class="foot-col"><p class="foot-h">{e(USEFUL[lang][0])}</p>' + "".join(f'<a href="{up}{d}{path}">{e(x)}</a>' for path, x in USEFUL[lang][1]) + '</div>'
            f'<div class="foot-col"><p class="foot-h">{e(F["contacts"])}</p>' + "".join(f'<a href="{h}"><img src="{up}assets/icons/{k}-icon.svg" alt="" width="18" height="18" loading="lazy">{x}</a>' for k, h, x in CONTACTS[:1])
            + '<div class="foot-soc">' + "".join(f'<a href="{h}" target=_blank rel=noopener aria-label="{x}"><img src="{up}assets/icons/{k}-icon.svg" alt="" width="18" height="18" loading="lazy">{x}</a>' for k, h, x in CONTACTS[1:]) + '</div></div>'
            f'<div class="foot-under"><span class="foot-legal"><span class="nw">© 2026 SavvaDev - Ihor Savva</span> · <span class="nw">ul. Bobrowiecka 10/67,</span> <span class="nw">00-728 Warszawa, Poland</span> · <span class="nw">NIP 5214103415</span> · <span class="nw">REGON 540758121</span></span><span><a href="{up}{d}privacy-policy/">{e(F["privacy"])}</a><a href="{up}{d}terms-and-conditions/">{e(F["terms"])}</a></span></div></div></footer>')


FB_DOMAIN_VERIFICATION = ""  # Meta Business > Brand safety > Domains > meta-tag content; owner gives it. Empty = no tag.


# Owner 13.12 (Xiaomi, Android 13): Chrome "Desktop site" switched on for all sites reports a 980px viewport and the
# phone gets the desktop layout. A touch screen narrower than 900 with a 900+ viewport is that case: ask for the real width.
VPFIX = ('<script data-vpfix>(function(){var s=screen.width;if(navigator.maxTouchPoints>0&&s<900&&innerWidth>=900){'
         'var m=document.querySelector("meta[name=viewport]");if(m)m.setAttribute("content","width="+s+",initial-scale=1,viewport-fit=cover")}})()</script>')


SITE_SKIP = {"index.html", "en/index.html", "pl/index.html", "ru/index.html"}  # the story pages build their own frame


CLUSTERS = (  # SEO audit 13.12 (M1): "read next" stays inside the article's topic cluster (same lists as llms.txt)
    ("crm-for-personal-trainers", "excel-and-telegram-are-not-a-crm-for-coaches", "app-for-personal-trainers",
     "workout-program-on-the-clients-phone", "how-trainers-track-client-progress", "online-personal-training-without-excel",
     "client-app-for-personal-training", "move-clients-from-excel-in-a-week", "nutrition-tracking-for-personal-trainer-clients",
     "personal-trainer-app-pricing"),
    ("skills-clients-pay-more-in-2026", "just-training-is-not-enough", "five-sales-techniques-for-coaches", "why-coaches-burn-out",
     "five-autumn-content-topics-for-coaches", "why-clients-quit-training-even-with-results", "secret-principle-of-finding-clients",
     "is-coaching-not-for-you", "why-potential-clients-dont-stay", "should-a-coach-grow-social-media",
     "free-consultations-and-workouts-ok-or-not", "why-a-coach-needs-a-system", "where-to-find-time-to-attract-new-clients",
     "official-launch", "stablefit-on-censuus"),
)
RELATED = {
    "ua": ("Читайте також", "StableFit - {}: клієнти, тренування, харчування, заміри й оплати в одному місці. До 3 клієнтів - безкоштовно.", "додаток для персонального тренера"),
    "en": ("Read next", "StableFit is a {}: clients, workouts, food, measurements and payments in one place. Up to 3 clients free.", "personal trainer app"),
    "pl": ("Czytaj także", "StableFit to {}: klienci, treningi, jedzenie, pomiary i płatności w jednym miejscu. Do 3 klientów za darmo.", "aplikacja dla trenera personalnego"),
}


def related_block(lang, d, slug):
    """3 articles from the same cluster (the ones after this one, wrapping) + a keyword link to the home page."""
    cl = next((c for c in CLUSTERS if slug in c), None)
    if not cl:
        return ""
    i, items = cl.index(slug), []
    for other in cl[i + 1:] + cl[:i]:
        f = ROOT / d / "blog" / other / "index.html"
        if not f.exists():
            continue
        m = re.search(r"<title[^>]*>\s*(.*?)\s*</title>", f.read_text(), re.S)
        if not m or "Redirect" in m.group(1):
            continue
        items.append(f'<li><a href="/{d}blog/{other}/">{m.group(1).rsplit(" - StableFit", 1)[0]}</a></li>')
        if len(items) == 3:
            break
    h2, line, kw = RELATED[lang]
    link = '<a href="/' + d + '">' + kw + "</a>"
    return f'<aside class="related" data-related><h2>{h2}</h2><ul>{"".join(items)}</ul><p>{line.format(link)}</p></aside>'


OGL = {"ua": "uk", "en": "en", "pl": "pl", "ru": "uk"}  # og images per language (SEO 13.12, docs/marketing/seo/og)
OG_BLOG_ALT = {"ua": "Блог StableFit", "en": "StableFit blog", "pl": "Blog StableFit"}


def og_blog(h, lang):
    """Blog index: its own og image per language (the hand-written UA source and the generated EN/PL)."""
    img = f"{ORIGIN}/assets/images/og/blog.{OGL[lang]}.jpg"
    h = re.sub(r'(<meta (?:property="og:image"|name="twitter:image") content=")[^"]*(")', lambda m: m.group(1) + img + m.group(2), h)
    h = h.replace('<meta property="og:image:type" content="image/png">', '<meta property="og:image:type" content="image/jpeg">')
    h = re.sub(r'\s*<meta property="og:image:alt" content="[^"]*">', "", h)
    return h.replace('<meta property="og:image:type" content="image/jpeg">',
                     f'<meta property="og:image:type" content="image/jpeg">\n  <meta property="og:image:alt" content="{OG_BLOG_ALT[lang]}">', 1)


def restyle_pages():
    """owner 13.12: every other page (support, legal, blog, for-clients, get, 404; UA sources and the EN/PL that
    build-en-pages.py makes from them) gets the main page's header and footer, glow and snow. Idempotent:
    run after build-en-pages.py, it rewrites the frame again in each page's own language."""
    hdr = re.compile(r'<header>\s*<div class="header-wrp">.*?</header>|<header class="top" data-site>.*?</header>', re.S)
    ftr = re.compile(r'<footer(?: class="site")?>.*?</footer>', re.S)
    langs = (("ua", "UA", "uk", ""), ("en", "EN", "en", "en/"), ("pl", "PL", "pl", "pl/"))
    done = 0
    for f in sorted(ROOT.rglob("*.html")):
        rel = f.relative_to(ROOT).as_posix()
        if rel in SITE_SKIP or rel.split("/")[0] in ("scripts", "assets", "node_modules", "content", "coach"):
            continue
        h = f.read_text()
        if not hdr.search(h):
            continue
        hl = re.search(r'<html[^>]*\blang="([a-z]+)"', h).group(1)
        lang = {"uk": "ua"}.get(hl, hl)
        d = "" if lang == "ua" else lang + "/"
        base = rel[len(d):] if d and rel.startswith(d) else rel
        base = base[:-len("index.html")] if base.endswith("index.html") else ""  # 404.html -> the language home
        def href(dd):
            r = dd + base
            return "/" + (r if (ROOT / r / "index.html").exists() else dd)
        switch = "".join(f'<a href="{href(dd)}" hreflang="{hh}" lang="{hh}"{" aria-current=page" if k == lang else ""}>{n}</a>' for k, n, hh, dd in langs)
        header = (f'<header class="top" data-site><div class="wrap"><a class="logo" href="/{d}">' + LOGO.format(up="/") + '></a>'
                  f'<nav><div class="lang">{switch}</div><a class="btn" href="/{d}#download">{T[lang]["cta"]}</a></nav></div></header>')
        h = hdr.sub(lambda m: header, h, count=1)
        h = ftr.sub(lambda m: site_footer(lang, "/", d, switch, ' class="site"'), h, count=1)
        h = re.sub(r'<html([^>]*?)(?: class="winter")?>', lambda m: f'<html{m.group(1)}{" class=" + chr(34) + "winter" + chr(34) if WINTER else ""}>', h, count=1)
        h = re.sub(r'\s*<link rel="stylesheet" href="/style/site\.css[^"]*">', "", h)
        h = re.sub(r'<script data-vpfix>.*?</script>', "", h)
        h = re.sub(r'(<meta name="viewport"[^>]*>)', lambda m: m.group(1) + VPFIX, h, count=1)
        h = h.replace("</head>", f'  <link rel="stylesheet" href="/style/site.css?v={V}">\n</head>', 1)
        h = re.sub(r'\s*<script src="/script/winter\.js[^"]*" defer></script>', "", h)
        h = re.sub(r'/script/main\.js\?v=[0-9a-z]+', f"/script/main.js?v={V}", h)  # main.js skips the hreflang links now
        h = h.replace("</body>", f'  <script src="/script/winter.js?v={V}" defer></script>\n</body>', 1)
        if base == "blog/":
            h = og_blog(h, lang)
        if base in VS_LINKED:
            h = re.sub(r'\s*<p data-vs>.*?</p>', "", h)
            txt = VS_IN_PRICING[lang] if base == "blog/personal-trainer-app-pricing/" else VS_IN_ARTICLE[lang]
            h = re.sub(r'(\s*)(<a\s+href="/(?:en/|pl/)?#download-app")', lambda m: f'{m.group(1)}<p data-vs>{txt}</p>{m.group(1)}{m.group(2)}', h, count=1)
        m = re.fullmatch(r"blog/([\w-]+)/", base)
        if m:
            h = re.sub(r'\s*<aside class="related" data-related>.*?</aside>', "", h, flags=re.S)
            rb = related_block(lang, d, m.group(1))
            if rb:
                h = h.replace("</article>", f"  {rb}\n      </article>", 1)
        f.write_text(h); done += 1
    return done

HERO_SHOT = {"ru": "v2_clients", "ua": "v2_clients", "en": "en_01_coach_clients_live", "pl": "en_01_coach_clients_live"}


def build(lang, t):
    up = "../" if t["dir"] else ""
    fb_verify = f'<meta name="facebook-domain-verification" content="{e(FB_DOMAIN_VERIFICATION)}">' if FB_DOMAIN_VERIFICATION else ""
    A = f"{up}assets/story/"
    def qr_card(href, icon, store, dev, img, alt, place):
        return (f'<a class="qrc" href="{href}" data-place="{place}" target="_blank" rel="noopener"><span class="qrc-top"><span class="qrc-store">'
                f'<img src="{up}assets/icons/{icon}.svg" alt="" width="16" height="16" loading="lazy">{store}<span class="qrc-arrow" aria-hidden="true"></span></span>'
                f'<span class="qrc-dev">{dev}</span></span><span class="qrc-img"><img src="{A}{img}.jpg" alt="{e(alt)}" width="108" height="108" loading="lazy"></span>'
                f'<span class="qrc-foot">{e(F["scan"])}</span></a>')
    F = FOOT[lang]

    def li(b, r, p):
        return f'<li><b>{e(b.rstrip(":"))}</b> {e(r)}</li>'  # one format: no colon after the lead; owner 13.12: no Plus badges on the page

    def items(lst, cap=None):  # owner 12.12: lighter page - 2 points per step, the rest behind «Ще N»
        if not cap or len(lst) <= cap + 1:  # never a lonely «Ще 1»
            return '<ul class="pts">' + "".join(li(*x) for x in lst) + "</ul>"
        rest = lst[cap:]
        return ('<ul class="pts">' + "".join(li(*x) for x in lst[:cap]) + "</ul>"
                f'<details class="pts-more"><summary>{e(t["more_n"].format(len(rest)))}{DOWN}</summary><ul class="pts">' + "".join(li(*x) for x in rest) + "</ul></details>")

    def store_btn(place, cls="btn"):
        return (f'<a class="{cls} only-ios" href="{IOS}" data-place="{place}" target="_blank" rel="noopener">{t["cta"]}</a>'
                f'<a class="{cls} only-android" href="{AND}" data-place="{place}" target="_blank" rel="noopener">{t["cta"]}</a>'
                f'<a class="{cls} desk-only" href="#download" data-place="{place}_desk">{t["cta"]}</a>')

    def cta(place):  # phones: one store button by OS; desktop: scroll to the QR codes
        return f'<div class="ctas">{store_btn(place)}</div>'

    screens = {cid: (sky, st) for cid, sky, st in SCREENS}

    def chapter(c):
        cid, time, label, title, was, steps, grp = c
        sky, st = screens[cid]
        out = [f'<section id="{cid}" data-chapter aria-labelledby="{cid}-h">']
        for n, ((tt, k, acts, sync, x), lst, g) in enumerate(zip(st, steps, grp)):
            attrs = (f'data-x="{",".join(x)}" ' if x else "") + f'data-t="{tt}"' + (f' data-k="{k}"' if k else "") + \
                f' data-acts="{acts}"' + (f' data-sync="{sync}"' if sync else "") + f' data-sky="{sky}"'
            head = (f'<div class="time"><b>{time}</b> · {e(label)}</div><h2 id="{cid}-h">{e(title).replace(" - ", "&nbsp;- ")}</h2>'
                    f'<p class="was"><span>{t["instead"]}</span> {e(was)}</p>') if n == 0 else ""
            out.append(f'<article class="step" {attrs}>{head}{f"<div class=grp>{e(g)}</div>" if g else ""}{items(lst)}</article>')
        return "\n".join(out + ["</section>"])

    stage = (f'<div class="stage" aria-hidden="true"><div class="phone t"><span class="tag">{t["you"]}</span><div class="scr"></div></div>'
             f'<span class="wire"><i></i></span><div class="phone k"><span class="tag">{t["cl"]}</span><div class="scr"></div></div></div>')

    def story(chs, lead=""):
        return f'<div class="wrap story"><div class="script">{lead}{"".join(chapter(c) for c in chs)}</div>{stage}</div>'

    eb, h1, sub, fine, shot_alt = t["hero"]
    note, sh, who, msgs, paper = t["junk"]
    chaos = f'''<div class="step chaos-step" data-t="clients" data-acts="t"><div class="chaos-in">
<div class="hero-copy"><div class="eyebrow">{e(eb)}</div>
<h1>{h1}</h1>
<p>{e(sub)}</p>
{cta("hero")}
<p class="fine">{"".join(f"<span>{e(x[0].upper() + x[1:])}</span>" for x in fine.split(" · "))}</p></div>
<div class="junks">
<div class="phone hero-phone"><div class="scr"><img class="on" src="{A}{HERO_SHOT[lang]}.webp" alt="{e(shot_alt)}" width="600" height="1304" fetchpriority="high" decoding="async"></div></div>
<div class="junk note" aria-hidden="true" data-dx="-195" data-dy="-210" data-r="-8" style="--r:-8deg;--w:190px">{e(note)}</div>
<div class="junk sheet" aria-hidden="true" data-dx="200" data-dy="-170" data-r="5" style="--r:5deg;--w:190px"><table>{"".join(f"<tr><td>{e(sh[i])}</td><td>{e(sh[i + 1])}</td></tr>" for i in range(0, 8, 2))}</table></div>
<div class="junk tg" aria-hidden="true" data-dx="-200" data-dy="150" data-r="4" style="--r:4deg;--w:210px"><div class="h">{e(who)}</div><div class="m in">{e(msgs[0])}</div><div class="m">{e(msgs[1])}</div><div class="m in">{e(msgs[2])}</div></div>
<div class="junk paper" aria-hidden="true" data-dx="205" data-dy="200" data-r="-5" style="--r:-5deg;--w:200px">{paper}</div>
</div>
<div class="order"><h2>{e(t["after"][0])}</h2><p>{e(t["after"][1])}</p></div>
</div></div>'''

    chs = t["ch"]
    clock = (f'<div class="clock" aria-label="{t["clock"]}"><div class="wrap">'
             + "".join(f'<a href="#{c[0]}"><b>{c[1]}</b>{e(c[2])}</a>' for c in chs)
             + f'<a href="#start"><b>21:00</b>{t["startl"]}</a></div></div>')
    strip = (f'<div class="wrap strip-wrap"><div class="strip"><div><h3>{e(t["strip"])}</h3>'
             f'<p class="mute">{e(t["offer"])}</p></div>{cta("strip")}</div></div>')
    more_h, more = t["more"]
    sh2, sp, cards = t["start"]
    start = (f'<section class="band" id="start"><div class="wrap"><div class="time center"><b>21:00</b></div>'
             f'<h2 class="center">{e(sh2)}</h2><p class="mute center lead">{e(sp)}</p><div class="steps3">'
             + "".join(f'<div class="card"><div class="n">{i}</div><div><h3>{e(a)}</h3><p class="mute">{e(b)}</p></div></div>' for i, (a, b) in enumerate(cards, 1))
             + "</div></div></section>")
    ph, fr, pl, pnote = t["prices"]
    prices = f'''<section class="band" id="prices"><div class="wrap">
<h2 class="center">{e(ph)}</h2>
<div class="prices">
<div class="card"><h3>{e(fr[0])}</h3><div class="price">{fr[1]} <small>{e(fr[2])}</small></div><p class="mute bill">{e(fr[5])}</p><ul class="ticks">{"".join(f"<li>{CHECK}{e(x)}</li>" for x in fr[3])}</ul><div class="ctas price-cta"><a class="btn ghost only-ios" href="{IOS}" data-place="price_free" target="_blank" rel="noopener">{e(fr[4])}</a><a class="btn ghost only-android" href="{AND}" data-place="price_free" target="_blank" rel="noopener">{e(fr[4])}</a><a class="btn ghost desk-only" href="#download" data-place="price_free_desk">{e(fr[4])}</a></div></div>
<div class="card hi"><h3>{e(pl[0])}</h3><div class="price"><small>{e(pl[1][0])}</small> {pl[1][1]} <small>{e(pl[1][2])}</small></div><p class="mute bill">{e(pl[1][3])}</p><ul class="ticks">{"".join(f"<li>{CHECK}{e(x)}</li>" for x in pl[3])}</ul><p class="mute risk">{e(pl[4])}</p><div class="ctas price-cta"><a class="btn only-ios" href="{IOS}" data-place="price_plus" target="_blank" rel="noopener">{e(pl[2])}</a><a class="btn only-android" href="{AND}" data-place="price_plus" target="_blank" rel="noopener">{e(pl[2])}</a><a class="btn desk-only" href="#download" data-place="price_plus_desk">{e(pl[2])}</a></div></div>
</div>
<p class="mute center note">{e(pnote)}</p>
</div></section>'''
    def links(h):
        h = h.replace("support@stable-fit.com", '<a href="mailto:support@stable-fit.com" data-place="support_email">support@stable-fit.com</a>')
        h = h.replace("чат тренеров в Telegram", '<a href="https://t.me/stable_fit" target="_blank" rel="noopener" data-place="support_tg">чат тренеров в Telegram</a>')
        h = h.replace("нашому Telegram-каналі", '<a href="https://t.me/stable_fit_channel" target="_blank" rel="noopener">нашому Telegram-каналі</a>')
        return h.replace("чаті комʼюніті тренерів у Telegram", '<a href="https://t.me/stable_fit" target="_blank" rel="noopener" data-place="support_tg">чаті комʼюніті тренерів у Telegram</a>').replace("чат комʼюніті тренерів у Telegram", '<a href="https://t.me/stable_fit" target="_blank" rel="noopener" data-place="support_tg">чат комʼюніті тренерів у Telegram</a>')
    def support_block():  # Lucide send / mail / megaphone
        sh, tg, ch = t["support"]
        b = f'<div class="support"><p class="support-h">{e(sh)}</p><div class="support-btns">'
        if tg:
            b += f'<a class="btn ghost" href="https://t.me/stable_fit" target="_blank" rel="noopener" data-place="support_tg">{SEND}{e(tg)}</a>'
        b += f'<a class="btn ghost" href="mailto:support@stable-fit.com" data-place="support_email">{MAIL}support@stable-fit.com</a></div>'
        if ch:
            b += f'<a class="support-ch" href="https://t.me/stable_fit_channel" target="_blank" rel="noopener">{e(ch)}</a>'
        return b + "</div>"
    rv_h, rv_proof, rv_q, rv_n, rv_role, rv_alt = t["review"]
    review = (f'<section class="band reviews" id="reviews"><div class="wrap"><h2 class="center">{e(rv_h)}</h2><p class="proof center">{e(rv_proof)}</p>'
              f'<figure class="quote"><blockquote>{QO[lang][0]}{e(rv_q)}{QO[lang][1]}</blockquote><figcaption><img src="{A}review_roman.jpg" alt="{e(rv_alt)}" width="48" height="48" loading="lazy">'
              f'<span><b>{e(rv_n)}</b><span class="mute">{e(rv_role)} · <a href="https://www.instagram.com/roman_korostenski/" target="_blank" rel="noopener nofollow">@roman_korostenski</a></span></span></figcaption></figure>'
              + support_block() + '</div></section>')
    fq_h, fq = t["faq"]
    faq = (f'<section class="band" id="faq"><div class="wrap"><h2 class="center">{e(fq_h)}</h2><div class="faq">'
           + "".join(f'<details><summary><span class="fq-i">{SVG}{FAQ_ICONS[i]}</svg></span><span class="fq-q">{e(q)}</span><span class="fq-c">{DOWN}</span></summary><p>{links(e(a))}</p></details>' for i, (q, a) in enumerate(fq)) + "</div></div></section>")
    dl = f'''<section class="band dl" id="download"><span id="download-app"></span><div class="wrap">
<h2>{e(t["final"])}</h2>
<p>{e(t["offer"])}.</p>
<div class="mob-only">{store_btn("final")}</div>
<p class="qrhint">{e(t["qrhint"])}</p>
<div class="qr">{qr_card(IOS, "apple_icon", "App Store", "iOS", "qr-ios", t["qr"][0], "qr_ios")}{qr_card(AND, "googlePlay_icon", "Google Play", "Android", "qr-android", t["qr"][1], "qr_android")}</div>
</div></section>'''

    langs = (("ua", "UA", "uk", ""), ("en", "EN", "en", "en/"), ("pl", "PL", "pl", "pl/"))
    switch = "".join(f'<a href="{up}{d or "./"}" hreflang="{hl}" lang="{hl}"{" aria-current=page" if k == lang else ""}>{n}</a>' for k, n, hl, d in langs)
    d = t["dir"]
    footer = site_footer(lang, up, d, switch)
    if t.get("ru"):  # /ru/: no switcher, links go to the UA pages (there are no RU ones)
        footer = site_footer(lang, up, "", "").replace('<div class="lang"></div>', "")

    body = (f'<header class="top"><div class="wrap"><a class="logo" href="{up}{t["dir"] or "./"}">' + LOGO.format(up=up) + f'></a>'
            f'<nav><div class="lang">{switch}</div>{store_btn("header", "btn sm")}</nav></div></header>\n<main>'
            + '<div class="day">' + clock + story(chs[:3], chaos) + strip + story(chs[3:])
            + f'<section class="band more" id="more"><div class="wrap"><h2>{e(more_h)}</h2>{items(more)}</div></section>'
            + start + "</div>" + review + prices + faq + dl + f'</main>{footer}<div class="sticky-cta off">{store_btn("sticky")}</div>')

    if t.get("ru"):  # /ru/: the full story page, no language switcher, plus the "vs a regular CRM" band for search
        crm = f'<section class="band"><div class="wrap narrow"><h2 class="center">{e(t["crm"][0])}</h2><p class="mute center lead">{e(t["crm"][1])}</p></div></section>'
        body = body.replace(f'<div class="lang">{switch}</div>', "", 1).replace('<section class="band" id="start">', crm + '<section class="band" id="start">', 1)
    alt = ("".join(f'<link rel="alternate" hreflang="{hl}" href="{ORIGIN}/{d}">' for _, _, hl, d in langs)
           + f'<link rel="alternate" hreflang="ru-UA" href="{ORIGIN}/ru/"><link rel="alternate" hreflang="x-default" href="{ORIGIN}/">')
    schema = {"@context": "https://schema.org", "@graph": [
        {"@type": "Organization", "@id": f"{ORIGIN}/#organization", "name": "StableFit", "url": f"{ORIGIN}/",
         "logo": {"@type": "ImageObject", "url": f"{ORIGIN}/assets/images/logo.png", "width": 180, "height": 180}, "email": "support@stable-fit.com",
         "sameAs": ["https://t.me/stable_fit", "https://www.instagram.com/stablefit.app/", "https://www.threads.com/@stablefit.app",
                    "https://www.linkedin.com/company/stablefit", "https://apps.apple.com/app/id6755842178", AND]},
        {"@type": "WebPage", "@id": f"{t['page_url']}#webpage", "url": t["page_url"], "name": t["title"], "description": t["desc"], "inLanguage": t["schema"], "isPartOf": {"@id": f"{ORIGIN}/#website"}},
        {"@type": "WebSite", "@id": f"{ORIGIN}/#website", "url": f"{ORIGIN}/", "name": "StableFit", "publisher": {"@id": f"{ORIGIN}/#organization"},
         "inLanguage": ["uk-UA", "en-US", "pl-PL"]},
        {"@type": "SoftwareApplication", "@id": f"{ORIGIN}/#app", "name": "StableFit PRO", "applicationCategory": "BusinessApplication",
         "operatingSystem": "iOS, Android", "publisher": {"@id": f"{ORIGIN}/#organization"},
         "description": t["desc"], "offers": {"@type": "AggregateOffer", "lowPrice": "0", "highPrice": "99.99", "priceCurrency": "USD"}, "downloadUrl": [IOS, AND],
         **({"aggregateRating": RATING} if RATING else {})},
        {"@type": "FAQPage", "@id": f"{t['page_url']}#faq", "inLanguage": t["schema"],
         "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in fq]}]}
    head = f'''<!DOCTYPE html>
<html lang="{t["html_lang"]}" data-assets="{A}"{" class=winter" if WINTER else ""}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">{VPFIX}
<meta name="theme-color" content="#0A0A0A"><meta name="color-scheme" content="dark"><meta name="format-detection" content="telephone=no">{fb_verify}
<title>{e(t["title"])}</title>
<meta name="description" content="{e(t["desc"])}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta property="og:type" content="website"><meta property="og:site_name" content="StableFit"><meta property="og:url" content="{t["page_url"]}">
<meta property="og:title" content="{e(t["title"])}"><meta property="og:description" content="{e(t["desc"])}"><meta property="og:locale" content="{t["og"]}">
<meta property="og:image" content="{ORIGIN}/assets/images/og/home.{OGL[lang]}.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:image:type" content="image/jpeg"><meta property="og:image:alt" content="{e("StableFit: " + re.sub("&nbsp;", " ", t["hero"][1]))}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{ORIGIN}/assets/images/og/home.{OGL[lang]}.jpg">
<link rel="canonical" href="{t["page_url"]}">{alt}
<link rel="icon" href="{up}assets/favicon/favicon.ico" type="image/x-icon"><link rel="apple-touch-icon" sizes="180x180" href="{up}assets/favicon/apple-touch-icon.png">
<meta name="apple-itunes-app" content="app-id=6755842178">
{f'<link rel="preload" href="{up}assets/fonts/onest-cyrillic.woff2" as="font" type="font/woff2" crossorigin>' if lang == "ua" else ""}<link rel="preload" href="{up}assets/fonts/onest-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{A}{HERO_SHOT[lang]}.webp" as="image" fetchpriority="high">
<script>(function(){{var u=navigator.userAgent,c=document.documentElement.classList;c.add(/iPhone|iPad|iPod/.test(u)||(/Macintosh/.test(u)&&navigator.maxTouchPoints>1)?"os-ios":/Android/.test(u)?"os-android":"os-other")}})()</script>
<link rel="stylesheet" href="{up}style/story.css?v={V}">
<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>
</head>
<body>
'''
    tail = f'\n<script src="{up}script/story.js?v={V}" defer></script><script src="{up}script/winter.js?v={V}" defer></script><script src="{up}script/analytics.js?v={V}" defer></script>\n</body>\n</html>\n'
    out = ROOT / t["dir"] / "index.html"
    out.write_text(head + body + tail)
    return out


if __name__ == "__main__":
    RATING = store_rating()
    print("rating", RATING)
    for lang, t in T.items():
        print("ok", build(lang, t).relative_to(ROOT))
    print("restyled", restyle_pages(), "pages")
