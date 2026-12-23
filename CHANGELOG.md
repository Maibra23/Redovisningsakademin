# Changelog

Notable changes, newest first, grouped by day and task.

## After 2.1.0 (23 December 2026)

Fixed
* In English mode the grid headings in the konteringsstämpel were cut off. The amount columns are wider and the account column is headed "Account (konto)". The booked verifikation in the stamp shows its headings and amounts whole too.
* The typefaces were requested twice, and the second request failed on the live app. They are registered in `.streamlit/config.toml` only.

## 2.1.0 (23 December 2026)

A new look and layout, "Skrivbordet". The accounting engine, grading, content, progress and sparkod are unchanged.

Added
* The simulator as a desk: the Inkorg, the open document and the konteringsstämpel side by side, a rättelselapp for a wrong booking and the stamp BOKFÖRD or RÄTTAD on the document for a right one (T3).
* Mockups and palette in `docs/design/`, screenshots in the README, and page captures before and after with their report in `qa/` (T1, T5).

Changed
* New palette and the typefaces Atkinson Hyperlegible Next and Mono, served by the app; Inter and IBM Plex Mono are removed (T2).
* A top bar with menus instead of the sidebar on wide windows, and a footer with the language, Om appen and Rapportera fel (T2).
* The root address takes a returning learner to the desk. Översikt leads with the desk, with the next step and the other ways in beside or below it (T3, T4).
* Exercises with a verifikation have the underlag and the konteringsstämpel beside each other (T4).
* Lektioner and Kompetensprofil have one expander per module and are 70 and 44 percent shorter (T4).
* A report tab in the simulator stays selected when the month is changed (T3).

Fixed
* "Nästa dokument" left the old document open (T3).

## Published (21 December 2026)

Changed
* Version 2.0, phases 1 to 3, and the version 1.1 leftovers are published on the owner's decision: every lesson, rule, exam, skill, role target, the simulator's December, the Reskontra and Arbetsgivardeklaration tabs and the bokslut workspace are shown without `RA_SHOW_DRAFTS`. The content is checked against its sources but not reviewed by a qualified accountant; on the owner's decision this is stated in the documentation only, and the notice on the bokslut page is removed.

Fixed
* A `DATABASE_URL` that is a pasted placeholder, or a database that cannot be reached (for example a paused Supabase project), gives a readable message at start instead of a stack trace; the message never shows the password.

## Unreleased (phases 2 and 3 completed and the version 1.1 leftovers, status utkast)

Built on the branch `expanding-phase` on 21 December 2026. Content has status utkast.

Added
* December's salary run and the payment of November's skatt and avgifter, meeting the råbalans; December hand calculated for run seed 3 (`docs/METHODOLOGY.md` section 4.6), with a test.
* Förseningsersättning as a recipe; the simulator's arbetsgivardeklaration per person, checked against 2710 and 2731, also in `simulate_month.py`.
* The momsrapport and momsomföring with fält 24, 36, 41, 50 and 60; M13 lesson 2 on the periodisk sammanställning, OSS, invoices in foreign currency and the rättelse of a momsdeklaration.
* Nyckeltal for last year beside this year, and räntetäckningsgrad.
* K3 as a pathway: M14 lessons on income from uppdrag by successiv vinstavräkning and on uppskjuten skatt and egna utvecklingsutgifter with the fond.
* SIE export (type 4E) of the learner's month and bokslut; `scripts/cleanup_inactive_learners.py`; module M15 on bokslutsmetoden with a second company, Ljungdals Måleri.

* A påminnelseavgift or förseningsersättning charged by a supplier, on 6991, with an exercise in M10 L2; 3590 for fees charged to customers is the owner's confirmed practice.

Fixed
* The rule on påminnelseavgift and förseningsersättning now follows lag 1981:739 5 §: between businesses the förseningsersättning covers the påminnelseavgift.

Published
* BAS accounts 1010, 1370, 1620, 2089, 2670, 3106, 3870, 3960, 4310, 6991, 7960 and 8940 on the Kontoplan page.

## Unreleased (December and version 2.0, phase 3, status utkast)

Built on the branch `expanding-phase` on 20 December 2026. Everything here has status utkast and is shown only with `RA_SHOW_DRAFTS=1`.

Added
* December 2026 in the simulator: documents and a bankavstämning, opening from the bokslut's råbalans minus December's bookings, so January, February and December lead into the bokslut from the learner's own books; in CI.
* `core/cashflow.py`: the kassaflödesanalys by the indirect method (K3 kapitel 7) and five nyckeltal by SCB's definitions, in a new tab of the bokslut workspace; module M12 with a recipe, two rules, a lesson and an exam.
* Module M13: moms at export and import outside the EU and omvänd betalningsskyldighet for byggtjänster, four recipes, two rules, a lesson and an exam.
* Module M14: K3 as a separate pathway, when K3 applies, komponentavskrivning and uppskjuten skatt, a recipe, three rules, a lesson and an exam.
* The balansräkning line Byggnader och mark, hidden while zero.

Published
* Nine BAS accounts (1110, 1119, 2615, 2647, 3105, 3231, 4085, 4425, 7821), compared by script with BAS 2026 v 1.1, on the Kontoplan page.

## Unreleased (version 2.0, phase 2, status utkast)

Built on the branch `expanding-phase`. Everything in this section has status utkast and is shown only with `RA_SHOW_DRAFTS=1` until a qualified accountant has reviewed it. A published app is unchanged except where "Published" says so.

### Kund- and leverantörsreskontra (19 December 2026)

Added
* Engine: `core/subledger.py`, open items with payments and credit notes, the state and days overdue on a date, and the difference against the ledger.
* The simulator's Reskontra tab: the kundreskontra and leverantörsreskontra of the month from the documents the learner has booked, with the avstämning against 1510 and 2440. A planted bank row can name the invoice it pays (`avser`).
* Five recipes (delbetalning from a customer and to a supplier, kreditfaktura from a supplier, befarad and konstaterad kundförlust), each with hand calculated figures.
* Four rule entries: moms on a kundförlust (ML 7 kap. 43 and 44 §§, 8 kap. 16 §), the value of kundfordringar (K2 13.4, ÅRL 4 kap. 9 §), dröjsmålsränta with the referensränta for 2026 (räntelagen), påminnelseavgift and förseningsersättning (lag 1981:739).
* Module M10 Kund- och leverantörsreskontra: two lessons in Swedish and English, 16 exercises, an exam, skills I1 and I2.

