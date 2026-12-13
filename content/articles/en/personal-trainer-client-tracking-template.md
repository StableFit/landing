---
title: "Personal Trainer Client Tracker Spreadsheet (Free Setup)"
description: "Build a personal trainer client tracker spreadsheet in Google Sheets or Excel: 4 tabs, formulas for sessions left and monthly income, color alerts."
date: 2026-12-13
lang: en
slug: personal-trainer-client-tracking-template
cover_alt: "Google Sheets client tracker for a personal trainer with Clients, Sessions, Payments and Measurements tabs, one client row with 2 sessions left highlighted yellow"
keyword: "personal trainer client tracker spreadsheet"
---

A personal trainer client tracker spreadsheet needs four tabs: Clients, Sessions, Payments and Measurements. You log every session and every payment as a new row, and formulas work out how many sessions are left in each package, what you earned this month and who hasn't been in for a while. Below is the layout of each tab, formulas you can paste into Google Sheets or Excel, and an honest look at where a spreadsheet stops working.

It is built for a solo trainer with a handful of clients, in the gym or online, and takes one evening in free Google Sheets or in Excel.

## The layout: 4 tabs

Rule one: one event, one row. You ran a session - new row in Sessions. A client paid - new row in Payments. Don't type totals into the client's row by hand. Let the formulas count, and the file won't drift out of sync after a month.

Rule two: a client's name is spelled the same way everywhere. "Sarah K." and "Sara K." are two different people to a formula. So in Sessions, Payments and Measurements, make the Client column a dropdown: **Data → Data validation**, add a rule "Dropdown (from a range)" and point it at `Clients!A2:A`.

### Clients tab

One row per client. Columns G and H are formulas, you fill in the rest.

| | A | B | C | D | E | F | G | H |
|---|---|---|---|---|---|---|---|---|
| 1 | Name | Contact | Goal | Start | Format | Status | Sessions left | Last session |
| 2 | Sarah K. | @sarah_k | lose 10 lb, get stronger | 9/1/2026 | gym | active | formula | formula |
| 3 | Mike D. | (555) 014-… | first half marathon | 10/15/2026 | online | active | formula | formula |

Make Format and Status dropdowns too: gym / online / hybrid and active / paused / left. The color alerts below use them.

### Sessions tab

| | A | B | C | D |
|---|---|---|---|---|
| 1 | Date | Client | Program | Status |
| 2 | 12/2/2026 | Sarah K. | Legs + core, week 3 | done |
| 3 | 12/3/2026 | Mike D. | Run, intervals | no-show |

Status is a dropdown: done / no-show / canceled. Program is a short name or a link to a separate tab or doc with the exercises. Keep sets and weights out of this tab: a row per set turns the file into thousands of rows within weeks.

### Payments tab

| | A | B | C | D | E |
|---|---|---|---|---|---|
| 1 | Date | Client | Amount, $ | Package, sessions | Sessions left |
| 2 | 12/1/2026 | Sarah K. | 600 | 10 | formula |
| 3 | 12/5/2026 | Mike D. | 280 | 4 | formula |

Amount and package size are plain numbers, no "$" or "sessions" typed into the cell, or the formulas will skip them. Use the currency format instead. The prices here are made up, put in your own.

### Measurements tab

| | A | B | C | D | E | F | G |
|---|---|---|---|---|---|---|---|
| 1 | Date | Client | Weight, lb | Waist, in | Hips, in | Chest, in | Weight change |
| 2 | 9/1/2026 | Sarah K. | 151.0 | 29.0 | 40.0 | 36.0 | formula |
| 3 | 12/1/2026 | Sarah K. | 145.5 | 28.0 | 38.5 | 35.5 | formula |

## Formulas: sessions left, monthly income, last session

These formulas use the US locale: commas between arguments and a dot for decimals. If your sheet uses a European locale (**File → Settings → Locale**), replace `,` with `;`. Function names below are the same in Google Sheets and in English Excel.

### Sessions left in a package (SUMIFS and COUNTIFS)

In Clients, cell G2:

```
=SUMIFS(Payments!D:D,Payments!B:B,A2)-COUNTIFS(Sessions!B:B,A2,Sessions!D:D,"done")
```

SUMIFS adds up every session this client has bought in Payments. COUNTIFS counts the sessions marked "done". The difference is what's left. When a client buys a second package, nothing resets: you just add another row in Payments.

If a no-show without notice counts as a used session in your policy, subtract those too:

