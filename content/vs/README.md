# Страницы сравнения `/vs/` (черновики текстов)

Решение владельца 13.12.2026: вариант A, честные страницы сравнения по публичным фактам, без выпадов (`../2026-12-seo-audit.md`, раздел 7, п. 7). Тексты готовы к вёрстке сессией лендинга (`landing_wt_story`). Здесь ничего не сверстано и не задеплоено.

Факты о конкурентах проверены **13.12.2026** только по их официальным страницам и их карточкам в App Store. Перед публикацией и затем раз в квартал - перепроверить цены (у вендоров они меняются часто).

## Приоритет (владелец, 13.12.2026)

Главный рынок - Украина, цель - №1 по трафику в UA. Порядок вёрстки и публикации:
1. UA: `/vs/excel-telegram-crm/` (держит запрос «CRM для тренера», сейчас его забирает статья Bitrix24), `/vs/trainer-apps-ukraine/` (местные конкуренты), хаб `/vs/`, Trainerize / TrueCoach / Everfit.
2. EN.
3. PL.

## Страницы

| Файл | Слаг | Язык | Основной запрос |
|---|---|---|---|
| [index.en.md](index.en.md) | `/en/vs/` | EN | trainerize alternatives, personal trainer app comparison |
| [trainerize.en.md](trainerize.en.md) | `/en/vs/trainerize/` | EN | trainerize alternative |
| [truecoach.en.md](truecoach.en.md) | `/en/vs/truecoach/` | EN | truecoach alternative |
| [everfit.en.md](everfit.en.md) | `/en/vs/everfit/` | EN | everfit alternative |
| [index.pl.md](index.pl.md) | `/pl/vs/` | PL | aplikacja dla trenera personalnego porównanie |
| [trainerize.pl.md](trainerize.pl.md) | `/pl/vs/trainerize/` | PL | alternatywa dla Trainerize |
| [truecoach.pl.md](truecoach.pl.md) | `/pl/vs/truecoach/` | PL | alternatywa dla TrueCoach |
| [everfit.pl.md](everfit.pl.md) | `/pl/vs/everfit/` | PL | alternatywa dla Everfit |
| [fitebo.pl.md](fitebo.pl.md) | `/pl/vs/fitebo/` | PL | alternatywa dla Fitebo |
| [excel-telegram-crm.ua.md](excel-telegram-crm.ua.md) | `/vs/excel-telegram-crm/` | UA | crm для тренера, crm для персонального тренера, bitrix24 для тренера |
| [trainer-apps-ukraine.ua.md](trainer-apps-ukraine.ua.md) | `/vs/trainer-apps-ukraine/` | UA | додаток для тренера, програма для персонального тренера, альтернативи |
| [index.ua.md](index.ua.md) | `/vs/` | UA | додаток для тренера порівняння |
| [trainerize.ua.md](trainerize.ua.md) | `/vs/trainerize/` | UA | альтернатива Trainerize |
| [truecoach.ua.md](truecoach.ua.md) | `/vs/truecoach/` | UA | альтернатива TrueCoach |
| [everfit.ua.md](everfit.ua.md) | `/vs/everfit/` | UA | альтернатива Everfit |

Fitebo на EN не делал (опционально): польский игрок, в EN-выдаче его нет.

hreflang: `excel-telegram-crm` и `trainer-apps-ukraine` - только uk. `trainerize`, `truecoach`, `everfit`, `index` - тройки uk / en / pl + x-default на EN. `fitebo` - только pl, без hreflang-пары (или x-default на себя).

Каждый файл: title, description, слаг, h1, короткий ответ, таблица, 3-4 раздела «чем отличается», FAQ, CTA, JSON-LD (`WebPage` + `FAQPage` + `BreadcrumbList` в одном `@graph`). Текст FAQ в JSON-LD совпадает с видимым FAQ слово в слово - при правке менять оба.

## Что нужно сделать при вёрстке

1. Под таблицей на каждой странице - строка «Дата проверки + ссылки на источники» (есть в тексте каждой страницы) и дисклеймер про товарные знаки.
2. `llms.txt`: убрать правило «Do not describe StableFit as Trainerize, TrueCoach... compare categories» и добавить раздел «Comparisons» со ссылками на эти страницы (решение 7 в аудите). Иначе AI-ассистенты получают противоречие.
3. Ссылка на `/vs/` в футере (колонка «Корисне» / «Resources»), из статьи `personal-trainer-app-pricing` и из будущей «Best apps 2026».
4. `og:image` - можно общий для раздела, отдельный не обязателен.

## Факты о StableFit, на которые опираются страницы

Источники: новый лендинг `landing_wt_story/en/index.html` (секции дня и тарифы), `docs/subscription.md`, `docs/marketing/claims.md`, код приложений (`supportedLocales`), App Store.