### Payroll beyond the monthly salary (19 December 2026)

Added
* Engine: `core/payroll_rules.py`, arbetsgivaravgifter by year of birth and payment date (no avgift, ålderspensionsavgift, the temporary youth rate with its ceiling, full), semesterlön by the procentregel, semestertillägg, sjuklön with karensavdrag, särskild löneskatt and kostförmån. `core/payroll.py` is unchanged.
* Dated parameters for all of these, each with its source; the youth birth years for 2026 only, as no source names those for 2027.
* Six recipes (semesterlöneskuld, lön with semestertillägg, lön with sjuklön, arbetsgivaravgifter by age, kostförmån, pensionspremie), each with hand calculated figures.
* Seven rule entries from semesterlagen, lagen om sjuklön, socialavgiftslagen, lagen om särskild löneskatt, K2 17.10 and Skatteverket's 2026 amounts.
* Module M11 Lön: semester, sjukdom, förmåner och pension: two lessons in Swedish and English, 18 exercises, an exam, skills J1 and J2. The role target Redovisningsekonom (K2) now needs 31 skills.

### The bokslut from the learner's own books (20 December 2026)

Added
* `simulator/own_books.py`: the learner's own books after the simulator's months and the supplied rest of the year, March to December. Right books give exactly the scenario's råbalans; a mistake left in the simulator carries into the bokslut once.
* The bokslut page's Startpunkt: start from the scenario's råbalans or, once every document and bankavstämning in the simulator is booked, from the learner's own books, with each account's own balance, the supplied rest of the year and the råbalans.
* `tests/test_own_books.py` and `scripts/simulate_own_books.py`, run in CI.

Published
* Twelve BAS accounts (1519, 2514, 2920, 6351, 6352, 7281, 7285, 7290, 7412, 7512, 7519, 7533), compared by script with BAS 2026 v 1.1, with their texts, appear on the Kontoplan page.

### Limitations of phase 2 removed (20 December 2026)

Added
* The youth arbetsgivaravgift by age at the start of the year, as lag (2026:100) states it, so the birth years for 2027 come from the law; a test that 20,81 procent follows from the law's formula.
* Påminnelseavgifter (1510 and 3590) and dröjsmålsränta (1510 and 8313) as recipes, both without moms after Skatteverket's rättsliga vägledning; the ränta at the referensränta of each kalenderhalvår from dated parameters, with a calculation step in days. A rule on the moms and four exercises in M10 L1.
* The individuppgift of the arbetsgivardeklaration: rutor 001, 011 and 012 and the avgifter on their sum, as Skatteverket's e-tjänst computes them. A rule and two exercises in M11 L2.

Published
* Two BAS accounts, 3590 and 8313, with their texts, on the Kontoplan page.

Docs
* `docs/METHODOLOGY.md`: the roadmap statuses, four source check rows with a correction to the row of 16 December 2026, the limitations of phase 2 and section 7.6.

## Unreleased (version 2.0, phase 1, status utkast)

Everything in this section has status utkast and is shown only with `RA_SHOW_DRAFTS=1` until a qualified accountant has reviewed it. A published app is unchanged except where "Published" says so.

### Bokslut, årsredovisning enligt K2 and bolagsskatt (18 and 19 December 2026)

Added
* Engine: `core/closing.py` (årets resultat from 8999 to 2099, next year's ingående balanser, the stämma's disposition with utdelning on 2898), `core/tax.py` (överskott, beskattningsbar inkomst rounded down to tiotal kronor, bolagsskatt, largest avsättning till periodiseringsfond, schablonintäkt) and `core/ink2.py` (INK2R and INK2S from the books, fields from `content/ink2.yaml`). The report engine has the lines a bokslut needs, hidden while zero, a `year_to_date` resultaträkning and leaves 8999 out of the resultaträkning. Engine changes approved by the owner in the plan of 18 December 2026; existing reports and both simulator months give the same results as before.
* Dated parameters: bolagsskatt 20,6 procent, periodiseringsfond 25 procent, statslåneräntan 2,55 procent for beskattningsår ending in 2026 and its floor 0,5 procent, each with its source.
* Eleven recipes for the bokslut and the skatt, each with a test of hand calculated figures, and two calculation operations (an amount times a number, rounding down to tiotal kronor).
* Sixteen rule entries from inkomstskattelagen, årsredovisningslagen, aktiebolagslagen, K2 and Skatteverket, each checked against the primary source (`docs/METHODOLOGY.md` section 5).
* Modules M7 Bokslut, M8 Årsredovisning enligt K2 and M9 Bolagsskatt och inkomstdeklaration: eight lessons in Swedish and English, 61 exercises (each lesson with at least three, one of them a beräkning), three module exams, skills F1 to H3 and the role target Redovisningsekonom (K2), which needs all 27 skills at Kompetent. Modules, skills and role targets can now have status utkast.
* The bokslut workspace (Praktik, Bokslut och årsredovisning): avstämning against the underlag outside the books, ten bokslutsposter with rättelser and keys from the learner's own books, the årsredovisning with förvaltningsberättelse, resultaträkning, balansräkning, noter and underskrifter from the learner's books with ten checks, INK2R and INK2S, and next year's ingående balanser. Hand calculated in `docs/METHODOLOGY.md` section 4.5.
* `scripts/simulate_year_end.py`, run in CI together with `simulate_month.py --manad 2026-02`; `tests/test_bokslut.py`; the smoke test covers the new page; the content validator checks the bokslut scenario and that its jämförelsetal are the simulator's ingående balanser.
* The nivå Redovisningsekonom, after Avancerad nivå, reached only with the role target of the same name and hidden while that role target is a draft.
* A roadmap for phases 2 and 3 with status, dependencies and acceptance criteria (`docs/METHODOLOGY.md` section 2.10).

Published
* Twelve BAS accounts for the bokslut (2126, 2512, 2518, 2898, 3973, 4960, 6072, 7973, 8314, 8423, 8811, 8999), checked against BAS 2026 v 1.1, with their texts, appear on the Kontoplan page, which is not hidden with the drafts. The kind Obeskattad reserv is new on that page.

## Unreleased (version 1.1)

### Levels and the notice on qualifications (18 December 2026)

Changed
* The highest nivå, Redovisningsekonom, is now Avancerad nivå: the course does not cover bokslut, årsredovisning or skatt, so a professional title promised more than it held. It still needs 3 000 XP and every skill of Redovisningsassistent at Kompetent. In English mode the level names carry an English gloss, as the role targets already did.