```
=SUMIFS(Payments!D:D,Payments!B:B,A2)-COUNTIFS(Sessions!B:B,A2,Sessions!D:D,"done")-COUNTIFS(Sessions!B:B,A2,Sessions!D:D,"no-show")
```

Drag the formula down for every client. In Payments, cell E2, use the same formula with `B2` instead of `A2`, so you see the balance next to each payment.

A negative number means the client is training on credit.

### Last session (MAXIFS)

In Clients, cell H2:

```
=MAXIFS(Sessions!A:A,Sessions!B:B,A2,Sessions!D:D,"done")
```

Set column H to **Format → Number → Date**. If there are no sessions yet, the formula returns zero and the cell shows 12/30/1899. That's expected.

### Income this month (SUMIFS with dates)

In a spare cell, for example G1 in Payments:

```
=SUMIFS(C:C,A:A,">="&EOMONTH(TODAY(),-1)+1,A:A,"<="&EOMONTH(TODAY(),0))
```

`EOMONTH(TODAY(),-1)+1` is the first day of the current month, `EOMONTH(TODAY(),0)` is the last. On the 1st you don't change anything, the month rolls over by itself.

To check any month, type its first day in G2 (for example 11/1/2026) and put this in G3:

```
=SUMIFS(C:C,A:A,">="&G2,A:A,"<"&EDATE(G2,1))
```

The date in column A has to be a real date, not text. Quick check: a date sits on the right edge of the cell. If it hugs the left edge, it's text and the formula will skip it.

### Weight change from the start (MINIFS)

In Measurements, cell G2:

```
=C2-SUMIFS(C:C,B:B,B2,A:A,MINIFS(A:A,B:B,B2))
```

MINIFS finds the date of this client's first measurement, SUMIFS takes the weight from that date. The result is something like -5.5 lb or +2 lb from the start. For waist or hips, swap C for D or E. The formula assumes one measurement per client on the first day.

## Conditional formatting: "package running out" and "haven't seen them"

In Clients, select `A2:H`, open **Format → Conditional formatting**, and under "Format rules" pick **Custom formula is**.

| Rule | Formula | Color |
|---|---|---|
| Package running out (2 sessions or fewer) | `=AND($A2<>"",$G2<=2)` | yellow |
| Haven't seen them (more than 10 days) | `=AND($A2<>"",$F2="active",TODAY()-$H2>10)` | red |

`$A2<>""` keeps empty rows uncolored. The "active" check in the second rule skips clients who are on pause. Change 10 to fit your schedule: for someone who trains twice a week, 7 days is already a signal.

If a row matches both rules, the color comes from the rule higher in the list. Drag rules in the side panel to change the order.

In Excel the path is **Home → Conditional Formatting → New Rule → Use a formula to determine which cells to format**, with the same formulas.

## How to keep the tracker up to date

A spreadsheet only works if the data goes in the same day. A simple routine:

1. **After every session** - a row in Sessions. From your phone, in the Google Sheets app, while the client is still in the gym.
2. **After every payment** - a row in Payments. Whether they paid by card, Venmo, Zelle or cash, the balance in Clients updates on its own.
3. **Once a week** - open Clients and go through the yellow and red rows: who needs a payment reminder, who needs a "how are you doing?" text.
4. **Every 2-4 weeks** - measurements.
5. **On the 1st** - look at last month's income.

Before you start with a new client, run your intake: goals, injuries, training history, schedule. What to ask is in our [client intake form for personal trainers](/en/blog/client-intake-form-for-personal-trainers/).

## Where the spreadsheet stops working

A spreadsheet handles roughly 10 clients well. Trainerize's own guide puts a similar line at fewer than 10-15 clients. Past that the formulas still count correctly. What breaks is everything around them:

- **The client can't see their row.** You can't share the file with them: everyone else's payments are in it. A separate file per client means copying data by hand.
- **No reminders.** The sheet turns yellow when a package runs low, but only when you open it. It won't message the client. You can set up alerts with Apps Script, but that's programming.
- **Photos and progress.** You can drop before/after photos into a cell, but comparing them on a phone is painful and the file gets heavy.
- **The program isn't on the client's phone.** The client gets a screenshot or a doc link, writes their sets in Notes or a text to you, and you copy them into the sheet later. Or you don't.
- **One typo breaks it.** A different spelling of a name, a deleted row, a date stored as text, and "sessions left" shows the wrong number. You find out from the client.

