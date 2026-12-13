---
title: "Arkusz trenera Excel i Google Sheets: gotowy układ"
description: "Arkusz trenera w Excelu lub Google Sheets: 4 zakładki, formuły na pozostałe treningi z pakietu i przychód z miesiąca, kolory i polskie nazwy funkcji."
date: 2026-12-13
lang: pl
slug: personal-trainer-client-tracking-template
cover_alt: "Arkusz Google trenera z zakładkami Klienci, Treningi, Płatności i Pomiary, wiersz podopiecznego z 2 pozostałymi treningami podświetlony na żółto"
keyword: "arkusz trenera excel"
---

Arkusz trenera w Excelu albo w Google Sheets to cztery zakładki: Klienci, Treningi, Płatności i Pomiary. Treningi i płatności wpisujesz jako nowe wiersze, a formuły same liczą, ile treningów zostało w pakiecie, ile zarobiłeś w tym miesiącu i którego podopiecznego dawno nie było. Niżej: układ każdej zakładki, formuły do skopiowania (w wersji z angielskimi i z polskimi nazwami funkcji) i uczciwie o tym, gdzie taka tabela podopiecznych przestaje wystarczać.

Szablon jest dla trenera, który pracuje sam z kilkoma klientami. Złożysz go w jeden wieczór w Arkuszach Google albo w Excelu.

## Układ arkusza: 4 zakładki

Zasada pierwsza: jedno zdarzenie, jeden wiersz. Był trening - nowy wiersz w Treningach. Podopieczny zapłacił - nowy wiersz w Płatnościach. Nie przepisuj liczb ręcznie do wiersza klienta, niech liczą je formuły. Wtedy ewidencja klientów nie rozjedzie się po miesiącu.

Zasada druga: imię podopiecznego wszędzie zapisane tak samo. "Ania K." i "Anna K." to dla formuły dwie różne osoby. Dlatego w zakładkach Treningi, Płatności i Pomiary kolumnę Klient zrób jako listę rozwijaną: **Dane → Sprawdzanie poprawności danych**, reguła "Menu (z zakresu)" i zakres `'Klienci'!A2:A`.

### Zakładka "Klienci"

Jeden wiersz to jeden podopieczny. Kolumny G i H to formuły, resztę wypełniasz sam.

| | A | B | C | D | E | F | G | H |
|---|---|---|---|---|---|---|---|---|
| 1 | Imię | Kontakt | Cel | Start | Forma | Status | Zostało treningów | Ostatni trening |
| 2 | Ania K. | @ania_k | minus 5 kg, siła | 01.09.2026 | siłownia | aktywny | formuła | formuła |
| 3 | Marek D. | +48 … | pierwszy półmaraton | 15.10.2026 | online | aktywny | formuła | formuła |

Formę i Status też zrób jako listy rozwijane: siłownia / online / hybryda oraz aktywny / przerwa / odszedł. Przydadzą się do kolorów niżej.

### Zakładka "Treningi"

| | A | B | C | D |
|---|---|---|---|---|
| 1 | Data | Klient | Plan | Status |
| 2 | 02.12.2026 | Ania K. | Nogi + core, tydzień 3 | odbyty |
| 3 | 03.12.2026 | Marek D. | Bieg, interwały | nieobecność |

Status to lista rozwijana: odbyty / nieobecność / odwołany. Plan to krótka nazwa albo link do osobnej zakładki czy dokumentu z ćwiczeniami. Serii i ciężarów lepiej tu nie wpisywać: wiersz na każdą serię szybko zrobi z pliku tysiące wierszy.

### Zakładka "Płatności"

| | A | B | C | D | E |
|---|---|---|---|---|---|
| 1 | Data | Klient | Kwota, zł | Pakiet, treningów | Zostało treningów |
| 2 | 01.12.2026 | Ania K. | 1500 | 10 | formuła |
| 3 | 05.12.2026 | Marek D. | 480 | 4 | formuła |

Kwota i liczba treningów to same liczby, bez "zł" i "szt." w komórce, inaczej formuła ich nie policzy. Walutę ustaw formatem komórki. Kwoty w przykładzie są umowne, wpisz swoje.

### Zakładka "Pomiary"