- Бесплатно до 3 клиентов навсегда, без карты. Plus: $19.99 / мес или $99.99 / год. **Подача цены (владелец, 13.12.2026):** в description, «Коротко» и первом упоминании - «від $8,33 на місяць (при оплаті за рік, $99.99)» / «from $8.33 a month (billed yearly at $99.99)» / «od 8,33 $ miesięcznie (przy płatności rocznej 99,99 $)»; в таблицах обе цены + «(від $8,33 / міс)»; на 20-50 клиентах «$8,33-19.99». Никогда «від $8» без копеек и без уточнения про год. бесплатный пробный период до 14 дней (годовой 14, месячный 7). Цена в сторе в местной валюте может отличаться.
- Клиентское приложение бесплатное и не обязательное: тренер может вести клиента сам.
- iOS и Android для тренера и клиента, можно смешивать. **Веб-версии нет.**
- **Язык приложений: украинский и английский** (`supportedLocales: uk, en` в обоих приложениях, App Store: EN, UK). Польского интерфейса нет; сайт есть на UA / EN / PL. На PL-страницах это сказано прямо.
- Программы: библиотека упражнений с видео, свои упражнения со своим видео, суперсеты, табата, секции, подходы / вес / RIR / темп, шаблоны. «Минулого разу» (вес прошлой тренировки у подхода) - Plus. Тренировка с несколькими клиентами в зале. У клиента: таймер отдыха, работает без интернета.
- Питание: цели по калориям, БЖУ и воде для каждого клиента; клиент логирует фото, штрихкодом или голосом; комментарий к приёму пищи в чате; средние за неделю.
- Прогресс: заміри и графики, фото, напоминания о замерах, статистика тренировок (тоннаж, нагрузка по мышцам), шаги и сон из Health. Прогноз цели и % жира - Plus.
- Чат: голосовые, видеокружки, медиа, карточка приёма пищи или упражнения в сообщении.
- Оплаты: учёт дохода, неоплаченных занятий, пакетов (сколько осталось), напоминания об оплате тренеру и клиенту. **Приём оплат картой в приложении нет** - это учёт, а не эквайринг.
- Анкеты, экспорт в PDF и CSV - Plus.
- Для кого: один тренер, в зале или онлайн. Не студия, не зал, не white-label.

Не использовал (нет в `claims.md`): «2,000+ trainers», «№1», «найкращий». Отзывы не цитировал.

## Источники по конкурентам (проверено 13.12.2026)

### Trainerize (ABC Trainerize)

| Факт | Источник |
|---|---|
| Free - 1 клиент навсегда; Grow $9 / мес, 2 клиента; Pro от $23 / мес (5 клиентов, до 200); Studio Plus $248 / мес за локацию; цены в USD; годовая оплата -10% | https://www.trainerize.com/pricing/ |
| **Расхождение на их же странице:** в FAQ Grow $10, Pro от $25, в таблице Studio $275. На наших страницах - цифры с карточек тарифов и пометка | https://www.trainerize.com/pricing/ |
| Пробный период 30 дней, без лимита клиентов, без карты; потом возврат на Free (1 клиент) | https://www.trainerize.com/pricing/ |
| Аддоны: Advanced Nutrition $20-45 / мес, Stripe Payments $10 / мес, Video Coaching $10 / мес, Business $25 / мес, брендированное приложение - $169 разово (Pro) | https://www.trainerize.com/pricing/ , https://www.trainerize.com/features/custom-branded-fitness-apps/ |
| Клиентское приложение бесплатно, iOS и Android | https://www.trainerize.com/pricing/ |
| Питание: фото, штрихкод, поиск; планировщик питания; синхронизация с MyFitnessPal, Fitbit, Withings | https://www.trainerize.com/features/nutrition/ |
| Чат 1-1 и группы, голосовые, видеозвонки (аддон); AI Workout Builder | https://www.trainerize.com/features/ |
| Оплаты через Stripe (аддон), разовые и регулярные, пакеты занятий, 40+ стран | https://www.trainerize.com/features/stripe-payments/ |
| Для: независимые тренеры, студии и залы, клубы и франшизы | https://www.trainerize.com/independent-trainers/ , https://www.trainerize.com/personal-training-studios/ , https://www.trainerize.com/enterprise/ |
| Языки карточки в App Store: EN | https://apps.apple.com/us/app/fitness-app-abc-trainerize/id516851502 |
| Языки интерфейса: не указаны публично (help.trainerize.com отдал 403) | - |

### TrueCoach