If you have three clients and all of them train with you in person, a spreadsheet can last a long time. If you have more than 10, or half of them are online, most of your admin time goes to moving data from texts into cells. More on that in [why Excel and Telegram are not a CRM for coaches](/en/blog/excel-and-telegram-are-not-a-crm-for-coaches/).

## When the spreadsheet gets in the way: moving clients over

You don't need a day off to switch. Move a few clients a day while the sheet still works. Here is a day-by-day plan: [move your clients from Excel in a week](/en/blog/move-clients-from-excel-in-a-week/).

In StableFit, what the formulas did here is counted for you: sessions left in each client's package, income and unpaid sessions for the month, and payment reminders to you and the client. The app only records payments: the money still goes to you directly, by card, Venmo or cash, the way it does now. The client sees their program on their phone and logs sets, food and measurements themselves, and you see every set right after the workout. The workout in the client app works offline too. If a client doesn't want to install anything, you track them yourself.

Up to 3 clients is free forever, no card needed. Past three, Plus is from $8.33 a month, billed yearly ($99.99), or $19.99 billed monthly, through the App Store or Google Play.

## FAQ

### How do personal trainers keep track of clients in a spreadsheet?

Use four tabs: Clients, Sessions, Payments and Measurements. Every session and every payment is its own row, and client names come from a dropdown so they match everywhere. Count sessions left with a SUMIFS minus COUNTIFS formula instead of by hand, and log data the same day.

### What formula counts sessions left in a package?

In Google Sheets with the US locale: `=SUMIFS(Payments!D:D,Payments!B:B,A2)-COUNTIFS(Sessions!B:B,A2,Sessions!D:D,"done")`. The first part adds up all sessions the client bought, the second subtracts the sessions completed. In a European locale, replace the commas with semicolons.

### Is Google Sheets or Excel better for a personal trainer?

For a solo trainer, Google Sheets is usually more practical: free, on your phone at the gym and in the cloud. The same formulas work in Excel, with MAXIFS and MINIFS from Excel 2019 or Microsoft 365. Excel without OneDrive is tied to one computer.

### How many clients can a spreadsheet handle?

About 10, if you log data the same day. Past that it still counts correctly, but more and more of your time goes to copying data from messages, and the client sees neither their program nor their progress.

When the spreadsheet starts slowing you down, install the [app for personal trainers](/en/) and move three clients over, free and without a card. Sessions left and monthly income are counted for you. [Try it free](/en/#download)

<!-- sources:
- docs/marketing/seo/articles/_brief.md, docs/subscription.md, landing_wt_story/llms.txt - Free up to 3 clients, Plus $19.99 / $99.99 (from $8.33), payments: sessions left per package, income and unpaid for the month, reminders; app tracks payments, no card processing; offline workout in the client app (13.12.2026)
- https://www.trainerize.com/blog/google-sheets-workout-templates-for-personal-trainers/ - a spreadsheet covers a trainer's workflow with "fewer than 10-15 clients" (13.12.2026)
- https://support.google.com/docs/answer/3256550 - COUNTIFS syntax; https://support.google.com/docs/table/25273 - Google Sheets function list (SUMIFS, MAXIFS, MINIFS, EOMONTH, EDATE) (13.12.2026)
- https://support.google.com/docs/answer/58515 - File → Settings → Locale changes argument separator / number format (13.12.2026)
- MAXIFS / MINIFS need Excel 2019 or Microsoft 365 - Microsoft function availability, also noted in Etsy tracker listings (13.12.2026)
- SERP check "personal trainer client tracker spreadsheet" 13.12.2026: top is paid Etsy / Payhip templates, Fiverr, Trainerize guide, CoachWay free tracker (one row per client); no free guide with copy-paste package/income formulas
seo:
- primary: personal trainer client tracker spreadsheet; secondary: personal trainer spreadsheet template, client tracking sheet for personal trainers, Google Sheets template for personal trainers, Excel template personal trainer
- internal links: /en/blog/move-clients-from-excel-in-a-week/, /en/blog/excel-and-telegram-are-not-a-crm-for-coaches/, /en/blog/client-intake-form-for-personal-trainers/ (new, plan 4.1 #9), /en/ (anchor "app for personal trainers")
landing note: optionally publish the template as a Google Sheets copy link (4 tabs + formulas from this article) and add a "Copy the template" button after "The layout: 4 tabs".
-->