| | A | B | C | D | E | F | G |
|---|---|---|---|---|---|---|---|
| 1 | Data | Klient | Waga, kg | Talia, cm | Biodra, cm | Klatka, cm | Waga od startu |
| 2 | 01.09.2026 | Ania K. | 68,4 | 74 | 101 | 92 | formuła |
| 3 | 01.12.2026 | Ania K. | 65,9 | 71 | 98 | 90 | formuła |

## Formuły: pozostałe treningi, przychód z miesiąca, ostatni trening

Formuły niżej są dla polskich ustawień regionalnych: argumenty rozdziela średnik `;`, a część dziesiętną przecinek. Jeśli w **Plik → Ustawienia** masz region "Stany Zjednoczone", zamień `;` na `,`.

**Nazwy funkcji: angielskie czy polskie?** Arkusze Google mają dla polskiego dwa tryby: angielskie nazwy (COUNTIFS, SUMIFS) albo polskie. Przełącznik jest w **Plik → Ustawienia**: opcja "Zawsze używaj angielskich nazw funkcji". Zaznacz ją, a formuły niżej wkleisz bez zmian, przy polskim regionie i ze średnikiem. Polski Excel używa polskich nazw. Na końcu sekcji jest tabela odpowiedników i jedna formuła w wersji dla polskiego Excela.

### Ile treningów zostało w pakiecie (SUMIFS i COUNTIFS)

W zakładce Klienci, komórka G2:

```
=SUMIFS('Płatności'!D:D;'Płatności'!B:B;A2)-COUNTIFS('Treningi'!B:B;A2;'Treningi'!D:D;"odbyty")
```

Jak to działa: SUMIFS sumuje wszystkie kupione treningi tego podopiecznego z Płatności, COUNTIFS liczy odbyte treningi. Różnica to, ile zostało. Gdy klient kupi drugi pakiet, nic się nie zeruje: dodajesz po prostu nowy wiersz w Płatnościach.

Jeśli nieobecność bez uprzedzenia przepada, odejmij też ją:

```
=SUMIFS('Płatności'!D:D;'Płatności'!B:B;A2)-COUNTIFS('Treningi'!B:B;A2;'Treningi'!D:D;"odbyty")-COUNTIFS('Treningi'!B:B;A2;'Treningi'!D:D;"nieobecność")
```

Przeciągnij formułę w dół na wszystkich klientów. W Płatnościach, komórka E2, ta sama formuła, tylko zamiast `A2` wpisz `B2`: wtedy saldo widać przy każdej płatności.

Liczba ujemna oznacza, że podopieczny trenuje na kredyt.

### Ostatni trening (MAXIFS)

W zakładce Klienci, komórka H2:

```
=MAXIFS('Treningi'!A:A;'Treningi'!B:B;A2;'Treningi'!D:D;"odbyty")
```

Kolumnie H ustaw **Formatuj → Liczba → Data**. Jeśli treningów jeszcze nie było, formuła zwróci zero i komórka pokaże 30.12.1899. To normalne.

### Przychód z bieżącego miesiąca (SUMIFS z datami)

W wolnej komórce, na przykład G1 w Płatnościach:

```
=SUMIFS(C:C;A:A;">="&EOMONTH(TODAY();-1)+1;A:A;"<="&EOMONTH(TODAY();0))
```

`EOMONTH(TODAY();-1)+1` to pierwszy dzień bieżącego miesiąca, `EOMONTH(TODAY();0)` to ostatni. Pierwszego niczego nie zmieniasz, miesiąc przełączy się sam.

Żeby zobaczyć dowolny miesiąc, wpisz w G2 jego pierwszy dzień (na przykład 01.11.2026), a w G3:

```
=SUMIFS(C:C;A:A;">="&G2;A:A;"<"&EDATE(G2;1))
```

Ważne: data w kolumnie A musi być datą, a nie tekstem. Prosty test: data jest dosunięta do prawej krawędzi komórki. Jeśli do lewej, to tekst i formuła ją pominie.

Przychód z tej komórki to kwota brutto od klientów. Do rozliczenia z urzędem skarbowym, ZUS-em czy ryczałtu w JDG i tak potrzebujesz ewidencji przychodów lub księgowej, arkusz jej nie zastępuje.