Added
* Prestationer, Kompetensprofil, Om appen and the README say that levels, role targets and Kompetent are the app's own assessment and not a qualification, certification or authorisation.

### External review (15 and 16 December 2026)

Checked
* A second reading of the finished app: the 59 accounts against the BAS file again, the dated rates and limits against official sources, all recipes on 300 seeds with every amount recalculated independently, more than 50 000 wrong answers through the grader, the fixed questions, rules, account texts and new exercises, the exams through the services, January and February for run seed 3 derived again outside the engine (all 48 verifikationer and every balance and report line agree), and every page at 1440 and 390 pixels in both languages. No answer key or amount was wrong. Method and findings in `docs/METHODOLOGY.md` section 7.4.

Changed
* An answer that leaves out a row, such as the skatteavdrag on 2710 with the bruttolön on 1930, now leads with "En rad saknas" instead of "Fel belopp" or "Verifikationen balanserar inte": `RAD_SAKNAS` comes before `OBALANS` and `FEL_BELOPP` in the grader's order, as `MOMS_SAKNAS` already did. Which answers are right is unchanged.
* The förenkling of lesson M5 L2 names the lower arbetsgivaravgifter the app does not model: 20,81 procent for employees aged 19 to 23 on salary up to 25 000 kronor a month, paid 1 April 2026 to 30 September 2027, and only the ålderspensionsavgift, 10,21 procent, from the year an employee has turned 67.
* Four account texts corrected: 1220 (furniture and machinery, as BAS keeps computers on an account of their own), 2510 (the tax calculated on the year's profit), 2621 (also restaurant and catering services) and 2631 (also livsmedel from 1 April 2026 to 31 December 2027).
* README, methodology and Om appen no longer say that no key is written by hand: the 33 resonemang and 12 klassificering items have their key in the content files, reviewed by hand; every key with an amount or a kontering still comes from the engine.

Removed
* Plotly, unused since the interface redesign, from the dependencies.

### Account choice and visuals from the ekonomistyrning app

Added
* What each account is used for: one sentence per account in the kontoplan (`content/kontoanvandning.yaml`, with an English version), shown in a new "Används för" column on the Kontoplan page and searchable there. The content validator checks that every account has exactly one text. Written by an AI assistant on the owner's authority, without a review by a qualified accountant; the texts hold no figures and no legal references.
* When a kontering is graded "Fel konto" or "Kontot är av fel slag", Vad som blev fel now names the account chosen and the account that fits, and what each is used for ("Du valde 6230 Datakommunikation. Här passar 6110 Kontorsmateriel."), in Övningar, lessons, Repetition, exam results and the simulator. The comparison is made in the service after grading, with accepted alternative accounts counted as right; the grader and its codes are unchanged.
* Four resonemang exercises in lesson M1 L4 on choosing an account (m1.l4.e6 to e9), for accounts no exercise used before: 6212 against 6230, 5800, 8410 against the loan on 2350 and the bank fees on 6570, and 1910 against 1930. 155 exercises in all; the module exam and the slutprov draw from the larger pool of skill A3.
* Beräkning feedback draws the calculation as a chain of boxes, the figures a step starts from, the operation and the result, adapted from the formula chains of the ekonomistyrning app (`ui/components/calc_chain.py`). The steps and figures are the recipe's own; the sentences stay in the feedback for the AI tutor.
* Simulator, Rapporter: a "Mot facit" tab compares the learner's books with the correct bookings of the same documents, first the accounts whose balance differs, which also catches a wrong account inside one report line, then the report lines that differ, each with a bar for the difference; and under the balansräkning, every line from ingående balans to now with the change and two bars on one scale, adapted from the bar tables of the ekonomistyrning app.
* Översikt: the key figure "Rätt svar, 7 dagar" with the change from the week before as an arrow and in words; the nivå tile shows the XP under the level.
* Services, read only: `practice.calc_steps`, `services/accounts.py` (`uses`, `mixups`), `simulator.reports` with `balance_changes` and `comparison`, and the week's right answers in `profile.overview`, all built from existing data or by engine functions.

### Interface redesign, phase 6: verification (U6.1 to U6.4)

Checked
* Every page loaded at 1440, 1024, 768 and 390 pixels, in Swedish and English, for a new learner and for a learner with history, a half booked month with a rättelse, a passed and a failed exam: no error and no sideways page scroll (U6.1).
* The accounting is unchanged: the diff against `7328c11` over the engine, learning, simulator, model and storage code, the content and the hand calculated tests is empty; 90 tests pass, the content validator reports 0 problems, and `scripts/simulate_month.py` books January and February (U6.2).

Documentation
* Methodology: the design system with its contrast table (section 2.8), the components (3.4), the exercise grid, reference pages, Kompetensprofil and simulator page (3.8, 3.9), two interface limitations instead of the grid placeholder that Streamlit 1.68 fixed (6.6), and the redesign with its decisions and the open work outside it (new section 7.3; the reviews are now 7.4). The working plan `docs/UX_UI_MODERNIZATION_PLAN.md` is removed, as it said it would be; code comments point to the methodology instead (U6.3).

### Interface redesign, phase 5: progress and reference pages (U5.1 to U5.4)

Changed
* Kompetensprofil: the two role targets first, each as a panel with a bar and the skills still missing by name; then every skill grouped by module in tables that line up, with the state as a shape and a word (Befäst has its own ringed mark), the share right as a small bar, attempts, the day last practised and the next repetition with the successful repetitions so far; then the passed exams. The rules for Kompetent and Befäst are under "Så använder du sidan" (U5.1).
* Services, read only: each skill in the competence profile carries its next repetition and its successful repetitions, which the service already read (redesign plan section 7.2 item 2, decision D1) (U5.1).
* Prestationer: nivå, XP and the XP left to the next level as three figures with a bar toward the next level; the märken as a quiet two column list with what each one asks for and its state in words instead of ★ and ☆; the nivåer as a table with the reached ones marked (U5.2).
* Reference pages on one layout: a search field, a filter where it helps and a count. Regelbibliotek: each entry starts with the gold rule reference and a row with source, lagrum, normtyp and the check date, then the explanation, example and practice as a definition list. Konteringsguide: each entry reads as a worked example, Affärshändelse, Verifikation, then Regel och lektion. Kontoplan: one compact table with a section row per kontoklass, account numbers in the tabular font and a kontoklass filter. Ordlista: a letter index that stays at the top while scrolling and jumps to each letter, and the terms as a definition list with the English term beside each (U5.3).
* Inställningar in three sections, Språk, Spara och fortsätt and Börja om; Återställ simulatorn and Radera min progression sit apart in a marked panel and each asks for confirmation in a dialog instead of a checkbox. Om appen och integritet is a reading page with serif text (U5.4).
* 13 English texts no page uses any more are removed.

### Interface redesign, phase 4: the bookkeeping simulator (U4.1 to U4.7)

Changed
* The simulator opens with an overview strip: the company, the period, the simulator's date, uppdrag done, documents left, verifikationer and rättelser, and a bar for the documents booked right. On Uppdrag the month's next step is the view's one primary action: the earliest document not booked, then the bankavstämning once every bank document is booked, then a document booked wrong, and finally the month's result (U4.1).
* Uppdrag is a numbered workflow list with each mission's status as a shape and a word (Klart, Pågår, Väntar) and its action. The month's summary shows the result as a chart, the resultaträkning and the balansräkning as report tables and the share right per skill as bars. "Börja om med nya siffror" asks for confirmation in a dialog (U4.2).
* Inkorg: a table with date, type, document, counterparty, amount, status and verifikation, with the open document's row selected; choosing a row opens the document. Filters Alla, Nya, Bokförda and Rättade carry their counts, and the toolbar shows "Inkorg (n nya)" (U4.3).
* Booking workspace: the document on the left with its type, counterparty, date, amount and status, the verifikation on the right. A missing text or a date outside the month is explained right under those fields, and other refusals above the rows; an empty text is pointed out before booking. Beside a document the grid uses narrower columns, so debet and kredit stay in view, and its totals row follows them (U4.4).
* Rättelse: a booked document shows whether it is right and one primary action, "Rätta verifikationen" when it is wrong and "Nästa dokument" when it is right; the rättelse form opens on demand. A corrected document shows the original and its rättelser side by side with their links, and their combined effect per account, which is what is graded (U4.5).
* Bankavstämning: the kontoutdrag's closing balance, the bank account's balance and the difference as three figures; the kontoutdrag shows every line with the amount before the text, beside the bank account in the huvudbok, then the bookings and the form (U4.6).
* Reports: every report starts with one sentence on what it is for, rows are marked as section, subtotal and total rows, and negative amounts have a real minus sign. The resultaträkning has a bridge chart from intäkter to periodens resultat, the balansräkning the accounting equation above one table with a section per side, and the momsrapport a chart of utgående against ingående moms above the fält grouped as on the form. The tabs, toolbar and tables' controls are left out when printing (U4.7).
* Services, read only (redesign plan section 7.2 items 1, 5 and 7, decision D1): each Inkorg item carries the total the document shows; `simulator.overview` gives the counts and the next step in one call; `simulator.correction_view` gives a corrected document's verifikationer and their combined effect, built by `voucher_view`; report lines, the resultaträkning's totals and the momsrapport carry their amounts in öre for the charts, next to the formatted text (U4.1, U4.3, U4.5, U4.7).

Fixed
* The empty account cell of the verifikation grid no longer shows Streamlit's grey "None": Streamlit 1.68's `placeholder` leaves it empty (methodology section 6.6) (U4.4).

### Interface redesign, phase 3: learning experience (U3.1 to U3.7)

Changed
* Exercise workspace: every exercise (Övningar, lessons, Repetition, Dagens utmaning, and the items of Prov and Placeringstest) has the same fixed regions: Uppgift in the reading font, the underlag, Ditt svar, then the tip and the buttons, and Återkoppling. The verifikation grid has a totals row under the debet and kredit columns, sized like the grid's own columns, with the balance indicator under it; the grid's help text moved below the totals (U3.4).
* Övningar shows the skill's state, share right and next repetition as one quiet strip instead of three large tiles above the exercise (U3.4).
* Lesson list: each module has a serif heading, its description and a progress bar, and each lesson is one row that opens it, with its state in words ("Klar", "Inte klar"), so a module no longer needs three rows per lesson on a phone (U3.1).
* A lesson shows one step at a time instead of four tabs. A step control marks the done steps (Förklara and Visa once visited, Gör once an exercise of the lesson is right, Kontroll once the lesson is done) and a line of text names them; every step ends with "Föregående steg" and "Nästa steg". An answer typed but not graded is not kept when the learner changes step, and the lesson says so; graded results are kept, as before (U3.2, decision D9).
* Visa step: the worked example in one reading order with serif section headings, and the accounting equation, summa tillgångar equal to summa eget kapital och skulder, above the effect tables (U3.3).
* Prov: the list is one compact row per exam with its size and state; "Öppna" leads to a start screen with the facts (tasks, pass mark, best result, attempts) and the rules, and "Starta provet" as its one primary action. During the exam a row of numbered links jumps to each task, every task sits in its own panel, and "Avbryt provet" asks for confirmation. The result shows the score, right and wrong per skill as bars, and every task in an expander, open when the answer was wrong. Grading, storing and the 80 procent threshold are unchanged. On a phone the exam and the result no longer scroll sideways: a wide table scrolls inside its own box (U3.6).
* Placeringstest: the same start, progress and result pattern as Prov (U3.6).
* Services, read only: each exam and placeringstest item result carries its skill id and name, taken from the graded exercise, for the result per skill (redesign plan section 7.2 item 3, decision D1) (U3.6).
* Repetition is a planner: today's skills with "Starta repetitionen" as the one primary action, then the next six days as a timeline with the skills planned for each day and every skill's successful repetitions. With one skill due the text now reads "en färdighet" instead of "1 färdigheter" (U3.7).
* Services, read only: `practice.repetition_plan` gives the skills by due date for today and the next six days, with successful repetitions, from one query of the skill states (redesign plan section 7.2 item 4, decision D1) (U3.7).
* Feedback panel: the heading is larger, "Vad som blev fel" weighs most, "Rätt hantering" sits in its own box, the rule is a gold rule reference with a link to the source, and the tip is quiet. The five parts and their order are unchanged (U3.5).

### Interface redesign, phase 2: navigation and Översikt (U2.1 to U2.3)

Changed
* Översikt for a new learner: one recommended way in as the page's only primary button, in a highlighted panel (the lesson the placeringstest suggested, otherwise the first lesson, which now opens directly); "Jag har erfarenhet" and the placeringstest as quieter links under "Andra vägar in"; Dagens utmaning as an optional row with a secondary button (U2.2).
* Översikt for a returning learner: "Fortsätt där du slutade" with the recommended next step as the only primary button; four smaller key figures that sit two across on a phone instead of four stacked tiles; progress bars per module; the weakest skills with a bar for the share right and an "Öva" button each; and a 30 day calendar grid of activity, drawn in HTML instead of the Plotly bar chart, with a sentence giving active days, right and wrong answers. The grid's shading thresholds and the summary are counted in the page from the service's day rows; no service changed. On a phone the content now starts below Streamlit's fixed header instead of under it (U2.3).
* Sidebar: the wordmark at the top, Översikt on its own without the "Hem" label, group labels in small capitals in a quieter colour, and the active page marked by a white bar, a lighter row and semibold text, styled on the `aria-current="page"` that Streamlit sets, so screen readers get it too. The footer starts with the language switch and ends with "Om appen och integritet" and the error report links as one text row instead of buttons (U2.1).

Fixed
* A typed or shared `/oversikt` address no longer shows "Page not found": Streamlit serves the default page at the root and reserves its own path without serving it, so the home page now reserves `hem` and a hidden page at `oversikt` passes on to the root, keeping the sparkod (U2.1).

### Interface redesign, phase 1: design foundation (U1.1 to U1.4)

Changed
* A new visual identity from design tokens: parchment background, white panels, ink text, one blue for actions and links, gold kept for rule references, and green, amber and red only for right, incomplete and wrong. Every colour, size and space is a CSS variable built from `TOKENS` in `ui/theme.py`; the stylesheet uses only the variables, which removes the `UP031` lint exception. `.streamlit/config.toml` carries the same palette, so Streamlit's own widgets, messages and the dark sidebar follow it without overrides. Every text colour is 4.5 to 1 or more against its background, and input, checkbox and radio edges are 3 to 1 (U1.1).
* Focus is always visible (a 2 pixel outline), motion is turned off for learners who ask for reduced motion, and printing shows only the content in black on white. Streamlit's Deploy button is hidden (`toolbarMode = "minimal"`). Rules that style Streamlit's own markup are collected in one marked block (U1.1).
* One place for interface labels used on several pages: the skill state names (once instead of three times) and the texts for refused answers, where the simulator's list extends the shared one (`ui/labels.py`). The placeholder page and its fallback in the navigation, no longer reached since every page is built, are removed with their 13 English texts; the menu is a plain list of pages (`navigation.MENU`), which the smoke test reads instead of the old placeholder list (U1.4).
* Typography: headings, the page title and lesson reading text in a system serif, the interface in Inter, amounts and account numbers in IBM Plex Mono. No new font files and no external font request (U1.2).

Added
* Shared layout primitives: `page_header` (eyebrow, serif title, lead and an optional "Så använder du sidan"), `section_heading`, `panel`, `stat_strip`, `notice` in four kinds, `status_mark` (a CSS shape beside a word), `progress_bar` with `role="progressbar"` (`ui/components/progress.py`), and `empty_state`, `error_state` and `confirm_dialog` (`ui/components/states.py`). `page_title`, `info_box` and `kpi_tile` keep their signatures, so every page works unchanged (U1.3).

### Interface redesign, phase 0: preparation (U0.1 to U0.4)

Fixed
* `ruff check .` passes again, so CI on `main` is green: `scripts/provenance_audit.py` splits a line over 100 characters and no longer uses the variable name `l`; the allow file is now closed after reading. The audit's behaviour is unchanged (U0.1).

Changed
* Streamlit is pinned to `~=1.68.0` in `pyproject.toml`, instead of any version from 1.60, because the planned redesign styles Streamlit's own elements and a deploy could otherwise install a release that was never checked. `pytest`, `ruff`, the content validator and `scripts/simulate_month.py` for January and February pass on Streamlit 1.68.0 and Plotly 7.2.0. `DEVELOPMENT.md` section 3 and methodology section 3.3 name the pinned version (U0.2).

Documentation
* `docs/UX_UI_MODERNIZATION_PLAN.md`: the plan for the interface redesign, revised after the history cleanup. New baseline commit for the accounting invariance check, references to `DEVELOPMENT.md`, two sidebar colour tokens that meet AA (the first version's group labels were 2.8 to 1), the path to the reference design system, decisions D8 (Streamlit version) and D9 (lesson stepper and typed input), a recommended order in two releases, and a list of related work outside the plan. The facts the plan relies on were checked in the running app on Streamlit 1.68.0: `aria-current="page"` on the active sidebar link, the visible Deploy button, the "Page not found" dialog on `/oversikt`, and the 17 theme keys (U0.3, U0.4).
* Methodology section 3.4 lists the plan as a working document, to be removed when the redesign is done.

### Documentation

Changed
* The documents are consolidated into one, `docs/METHODOLOGY.md`: the product specification (from the PRD), the architecture, how the accounting is verified (with the hand calculated February), the source log (källkontroll), the limitations, and a summary of the build plan and the three reviews. `docs/PRD.md`, `docs/ARCHITECTURE.md`, `docs/TASKS.md`, `docs/KALLKONTROLL.md`, `docs/LIMITATIONS.md`, `docs/HAND_CALCULATED_FEBRUARY.md`, `docs/REVIEW_DAY1_3.md`, `docs/REVIEW_D7.md` and `docs/REVIEW_V11.md` are removed; older entries below still name them as they were. Code and content comments, `DEVELOPMENT.md` and the README point to the new sections. The README drops the screenshot table, whose images were never added.

### Wave 1: quick wins (W1.1 to W1.6)

Added
* A notice at the top of every page after the first graded answer asks the learner to bookmark the page, since the progress lives in the address; "Jag har sparat länken" hides it for good (setting `bokmarke_dolt`) (W1.1).
* A finished lesson ends with "Nästa lektion" and "Öva på färdigheten". A new lesson opens on Förklara (W1.2).
* Exercises answered right are marked "(✓ rätt)" in a lesson's Gör picker and Kontroll headings, also after a reload (W1.3).
* Beräkning feedback shows how the amount is reached, for example "Arbetsgivaravgifter: bruttolön 52 800,00 kr × 31,42 % = 16 589,76 kr". The recipes return the steps from the same values as the key (`RecipeResult.steps`); no key and no calculation in the engine changed. One recipe test with hand calculated figures (W1.4).
* Klassificering feedback marks each item right or wrong, names the group chosen and the right group, and counts the items placed right. Grading is unchanged (W1.5).
* Each wrong alternativ in the 28 resonemang exercises has a short explanation in Swedish and English, shown under "Vad som blev fel" when it is chosen. The validator requires one for every wrong alternativ (W1.6).

### Wave 2: learning aids (W2.1 to W2.3)

Added
* Ordlista page under Praktik: the 94 terms of `ordlista.yaml` with search, grouped by letter in Swedish order. English definitions in `content/en/ordlista.yaml`, checked against the Swedish file by the validator. Two Swedish definitions now follow the wording of the D7 review ("de flesta svenska företag", "håller inne") (W2.1).
* Konteringsguide page under Praktik: 21 common transactions in seven groups, each with a short text, an example verifikation computed by its recipe, and links to its lesson and rule (`content/konteringsguide.yaml`, Swedish and English) (W2.2).
* T-konton: every verifikation view carries one T-konto per account; the lesson Visa step and the correct verifikation in the feedback show them (W2.3).
* Every worked example gives a reason for each row ("1510 Kundfordringar, debet: ..."), in Swedish and English (W2.4).
* Every lesson ends with three key points under the Kontroll step, in Swedish and English (W2.5).
* New exercise type `kedja`: two or three transactions in order, each with its own underlag and verifikation, generated by existing recipes and linked so a payment equals its invoice. Sixteen new avancerad exercises, so every skill has at least one: seven kedja tasks, five Hitta felet, two Kontering (one with an underlag that hides the moms rate for livsmedel) and one Resonemang for E1. The exercises grow from 133 to 149 (W2.6).
* E1 report reading: two recipes post a short month and read the engine's resultaträkning and balansräkning. Two new beräkning exercises in m6.l4 ask for the rörelseresultat (medel) and for the årets resultat missing from a balansräkning (avancerad), with the calculation steps in the feedback. The exercises grow to 151.

Changed
* A right kedja counts as a right kontering for the Kompetent rule and the märken, like a right Kontering exercise (W2.6).

Fixed
* The right alternativ was the first one in all 28 resonemang exercises, in practice and in exams. The order is now drawn from the instance seed; grading uses the content index, so it is unchanged (W1.6).

### Wave 3: larger improvements (W3.1 to W3.8)

Added
* Phone form for the verifikation: every grid offers "Tabell" or "Formulär, en rad i taget". The form has konto, debet and kredit with "Lägg till rad" and "Ta bort", gives the same rows to grading, and the row being written counts when the learner answers. The choice holds for every grid in the session (W3.1).
* Placeringstest under Lär: ten fixed items in course order (`content/placeringstest.yaml`), graded like a prov. The lesson after the last item in the unbroken run of right answers from the start is saved as the learner's starting point (setting `startlektion`); Översikt shows it to a new learner and the next step begins there. No attempt is stored, so mastery, XP and the svit do not change (W3.2).
* README: the exercise counts and the seven exercise types are up to date.
* Second simulator month, February 2026, published after the review of its hand calculation (now `docs/METHODOLOGY.md` section 4.4): 21 documents and a bankavstämning. February opens from January's reference solution for the same run, with a planted January misbooking to correct; January's skatteavdrag and arbetsgivaravgifter are paid to the skattekonto and charged by Skatteverket on 12 February. Moms follows the main rule, so January's moms (due 12 March) stays on 2650. The learner chooses the month in the simulator. New recipes `insattning_skattekonto`, `dragning_arbetsgivardeklaration` and `rattelse_kostnadskonto`, one test each (W3.3).

Changed
* Simulator: Förklara med andra ord under the feedback of a wrong booking or rättelse, with the same guard, budget and cache as in Övningar, shown only when the model is available (W3.4).
* Prov: every submitted attempt stores its answers in a new table `exam_answer`; under each exam the learner can open an earlier attempt and read every item with the answer given and the five part feedback, also after a reload (W3.5).
* `scripts/error_stats.py`: share right and the most common error codes per exercise from the stored attempts, aggregated per exercise only, with no learner id, sparkod or date; exercises with fewer than five attempts are left out (W3.6).
* Rapportera fel via e-post: with the owner's setting `REPORT_EMAIL`, a mailto link in the sidebar, on Om appen and under every exercise's feedback, with the page or the exercise id and seed filled in and no sparkod; nothing is stored (W3.7).
* English dates in English mode: "5 December 2026" on every page, in the feedback, the simulator's lists and reports, exam attempts and the activity chart; Swedish is unchanged, and the simulator's documents keep their Swedish dates. The opening verifikation's text is now "Ingående balanser" without a date (W3.8).
* Accounting engine: `reports.balance_sheet` takes Årets resultat from the result accounts' utgående balanser (`reports.result_to_date`) instead of the period's movements, so a month that opens with earlier months' results on the result accounts still balances. With no ingående balanser on the result accounts, as in January and in the D2.8 hand calculated month, the figure is the same as before. One new test in `tests/test_core.py` (W3.3).
* Simulator: the balansräkning caption says that Årets resultat is the result so far this year (W3.3).

## 1.0.0 (7 December 2026)

The first version, built in one week. A Swedish language Streamlit app for extern
redovisning with BAS-kontoplanen 2026: an accounting engine in integer öre with
moms by date, EU trade, payroll, depreciation, bankavstämning and reports; 25
recipes that compute every answer key; a deterministic grader with eleven error
codes and feedback in five parts; 20 lessons in six modules with 94 övningar and 39
kontroll items; a simulator month for Nordvik Kontorsmiljö AB; six module exams and
a slutprov; mastery, repetition, XP, nivåer and märken; 22 rule entries checked at
their official sources; an optional AI tutor behind a guard; and English as an
alternative language. Lessons and exams were reviewed and published on 7 December 2026.
Known gaps are in `docs/LIMITATIONS.md`.

### Day 7: review, English, polish and presentation (D7.1 to D7.5)

Added
* `docs/REVIEW_D7.md`: the content and accounting review, done by an AI assistant acting as the owner. Every recipe on five seeds checked by hand, every exercise answered with its key in both languages, every worked example rendered, all Swedish text read; nine findings, none in the engine or the recipes (D7.1).
* English content under `content/en`: all 20 lessons, the rule entries, the feedback texts, the exams, the modules, the skills and the märken. Swedish accounting terms, account names, law names and document contents stay in Swedish with the English meaning beside them. `scripts/validate_content.py` now checks every English file against its Swedish source, not only the lessons: the same structure, ids, recipes, parameters, answers and status, with only the text fields free to differ (D7.3).
* README in Swedish with an English summary, places for four screenshots, the architecture diagram, how keys are computed, how the AI guard works, the source checking routine and how to run the app. `docs/LIMITATIONS.md` rewritten for version 1.0 from PRD sections 15 and 16 and the gaps found during the week. Version 1.0.0 in `pyproject.toml` (D7.5).

Changed
* The nine review findings fixed in Swedish and English: the m1.l2 example text now matches its report effect (deductible moms reduces the debt to the state, not an asset); the livsmedel tips say the delivery date decides the rate; the upplupen kostnad exercises draw amounts of at least 7 000 kronor, the K2 limit the lesson names; four märken describe what their condition checks; five wording fixes. All 20 lessons and the seven exams set to status publicerad (D7.2).
* D7.4: with content published, Lektioner, Övningar, Prov and Dagens utmaning have content for a first time visitor. The verifikation grid on a phone stays a documented limitation; no form was built (D7.4).
* `docs/ARCHITECTURE.md` brought in line with the build: Streamlit 1.60 or later, the directory tree, Inställningar without a "Byt enhet" button, and the cleanup script for inactive learners marked as not built (D7.5).

### Day 6: AI layer, prov, dashboard and profile (D6.1 to D6.6)

Added
* `src/ra/llm`: model client (Hugging Face Inference Providers, token, model and provider from the environment or secrets, Qwen3-14B as default, thinking removed, 30 second timeout, cache of identical prompts), cleaning step, guard, budget (30 calls per session, a daily cap for the app) and the system prompt with the glossary; adapted from `utils/llm.py`, `utils/humanizer.py` and `utils/llm_budget.py` in the ekonomistyrning repository. Table `llm_usage` for the daily count, `services/ai.py` as the only way to the model, and one guard test (D6.1).
* "Förklara med andra ord" and "Fråga handledaren" under the feedback of practice exercises: `services/tutor.py` builds the facts from the exercise, the learner's answer and the grader's feedback; `ui/components/tutor.py` shows the labelled AI text or the reason there is none. `SubmitResult` carries the learner's answer as text lines (D6.2).
* "Nytt scenario" on Övningar: `llm/scenario_text.py` asks the model for a story as JSON and validates it, with a built in fallback; `services/scenarios.py` draws a new instance and keeps the story; the underlag shows the story's counterparty, situation and a detail after the recipe's own description. `ai.complete` for raw structured answers, and a temperature parameter in the client (D6.3).
* Prov: `content/prov` with six module exams and the slutprov, `learning/exams.py` (draw by seed with the skills taking turns, score with the pass mark), `services/exams.py` and the Prov page. An exam may name `kompetenser` as well as `ovningar`; the pool size check moved from the schema to the loader, which also refuses a published exam that draws from draft lessons. `practice.grade_item` grades an item without storing it, and each type's correct treatment now comes from one function shared by the graders; grading itself is unchanged (D6.4).
* Översikt and Kompetensprofil from `services/profile.py`; the start page keeps the welcome as the empty state for a new learner. Queries for attempts since a date and the last attempt per skill; `practice.progress_of` and `practice.skill_view_of` are now public for the profile service (D6.5).
* Prestationer with seven märken from `content/marken.yaml` derived by `learning/badges.py` (schema `Badge` with a `villkor`), and the nivåer; Inställningar with language, the sparkod link, "Återställ simulatorn" (a new seed through `simulator.reset`) and "Radera min progression", each with a confirmation; Dagens utmaning on Översikt, five exercises drawn from the date. `simulator.month_finished` checks every stored run (D6.6).

### Day 5: simulator (D5.1 to D5.5)

Added
* `content/scenario_nordvik` and `simulator/scenario.py`: Nordvik Kontorsmiljö AB with profile and redovisningsval, parties, three employees, the opening verifikation with open invoices, a calendar of 23 events for January 2026 and the kontoutdrag with two planted differences; loader with checks and the reference month per seed, run by the content validator (D5.1).
* Recipe `upplosning_forutbetald_hyra` (debet 5010, kredit 1710, 1790 accepted) with one test and its document template, for the month's rent paid in advance last month. No existing recipe or engine rule changed; `recipes.tax_withheld`, `recipes.sample_value` and `recipes.percent_text` are now public so the scenario uses the same rules as the exercises (D5.1).
* `simulator/documents.py`, `simulator/evaluate.py`, `services/simulator.py` and `scripts/simulate_month.py`: the Inkorg, grading of bookings and rättelser, reports from the stored verifikationer, and a script that books the reference month through the service (D5.2).
* Bokföringssimulatorn page: Inkorg, Bokför and Rättelse (D5.3).
* Uppdrag, bankavstämning and month summary with the badge "Månaden avslutad"; missions in `content/scenario_nordvik/uppdrag.yaml`; `scripts/simulate_month.py` now also reconciles the bank and checks the summary (D5.5).
* Simulator reports: verifikationslista, huvudbok per konto, råbalans, resultaträkning, balansräkning and momsrapport with balance indicators (D5.4).
* `practice.record_graded`: the attempt, XP, mastery and svit writes moved out of `practice.submit` unchanged, so the simulator follows the same rules. `format_date` moved to `core/formatting.py` (still exported from `services/formatting.py`). Storage queries for the run seed in the learner's settings and for adding and reading simulator verifikationer (D5.2).

### Day 4: content (D4.1 to D4.7)

Added
* `content/ordlista.yaml` (94 terms) and 22 rule entries in `content/regler`, each checked at riksdagen.se, bfn.se or skatteverket.se on 14 November 2026 (D4.1).
* `content/moduler.yaml` and the 20 lessons of modules M1 to M6, with 94 övningar and 39 kontroll items; all lessons are status utkast pending the owner's review (D4.2 to D4.6).
* Lektioner page with module progress and the Förklara, Visa, Gör and Kontroll steps; `services/lessons.py`; `ui/components/exercise.py` shared by Övningar, lessons and Repetition; `ui/components/report_effect.py` (D4.2).
* Optional lesson field `forenkling`, shown as a "Förenklat exempel" box (D4.5).
* Regelbibliotek, Kontoplan and Repetition pages; `services/reference.py`; `practice.due_skills` (D4.7).

Changed
* `practice.next_exercise` accepts no difficulty (any level), `practice.submit` takes the attempt context, and `practice.start_exercise` starts a named exercise. No change to grading or to the accounting engine.
* Övningar now draws its exercise with the shared component; behaviour unchanged.

Fixed after the day 4 review
* The Visa tab listed every report line with "+0,00 kr"; it now shows only the lines the verifikation changes (`Money` has no truth value, so the filter now tests `amount.ore`).
* Asking for a new exercise cleared the shown tip of every open exercise, so a later answer on another exercise could earn full XP after using its tip. Only the replaced instance is cleared now, and its stored result with it.
* "Ny uppgift" and Repetition's "Nästa uppgift" used a fragment rerun that fails when the fragment is drawn during a full run; both are click callbacks now.
* Repetition says when a session is capped at ten skills instead of dropping the rest silently.
* Modules, lessons and rule entries sort in natural id order, so m10 and bfl.10.1 will not land before m2 and bfl.5.7.
* The kontoplan source block is read through `core.chart.load_chart_source` with a typed error, not parsed in the services layer.
* The English sample lesson m3.l2 now matches the revised Swedish text and rule list.

### Day 3: learning engine and exercise interface (D3.1 to D3.6)

Added
* `learning/schemas.py`, `learning/loader.py` and `scripts/validate_content.py`: Pydantic content schemas, a loader with an English overlay and hidden drafts, and a validator that runs every recipe and the Swedish spelling guard; `content/kompetenser.yaml`, `content/regler/bfl.yaml`, `content/dokumentmallar.yaml` and the sample lesson `m3.l2` (D3.1).
* `learning/recipes.py`: 24 recipes with seeded parameters and accepted alternative accounts, one hand calculated test each (D3.2).
* `learning/grading.py` and `learning/feedback.py` with `content/feedback.yaml`: eleven error codes and the five part feedback (D3.3).
* `learning/mastery.py`, `learning/gamification.py`, `learning/documents.py` and `services/practice.py` with `services/views.py`: skill states, repetition, XP, levels, svit and the practice use cases (D3.4).
* `learning/hitta_felet.py` and `learning/avstamning.py` (D3.5).
* `ui/components` (verifikation grid and table, document viewer, feedback panel, statement, hint) and the Övningar page (D3.6).

Changed after the day 3 review
* Owner checks for D2.2, D2.5, D2.6, D2.8 and D3.2 completed with sources; the hand calculated month now has expected figures and the engine agrees on every line. 2820 added to the kontoplan as an accepted account for utlägg; the momsbetalning recipe is now the skattekonto debitering (debet 2650, kredit 1630).
* Mastery: a success before the due date no longer moves the due date, so daily practice can reach Befäst.
* The smoke test now loads every page in both languages and checks that every interface string has an English text; CI also runs the content validator. Streamlit minimum raised to 1.60 for `width="stretch"` and right aligned grid columns.
* Engine: `vat.report` and `vat.settlement` take optional period bounds by date, so a second month's momsomföring no longer counts the first month's moms. `settlement` can book a net to get back on 1650 Momsfordran through `refund_account`; the default is still 2650. Approved by the owner in the day 3 review; one test for each.
* Recipes: `forsaljning_faktura` and `kreditfaktura` accept the dated `livsmedel` code, so exercises can show the 6 procent rate that applies from 1 April 2026.

### Day 2: accounting engine (D2.1 to D2.8)

Added
* `core/money.py` and `core/voucher.py`: integer öre, percent half up, Swedish parsing, verifikation validation (D2.1).
* `content/kontoplan.yaml` with 58 accounts copied by script from BAS 2026 v 1.1, and `core/chart.py` (D2.2).
* `core/ledger.py`: append only journal, numbering per series, rättelser, huvudbok and råbalans (D2.3).
* `content/momssatser.yaml` and `core/vat.py`: rates by date including livsmedel 6 procent from 1 April 2026 to 31 December 2027, report and momsomföring (D2.4).
* Omvänd betalningsskyldighet for EU purchases and moms free EU sales, with their own report lines (D2.5).
* `content/parametrar.yaml` (arbetsgivaravgift 31,42 procent), `core/parameters.py`, `core/payroll.py` and `core/depreciation.py` (D2.6).
* `core/reconciliation.py` for bankavstämning (D2.7).
* `core/reports.py` and the hand calculated month in `tests/hand_calculated_month.md` (D2.8).

Changed
* `Money.percent` now computes with exact fractions instead of Decimal division. The rounding rule is unchanged (half up to whole öre, halves away from zero). Reason: moms inside a gross amount at 12 procent uses the rate 12/112, which Decimal cannot hold exactly, so a true half öre (for example 14 öre gross) rounded down. Found while writing `vat.split` (D2.4).

### Day 1: foundation (D1.1 to D1.5)

Added
* Repository, project scaffold, CI (ruff and pytest on every push) and the MIT licence (D1.1, D1.2).
* PostgreSQL driver `psycopg[binary]` as a dependency. It is required for SQLAlchemy to reach Supabase; recorded in `DEVELOPMENT.md` and `docs/ARCHITECTURE.md` section 3 (D1.2).
* Design system `ui/theme.py`, `t()` and the language switch in `ui/i18n.py`, English texts, self-hosted fonts, and `core/formatting.format_ore` with one test (D1.3).
* Six tables, database engine, queries and the anonymous learner with a hashed sparkod in `?kod=` (D1.4).
* Grouped navigation, start view, "Om appen och integritet", "Rapportera fel" link, `keep_warm.yml` and `requirements.txt` for Streamlit Community Cloud (D1.5).

Fixed during day 1
* The learner was lost on page switches: Streamlit can drop query parameters when the page changes, and a missing `kod` created a new learner. `get_or_create` now writes the code from session state back into the address (D1.5).
* Fonts: the Streamlit widgets and headings used Streamlit's own font. The self-hosted Inter and IBM Plex Mono are now registered as `[[theme.fontFaces]]` in `.streamlit/config.toml` (D1.5).
* The "Rapportera fel" button in the sidebar showed white text on white; it now has a transparent background with a light border (D1.5).
* The sidebar label style also capitalised the radio options; it is now limited to the widget heading (D1.3).
* Licence metadata in `pyproject.toml` moved to the current SPDX form, which removed a setuptools warning (D1.2).