| Факт | Источник |
|---|---|
| Starter $26.34 / мес до 5 активных клиентов; Standard $57.99 до 20; Pro $136.99 до 50; больше 50 - индивидуально; USD | https://truecoach.co/pricing/ |
| Бесплатного плана нет; пробный период 14 дней без карты; годовая оплата = 1-2 месяца бесплатно; 90 дней возврата на годовом | https://truecoach.co/pricing/ |
| Клиентам бесплатно; iOS, Android и веб | https://truecoach.co/pricing/ |
| Библиотека 3,000+ видео, свои видео или YouTube / Vimeo | https://truecoach.co/ |
| Питание: интеграция с MyFitnessPal; собственного дневника питания на публичных страницах не нашёл | https://truecoach.co/features/personal-trainer-billing-software/ , https://help.truecoach.co/en/collections/2415755-myfitnesspal |
| Прогресс: свои метрики и цели, история упражнений, compliance 7 / 30 / 90 дней, носимые устройства на Standard / Pro | https://truecoach.co/ , https://truecoach.co/pricing/ |
| Чат с фото, видео, GIF | https://truecoach.co/pricing/ |
| Оплаты встроены (Stripe), только США, Великобритания, Канада, Австралия | https://truecoach.co/features/personal-trainer-billing-software/ |
| Брендирование веб-приложения клиента на Standard / Pro | https://truecoach.co/features/custom-branded-fitness-app/ |
| Для: от тренера-одиночки (Starter) до «established fitness businesses», есть командные аккаунты | https://truecoach.co/pricing/ , https://help.truecoach.co/en/collections/1396601-transfers-and-team-accounts |
| Языки карточки в App Store: EN, ES, ZH | https://apps.apple.com/us/app/truecoach/id1439127794 |

### Everfit

| Факт | Источник |
|---|---|
| Starter - бесплатно навсегда до 5 клиентов (чат, конструктор, метрики и фото прогресса, задачи; без планов питания, оплат и брендинга) | https://everfit.io/pricing/ |
| Pro от $19 / мес ($16 при оплате за год), 5 клиентов, до 300 клиентов за $290; Studio от $105 / мес (50 клиентов); Enterprise от 500+ | https://everfit.io/pricing/ |
| На главной упомянут 30-дневный пробный период, на странице цен - 5 клиентов бесплатно. На их сайте не сведено, пишем оба | https://everfit.io/ , https://everfit.io/pricing/ |
| Аддоны: Autoflow от $29, On-Demand от $25, Payments & Packages от $9, Meal Plans & Recipe Books от $39 / мес | https://everfit.io/pricing/ |
| Клиентам бесплатно, iOS и Android; брендинг на Pro / Studio, white label - Enterprise | https://everfit.io/pricing/ , https://everfit.io/branding/ |
| Конструктор: drag-and-drop, суперсеты, AMRAP, %1RM, RPE; 1000+ видео упражнений | https://everfit.io/training/ |
| Питание: дневник и макросы (Pro / Studio), MacroSnap - фото, штрихкод, этикетка; AI-генератор планов питания (аддон) | https://everfit.io/nutrition/ , https://everfit.io/pricing/ |
| Чат: текст и голосовые, отложенные, групповые, рассылки, AI Smart Response | https://everfit.io/communication/ |
| Оплаты: разовые и регулярные, пакеты, напоминания (аддон) | https://everfit.io/payment/ |
| Для: коучи, залы и студии, нутрициологи, спорт-коучи | https://everfit.io/ , https://everfit.io/pricing/ |
| Языки карточки в App Store: клиентское EN, NL, FR, DE, IT, ES; тренерское EN | https://apps.apple.com/us/app/everfit-train-smart/id1438926364 , https://apps.apple.com/us/app/everfit-for-coach/id1485827117 |

### Fitebo

| Факт | Источник |
|---|---|
| Цена по числу клиентов: 5 - 33,99 zł, 15 - 61 zł, 30 - 88 zł, 50 - 133 zł, 75 - 178 zł, 100 - 232 zł, 200 - 331 zł brutto / мес (подписка odnawialna); разово 1 мес - 39 zł за 5 клиентов; 3 и 6 мес - скидка 10% и 20% | https://fitebo.com/pl/#pricelist (суммы в данных цены страницы, `window.config.pricelist`, подпись «brutto / msc») |
| Бесплатного плана нет; 14 дней пробного периода, полный доступ, без карты; в пробный период до 30 карточек клиентов | https://fitebo.com/pl/ , https://fitebo.com/en/tos (п. 8.2) |
| Fitebo Companion - бесплатное приложение для клиентов, App Store и Google Play, свой логотип и цвета | https://fitebo.com/pl/ , https://fitebo.com/en/features/app |
| Планы на нескольких языках без ручного перевода названий упражнений | https://fitebo.com/en/features/plans |
| Замеры и фото в приложении клиента, графики объёма, встроенный чат | https://fitebo.com/en/tos (п. 7.7) , https://fitebo.com/en/features/app |
| Питание: только «свои материалы, например планы питания»; дневник питания и макросы - не указаны публично | https://fitebo.com/en/features/plans |
| Приём оплат от клиентов тренера - не указан публично (оплаты в условиях - только за подписку Fitebo) | https://fitebo.com/en/tos |
| Для: персональные тренеры и физиотерапевты | https://fitebo.com/ |
| Языки карточки в App Store (Fitebo и Fitebo Companion): EN, PL | https://apps.apple.com/us/app/fitebo-companion/id6738732632 , https://apps.apple.com/us/app/fitebo/id6752614482 |