### Waga od startu (MINIFS)

W zakładce Pomiary, komórka G2:

```
=C2-SUMIFS(C:C;B:B;B2;A:A;MINIFS(A:A;B:B;B2))
```

MINIFS znajduje datę pierwszego pomiaru podopiecznego, SUMIFS bierze wagę z tego dnia. Wynik to na przykład -2,5 kg albo +1 kg od startu. Dla talii czy bioder zamień C na D albo E. Formuła zakłada, że pierwszego dnia klient ma jeden pomiar.

### Polskie nazwy funkcji

| Angielska nazwa | Polski Excel |
|---|---|
| SUMIFS | SUMA.WARUNKÓW |
| COUNTIFS | LICZ.WARUNKI |
| MAXIFS | MAKS.WARUNKÓW |
| MINIFS | MIN.WARUNKÓW |
| EOMONTH | NR.SER.OST.DN.MIES |
| EDATE | NR.SER.DATY |
| TODAY | DZIŚ |
| AND | ORAZ |

Pozostałe treningi w polskim Excelu:

```
=SUMA.WARUNKÓW('Płatności'!D:D;'Płatności'!B:B;A2)-LICZ.WARUNKI('Treningi'!B:B;A2;'Treningi'!D:D;"odbyty")
```

MAKS.WARUNKÓW i MIN.WARUNKÓW są w Excelu 2019 i Microsoft 365. W starszym Excelu formuły "Ostatni trening" i "Waga od startu" nie zadziałają.

## Formatowanie warunkowe: "kończy się pakiet" i "dawno go nie było"

W zakładce Klienci zaznacz zakres `A2:H`, otwórz **Formatuj → Formatowanie warunkowe** i w regułach wybierz "Niestandardowa formuła".

| Reguła | Formuła | Kolor |
|---|---|---|
| Kończy się pakiet (2 treningi lub mniej) | `=AND($A2<>"";$G2<=2)` | żółty |
| Dawno go nie było (ponad 10 dni) | `=AND($A2<>"";$F2="aktywny";TODAY()-$H2>10)` | czerwony |

W polskim Excelu: **Narzędzia główne → Formatowanie warunkowe → Nowa reguła → Użyj formuły do określenia komórek**, a w formułach ORAZ zamiast AND i DZIŚ() zamiast TODAY().

`$A2<>""` jest po to, żeby nie kolorować pustych wierszy. Sprawdzenie statusu "aktywny" w drugiej regule pomija tych, którzy mają przerwę. Liczbę 10 dopasuj do swojego grafiku: u podopiecznego, który trenuje dwa razy w tygodniu, 7 dni to już sygnał.

Jeśli wiersz pasuje do obu reguł, kolor bierze się z tej, która jest wyżej na liście. Kolejność zmienisz przeciąganiem w panelu.

## Jak prowadzić ewidencję klientów na co dzień

Arkusz działa tylko wtedy, gdy dane trafiają do niego tego samego dnia. Prosty rytm:

1. **Po każdym treningu** - wiersz w Treningach. Z telefonu, w aplikacji Arkusze Google, kiedy klient jest jeszcze na sali.
2. **Po każdej płatności** - wiersz w Płatnościach. BLIK, przelew czy gotówka, saldo w Klientach przeliczy się samo.
3. **Raz w tygodniu** - otwórz Klientów i przejrzyj żółte i czerwone wiersze: komu przypomnieć o płatności, do kogo napisać "jak tam?".
4. **Co 2-4 tygodnie** - pomiary.
5. **Pierwszego dnia miesiąca** - przychód z poprzedniego miesiąca.

Zanim zaczniesz z nowym podopiecznym, zrób wywiad: cele, kontuzje, doświadczenie, grafik. Co w nim zawrzeć, piszemy w artykule [wywiad z podopiecznym: ankieta dla trenera](/pl/blog/client-intake-form-for-personal-trainers/).

## Excel czy Google Sheets dla trenera?

Trenerowi, który pracuje sam, zwykle wygodniej w Google Sheets: za darmo, otwierasz z telefonu na siłowni, plik jest w chmurze. Formuły z artykułu działają też w Excelu (MAXIFS i MINIFS od Excela 2019 albo w Microsoft 365). Excel bez OneDrive żyje na jednym komputerze, więc z telefonu zaraz po treningu go nie uzupełnisz.

## Gdzie arkusz przestaje działać

Arkusz dla trenera personalnego dobrze radzi sobie mniej więcej do 10 podopiecznych. Trainerize w swoim poradniku podaje podobną granicę: poniżej 10-15 klientów. Formuły dalej liczą poprawnie. Psuje się wszystko wokół nich:

- **Podopieczny nie widzi swojego wiersza.** Nie udostępnisz mu pliku: są tam wszyscy inni klienci i ich płatności. Osobny plik dla każdego to ręczne kopiowanie danych.
- **Brak przypomnień.** Arkusz pokaże na żółto, że kończy się pakiet, ale tylko gdy go otworzysz. Klientowi nic nie napisze. Powiadomienia da się zrobić w Apps Script, ale to już programowanie.
- **Zdjęcia i postępy.** Zdjęcia przed / po wkleisz do komórki, ale porównywanie ich w telefonie jest niewygodne, a plik robi się ciężki.
- **Planu nie ma w telefonie klienta.** Podopieczny dostaje zrzut ekranu albo link do dokumentu, serie zapisuje w notatkach albo na WhatsAppie, a ty potem przepisujesz to do arkusza. Albo nie przepisujesz.
- **Jedna literówka wszystko psuje.** Inna pisownia imienia, usunięty wiersz, data jako tekst i "zostało treningów" pokazuje nieprawdę. Dowiadujesz się o tym od klienta.

Jeśli masz trzech podopiecznych i wszyscy trenują z tobą na siłowni, arkusz może wystarczyć na długo. Jeśli masz ich więcej niż 10 albo połowa jest online, większość czasu idzie na przepisywanie danych z czatów do komórek. Więcej o tym w artykule [dlaczego Excel i Telegram to nie CRM dla trenera](/pl/blog/excel-and-telegram-are-not-a-crm-for-coaches/).

## Kiedy arkusz przeszkadza: jak przenieść podopiecznych

Przeprowadzka nie wymaga wolnego dnia: możesz przenosić po kilku klientów dziennie, dopóki arkusz jeszcze działa. Plan dzień po dniu: [jak przenieść klientów z Excela w tydzień](/pl/blog/move-clients-from-excel-in-a-week/).

W StableFit to, co tutaj robiły formuły, liczy się samo: ile treningów zostało w pakiecie każdego podopiecznego, przychód i nieopłacone treningi z miesiąca, przypomnienia o płatności dla ciebie i dla klienta. Aplikacja tylko ewidencjonuje płatności, pieniądze dalej idą do ciebie BLIK-iem, przelewem albo gotówką. Podopieczny widzi swój plan w telefonie, sam wpisuje serie, posiłki i pomiary, a ty widzisz każdą serię zaraz po treningu. Trening w aplikacji klienta działa też bez internetu. Jeśli klient nie chce nic instalować, prowadzisz go sam. Uczciwie: strona jest po polsku, ale interfejs aplikacji jest po angielsku i ukraińsku.

Do 3 podopiecznych za darmo na zawsze, bez karty. Powyżej trzech - Plus od 8,33 $ miesięcznie przy płatności rocznej (99,99 $) albo 19,99 $ przy płatności miesięcznej, przez App Store lub Google Play (w sklepie cena jest w złotówkach i może się trochę różnić).

## Najczęstsze pytania

### Jak prowadzić ewidencję klientów trenera w Excelu?

Zrób cztery zakładki: Klienci, Treningi, Płatności i Pomiary. Każdy trening i każda płatność to osobny wiersz, a imiona podopiecznych wybierasz z listy rozwijanej. Pozostałe treningi licz formułą SUMA.WARUNKÓW minus LICZ.WARUNKI (w Arkuszach Google SUMIFS minus COUNTIFS), a nie ręcznie, i wpisuj dane tego samego dnia.

### Jaka formuła liczy pozostałe treningi z pakietu?