Языки во всех таблицах - это языки, заявленные в карточке App Store (`languageCodesISO2A` из iTunes Lookup API), а не полный список языков интерфейса. На страницах так и подписано.

### Местные конкуренты UA (страница `trainer-apps-ukraine`)

| Сервис | Факты | Источник |
|---|---|---|
| Coachero (UA, Serhii Zhura) | Free до 5 клиентов навсегда; Pro 499 ₴ / мес или 4990 ₴ / год, без лимита, до 10 залов; первый месяц Pro без карты; клиенты записываются по ссылке в браузере, Telegram-бот; UA + EN; iOS, Android, веб; шаблоны планов питания, AI-меню; вес и замеры; Spark AI. Чат тренер-клиент и учёт оплат - не указаны | https://coachero.app/ , https://coachero.app/pricing/ , App Store id6790219041 (EN, UK) |
| PRO Trainer (Andrii Mozolevych) | 119 ₴ / мес, 319 ₴ / 3 мес (разово), 999 ₴ / год; 14 дней без карты; все функции в любом тарифе; UA, RU, EN, PL; карточки клиентов, календарь, оборот, процент зала, долги, абонементы, продажа товаров, CSV. Программы, питание, приложение клиента - не указаны | https://pro-trainer.pro/about (суммы - в данных `PLANS` на странице), App Store id6802380204 |
| CoachPulse (APPSTERRA) | Free до 2 клиентов; Pro до 30; цена только в App Store; 14 дней без карты; клиент по ссылке в браузере, по желанию iPhone-приложение; iPhone, Apple Watch, веб-кабинет, Android нет; питания нет («We don't do meal plans»); чат с голосовыми, кружками, карточками тренировок; учёт пакетов и дохода; для 5-30 клиентов | https://coachpulse.pro/en , https://coachpulse.pro/uk , App Store id6762186159 (EN, PL, RU, ES, UK) |
| Trainary (Petro Shpahin) | Coach Basic бесплатно до 2 клиентов; Pro без лимита, цена в App Store; Studio на 5 / 10 / 25 тренеров; бесплатное приложение клиента; EN, UK, PL, DE, FR, ES, CS; iPhone и iPad; графики, замеры, BIA, Apple Health, фото, PDF; чат; питание и оплаты - не указаны | https://trainary.fit/ , App Store id6756851085 |
| 7Coach (Artem Ostapchuk) | Base бесплатно до 7 клиентов; Premium $7 / мес или $40 / год; клиентское приложение 7OC (запись, чат); сайт EN / RU; расписание, групповые, оплаты, аналитика дохода; программы - только повторяющиеся тренировки; питание не указано | https://7coach.pro/ , App Store id1560869900 (EN, RU) |
| Trenda Coach (TRENDA DEVCO) | 14 дней бесплатно; Pro 1700 ₽ / мес до 7 клиентов, Master 2400 ₽ (8-15), Expert 3500 ₽ (16-30); сайт и поддержка на русском; веб-приложение; конструктор тренировок, Trenda AI, CRM с оплатами, группы и марафоны, клубы и студии | https://trenda.coach/ , App Store id6809767888 (клиентское, RU) |
| Gymenta | Официальный сайт не найден (gymenta.com / .app / .com.ua не резолвятся), в App Store UA нет. В таблицу не включён | - |

### Bitrix24 (страница `excel-telegram-crm`)

| Факт | Источник |
|---|---|
| bitrix24.ua 13.12.2026 не открылся (DNS), цены в гривнях не нашли | - |
| Бесплатный тариф, неограниченно пользователей; платные тарифы за компанию, не за пользователя; онлайн-запись со «Стандартного» | https://www.bitrix24.ru/prices/ |
| CRM, задачи, мессенджер, календарь, документы, конструктор сайтов, мобильное приложение | https://www.bitrix24.ru/ |
| Статья «CRM для тренера» (рус., 18.08.2026): универсальная CRM подойдёт частному тренеру; залам и студиям - специализированные фитнес-CRM; у Bitrix24 нет готовых решений вроде интеграции с турникетами | https://www.bitrix24.ru/journal/crm-dlya-trenera/ |
| Страница решения для фитнес-клубов существует, не читали | https://www.bitrix24.ru/solutions/crm-dlya-fitnes-kluba/ |