W Arkuszach Google z polskim regionem: `=SUMIFS('Płatności'!D:D;'Płatności'!B:B;A2)-COUNTIFS('Treningi'!B:B;A2;'Treningi'!D:D;"odbyty")`. Pierwsza część sumuje wszystkie kupione treningi klienta, druga odejmuje odbyte. W polskim Excelu te same argumenty z funkcjami SUMA.WARUNKÓW i LICZ.WARUNKI.

### Czy Arkusze Google po polsku przyjmują angielskie nazwy funkcji?

Tak, jeśli w Plik → Ustawienia zaznaczysz "Zawsze używaj angielskich nazw funkcji". Wtedy COUNTIFS i SUMIFS działają przy polskim regionie, zmienia się tylko separator na średnik. Bez tej opcji Arkusze pokazują polskie nazwy, na przykład NR.SER.OST.DN.MIES zamiast EOMONTH. Polski Excel zawsze używa polskich nazw, na przykład LICZ.WARUNKI zamiast COUNTIFS.

### Do ilu podopiecznych wystarczy arkusz?

Mniej więcej do 10, jeśli wpisujesz dane tego samego dnia. Dalej arkusz liczy poprawnie, ale coraz więcej czasu zajmuje przepisywanie danych z wiadomości, a podopieczny nie widzi ani planu, ani swoich postępów.

Kiedy arkusz zacznie przeszkadzać, zainstaluj [aplikację dla trenera personalnego](/pl/) i przenieś trzech podopiecznych, za darmo i bez karty. Pozostałe treningi i przychód z miesiąca policzą się same. [Wypróbuj za darmo](/pl/#download)

<!-- sources:
- docs/marketing/seo/articles/_brief.md, docs/subscription.md, landing_wt_story/llms.txt - Free do 3 klientów, Plus $19.99 / $99.99 (od $8,33), płatności: pozostałe treningi w pakiecie, przychód i nieopłacone z miesiąca, przypomnienia; aplikacja tylko ewidencjonuje płatności; trening offline w aplikacji klienta; interfejs EN / UA (13.12.2026)
- https://www.trainerize.com/blog/google-sheets-workout-templates-for-personal-trainers/ - arkusz pokrywa pracę trenera przy "fewer than 10-15 clients" (13.12.2026)
- https://support.google.com/docs/answer/58515 - Plik → Ustawienia: region (separator ;) i opcja "Always use English function names"; polski jest na liście języków z lokalnymi nazwami funkcji (13.12.2026)
- https://support.google.com/docs/table/25273?hl=pl - lista funkcji Arkuszy Google po polsku: NR.SER.OST.DN.MIES, NR.SER.DATY, DZIŚ, ORAZ (13.12.2026)
- Polskie nazwy w Excelu (SUMA.WARUNKÓW, LICZ.WARUNKI, MAKS.WARUNKÓW, MIN.WARUNKÓW) - z pamięci, sprawdzić w polskim Excelu przed publikacją
- Czy polskie Arkusze przyjmują wpisane angielskie nazwy przy wyłączonej opcji - nie sprawdzone, tekst zaleca włączyć opcję; polskie nazwy menu (Sprawdzanie poprawności danych, Menu (z zakresu), Niestandardowa formuła, Narzędzia główne) - z pamięci, sprawdzić w interfejsie
- SERP "arkusz trenera excel" 13.12.2026: brak polskiego poradnika z formułami; w topie szablony ClickUp / Microsoft / Vertex42 (plany treningowe, nie ewidencja klientów), Etsy, systemy typu WodGuru
seo:
- primary: arkusz trenera excel; secondary: arkusz dla trenera personalnego, szablon Excel trener, tabela podopiecznych, ewidencja klientów trenera, Google Sheets dla trenera
- internal links: /pl/blog/move-clients-from-excel-in-a-week/, /pl/blog/excel-and-telegram-are-not-a-crm-for-coaches/, /pl/blog/client-intake-form-for-personal-trainers/ (nowa, plan 4.1 nr 9), /pl/ (anchor "aplikacja dla trenera personalnego")
landing note: opcjonalnie opublikować szablon jako kopię Arkusza Google (4 zakładki i formuły z artykułu) i dodać przycisk "Skopiuj szablon" po sekcji "Układ arkusza".
-->
