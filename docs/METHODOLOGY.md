# Methodology: Redovisningsakademin

**Version:** 1.1, 9 December 2026
**Owner:** Mustafa (GitHub: Maibra23)

This is the one reference document for the app: what it is meant to do, how it is built, how its accounting is verified, which sources every rate and rule comes from, what it does not do, and how it was planned and reviewed. It replaces the earlier separate documents (PRD, ARCHITECTURE, TASKS, KALLKONTROLL, LIMITATIONS, the hand calculated February and the three review reports); their key points are kept here. The working rules for code and language are in `DEVELOPMENT.md`, and every change is in `CHANGELOG.md`.

## Contents

1. [The app in numbers](#1-the-app-in-numbers)
2. [Product specification](#2-product-specification)
3. [Architecture](#3-architecture)
4. [How the accounting is verified](#4-how-the-accounting-is-verified)
5. [Source checks (källkontroll)](#5-source-checks-källkontroll)
6. [Limitations](#6-limitations)
7. [How the app was built and reviewed](#7-how-the-app-was-built-and-reviewed)

## 1. The app in numbers

| Part | Version 1.1 |
|---|---|
| Modules, lessons, skills | 6 modules, 20 lessons, 19 skills, two role targets |
| Exercises | 116 övningar and 39 kontrollfrågor, 155 in all, of seven types |
| Exams | one per module (8 items) and a slutprov (20 items), pass mark 80 procent |
| Placeringstest | 10 fixed items in course order |
| Recipes | 30, every one with a test of hand calculated figures |
| Rule entries | 22, each with an official source and a check date |
| Kontoplan | 59 accounts from BAS-kontoplanen 2026, each with a sentence on what it is used for |
| Ordlista, konteringsguide | 94 terms; 21 common transactions with an example verifikation |
| Simulator | Nordvik Kontorsmiljö AB, January (23 documents) and February 2026 (21 documents), each with a bankavstämning; December 2026 (8 documents, utkast) |
| Languages | Swedish; English as an alternative for interface, lessons, rules, feedback and exams |
| Tests | 90 in version 1.1; 130 with phase 1 of version 2.0; 155 with phase 2; 166 with December and phase 3 (pytest), plus ruff, the content validator, `simulate_month.py`, `simulate_year_end.py` and `simulate_own_books.py` in CI on every push |
| Version 2.0, phase 1 (status utkast, shown only with `RA_SHOW_DRAFTS=1`) | 3 modules (M7 to M9), 8 lessons, 8 skills, a third role target, 61 exercises, 3 exams, 11 more recipes (41 in all), 16 more rule entries (38), 12 more accounts (71), the bokslut workspace for Nordvik 2026, and Inkomstdeklaration 2 from Skatteverket's field lists |
| Version 2.0, phases 2 and 3 (status utkast, shown only with `RA_SHOW_DRAFTS=1`) | Phase 3: 3 modules (M12 to M14), 3 lessons, 3 skills, 24 exercises, 3 exams, 6 more recipes (61 in all), 7 more rule entries (58), 9 more accounts (94), nyckeltal and kassaflödesanalys in the bokslut workspace. Phase 2: | 2 modules (M10, M11), 4 lessons, 4 skills (the role target Redovisningsekonom (K2) now needs 31), 40 exercises, 2 exams, 14 more recipes (55 in all), 13 more rule entries (51), 14 more accounts (85), kundreskontra and leverantörsreskontra in the simulator, and the bokslut from the learner's own books |

## 2. Product specification

### 2.1 Vision and audience

Redovisningsakademin is a free, open, Swedish language training app for extern redovisning. A learner books real looking documents for a simulated Swedish aktiebolag, is told exactly what was wrong and which rule applies, and sees proof of what they can do. In one sentence: practise Swedish bookkeeping the way it is done at work, with the baskontoplan (BAS), moms and löner, and with feedback that teaches.

The problem it answers: courses and textbooks explain theory but give few repetitions with feedback, vendor guides teach where to click but assume you know the entry, and quiz apps test recognition rather than the ability to produce a verifikation from an invoice. No free resource without registration combined documents, booking, moms, löner, reports and rule references in one place.

Audience: the career changer (academic background, little hands on bookkeeping, applying for accounting roles; the primary group), the beginner (needs every term explained) and the professional (knows daily entries, wants to train moms, löner and månadsbokslut). The app is also a portfolio piece, so it must read well to an employer: correct accounting, clear Swedish, restrained design and honest limits.

Access: anyone with the link uses everything. No login, no account, no personal data. Progress is saved under a random sparkod in the page address, so a bookmark brings the learner back and the same link works on another device.

### 2.2 Language and accounting standard

* Swedish is the language of the interface and the content: full use of å, ä and ö, compounds written as one word, terms from one glossary (`content/ordlista.yaml`), short sentences, the learner addressed as "du". The English term appears once in parentheses when a concept is introduced. Dashes are not used as punctuation; a hyphen only where Swedish spelling needs it (T-konto, BAS-kontoplanen).
* English is an alternative language, chosen with a switch. Account names, document contents, law names and Swedish accounting terms stay in Swedish with the English explanation beside them, because the working language of Swedish bookkeeping is Swedish.
* BAS is the chart of accounts everywhere. Numbers and names come from the official BAS publication, never from memory. The reference company is a small aktiebolag under K2, using faktureringsmetoden, a calendar year and monthly moms.

### 2.3 Learning design

* **Four questions.** Every lesson has the fields Vad (what it is), Varför (its purpose), Hur (the procedure and the entry) and När (when it applies and when it does not).
* **Lesson loop.** Förklara (short text), Visa (one worked example with the document, the entry, a reason for every row, T-konton and the effect on the reports), Gör (exercises with new numbers each time) and Kontroll (a check without tips), ending with three key points and the next lesson.
* **Exercise types.** Kontering (build a verifikation from a document; the core type), Beräkning (moms, avskrivning, nettolön, arbetsgivaravgifter, report figures), Klassificering (place items in groups), Hitta felet (correct a booked verifikation with one planted error), Avstämning (compare a kontoutdrag with the bank account and book what is missing), Resonemang (choose the right justification) and Kedja (two or three linked transactions in order).
* **Feedback in five parts** on every answer: what was wrong, why, the correct treatment, the rule with its source, and a tip. The grader recognises common errors (debet and kredit swapped, moms on the gross amount, wrong momskonto, cost booked as an asset and others) and words the first two parts from the error.
* **Mastery is shown, not granted.** Per skill: Ej påbörjad, Övar, Kompetent, Befäst. Kompetent needs at least 5 graded attempts and at least 80 procent right over the latest 8 without tips, including one kontering. Befäst needs two successful repetitions on later days. Reading a lesson gives nothing.
* **Repetition.** Practised skills come back after 1, 3 and 7 days.

### 2.4 Curriculum and exams

Six modules, 20 lessons and 19 skills (`content/moduler.yaml`, `content/kompetenser.yaml`):

| Module | Content | Skills |
|---|---|---|
| M1 Grunderna | Extern redovisning, bokföringsekvationen, debet och kredit, baskontoplanen | A1 Bokföringsekvationen, A2 Debet och kredit, A3 Baskontoplanen |
| M2 Regler för bokföringen | Bokföringsskyldighet, verifikationens innehåll, rättelser, arkivering, normhierarkin | A4 Verifikationen och löpande bokföring, B5 Rättelser |
| M3 Löpande bokföring | Försäljning och inbetalning, inköp och utbetalning, bank, kort och utlägg, inventarier och avskrivning | B1 Kundfakturor, B2 Leverantörsfakturor, B3 Bank, kort och utlägg, B4 Inventarier och avskrivningar |
| M4 Moms | Grundprincipen och skattesatserna, moms i bokföringen, handel med EU, momsavstämning och momsredovisning | C1 Utgående och ingående moms, C2 Skattesatser, C3 Momsavstämning, C4 Moms vid handel med EU |
| M5 Löner | Löneverifikationen, arbetsgivaravgifter, skattekontot, arbetsgivardeklarationen | L1 Löneverifikationen, L2 Arbetsgivaravgifter och skattekonto |
| M6 Månadsbokslut och rapporter | Bankavstämning, periodiseringar, råbalans och felsökning, resultaträkning och balansräkning | D1 Periodiseringar, D2 Råbalans och felsökning, D3 Bankavstämning, E1 Resultaträkning och balansräkning |

Every skill has at least one avancerad exercise. The role view groups the skills under two targets: Ekonomiassistent (A1 to A4, B1 to B3, C1, C2, D3) and Redovisningsassistent (all 19).

**Version 2.0, phase 1 (status utkast).** Three modules build on the six above, for the accountant of a smaller aktiebolag under K2. They are hidden until a qualified reviewer has read them (section 6.2): modules, skills and the role target carry `status: utkast` like lessons, and the loader hides them with the lessons that train them.

| Module | Content | Skills |
|---|---|---|
| M7 Bokslut | Avstämningar and lagerinventering, avyttring av inventarier, årets resultat and the next räkenskapsår | F1 Avstämningar och värdering vid bokslutet, F2 Bokslutsposter, F3 Årets resultat och nästa räkenskapsår |
| M8 Årsredovisning enligt K2 | The parts and form of the årsredovisning, förvaltningsberättelse, noter, resultatdisposition and underskrifter | G1 Årsredovisningens delar och form, G2 Förvaltningsberättelse, noter och resultatdisposition |
| M9 Bolagsskatt och inkomstdeklaration | Skattemässiga justeringar, periodiseringsfond and bolagsskatt, Inkomstdeklaration 2 | H1 Skattemässiga justeringar, H2 Periodiseringsfond och bolagsskatt, H3 Inkomstdeklaration 2 |

Every new lesson has at least three exercises, at least one of them a beräkning, and a Kontroll of two items. The role target Redovisningsekonom (K2) needs all 27 skills at Kompetent, so it is reached only through graded attempts in exercises, exams, the simulator and the bokslut workspace, never through XP; the nivå of the same name needs it (section 2.6). Levels and role targets are the app's own assessment and no qualification, as the app says on Prestationer, Kompetensprofil and Om appen.

Exams: one per module (8 items drawn so every skill of the module appears) and a slutprov (20 items across all 19 skills). No tips and no AI help before submission, feedback after it, pass mark 80 procent, result and answers stored. A placeringstest of ten items suggests where a new learner should start, without changing mastery.

The Regelbibliotek holds the rule entries the lessons cite, from Bokföringslagen (1999:1078), Mervärdesskattelagen (2023:200), Skatteförfarandelagen (2011:1244), Årsredovisningslagen (1995:1554), Inkomstskattelagen (1999:1229), Bokföringsnämnden and Skatteverket. Each entry has the name, chapter and section, a plain explanation, an example, the type of norm, an official source link and the date it was checked.

### 2.5 Simulator

The learner is the accountant of Nordvik Kontorsmiljö AB, a fictional company in Sundsvall selling office furniture and ergonomics services, with three employees.

* **Inkorg:** the month's documents arrive in date order: kundfakturor, leverantörsfakturor, kvitton, bank events, lönespecifikationer, a hyresavi, EU purchases and sales, and in February payments to the skattekonto and a rättelse.
* **Bokför:** the learner builds the verifikation. An unbalanced entry is refused with an explanation, as in real systems.
* **Rättelse:** a booked verifikation cannot be edited; it is corrected with a new verifikation that refers to the old one.
* **Rapporter:** verifikationslista, huvudbok, råbalans, resultaträkning, balansräkning and momsrapport, always computed from the learner's own entries.
* **Bankavstämning:** the kontoutdrag is compared with the bank account in the huvudbok; two planted differences are found and booked.
* **Månadens avslut:** löner with arbetsgivaravgifter, avskrivning, a förutbetald kostnad, and momsavstämning with omföring to 2650.
* **Two months:** February opens from January's reference solution for the same run. Every booking gets the five part feedback, and a reset gives new amounts.

**Bokslut workspace (version 2.0, phase 1, status utkast).** The page Bokslut och årsredovisning takes Nordvik from the preliminary råbalans on 31 December 2026 to a finished årsredovisning and Inkomstdeklaration 2, in five steps: Avstämning (every balance account against its underlag outside the books: the kontoutdrag, the skattekonto statement, the reskontror and the inventering; each difference is a bokslutspost), Bokslutsposter (ten verifikationer booked in order: avskrivning, an avyttring found as an unclear payment, the lagerförändring, ränta on the skattekonto, an upplupen and a förutbetald kostnad, the momsomföring, the periodiseringsfond, the skatt and årets resultat; every booking that balances is stored, a wrong one is put right with a rättelse, and the momsomföring, the periodiseringsfond, the skatt and årets resultat get their keys from the learner's own books), Årsredovisning (förvaltningsberättelse with flerårsöversikt, förändringar i eget kapital and resultatdisposition, resultaträkning and balansräkning with jämförelsetal, noter and underskrifter, all from the learner's books; the learner fills in medelantalet anställda, who signs and what is balanserat i ny räkning, and ten checks show what is missing or does not agree), Skatt och INK2 (INK2R filled in from the books, INK2S filled in by the learner and checked field by field) and Nästa år (the utgående balanser carried into 2027 once årets resultat is booked). The hand calculated bokslut is in section 4.5.

### 2.6 Gamification

Points follow demonstrated skill only.

* **XP** per graded first attempt by difficulty (Grund 10, Medel 20, Avancerad 35): full when right without tips, half otherwise, none after the solution has been shown.
* **Nivåer:** Praktikant, Bokföringsbiträde, Ekonomiassistent, Redovisningsassistent, Avancerad nivå, at 250, 750, 1 500 and 3 000 XP (the thresholds are the app's own choice). Ekonomiassistent needs the skills of its role target at Kompetent, and Redovisningsassistent and Avancerad nivå those of Redovisningsassistent. The highest level was called Redovisningsekonom until 18 December 2026; it was renamed because the course has no bokslut, årsredovisning or skatt, so a professional title would promise more than it covers. In English mode the level names carry an English gloss. The Prestationer, Kompetensprofil and Om appen pages, and the README, say that levels, role targets and Kompetent are the app's own assessment and not a qualification, certification or authorisation.
* **Svit:** days in a row with at least one graded activity.
* **Märken:** seven badges for competence events, for example "Första balanserade verifikationen", "Månaden avslutad" and "Godkänt slutprov".
* **Dagens utmaning:** five mixed items chosen from the date, the same for everyone.

### 2.7 AI layer

A language model (Qwen3-14B through Hugging Face Inference Providers) does two kinds of job well and is kept away from two others.

* **Used for:** explaining a graded mistake in other words, answering questions about the current exercise from the facts it is given, and writing the story around a new practice exercise ("Nytt scenario").
* **Never used for:** grading (the deterministic grader alone decides right and wrong) and writing rules, rates, accounts or keys.
* **Safeguards:** every answer passes a guard that rejects any amount, account or legal reference not in the facts; the built in feedback is always shown; model text is labelled "Förklaring skapad av AI"; there is a cap per session and per day and a cache for identical prompts; with no token the app works fully and the AI buttons are hidden.

### 2.8 Navigation and design

* **Översikt** on its own at the top, without a group label. It is the default page, served at the root address; the address `/oversikt` passes on to it.
* **Lär:** Lektioner, Övningar, Repetition, Prov, Placeringstest.
* **Praktik:** Bokföringssimulatorn, Regelbibliotek, Konteringsguide, Kontoplan, Ordlista.
* **Min utveckling:** Kompetensprofil, Prestationer, Inställningar.

One main action per screen; verifikationer always in the same table with konto, kontonamn, debet, kredit, totals and a balance indicator (or a form with one row at a time on a phone); amounts right aligned in the tabular font in Swedish format; colour only for meaning, always with text or an icon; no animation beyond progress indicators.

**Design system (since the interface redesign, section 7.3).** Every colour, font, size and space is a token in `ui/theme.py` (`TOKENS`), rendered once as CSS variables; the stylesheet uses only the variables, and `.streamlit/config.toml` carries the same palette for Streamlit's own widgets. Parchment background, white panels, ink text, one blue for actions and links, green only for right answers and balanced verifikationer, amber for incomplete, red only for real errors, and gold only for a rule or legal reference. Headings and reading text are in a system serif, the interface in Inter and amounts and account numbers in IBM Plex Mono. Every page starts with an eyebrow, a serif title and a lead, and pages whose controls need it have "Så använder du sidan". Every status is a CSS shape beside a word, every progress bar has `role="progressbar"` and its count in text, focus is always visible, motion is off for learners who ask for reduced motion, and printing shows the content in black on white. Charts are drawn in HTML and CSS with every amount in text beside its bar: the activity grid on Översikt and the week's right answers against the week before, the bridge from intäkter to periodens resultat, the moms chart, the balansräkning from ingående to utgående balans and the comparison with facit in the simulator, the calculation chain in beräkning feedback, and bars for skills and modules. Contrast, measured with the WCAG 2.1 formula:

| Token | Value | Use | Contrast |
|---|---|---|---|
| `--ink` | `#1A2332` | Text and headings | 14.8 on bg, 15.8 on panel |
| `--muted` | `#6B6459` | Metadata, captions, labels | 5.5 on bg, 5.9 on panel |
| `--blue` | `#2C5F8A` | Actions, links, focus | 6.3 on bg, 6.8 on panel |
| `--gold-text` | `#8A6608` | Rule references | 4.9 on bg, 5.3 on panel |
| `--control-line` | `#8F877A` | Edges of inputs and checkboxes | 3.3 on bg, 3.55 on panel |
| `--success` | `#2E7D4F` | Right, balanced | 5.05 on panel, 4.65 on its bg |
| `--warning` | `#8A6914` | Incomplete, missing | 4.8 on its bg |
| `--error` | `#B3402A` | Real errors | 5.7 on panel, 5.0 on its bg |
| `--sidebar-muted` | `#94A3BB` | Sidebar labels | 6.4 on the sidebar `#0B1F3F` |

### 2.9 Requirements and quality

| Id | Requirement |
|---|---|
| R1 Access | A new visitor reaches a first exercise in two clicks; reopening the bookmarked address restores progress. |
| R2 Lessons | Every lesson has the four fields, a worked example, exercises and a check. |
| R3 Grading | Kontering accepts any row order and declared alternative accounts; wrong answers show the five parts. |
| R4 Engine | Unbalanced entries are refused; reports derive only from booked entries; tillgångar equal eget kapital plus skulder after every entry; rates are data with dates. |
| R5 Simulator | Each month can be completed; corrections create linked verifikationer; reports update at once. |
| R6 Mastery | States change only through graded attempts; the profile shows state, accuracy and attempts per skill and progress toward both role targets. |
| R7 Rules | Every entry has a source and a check date; every rule cited in a lesson exists. |
| R8 AI | No model output that failed the guard is shown; the app is fully usable with the model off. |
| R9 Swedish | Correct å, ä and ö and glossary terms in all learner text. |
| R10 Notice | Pages with legal or tax content say the material is educational and not professional advice. |
| R11 Exams | Module exams and the slutprov can be taken without help before submission; results are stored and shown. |
| R12 English | With English chosen, no interface string is untranslated and every lesson has an English version. |

Quality: exact money in integer öre; an engine independent of Streamlit and the database; content as data files; a small, focused test set; responses within about a second after a warm start; no personal data and no trackers.

### 2.10 Roadmap and risks

Roadmap for version 2.0 (the owner's brief of 18 December 2026, assessed and ordered the same day). Each phase is finished with working accounting logic, exercises, reports and tests before the next starts; nothing that looks finished to a learner is left half built.

| Phase and part | Status | Depends on | Accepted when |
|---|---|---|---|
| 1. Bokslut under K2 (M7, the workspace) | Built, status utkast | Version 1.1 | Lessons validate with keys from recipes; the workspace's reference bokslut agrees with the hand calculation in section 4.5; `simulate_year_end.py` passes in CI; a qualified reviewer has read it |
| 1. Årsredovisning under K2 (M8, the workspace) | Built, status utkast | Bokslut | Every part of a K2 årsredovisning for a small aktiebolag from the learner's books, with jämförelsetal, and checks for a balansräkning that does not balance, missing bokslutsposter, årets resultat, jämförelsetal, notes, underskrifter and resultatdisposition; reviewed |
| 1. Bolagsskatt and INK2 (M9, the workspace) | Built, status utkast | Bokslut | Skatt from dated parameters with verified sources; INK2R, INK2S and 1.1 from Skatteverket's field lists, INK2S checked against the books; reviewed |
| 1. Competence profile | Built: eight skills, the role target Redovisningsekonom (K2) and its nivå, hidden while drafts | Phase 1 content | The role target needs every skill at Kompetent; the nivå is never reached through XP alone |
| 2. Kundreskontra and leverantörsreskontra (M10, the simulator) | Built, status utkast: the reskontror with due dates and the avstämning in the simulator; partial payments, credit notes, befarade and konstaterade kundförluster, påminnelseavgifter and dröjsmålsränta as recipes and lessons; the förseningsersättning as a rule only (section 6.3) | Phase 1 | Open items per customer and supplier with due dates, partial payments, credit notes, påminnelser, befarade and konstaterade kundförluster (sources for moms on kundförluster checked first), and avstämning against 1510 and 2440 in the simulator |
| 2. The simulator from the learner's own books | Built, status utkast: December 2026 is a booked month that opens from the bokslut's råbalans minus its own bookings; the bokslut can start from the learner's January, February and December with March to November given (section 6.4) | Reskontror | A later month can open from the learner's own utgående balanser as an option beside today's reference opening; a shorter year (January and February, a supplied råbalans for November, then December and the bokslut) rather than twelve hand calculated months |
| 2. Payroll (M11) | Built, status utkast: semesterlön and semesterlöneskuld, sjuklön with karensavdrag, kostförmån, pension with särskild löneskatt, arbetsgivaravgifter by age and the individuppgift in the AGI (rutor 001, 011 and 012) as calculations; not in the simulator (section 6.3) | Sources for semesterlagen and benefits | Semesterlön and semesterlöneskuld, förmåner, pension, sjuklön, AGI per person, and the age based arbetsgivaravgifter as calculations; skatteavdrag stays an input unless Skatteverket's tables are added as dated data |
| 3. Advanced moms (M13) | Built in part, status utkast: export and import of goods outside the EU and omvänd betalningsskyldighet for byggtjänster, with fields 24, 30, 36, 41, 48, 50 and 60; OSS, periodisk sammanställning, currency and rättelse of a momsdeklaration are not built (section 6.3) | Phase 2 | Import and export outside the EU, omvänd betalningsskyldighet for byggtjänster, periodisk sammanställning, OSS, currency, rättelse of a momsdeklaration and every field of the momsdeklaration for the supported transactions |
| 3. Nyckeltal and kassaflödesanalys (M12, the workspace) | Built, status utkast: five nyckeltal by SCB's definitions and a kassaflödesanalys by the indirect method of K3 kapitel 7 from the learner's bokslut, reconciled with kassa och bank; no comparison over periods yet | Phase 1 | The ratios with definitions and worked examples, a kassaflödesanalys for the bokslut scenario, comparison over periods |
| 3. K3 (M14) | Built as an introduction, status utkast: when K3 applies, komponentavskrivning and uppskjuten skatt in a separate module; not a full K3 pathway and not reviewed (the roadmap asked for phase 1 to be reviewed first) | Phase 1 reviewed | A separate pathway with its own examples and exercises, not mixed into K2 |
| Kept from version 1.1 | Not started | None | A second company with bokslutsmetoden; SIE export; cleanup of inactive learners |

Risks and how they are met: incorrect content (keys computed by the engine, a source on every rule, reviews, a visible "Rapportera fel"); rule changes (rates are dated data, for example 6 procent moms on livsmedel from 1 April 2026 to 31 December 2027, and sources are checked again every January and July); free hosting (the app sleeps when idle and keeps no local files, so progress is in PostgreSQL); the sparkod in the address (anyone with the link can open that progress, accepted because it holds no personal data and stated in the app).

## 3. Architecture

Each part gives the decision and the reason.

### 3.1 System overview

One Streamlit app, one PostgreSQL database, content as YAML files, a pure Python accounting engine, and an optional language model behind a guard.

```mermaid
flowchart TB
    Browser["Browser (sparkod in the page address)"]
    UI["ui: Streamlit pages and components"]
    SVC["services: use cases"]
    LRN["learning: content, recipes, grading, mastery, XP"]
    SIM["simulator: company, documents, missions"]
    CORE["core: accounting engine (pure Python)"]
    LLM["llm: Qwen client, prompts, guard, budget"]
    DB["storage: models and queries"]
    PG[("PostgreSQL (SQLite locally)")]
    CONTENT[("content: YAML files")]
    HF["Hugging Face Inference Providers"]

    Browser ==> UI
    UI ==> SVC
    SVC ==> LRN
    SVC ==> SIM
    SVC ==> LLM
    SVC ==> DB
    LRN ==> CORE
    SIM ==> LRN
    SIM ==> CORE
    LRN ==> CONTENT
    SIM ==> CONTENT
    DB ==> PG
    LLM ==> HF
```

### 3.2 Principles

1. **The engine decides.** Every amount, balance, report and answer key comes from `core`. One place to be right.
2. **Dependencies point inward.** `ui` calls `services`. `services` combines `learning`, `simulator`, `llm`, `storage` and `core`. `core` imports nothing from the project and nothing from Streamlit. Reason: the engine can be reused behind another interface, and an employer can read it in isolation.
3. **Content is data.** Lessons, exercises, rules, rates, the kontoplan and the scenario are YAML files. A changed momssats is a data edit.
4. **The journal is append only.** Posted verifikationer are never changed; corrections are new verifikationer that point to the old one.
5. **Exact money.** Integer öre everywhere. No floats in `core`.
6. **The model never decides.** The language model receives finished facts and writes text. It does not grade, calculate, choose accounts or cite rules on its own.
7. **Simple first.** No migration framework, no background jobs, no client side code. What a week can carry.

### 3.3 Technology stack

* Python 3.12 and Streamlit 1.68, pinned to its patch releases (`~=1.68.0`) because the interface styles some of Streamlit's own elements, which can change between releases; an upgrade is its own task with a check of every page (`st.navigation`, `st.data_editor`, `st.fragment`, and `width="stretch"` with right aligned grid columns).
* SQLAlchemy 2. PostgreSQL in production (Supabase free tier) through the psycopg 3 driver (`psycopg[binary]`, address prefix `postgresql+psycopg://`), SQLite locally. Tables are created with `create_all` at start; a migration tool is added only when the schema first has to change after launch.
* Pydantic 2 and PyYAML for content.
* No chart library: the charts are drawn in HTML and CSS so they follow the theme and print. Plotly, unused since the interface redesign (U2.3), was removed as a dependency on 16 December 2026 on the owner's decision.
* `huggingface_hub` for the model: Qwen3-14B on DeepInfra, then on NextBit, with Qwen3-Next-80B-A3B-Instruct as the last fallback, all fixed in code (same setup as the owner's ekonomistyrning and Juridikverkstan apps; Qwen3-8B is no longer served by any provider).
* pytest and ruff. Nothing more.

### 3.4 Directory structure

```
redovisningsakademin/
    app.py                      entry point: page config, sparkod, navigation
    DEVELOPMENT.md
    CHANGELOG.md
    README.md
    pyproject.toml
    requirements.txt            "-e ." for Streamlit Community Cloud
    .streamlit/
        config.toml
        secrets.toml.example
    docs/
        METHODOLOGY.md          this document
    src/
        ra/
            core/
                money.py
                formatting.py           format_ore: Swedish display of amounts
                chart.py
                voucher.py
                ledger.py
                vat.py
                payroll.py
                depreciation.py
                reconciliation.py
                reports.py
                closing.py              årets resultat, next year's ingående balanser, disposition
                tax.py                  överskott, beskattningsbar inkomst, bolagsskatt, periodiseringsfond
                ink2.py                 INK2R and INK2S from the books
                subledger.py            open items: invoices, payments, credit notes, due dates
                payroll_rules.py        avgifter by age, semesterlön, sjuklön, löneskatt, kostförmån
            learning/
                schemas.py
                loader.py
                recipes.py
                grading.py
                feedback.py
                documents.py            underlag from a recipe's figures and its template
                hitta_felet.py
                avstamning.py
                chains.py               kedja: several transactions in order, one recipe each
                mastery.py
                gamification.py
                badges.py               märken from evidence, Dagens utmaning by date
                exams.py
            simulator/
                scenario.py
                documents.py
                evaluate.py
                year_end.py             the bokslut scenario, årsredovisning, checks and INK2S
                subledger.py            the month's kund- and leverantörsreskontra
                own_books.py            the bokslut's start from the learner's own books
            llm/
                client.py
                clean.py                cleaning step: stiff phrases, markup, dashes, number format
                prompts.py
                guard.py
                budget.py
                scenario_text.py
            storage/
                models.py
                db.py
                queries.py
            services/
                learner.py
                practice.py
                lessons.py              module list with progress, one lesson and its worked example
                reference.py            Regelbibliotek, Kontoplan, Ordlista and Konteringsguide
                simulator.py
                bokslut.py              the bokslut workspace
                exams.py                Prov: list, exam in progress, submission
                profile.py
                tutor.py
                scenarios.py            Nytt scenario: a new instance with a story
                ai.py                   the one way to the model: cache, budget, cleaning, guard
                formatting.py           passes core formatting to ui
            paths.py                content folder and local database: environment, then working directory
            ui/
                pages/
                components/             shared parts: verifikation, underlag, feedback, rule reference, states, progress bar, charts, equation strip, reference entries
                navigation.py           grouped st.navigation and sidebar links
                theme.py                design tokens, global CSS and layout primitives; palette mirrored in config.toml
                i18n.py                 t() and the language switch
                labels.py               interface labels shared by pages: skill states, refused answers
                texts_en.py             English interface texts
    static/
        fonts/                  self-hosted Inter and IBM Plex Mono, registered in config.toml
    content/
        kontoplan.yaml
        momssatser.yaml
        parametrar.yaml         dated values, for example the arbetsgivaravgift rate
        ordlista.yaml
        konteringsguide.yaml    common transactions: text, lesson, rule, recipe and parameters
        kompetenser.yaml
        moduler.yaml            module titles and descriptions; lessons refer to a module by id
        dokumentmallar.yaml     how each recipe's figures are shown as an underlag
        moduler/
            m1/ ... m6/
        regler/
        prov/
        en/                     English versions of lessons, rules, feedback, exams, modules, skills and märken
        scenario_nordvik/
        feedback.yaml
        marken.yaml
    tests/
        test_core.py
        test_recipes.py
        test_guard.py
        test_content.py
        test_smoke.py
        hand_calculated_month.md   the month calculated by hand for test_core.py
    scripts/
        validate_content.py
        simulate_month.py       books the reference month through the service and checks it
        error_stats.py          share right and common error codes per exercise, no learner data
    .github/
        workflows/
            ci.yml
            keep_warm.yml
```

File and identifier names are ASCII (`moduler`, `marken`, `ovar`). Text shown to learners always uses å, ä and ö.

### 3.5 Database

**Why PostgreSQL in production:** Streamlit Community Cloud does not keep local files between restarts, so a SQLite file would lose all progress. SQLite stays for local work because it needs no setup.

**What is stored:** only learner state. Content stays in files and is referred to by identifier.

Eight tables.

* **learner:** `id` (UUID), `code_hash` (SHA 256 of the sparkod, unique), `created_at`, `last_seen_at`, `streak_current`, `streak_longest`, `last_active_on`, `settings` (JSON: `sim_seed` for the simulator run, `sim_manad` for the chosen simulator month, `startlektion` from the placeringstest and `bokmarke_dolt` once the learner has hidden the bookmark notice).
* **attempt:** `id`, `learner_id`, `item_id`, `skill_id`, `context` (lektion, ovning, repetition, simulator, utmaning, prov), `difficulty`, `seed`, `is_correct`, `attempt_no`, `hints_used`, `error_codes` (JSON), `xp`, `created_at`. Index on (`learner_id`, `skill_id`, `created_at`).
* **skill_state:** key (`learner_id`, `skill_id`); `state`, `total`, `recent` (JSON list of the latest 8 results), `kontering_passed`, `repetitions_ok`, `due_on`.
* **sim_voucher:** `id`, `learner_id`, `sim_seed`, `series`, `number`, `entry_date`, `text`, `document_id`, `corrects_id` (nullable), `created_at`.
* **sim_voucher_line:** `id`, `voucher_id`, `account_no`, `debit_ore`, `credit_ore`. Check: exactly one of the two is greater than zero.

* **exam_result:** `id`, `learner_id`, `exam_id`, `seed`, `score`, `passed`, `created_at`.
* **exam_answer:** `id`, `exam_result_id`, `item_no`, `answer` (JSON). The answer to each item of a submitted exam (W3.5): grid rows, a beräkning, the chosen alternativ or groups, the marked kontoutdrag lines. Typed text is cut to 64 characters; no identifier beyond the link to its exam_result. Deleted with the learner.
* **llm_usage:** `day` (key), `calls`. Model calls per day for the whole app, with no learner identifier (D6.1).

XP total is the sum of `attempt.xp`; badges are derived from attempts and vouchers when the page loads. Reason: fewer tables and nothing that can drift out of step.

Limits: 500 verifikationer per learner and simulator run (`services/simulator.MAX_VOUCHERS`). A script that removes learners inactive for 18 months was planned and not built; see section 6.

### 3.6 Identity without accounts

1. First visit: the app creates a random sparkod (128 bits), stores its hash with a new learner row and writes the code into the page address with `st.query_params`.
2. Return visit: the code in the address is hashed and the learner is loaded.

Implementation: the address parameter is `kod` (22 URL safe characters from `secrets.token_urlsafe(16)`); a missing, malformed or unknown code creates a new learner. `services/learner.py` offers `get_or_create`, `reset_simulator` and `delete_all`. `storage/db.py` reads `DATABASE_URL` from the environment or Streamlit secrets, rewrites a plain `postgresql://` address to the psycopg driver, turns off prepared statements for the Supabase transaction pooler, and falls back to `ra_local.db` (SQLite). Streamlit can drop query parameters on a page switch, so `get_or_create` writes the code kept in session state back into the address instead of creating a new learner; a different valid code in the address loads that learner.
3. Settings shows the link with the code and a copy button (the same link works on any device), "Återställ simulatorn" and "Radera min progression", as described below.

The Inställningar page (D6.6) shows the language choice, the address with `?kod=` built from the address the browser used (`st.context.url`) in a code box with Streamlit's copy button and the sentence that the link gives access to the progress, then "Återställ simulatorn" and "Radera min progression" in a separate "Börja om" panel, each behind a confirmation dialog. "Återställ simulatorn" calls `simulator.reset`, a new seed, so the old run's verifikationer stay stored and still count for the badge "Månaden avslutad"; `learner.reset_simulator`, which removes them, is not used by the interface. "Radera min progression" calls `learner.delete_all` and the next run creates a new learner and sparkod.

Reason for the address and not browser storage: Streamlit has no built in access to browser storage, and proving a custom component across browsers would cost a day of the week. The address method is the one already used and tested in the owner's ekonomistyrning app. Cost: a shared link shares the progress. Accepted because no personal data exists, and stated on the settings page. Because a learner who closes the tab without the link loses the progress, `ui/components/bookmark.py` shows a notice at the top of every page after the first graded answer (`learner.last_active_on` is set) until the learner hides it.

### 3.7 Accounting engine (`core`)

**Model.** `Money` (integer öre, `percent` with round half up to whole öre, halves away from zero; `Money.parse` reads "1 250,50"; a float raises `MoneyTypeError`), `Account` (number, name, class, kind, normal side, report line), `VoucherLine` (account, side, amount), `Voucher` (series, number, date, text, lines, corrects), `VoucherKey` (series, number) used by `corrects`. All immutable. `validate` returns a list of `Issue` with an `IssueCode` and, for line issues, the account.

**Functions other layers use.**
* `validate(chart, voucher)`: unbalanced, fewer than two lines, unknown account, zero amount, missing text.
* `open_journal(chart, opening)` and `post(journal, voucher)`: the `Journal` holds the kontoplan, the ingående balanser (signed, debet positive, must balance) and the posted verifikationer. `post` validates, numbers per series, checks that a rättelse points at an existing verifikation and returns a new journal; it raises `PostingError` with the issues.
* `ledger(journal)`: ingående balans, debet, kredit and utgående balans per account.
* `trial_balance(journal)`: råbalans with summa debet and summa kredit of the utgående balanser.
* `reports.income_statement(chart, journal)` (period movements; rörelseresultat, resultat efter finansiella poster, årets resultat) and `reports.balance_sheet(chart, journal)` (utgående balanser; summa tillgångar, summa eget kapital och skulder, with the year's result so far in Årets resultat, from the result accounts' utgående balanser through `reports.result_to_date`, so a later month that opens with earlier months on the result accounts still balances) through the report line of each account. Line names follow K2 punkt 4.4 and ÅRL bilaga 1; an unknown report line raises `ReportError`.
* `vat.load_vat_table(path)` returns a `VatTable` with `rate_for(code, on_date)`, `add(net, code, on_date)` and `split(gross, code, on_date)` (moms = brutto x sats / (100 + sats)); `vat.report(chart, journal)` gives utgående moms per rate, ingående moms and the net, through each account's moms role; `vat.settlement(chart, journal, on_date)` returns the unposted momsomföring to the momsredovisningskonto. Both `report` and `settlement` take optional `period_from` and `period_to` dates (inclusive) and count only verifikationer in the period, so a journal can hold several months; `settlement` also takes `refund_account` (1650 Momsfordran) for a net to get back, as at a bokslut. `vat.eu_purchase_lines` and `vat.eu_sale_lines` give the kontering for trade with businesses in other EU countries; the report shows the EU bases (rutor 20, 21, 35, 39) and the calculated utgående moms (ruta 30) on their own lines, and ingående moms includes the calculated part (ruta 48). Reverse charge for trade with other EU countries: a purchase books calculated utgående and ingående moms that cancel out, a sale carries no moms, and both appear on their own lines in the report.
* `reconciliation.compare(bank_lines, ledger_lines, bank_opening=, ledger_opening=)`: lines match on equal amount with dates at most three days apart (closest date first); returns matched pairs, bank lines without a ledger entry, ledger entries without a bank line, and the difference between the statement's closing balance and the ledger balance.
* `payroll.calculate(gross, tax_withheld, on_date, params)` returning nettolön and arbetsgivaravgifter, and `payroll.vouchers(employees, salary_on, payment_on, params, accounts)` returning the löneverifikation, the arbetsgivaravgifter verifikation and the inbetalning to the skattekonto. Dated values come from `parameters.load_parameters(path)` (`content/parametrar.yaml`).
* `depreciation.monthly(cost, months)` (each month rounded down to whole öre, the last month takes the remainder) and `depreciation.voucher(amount, on_date)`.

**Rules that always hold.**
1. Every posted verifikation balances to the öre.
2. Total debet equals total kredit in the råbalans.
3. Tillgångar equal eget kapital plus skulder plus the period's result.
4. Posting never changes earlier verifikationer.

**Rates and thresholds** are read by transaction date from `momssatser.yaml` and `parametrar.yaml`, each with source and checked date. Reason: the temporary 6 percent on livsmedel in 2026 and 2027 shows that rates in code would be wrong for part of the time.

**Kontoplan.** `chart.load_chart(path)` returns a read only `Chart` (a mapping from number to `Account`, with `by_moms_role`). It rejects duplicate numbers, a first digit that differs from the class, and a kind that does not fit the class (1 tillgång; 2 eget kapital or skuld; 3 intäkt; 4 to 7 kostnad; 8 intäkt or kostnad). Report lines start with `rr.` or `br.`. `kontoplan.yaml` holds the BAS subset: number, name exactly as in the official BAS publication, class, kind, normal side, report line and moms role. The Kontoplan page credits BAS as the source.

**Bokslut and bolagsskatt (version 2.0, phase 1).** `closing.py` books årets resultat from 8999 to 2099 (`result_voucher`), gives next year's ingående balanser once the result accounts sum to zero (`carry_forward`) and books bolagsstämmans disposition from 2099 to 2091 with any utdelning on 2898 (`disposition_voucher`). `tax.py` computes the överskott from the result before skatt and the skattemässiga justeringar, the beskattningsbar inkomst rounded down to whole tiotal kronor, the bolagsskatt at the dated rate, the largest avsättning till periodiseringsfond in whole kronor and the schablonintäkt (sources in section 5). `ink2.py` reads the INK2 field file (`content/ink2.yaml`) and fills INK2R from the reports and INK2S from the result, the booked skatt and the justeringar, in whole kronor. `reports.py` has the lines a bokslut needs (övriga rörelseintäkter and rörelsekostnader, bokslutsdispositioner, periodiseringsfonder), shown only when they hold an amount unless `all_lines` asks for every line, and leaves out 8999 (report line `rr.arets_resultat`) so the resultaträkning still shows the year's result after the bokslut entry; `year_to_date` reads the result accounts' utgående balanser for a journal that opens with the year so far, as the bokslut's råbalans does. The kontoplan has the kind `obeskattad_reserv` for 2126. Existing reports are unchanged: the new lines are zero and hidden there, and the simulator's months were run again with the same results.

**Reskontra and payroll (version 2.0, phase 2).** `subledger.py` keeps open items: an invoice (`Item`) with its counterparty, invoice date, due date and amount, and the payments and credit notes against it (`Movement`); `statuses` gives each item what is settled, what remains, the state (betald, delvis betald, förfallen, ej förfallen) and the days overdue on a date, and `difference` the gap between the open items and the ledger balance. `payroll_rules.py` combines dated parameters only: the arbetsgivaravgift for an employee's year of birth and the payment date (none for those born 1937 or earlier, the ålderspensionsavgift for those who had turned 67 at the start of the year, the temporary youth rate up to its monthly ceiling and the full rate above it), semesterlön by the procentregel, semestertillägg by the sammalöneregel, sjuklön with karensavdrag, särskild löneskatt and kostförmån. `payroll.py`, the monthly salary and the full avgift used by M5 and the simulator, is unchanged.

### 3.8 Learning engine

**Content.** A lesson file holds title, skills, the four fields (`vad`, `varfor`, `hur`, `nar`), rule references, a worked example and a list of exercises. An exercise names its type, skill, difficulty, a parameter range and a **recipe**.

```yaml
id: m3.l2.e1
typ: kontering
kompetens: B2
niva: grund
parametrar: {netto_ore: {min: 200000, max: 2500000, steg: 10000}, momskod: [SE25]}
dokument: leverantorsfaktura
recept: leverantorsfaktura
regel: bfl.5.7
tips: "Börja med fakturans totalbelopp på leverantörsskulden. Dela sedan upp i kostnad och moms."
```

Lessons may add `forenkling`, a sentence on what the lesson simplifies, shown in a box headed "Förenklat exempel". Module titles live in `content/moduler.yaml`; a lesson that names an unknown module is an error.

**Loading and validation.** `learning/schemas.py` holds frozen Pydantic models that reject unknown keys. `learning/loader.py` parses every file and collects all errors (`read_content`), then checks references and builds a read only `ContentLibrary` (`resolve`): unknown skills or rules, duplicate ids, and a published lesson that cites a rule with status utkast are errors. Entries with status utkast are hidden unless `include_drafts` is set. With English chosen, a file with the same relative path under `content/en` replaces the Swedish one. `scripts/validate_content.py` adds the checks that need the engine: every exercise's recipe is run on five seeds and its key validated against the kontoplan, document templates and `svar` figures must exist, and Swedish files pass the spelling guard (ASCII misspellings and dashes used as punctuation).

**Recipes.** A recipe is a function that takes sampled parameters and calls `core` to produce the document figures and the accepted verifikation or verifikationer. Reason: the key always agrees with the engine, every attempt has new numbers, and a key can only be wrong where code is tested. 30 recipes are registered: 25 from version 1.0 (four of them for trade with other EU countries), two that read a report for E1, and three for the skattekonto and rättelser of the second simulator month.

`recipes.py` registers each recipe with its default parameter ranges. `generate(ctx, name, seed, overrides)` samples a date in the exercise year and the parameters from the seed, then runs the recipe; `run` does the same with fixed parameters (worked examples). A recipe returns a `RecipeResult`: the document figures, the accepted `Voucher` and `alternatives`, a mapping from a key account to other accounts accepted in its place (for example 6110 or 5460 for kontorsmateriel), and `steps`: per figure, the calculation that produced it as `CalcStep` lines (left value, operation, right value, result, and the names of the figures used), built from the same values as the key, so the feedback on a beräkning can show how the amount is reached. `RecipeContext` holds the kontoplan, momssatser and parametrar. `content/dokumentmallar.yaml` has one template per recipe that names which figures the underlag shows. Two recipes read a report instead of producing a kontering: `resultatrakning_manad` posts a month (a sale, the rent, a salary with its arbetsgivaravgifter and the avskrivning) and takes the report lines from `reports.income_statement`, and `balansrakning_manad` posts a first month after the aktiekapital is paid in and takes the lines from `reports.balance_sheet`. Their templates lay the report out as an underlag of kind `resultatrakning` or `balansrakning`, and a beräkning asks for the rörelseresultat or the hidden årets resultat, with steps built from the report lines. Their `voucher` is the month's last verifikation and is not used as a key.

**Grading.** Normalise the answer (merge equal rows, ignore order), validate with `core`, compare with the accepted solutions, classify the error.

Error codes: `OBALANS`, `FEL_SIDA`, `FEL_KONTO`, `FEL_KONTOKLASS`, `MOMS_SAKNAS`, `MOMS_FEL_SATS`, `MOMS_PA_BRUTTO`, `MOMS_FEL_RIKTNING`, `FEL_BELOPP`, `RAD_SAKNAS`, `EXTRA_RAD`.

Classification pairs the answer with the key after merging rows and reading accepted alternative accounts as the key's account: exact rows are removed, then the same account on the other side (`FEL_SIDA`), the same account with another amount (`FEL_BELOPP`, or for a moms row `MOMS_PA_BRUTTO` when the amount is the rate on the gross and `MOMS_FEL_SATS` when it is another rate on the net), then moms rows with moms rows (`MOMS_FEL_RIKTNING` across utgående and ingående, `MOMS_FEL_SATS` across rates), then other rows on the same side (`FEL_KONTOKLASS` when the kind differs, else `FEL_KONTO`). Leftovers are `MOMS_SAKNAS`, `RAD_SAKNAS` or `EXTRA_RAD`; an unbalanced answer adds `OBALANS`. Codes are ordered by how much they explain: `FEL_SIDA`, `MOMS_PA_BRUTTO`, `MOMS_FEL_RIKTNING`, `MOMS_FEL_SATS`, `MOMS_SAKNAS`, `FEL_KONTOKLASS`, `FEL_KONTO`, `RAD_SAKNAS`, `OBALANS`, `FEL_BELOPP`, `EXTRA_RAD`. A missing row comes before `OBALANS` and `FEL_BELOPP` (since 16 December 2026, on the owner's decision after the external review): a löneverifikation that leaves out the skatteavdrag and credits 1930 with the bruttolön used to be worded as "Fel belopp", although the amount on 1930 is wrong only because 2710 is missing.

**Feedback.** The five parts are built from the error code (texts in `feedback.yaml`), the exercise's rule and its tip. The first code words parts 1 and 2; further codes are named in one sentence. Without a matching code the general text in `feedback.yaml` is used, so the feedback is still complete. Part 3 holds the key verifikation and one note per accepted alternative account, for right and wrong answers alike. For a beräkning, part 3 also shows the recipe's calculation steps, worded with the phrases and figure names in `feedback.yaml` (`steg_*` and `berakningssteg`); the interface draws them as a chain of boxes, the figures a step starts from, the operation and the result (`practice.calc_steps`, `ui/components/calc_chain.py`, adapted from the formula chains of the owner's ekonomistyrning app), while the notes keep the same steps as sentences for the AI tutor. When a kontering is graded FEL_KONTO or FEL_KONTOKLASS, part 1 also names each account chosen instead of a key account, the key account on the same side and what both are used for (`services/accounts.mixups`, also for simulator bookings); it compares the answer with the key after grading, accepted alternative accounts included, and the grader is unchanged. What each account is used for is content, one sentence per account in `content/kontoanvandning.yaml` with an English version, shown in a column on the Kontoplan page; the validator checks that every account in the kontoplan has exactly one text. For a klassificering it marks each item right or wrong with the chosen and the right group and counts the items placed right; grading stays all or nothing. For a resonemang, the exercise's `forklaringar` say why each wrong alternativ is wrong, and the chosen one replaces the general text in part 1; the alternativ are shown in an order drawn from the instance seed, and the radio returns the content index, so grading does not depend on the order. The validator checks that `feedback.yaml` covers exactly the grader's codes, that every beräkning has calculation steps whose last result is the key and whose figures have names, and that every wrong alternativ has a forklaring.

**Hitta felet and Avstämning.** `hitta_felet.plant(chart, voucher, seed)` books a recipe's key with one error chosen by seed: debet and kredit swapped on every row, a wrong momskonto, or two adjacent kronor digits swapped on the largest row with the largest row on the other side adjusted so the verifikation still balances. `grade_correction` posts the learner's rättelse after the wrong verifikation (with `corrects` pointing at it) and compares the huvudbok with one where only the correct verifikation is booked; any correction with the same effect is accepted. `avstamning.generate(ctx, seed)` builds a month of payments for 1930 from `inbetalning_kund` and `utbetalning_leverantor`, adds a bank fee on the kontoutdrag that is missing in the huvudbok and books one payment with two digits swapped. The lines the learner must mark are the kontoutdrag lines `reconciliation.compare` leaves unmatched; the bookings are graded on their effect per account, and the remaining difference is computed with `compare`.

**Mastery, repetition, XP.** Pure functions that take the skill state and one result and return the new state, due date and XP, following sections 2.3 and 2.6. `mastery.update` counts a success as a correct answer without hints, keeps the latest eight results, and recomputes the state each time, so a skill can also fall back. A repetition is a success on or after the due date; due dates are 1, 3 and 7 days, and a miss sets the next due date to one day and the repetition count to zero. `gamification.xp_for` gives full XP on a correct first attempt without hints, half with hints, and none on a wrong answer or a later attempt on the same instance, because the feedback shows the solution. Levels use XP thresholds chosen by the app (250, 750, 1 500, 3 000), with the role gates from section 2.6.

**Practice service.** `services/practice.py` is the only entry point for exercises. `next_exercise` picks a published övning for the skill and difficulty, preferring ones the learner has not tried, and returns an `ExerciseView` with the underlag (`learning/documents.py` lays out recipe figures by template; a figure to compute is hidden). `submit` regenerates the instance from exercise id and seed, parses the grid rows (amounts are typed text, parsed with `Money.parse`; problems such as an unreadable amount are returned without grading), grades, builds the feedback and, in one transaction, stores the attempt, updates `skill_state` (first attempt only) and the svit. View models with formatted amounts and dates are in `services/views.py`. Content with status utkast is visible only when the environment variable `RA_SHOW_DRAFTS` is `1`.

**Exercise interface.** `ui/components/voucher.py` is the shared verifikation component: `voucher_grid` (st.data_editor; the account column offers every account as "1930 Företagskonto" so the learner searches by number or name; amounts are typed as text and right aligned; running totals and a balance indicator with colour, sign and sentence come from `services.practice.totals`; a radio above it switches to a form with one row at a time for narrow screens, which keeps its added rows in session state under the grid key and returns the same `RowInput` rows, with the row being written included; the choice is kept for the session under `radinmatning`) and `voucher_table_html` for read only verifikationer. `document_viewer.py` renders an underlag from the `DocumentView`, `feedback_panel.py` the five parts in fixed order, `statement.py` the kontoutdrag with a checkbox per line, and `hint.py` the tip button. Since the interface redesign (U3.4, U3.5) an exercise is drawn as a workspace with fixed regions: Uppgift (the instruction in the reading font), the underlag, Ditt svar, then the tip and the buttons, and Återkoppling. In grid mode a totals row sits under the grid in the grid's own column sizes (the grid gives konto 400 pixels and debet and kredit 200 each, or 260 and 130 in the compact grid beside a simulator document, and shares the extra width equally); on a phone it is hidden and the balance sentence carries the totals. An empty account cell stays empty (`placeholder`, Streamlit 1.68). The feedback panel gives Vad som blev fel the most weight, puts Rätt hantering in its own box and shows the rule as a gold rule reference (`rule_ref.py`), gold being kept for rule and legal references only. All HTML is built from escaped app data. The Övningar page (`ui/pages/ovningar.py`) keeps the current exercise id and seed in session state and runs the exercise inside `st.fragment`; it calls `services.practice` only.

**Lessons.** `services/lessons.py` builds the module list (lessons in id order, with a done flag) and one lesson. A lesson is done when every Kontroll item has at least one correct attempt (`queries.correct_items`). The worked example is run by its recipe with fixed parameters; its effect on the reports comes from `core.reports` on a journal that holds only that verifikation, so the lesson shows the changed lines of the resultaträkning and the balansräkning and both totals. `ui/pages/lektioner.py` lists each module with a progress bar and one row per lesson, and shows a lesson one step at a time in a step control (`ui/components/stepper.py`) that marks the done steps (Förklara and Visa once visited in the session, Gör once an exercise of the lesson is right, Kontroll once the lesson is done) and names them in a line of text, with Föregående steg and Nästa steg at the end of each step. Only the chosen step is drawn, so an answer typed but not graded is not kept when the learner changes step; graded results are. The steps: Förklara (the four fields, the simplification box and rule links to the Regelbibliotek with `?regel=<id>`), Visa, Gör (one exercise at a time, with tips) and Kontroll (no tips, attempts stored with context `kontroll`). Exercises answered right at least once are marked in the Gör picker and the Kontroll headings; the first right answer on an exercise reruns the whole page so the marks show at once. A finished lesson ends with "Nästa lektion" (the next lesson in id order) and "Öva på färdigheten" (Övningar on the lesson's first skill). The step control has a key per lesson, so a new lesson opens on Förklara. The Visa step shows the accounting equation, summa tillgångar equal to summa eget kapital och skulder, above the effect tables. The worked example's `motivering` gives one reason per account; the Visa step lists them as "Varför varje rad" with the account, its name and its side, and the validator checks that the reasons name exactly the example's accounts and hold no figures. Each lesson's `sammanfattning` holds three key points, shown at the end of the Kontroll step; the validator requires three. `ui/components/exercise.py` is the shared exercise body (instruction, underlag, answer widget, tip, buttons, feedback) used by Övningar, lessons and Repetition. "Ny uppgift" runs an `on_new` click callback instead of a fragment rerun, and `forget_instance` clears the tip state and result of only the instance being replaced. Modules, lessons and rules are listed in natural id order (`loader.natural_key`: m2 before m10, bfl.5.7 before bfl.10.1).

**Repetition and reference pages.** `practice.due_skills` returns skills whose due date has come and that have published övningar; the Repetition page runs them as a session of up to ten exercises (context `repetition`) and ends with a summary of right and wrong per skill and the next due date. Before a session the page is a planner: `practice.repetition_plan` reads the skill states in one query and returns today, holding every skill due today or earlier, and the next six days, each with its skills and their successful repetitions; the page shows today with Starta repetitionen as its one primary action and the six days as a timeline. `services/reference.py` serves the rule entries (search over every word, filter by type of norm) and the kontoplan grouped by kontoklass, and reads the source block of `kontoplan.yaml` through `core.chart.load_chart_source` for the BAS credit on the Kontoplan page. `reference.glossary` serves `ordlista.yaml` (with English definitions in `content/en/ordlista.yaml`) grouped by first letter in Swedish order, å, ä and ö last. `reference.guide` serves `konteringsguide.yaml`: each entry names a lesson, a rule and a recipe with fixed parameters, and its example verifikation is run by the recipe on every request, like a worked example. The loader checks the lesson and the rule, and the validator runs every recipe. The four reference pages share one layout (`ui/components/reference_entry.py`): a search field, a filter where it helps (type of norm, kontoklass) and a count; a Regelbibliotek entry starts with the gold rule reference and a row with source, lagrum, normtyp and check date, a Konteringsguide entry reads as a worked example (Affärshändelse, Verifikation, Regel och lektion), the Kontoplan is one table with a section row per kontoklass, and the Ordlista has a letter index that stays at the top and jumps to each letter. **T-konton.** `views.voucher_view` also builds one `TAccountView` per account (its debet and kredit amounts, and a side's sum when it has more than one amount), so every verifikation view can be drawn as T-konton by `ui/components/t_account.py`. The lesson Visa step shows them under the verifikation, and the feedback panel under the correct verifikation in part 3.

**Exams.** `exams.py` draws items by seed from the exam definition, grades everything at submission and returns score and pass or fail. No hints and no AI controls are available before submission. Each item result carries its skill id and name (`ExamItemResultView.skill_id` and `skill_name`, read from the graded exercise; also for the placeringstest), so the result can be shown per skill. The pages (`ui/pages/prov.py`, `ui/pages/placeringstest.py`, shared parts in `ui/components/exam.py`) go from a list to a start screen with the exam's facts, then to the exam, where every item stays drawn on one run, because Streamlit forgets widgets that are not drawn, and a row of numbered links jumps to each item; cancelling asks for confirmation. The result shows the score, right and wrong per skill as bars, and each item in an expander that is open when the answer was wrong. An exam file in `content/prov` names `ovningar`, `kompetenser` or both; the pool is the named exercises plus every exercise of the named skills (`loader.exam_pool`), and the loader checks the skills, the module, that the pool holds at least `antal` exercises and that a published exam draws from no lesson with status utkast. `draw` shuffles each skill's exercises by the seed and lets the skills take turns, so the six module exams (8 items) cover every skill of their module and the slutprov (20 items) covers all 19; each item gets its own recipe seed from the exam seed. `ExamScore` is passed when right times 100 reaches the pass mark times the number of items (80 procent, from the content), and shows the share rounded half up. `services/exams.py` lists the exams with the best stored result, rebuilds an exam from its id and seed, and at submission grades every item through `practice.grade_item` (an unreadable or empty answer is graded wrong with the general feedback and the correct treatment), stores `exam_result` and, when passed, records every item through `practice.record_graded` with context `prov`, in one transaction; a second submission of the same exam and seed stores nothing new. Passing the slutprov shows the badge "Godkänt slutprov". The Prov page shows the list, the exam (items through the shared `exercise_question`, without tips, AI controls or feedback) and the result with score, pass or fail and the feedback per item. `practice._treatment` gives each type's correct treatment apart from grading, so graders and exams share it. Each submitted attempt also stores its answers (`exam_answer`, `exams.encode`); under each exam the Prov page lists the earlier attempts (`exams.attempts`), and `exams.review` rebuilds one from the database: the stored seed gives the same items and figures, and grading the decoded answers again gives the five part feedback, shown with the answer given (`practice.answer_lines`). An attempt stored before answers were kept is listed without a review.

**Översikt and Kompetensprofil (`services/profile.py`).** Read only, from the stored attempts, skill states, svit and exam results. `overview` gives the recommended next step in a fixed order (due repetitions, then the weakest skill still at Övar that has published övningar, then the first lesson not done, then the simulator), the number of skills due today, the svit, the nivå from `gamification.level` with the XP left to the next level or the role target that holds it back, the three weakest practised skills below Kompetent (lowest share right among the latest eight, fewer attempts first on a tie) and the answers per day for the last 30 days, right and wrong, by Swedish date. `competence_profile` gives every skill with its state, its share right among the latest attempts, its number of attempts and the date it was last practised, its next repetition and its successful repetitions, the skills of each role target at Kompetent or Befäst and those still missing, and each passed exam with its best score and the date it was first passed. The Kompetensprofil page (`ui/pages/kompetensprofil.py`) shows the two role targets first, each with a bar and the missing skills by name, then the skills grouped by module in tables with the same columns: state as a shape and a word, share right as a bar, attempts, last practised and next repetition. Prestationer shows nivå, XP and XP left with a bar, the märken as a list with what each asks for, and the nivåer. A learner without attempts gets helpful empty states: on Översikt one recommended way in (the lesson the placeringstest suggested, otherwise the first lesson) with the other ways as quieter links, and an explanation above the empty profile. The Översikt page (`ui/pages/oversikt.py`) has one primary button, the recommended next step in a highlighted panel; below it four key figures (two across on a phone), progress per module from `lessons.modules`, the weakest skills with a bar and an "Öva" button for those with published övningar, the activity and Dagens utmaning with a secondary start button. The buttons switch page and preselect the skill on Övningar or the lesson on Lektioner. The activity is a calendar grid drawn in HTML (`ui/components/activity.py`): one column per week, a darker cell for more answers on a day, a red dot where wrong answers outnumber right ones, and a sentence with the active days and the right and wrong answers, which is also the grid's accessible name.

**Placeringstest (`learning/placement.py`, `services/placement.py`).** `content/placeringstest.yaml` lists ten exercises in course order; the loader checks that they exist, are published and follow the order of the lessons. `placement.draw` gives each item a recipe seed from the test's seed. At submission every item is graded with `practice.grade_item`; `recommended_lesson` takes the unbroken run of right answers from the first item and returns the lesson after the last lesson in it (the first lesson when item one is wrong, the last lesson when there is none after it). Only that lesson id is saved, in the learner's settings under `startlektion`; no attempt is stored. Översikt shows the starting point to a learner without history, and `profile._next_step` picks the first unfinished lesson at or after it.

**Kedja (`learning/chains.py`).** An exercise of type `kedja` lists two or more `steg`, each with a recipe, narrowed parameters, a `koppling` that takes parameters from the step before (one of its figures, such as the invoice's brutto, or one of its parameters) and `dagar` after the first step's date, kept inside the exercise year. Each step is generated by its recipe as usual, shown with its own underlag and verifikation grid, and graded with `grade_kontering`; the answer is right when every step is right, and the codes of all steps are collected. The feedback names each step right or wrong and shows every step's correct verifikation. A right kedja counts as a right kontering for mastery and the märken (`mastery.KONTERING_TYPES`). The validator runs every kedja on five seeds and checks each step's key, template and date order.

**Märken, Prestationer and Dagens utmaning (`learning/badges.py`, `services/profile.py`).** `content/marken.yaml` holds the seven märken, each with a `villkor`: `ratt_kontering` (a right answer on a kontering exercise or a simulator document), `ratt_svar` with skills (a right answer in any context on one of them: C3 for "Momsen stämmer", L1 for "Lönen är bokförd", D3 for "Banken är avstämd", B5 for "Felet är rättat"), `manaden_avslutad` (every uppdrag klart in any simulator run, `simulator.month_finished`) and `godkant_prov` (a passed `prov.slutprov`). The loader checks the skills and the exam. `profile.achievements` reads the evidence each time the Prestationer page loads; nothing is stored, so a märke cannot drift from the data. The page also shows the nivå, the XP left to the next one and the table of nivåer with their thresholds and role targets. `badges.daily_challenge` draws five exercises from five different skills with `random.Random("utmaning:<date>")`, so everyone gets the same five on the same day; Översikt runs them one at a time with context `utmaning` and shows how many are done and right from the first attempt on each instance.

**Languages.** Swedish is the source. Interface strings pass through `t()`, which returns the text in `texts_en.py` when English is chosen. Content has optional English files with the same identifiers under `content/en`; the loader falls back to Swedish when a file is missing. The validator checks that each English file keeps the structure, ids, recipes, parameters, answers and status of its Swedish source, so only text can differ. The kontoplan, the documents and the simulator scenario are never translated. Dates follow the language (W3.8): `services/formatting.format_date(day, lang)` writes "5 december 2026" or "5 December 2026", `month_label` the month and `short_month` the activity chart's axis; every service that formats a date takes `lang` from the page (a practice `Instance` carries it for the feedback), and `reference.chart_source` is cached per language. Simulator documents and verifikation texts keep the Swedish form from `core.formatting`, and the opening verifikation's text is only "Ingående balanser", with its date in the date column.

**Version 2.0, phase 1.** Modules, skills and role targets have a `status` like lessons; the loader hides the drafts and refuses a published lesson or role that needs a draft module or skill. Calculation steps have two more operations, `ganger` (an amount times a whole number, such as persons) and `tiotal` (rounded down to whole tiotal kronor), with phrases in `feedback.yaml` and boxes in the calculation chain. Eleven recipes cover the bokslut and the skatt: `lagerforandring`, `avyttring_inventarie`, `ranta_skattekonto`, `momsomforing_belopp`, `avsattning_periodiseringsfond`, `beraknad_skatt`, `skatt_med_schablonintakt`, `arets_resultat`, `resultatdisposition`, `fritt_eget_kapital` and `representation_maltid`, each with a test of hand calculated figures. `gamification.levels` leaves out a nivå whose role target is hidden, so Redovisningsekonom appears only with its role target.

### 3.9 Simulator

The scenario folder contains the company profile, opening balances as an opening verifikation, customers, suppliers, employees, each month's calendar (23 events in January, 21 in February), each month's kontoutdrag with two planted differences, and document templates. Each event names a recipe, so the simulator and the exercises share keys. For that reason `simulator` imports `learning.recipes` as well as `core`; it does not import `services`, `storage` or `ui`.

**Scenario (`simulator/scenario.py`, `content/scenario_nordvik`).** The first month's files, besides `dokumentmallar.yaml` and `uppdrag.yaml`: `foretag.yaml` (profile, redovisningsval, the inventarie in use), `parter.yaml` (three Swedish customers and one in Finland, three Swedish suppliers and one in Denmark, the shop for card purchases and the bank), `anstallda.yaml` (three employees with fixed monthly salaries), `ingaende_balanser.yaml` (the opening verifikation and the open invoices), `kalender.yaml` (23 events in January 2026) and `kontoutdrag.yaml`. An event's parameter is fixed, sampled from the run's seed (`{min, max, steg}` or a list), or taken from an earlier event's figure (`{fran, figur}`), so a payment always equals its invoice. Three month recipes are the scenario's own because their key depends on the whole company: `lon_manad` and `arbetsgivaravgifter_manad` (all employees through `payroll.vouchers`) and `momsomforing_manad` (`vat.settlement` over the month). `load_scenario` checks the schemas, references, date order, the opening verifikation against the kontoplan, 1510 and 2440 against the open invoices, 1220 and 1229 against the inventarie and its depreciation so far, the kontoutdrag's opening balance against 1930, and that every organisation number and momsregistreringsnummer fails its check digit, so none can belong to a real company. `realise(scenario, ctx, seed)` returns the reference month: each event's parameters and recipe result posted in order after the opening balances, and the kontoutdrag rows with amounts from each event's movement on 1930 plus the two planted rows (a customer payment and a bank fee that have no document). `check_scenario` runs both on five seeds and checks that every event that moves 1930 is on the kontoutdrag; the content validator calls it.

**Later months (`content/scenario_nordvik/februari`).** `load_months` returns the first month and each folder in `scenario.LATER_MONTHS`. A later month has its own `manad.yaml` (first day, status, `ingaende`), `kalender.yaml`, `kontoutdrag.yaml` without an ingående saldo, `uppdrag.yaml` and `dokumentmallar.yaml` for its month recipes; company, parties and employees are shared, and the `Scenario` points at the month before (`previous`). `realise` for a later month first realises the month before with the same seed, posts its planted kontoutdrag rows (the bankavstämning) and takes every utgående balans, the result accounts included, as the ingående balanser (`carried_balances`), then moves the planted misbooking in `ingaende.fel` to the wrong account. The kontoutdrag opens at the month before's utgående saldo. Events may link to figures of earlier months, and a link can take another figure off (`minus`, a kreditfaktura on an invoice). `check_month` also checks, for every seed, that 1510 and 2440 equal the open invoices named in `ingaende` and that 1930 equals the kontoutdrag. Event ids are unique across months; each month's bankavstämning has its own document id (`Scenario.reconciliation_id`).

**Documents and evaluation (`simulator/documents.py`, `simulator/evaluate.py`).** Each event's document is laid out by a template (the scenario's own `dokumentmallar.yaml` for the three month recipes, else the recipe's template in `content/dokumentmallar.yaml`) with the recipe figures for the run's seed; the counterparty and the text come from the event (`{bolag}`, `{motpart}`, `{fakturanummer}`, `{forfallodag}`, `{avser}` and recipe figures are filled in), and `dolda` hides figures as "Att beräkna" (the momsomföring). The current day is the date of the earliest event without a verifikation, and every document dated on or before it is in the Inkorg, so the month is worked in order. The key is the event's recipe result, except the momsomföring, whose key `vat.settlement` computes from the learner's own journal. A first booking is graded as an exercise answer; after a rättelse the original and all its rättelser are graded together on their net effect per account. An event is graded as a kontering exercise (`evaluate.as_exercise`, item id `sim.<event>`, difficulty medel), so XP, mastery and the five part feedback are shared with practice through `practice.record_graded`.

**Service (`services/simulator.py`).** The run's seed is kept in `learner.settings["sim_seed"]`; `start` creates it. The chosen month is kept in `learner.settings["sim_manad"]` (`month_choices`, `choose_month`); a month with status utkast is offered only when drafts are shown. Every call works on the chosen month: its stored verifikationer are those whose document id is one of its events or its bankavstämning, and its journal opens from the month's ingående balanser. Voucher numbers continue through the whole run, and the cap of 500 counts the whole run. `inbox` lists the arrived documents with status ny, bokförd or rättad and whether the booking is right; `document` renders one. `submit` refuses what core rejects (obalans, missing text, a date outside the month, the 500 verifikationer limit) with the totals for an obalans, refuses a document that has not arrived or is already booked, and otherwise stores the verifikation with the next number in series A, records the attempt and skill state and returns the feedback, in one transaction. `correct` stores a new verifikation with `corrects_id` pointing at the old one and grades the document again. `reports` recomputes verifikationslista (with the ingående balanser as IB and links in both directions), huvudbok, råbalans, resultaträkning, balansräkning and the momsrapport by fält from the stored lines. `reset` gives the learner a new seed; the old run's verifikationer stay stored and unchanged but are no longer shown. No code updates or deletes a stored verifikation; only "Radera min progression" (`learner.delete_all`) and `learner.reset_simulator` remove a learner's rows. `scripts/simulate_month.py` books the reference month through the service in a temporary database and checks the result.

**Page (`ui/pages/simulator.py`).** Bokföringssimulatorn is one page in the Praktik group. It opens with an overview strip (`simulator.overview`: company, period, the simulator's date, uppdrag done, documents left, verifikationer, rättelser and a bar for the documents booked right) and a toolbar with four views. Uppdrag shows the month's next step as the view's one primary action (the earliest document not booked, then the bankavstämning once every bank document is booked, then a document booked wrong, then the month's result), the missions as a numbered list with status and action, the month's summary and "Börja om" behind a confirmation. Inkorg is a table with date, type, document, counterparty, the total the document shows, status and verifikation, filtered by Nya, Bokförda or Rättade, with the open document's row selected; choosing a row opens the document beside the verifikation (series A, date limited to the month, text, compact grid). A refused booking explains why beside the date and text fields or above the rows; for an obalans it states summa debet, summa kredit and the difference and that nothing was booked. A booked document shows whether it is right and one primary action, "Rätta verifikationen" or "Nästa dokument"; the rättelse form opens on demand and books a new verifikation against a chosen earlier one. A corrected document shows the original and its rättelser side by side with the links in both directions ("Rättar verifikation A 1", "Rättas av verifikation A 2") and their combined effect per account (`simulator.correction_view`), which is what is graded. Bankavstämning shows the two closing balances and the difference as figures, the kontoutdrag (every line, amount before text) beside the bank account in the huvudbok, the bookings and the form. The workspace is an `st.fragment`; a booking reruns the whole page so the Inkorg and its statuses update. Rapporter (`ui/components/sim_reports.py`) has tabs for verifikationslista (with IB and rättelse links), huvudbok per konto (ingående balans, entries, summa rörelser, utgående balans), råbalans, resultaträkning (rörelseresultat, resultat efter finansiella poster, periodens resultat), balansräkning and the momsrapport by fält 10 to 12, 20, 21, 30, 35, 39, 48 and 49, grouped as on the form. Each report starts with a sentence on what it is for and marks section, subtotal and total rows; negative amounts have a real minus sign. The resultaträkning has a bridge chart from intäkter to periodens resultat, the balansräkning the accounting equation above it, and the momsrapport a chart of utgående against ingående moms (`ui/components/charts.py`, from amounts in öre that the service passes beside the formatted text). Under the balansräkning, "Från ingående till utgående balans" lists every line at the start of the month and now, with the change and two bars on one scale (adapted from the bar tables of the ekonomistyrning app). The tab "Mot facit" compares the learner's books with what the correct bookings of the same documents give (`simulator.reports`: the realised keys of the booked documents posted on the month's ingående balanser, with the bankavstämning's key once it is booked): the accounts whose utgående balans differs, which also catches a wrong account inside one report line, and the report lines that differ, each with a bar for the difference. The råbalans and the balansräkning carry an indicator with colour, sign and sentence. Every report is recomputed from the stored verifikationer on each run, so it changes as soon as something is booked.

**Uppdrag, bankavstämning and month end.** January's `content/scenario_nordvik/uppdrag.yaml` lists six missions in order (February's lists eight) under Löpande bokföring, Bankavstämning and Månadens avslut (löner with arbetsgivaravgifter, förutbetald kostnad, avskrivning, momsavstämning with omföring); every event belongs to exactly one mission, which the loader checks. A document mission is klart when all its documents are booked and graded right after any rättelser, pågår when one of them is in the Inkorg, and väntar otherwise; `missions` also names the next document to open. The bankavstämning is ready when every document that moves 1930 is booked. `reconciliation` shows the kontoutdrag beside the bank account's entries with both balances; `reconcile` stores the learner's booking (document id `avstamning`) and grades it like the Avstämning exercise: the marked lines must be the kontoutdrag lines `reconciliation.compare` leaves unmatched against the bank account without the avstämning bookings, and all avstämning bookings together must have the effect of the two planted rows (a booking that covers only some of them is graded RAD_SAKNAS). The mission is complete when the ledger balance of 1930 equals the kontoutdrag's closing balance. `month_summary` gives the resultaträkning, the balansräkning, the share of documents right at the first booking per skill, and the badge "Månaden avslutad" once every mission is klart. The page opens on Uppdrag, whose buttons open the next document or the bankavstämning; "Börja om med nya siffror" calls `reset`.

Posting a verifikation: the page sends the rows to `services.simulator.submit`; the service validates with `core`, evaluates against the event's recipe, and in one database transaction stores the verifikation, the attempt and the skill state; it returns feedback and fresh report figures. Reports are recomputed from the stored lines each time; a month is a few hundred lines, so this is fast and always correct.

Bankavstämning needs no table of its own: the mission is complete when the ledger balance of the bank account equals the closing balance of the kontoutdrag.

**Bokslut workspace (version 2.0, phase 1).** `simulator/year_end.py` loads and checks the scenario, opens a journal with the råbalans as ingående balanser, gives each uppgift its key (a recipe with fixed parameters, or for the momsomföring, the periodiseringsfond, the skatt and årets resultat a key computed from the learner's journal of the uppgifter before it, so a mistake is not counted twice), builds the reference journal and computes the årsredovisning (lines with jämförelsetal, flerårsöversikt with soliditet, förändringar i eget kapital, fritt eget kapital, the note on inventarier), its ten checks and the INK2S fields from any journal. `services/bokslut.py` stores the learner's verifikationer in `sim_voucher` under serie B and a negative run number that the simulator never draws, grades a booking as the simulator does (rättelser on the net effect, through `simulator.evaluate`), records attempts with context `bokslut`, and keeps the learner's inputs in the learner's settings. `ui/pages/bokslut.py` draws the five steps; the page is in the Praktik menu only while the scenario is available, that is with drafts shown until it is published.

**Reskontra and the bokslut from the learner's own books (version 2.0, phase 2).** `simulator/subledger.py` builds the kundreskontra and leverantörsreskontra of a month from the documents the learner has booked: open invoices carried from earlier months, the month's invoices and credit notes, and the payments, a bank row naming the invoice it pays with `avser`. The Reskontra tab shows each ledger with its avstämning against the learner's 1510 or 2440. `simulator/own_books.py` gives the learner's own books after the last month as that month's journal plus each earlier month's deviation from its reference solution (each month opens from the reference, section 6.4), and the rest of the year as the bokslut scenario's råbalans minus the reference books after the last month for the same run seed. A learner who booked everything right therefore starts from exactly the scenario's råbalans, and a mistake left in the simulator carries into the bokslut once. `services/bokslut.py` offers the start when every document and bankavstämning of the run is booked, right or wrong, keeps it as a snapshot in the learner's settings and starts a new bokslut run from it.

### 3.10 AI layer (`llm`)

```mermaid
flowchart LR
    F["Facts from the engine: document, key, learner answer, error code, rule text"]
    P["Prompt with Swedish glossary"]
    Q["Qwen (Hugging Face)"]
    G{"Guard"}
    OK["Shown, labelled as AI"]
    FB["Built in explanation"]

    F ==> P
    P ==> Q
    Q ==> G
    G == "passes" ==> OK
    G == "fails or model off" ==> FB
```

**Three uses.**
* `tutor.explain`: rephrases the already decided feedback in at most 120 words.
* `tutor.answer`: answers a learner question about the current exercise, from the supplied facts only; declines other topics.
* `scenario_text.generate`: returns JSON with company type, counterparty name, goods or service description and one situation sentence for a chosen recipe. The JSON is validated with Pydantic and its text is placed in the document template. Amounts and accounts are filled in by the recipe afterwards.

**Client (`client.py`).** `HF_TOKEN` is read from the environment, then Streamlit secrets. The model and provider are fixed and match ekonomistyrning and Juridikverkstan: Qwen3-14B on DeepInfra (the provider Wraith uses), reached through the Hugging Face router as `Qwen/Qwen3-14B:deepinfra`, because `huggingface_hub` has no DeepInfra client of its own. `chat` sends the request through `huggingface_hub.InferenceClient` with a 30 second timeout and temperature 0.2, switches Qwen3's thinking off with `/no_think` and removes any `<think>` block from the answer. If Qwen3-14B at DeepInfra fails for any reason but the token or the account (401, 402, 403), the same request goes to Qwen3-14B at NextBit, and only if that fails too to the far more expensive Qwen3-Next-80B-A3B-Instruct at DeepInfra. Every failure is logged and the last one is raised as `ModelUnavailable`. Identical prompts (same model, provider, system prompt, user prompt and token limit) are answered from a process wide cache of 256 entries.

**Guard (`guard.py`).** An answer is shown only if all hold: every amount in it exists among the supplied facts; every four digit account number exists among the supplied facts; no paragraph sign or law name appears that was not supplied; length within the limit; the text is Swedish (contains no long runs of English and no Chinese characters); the model's thinking block is removed. Otherwise the built in explanation is used and the failure is logged. "Supplied" means written in the facts text the model received: `read_claims` reads the facts and the answer with the same rules. A number before "kr", "kronor" or "SEK", or with a decimal comma or space grouped thousands, is an amount, compared in öre; a number before "%" or "procent" is a rate; another four digit number is an account number or a year; any other number of three or more digits must also be in the facts. Law names (bokföringslagen, mervärdesskattelagen and the others the content cites), their abbreviations, K2 and K3, chapters and paragraphs must appear in the facts. A run of English is three English function words within eight words; in English mode only the Chinese, Japanese and Korean check applies.

**Cleaning (`clean.py`).** Before the guard: Markdown headings and LaTeX are removed, known stiff phrases ("Sammanfattningsvis", "Det är viktigt att notera att") are dropped and the sentence gets its capital back, dashes used as punctuation become commas, a subtraction is written "minus", and English number formatting (1,234.56) becomes Swedish (1 234,56).

**Budget (`budget.py`).** 30 calls per session and a daily cap for the whole app, counted in the database. Identical prompts are cached. The daily cap is `LLM_DAILY_CAP` (default 200). The session count is kept in session state, the daily count in `llm_usage`; a call is counted before it is sent, and a cached answer costs nothing.

**Service (`services/ai.py`).** `available()` is true when a token is set; the interface shows AI controls only then. `ask(task, facts, max_words, language)` builds the system prompt with the glossary, asks the cache, checks and counts the budget, calls the model, cleans the answer and runs the guard. It returns the text, or no text with a status (off, session cap, daily cap, failed call, stopped by the guard) so the page shows its built in explanation. Failures are logged without the learner's text.

**Tutor (`services/tutor.py`, `ui/components/tutor.py`).** Both controls appear under the feedback of a graded practice exercise (Övningar, the Gör and Kontroll steps of a lesson, Repetition) and only when `available()` is true. `facts` writes the exercise as the learner saw it (type, instruction, underlag, the booked verifikation in Hitta felet, the kontoutdrag and huvudbok lines in Avstämning), the learner's answer (`SubmitResult.answer`, built by `practice.answer_lines`), the grade with its error codes, Vad som blev fel, Varför, the correct treatment with its verifikation and notes, the tip and the rule entry. `explain` (wrong answers only) asks for three to five short sentences, at most 120 words, that compare the answer with the key and use only the feedback's reasons. `answer` sends the learner's question (one line, at most 300 characters, not part of the facts the guard checks against) and asks for an answer from the facts only; for an off topic question the model writes the marker `[UTANFÖR]`, and the page shows its own polite refusal, so a refusal is always correct Swedish. In English mode the model is asked to answer in English; the facts stay in Swedish. Model text is shown escaped in a box labelled "Förklaring skapad av AI. Facit och belopp kommer från appens bokföringsmotor."; with no text the page says why (no safe answer, session cap, daily cap) and the built in feedback stands alone. The state belongs to the graded result, so grading again clears it. In the simulator, `booking_explanation` shows Förklara med andra ord under the feedback of a wrong booking or rättelse of a document; `tutor.explain_booking` uses `booking_facts`: the document, the booked verifikationer of that document (`SimSubmitResult.answer`), the same feedback lines and the event's rule entry, through the same `ai.ask`, guard, budget and cache. The bankavstämning and Fråga handledaren are not offered in the simulator.

**Nytt scenario (`llm/scenario_text.py`, `services/scenarios.py`).** Ten domestic recipes with an outside counterparty (supplier and customer invoices and payments, receipts, purchases of inventarier) support a story; internal documents, Skatteverket, the bank, the landlord and EU trade keep their text. `generate(recipe, category, seed, call)` asks for JSON with bransch, motpart, beskrivning and situation; the prompt names the role, the recipe's own description as the category, a starting letter drawn by seed (so each instance has its own prompt and is not served from the cache) and one example answer, at temperature 0.7. `ScenarioText` (Pydantic, frozen, no extra keys) caps every length and refuses digits, "kr", "%", "konto", dashes, markup, Chinese characters and English, a name without AB, HB or KB, a name containing one of about 90 well known companies and authorities, a situation that is not one sentence starting with "Företaget", and furniture, machines or computers under kontorsmateriel or förbrukningsmaterial. Anything refused, and no answer at all, gives a built in story from paired name and bransch lists, without a message. `services.scenarios.new_instance` draws a new seed for the same exercise, generates the story and keeps it in session state; `practice` applies it to the underlag: the counterparty with its bransch, the situation before the template's text, and the description after the recipe's own on the amount row ("Kontorsmateriel: papper och pärmar"), because the recipe's description decides the account. The amounts, the accounts and the key are the recipe's. The Övningar page shows "Nytt scenario" beside "Ny uppgift" when the model is configured and the exercise supports a story, and a caption under the underlag says the story is written by AI. `ai.complete` gives the raw text for such structured requests: no cleaning and no guard, so the caller validates everything itself.

**Swedish quality.** The system prompt includes the terms from `ordlista.yaml` and asks for short sentences. A cleaning step fixes known stiff phrases. Low temperature. Lesson text, rules and keys are never model written.

**Privacy.** Prompts contain exercise facts and the learner's question, no identifier. The privacy page says that questions to the tutor are processed by Hugging Face.

**Reuse.** `client.py`, the cleaning step and the budget are adapted from `utils/llm.py`, `utils/humanizer.py` and `utils/llm_budget.py` in the owner's ekonomistyrning repository.

### 3.11 Testing (kept small on purpose)

Tests exist where an error would teach wrong accounting, and nowhere else.

* `test_core.py`: money rounding, validation of an unbalanced verifikation, moms at each rate and on both sides of a dated change, one purchase from and one sale to another EU country, one payroll case, one depreciation case, one bankavstämning case, and one small month of about 15 verifikationer whose råbalans and reports were calculated by hand.
* `test_recipes.py`: each recipe once, with hand calculated figures written in the test.
* `test_bokslut.py` (version 2.0, phase 1): closing and carrying a year forward, a loss, a disposition with utdelning, bolagsskatt with a periodiseringsfond, rounding to tiotal kronor, the schablonintäkt floor, INK2 fields from a small journal, and for the bokslut scenario the hand calculated årsredovisning, INK2S, checks that fail on a missing bokslutspost and wrong inputs, a learner mistake flowing into the later keys, and next year's ingående balanser.
* `test_reskontra.py`, `test_payroll_rules.py` and `test_own_books.py` (version 2.0, phase 2): open items with a partial payment, a credit note and days overdue, and January's reskontror against 1510 and 2440 for run seed 3; the arbetsgivaravgift by year of birth and payment date, semesterlön, sjuklön with karensavdrag, särskild löneskatt and kostförmån, each with hand calculated figures; the bokslut råbalans from right books and from books with one mistake in each month.
* `test_guard.py`: the guard rejects an answer with an amount that was not supplied and accepts one that uses only supplied amounts (asked for by D6.1).
* `test_content.py`: runs `scripts/validate_content.py` (schemas, references, the four lesson fields, every recipe executed on a few sampled parameters, Swedish spelling guard).
* `test_smoke.py`: the app starts and every page loads in both languages, and every interface string has an English text.

`scripts/simulate_year_end.py` books the whole bokslut through the service layer, with one wrong booking and its rättelse, fills in the årsredovisning and INK2S, and checks every uppgift, every check, the hand calculated figures and next year's ingående balanser; CI runs it with `simulate_month.py --manad 2026-02`. `scripts/simulate_own_books.py` books both simulator months through the services with one January card purchase left on the wrong account, starts the bokslut from the learner's own books, checks that the råbalans is the scenario's with exactly that mistake moved, and books the whole bokslut; it runs in CI as well.

No tests for interface details, queries, services or the model's wording. No coverage target.

### 3.12 Security and privacy

No personal data, no trackers. Secrets only in Streamlit secrets. SQL through SQLAlchemy parameters. Rapportera fel has two ways: the GitHub issues link, and, when the owner sets `REPORT_EMAIL`, a mailto link built by `services/report.py` with the page (sidebar and Om appen) or the exercise id and seed (under the feedback of an exercise) in the subject and body. Nothing is stored, no form collects data and the sparkod is never put in the message; the learner sends it from their own mail program. Learner text (verifikation text, tutor questions) is length limited and shown as plain text. The sparkod is stored hashed. Model calls are capped.

### 3.13 Deployment

```mermaid
flowchart LR
    GH["GitHub main"] == "ruff and pytest" ==> CI["GitHub Actions"]
    GH ==> SCC["Streamlit Community Cloud"]
    SCC ==> PG[("Supabase PostgreSQL")]
    SCC ==> HF["Hugging Face"]
    KW["keep_warm workflow"] ==> SCC
```

Secrets: `DATABASE_URL`, `HF_TOKEN`, `LLM_DAILY_CAP`. The repository secret `APP_URL` holds the app address for `keep_warm.yml`. A scheduled workflow requests the app during European daytime to reduce cold starts and keep the database active.

### 3.14 Growth path

More learners: a paid host with more memory. A richer interface: replace `ui` and keep everything else, which principle 2 makes possible. Schema changes after launch: add a migration tool at that point. Further content: new YAML files and recipes, no structural change.

## 4. How the accounting is verified

No answer key with an amount or a kontering is typed by hand, and every figure a learner sees comes from the engine in `core`. The exceptions are the fixed items without figures, 33 resonemang and 12 klassificering: their key (`ratt`, or the `kategori` of each item) is written in the content file, with an explanation for every wrong alternativ, and was reviewed by hand (section 7.4, external review of 16 December 2026). The method has five layers, each catching a different kind of error.

### 4.1 Keys from recipes

Every exercise with figures is built from recipes (`src/ra/learning/recipes.py`): a kontering, beräkning, hitta felet or kedja names its recipe, and an avstämning generates its month of payments from the payment recipes (`learning/avstamning.py`). The recipe samples parameters from a seed, calls `core` and returns the document figures, the accepted verifikation, accepted alternative accounts and, for a beräkning, the calculation steps. The key therefore always agrees with the engine, and every attempt has new numbers. Money is integer öre; percentages go only through `Money.percent`, rounding half up to whole öre; rates and thresholds are read by date from `content/momssatser.yaml` and `content/parametrar.yaml`; accounts exist only in `content/kontoplan.yaml`.

### 4.2 Tests with hand calculated figures

The test set is small on purpose (section 3.11). Every recipe has one test whose expected figures were calculated by hand, with the arithmetic in a comment (`tests/test_recipes.py`). The engine has tests per behaviour (`tests/test_core.py`), and a whole month is calculated by hand: a small aktiebolag in June 2026 with 14 verifikationer, its råbalans, resultaträkning and balansräkning (`tests/hand_calculated_month.md`, encoded in `test_hand_calculated_month`). The engine agreed with that month on every line at the first run. When an engine bug is fixed, one test that would have caught it is added; a hand calculated figure is never changed without the owner's confirmation.

### 4.3 Validation of all content

`scripts/validate_content.py` runs in CI and in `tests/test_content.py`. It checks the schemas and references, runs every recipe and every exercise on five seeds and validates each key against the kontoplan, checks templates, calculation steps, explanations of wrong alternatives, row reasons and key points, compares each English file with its Swedish source, rejects ASCII misspellings and dashes in Swedish text, and realises every simulator month on five seeds, checking its ingående balanser against the open invoices and the kontoutdrag. `scripts/simulate_month.py` books a whole simulator month through the service layer, the way a learner does, and checks that every booking is graded right, the råbalans and balansräkning balance, and the bankavstämning and every uppdrag are completed.

### 4.4 Hand calculated February 2026

The simulator's second month for Nordvik Kontorsmiljö AB, run seed 3. Reviewed and published on 9 December 2026 (`status: publicerad` in `content/scenario_nordvik/februari/manad.yaml`). Moms follows the main rule for a company of Nordvik's size: January's moms is due on 12 March 2026, so it is still a skuld on 2650 at the end of February.

Amounts are in kronor. Every figure below was calculated by hand from the document figures: moms 25 procent of the amount without moms, moms in a receipt total × 25 / 125, skatteavdrag rounded down to whole kronor, arbetsgivaravgifter 31,42 procent of the summed bruttolön. The engine was then run on the same month through the services (every document booked, then the bankavstämning). **It agreed on every line at the first run:** 24 utgående balanser, the five resultaträkning lines, the rörelseresultat, årets resultat, both balansräkning totals and the momsrapport.

#### Where February starts

February opens from January's reference solution for the same seed, with January's bankavstämning booked, plus one planted error: invoice KD-4410 (IT support, 5 000,00 kr without moms) is on 6110 Kontorsmateriel instead of 6540 IT-tjänster. The result accounts keep January's amounts, because the year's result stays on them until the bokslut.

| Konto | Kontonamn | Debet | Kredit |
|---|---|---:|---:|
| 1220 | Inventarier, verktyg och installationer | 120 000,00 | |
| 1229 | Ackumulerade avskrivningar på inventarier | | 26 000,00 |
| 1460 | Lager av handelsvaror | 85 000,00 | |
| 1510 | Kundfordringar | 365 862,50 | |
| 1710 | Förutbetalda hyreskostnader | 18 500,00 | |
| 1930 | Företagskonto | 161 550,00 | |
| 2081 | Aktiekapital | | 25 000,00 |
| 2091 | Balanserad vinst eller förlust | | 423 250,00 |
| 2440 | Leverantörsskulder | | 73 125,00 |
| 2650 | Redovisningskonto för moms | | 46 538,50 |
| 2710 | Personalskatt | | 33 090,00 |
| 2731 | Avräkning lagstadgade sociala avgifter | | 33 776,50 |
| 3001 to 7832 | January's result accounts: 3001 251 650,00 and 3108 94 300,00 in kredit, the costs on 4010 to 7832 in debet | | |

Checks on the opening:
* 1510: faktura 1046 278 875,00 less kreditfaktura 1048 7 312,50, plus faktura 1049 to Finland 94 300,00 = 365 862,50.
* 2440: faktura SM-20511 41 875,00 + faktura SM-20587 31 250,00 = 73 125,00.
* 1930 equals January's kontoutdrag utgående saldo, 161 550,00.
* 2710 and 2731 are January's skatteavdrag and arbetsgivaravgifter (33 090,00 and 33 776,50), and 2650 is January's moms att betala (46 538,50).

#### The month's verifikationer

| Ver | Datum | Händelse | Konton och belopp |
|---|---|---|---|
| A1 | 1 feb | Februarihyran blir kostnad | 5010 D 18 500,00; 1710 K 18 500,00 |
| A2 | 2 feb | Rättelse av KD-4410 | 6540 D 5 000,00; 6110 K 5 000,00 |
| A3 | 3 feb | Leverantörsfaktura handelsvaror, 26 800 × 25 % = 6 700 | 4010 D 26 800,00; 2641 D 6 700,00; 2440 K 33 500,00 |
| A4 | 4 feb | Betalning SM-20511 | 2440 D 41 875,00; 1930 K 41 875,00 |
| A5 | 5 feb | Kundfaktura 1050, 35 200 × 25 % = 8 800 | 1510 D 44 000,00; 3001 K 35 200,00; 2611 K 8 800,00 |
| A6 | 9 feb | Inbetalning 1046 less kreditfaktura, 278 875 − 7 312,50 | 1930 D 271 562,50; 1510 K 271 562,50 |
| A7 | 10 feb | Kvitto 1 770,00; moms 1 770 × 25 / 125 = 354 | 6110 D 1 416,00; 2641 D 354,00; 1930 K 1 770,00 |
| A8 | 12 feb | Insättning på skattekontot, 33 090 + 33 776,50 | 1630 D 66 866,50; 1930 K 66 866,50 |
| A9 | 12 feb | Skatteverket drar arbetsgivardeklarationen | 2710 D 33 090,00; 2731 D 33 776,50; 1630 K 66 866,50 |
| A10 | 13 feb | Betalning SM-20587 | 2440 D 31 250,00; 1930 K 31 250,00 |
| A11 | 16 feb | Inbetalning 1049 från Finland | 1930 D 94 300,00; 1510 K 94 300,00 |
| A12 | 17 feb | Leverantörsfaktura IT, 5 100 × 25 % = 1 275 | 6540 D 5 100,00; 2641 D 1 275,00; 2440 K 6 375,00 |
| A13 | 18 feb | Kundfaktura 1051, 152 600 × 25 % = 38 150 | 1510 D 190 750,00; 3001 K 152 600,00; 2611 K 38 150,00 |
| A14 | 25 feb | Löner: 42 000 × 32 % = 13 440; 34 500 × 30 % = 10 350; 31 000 × 30 % = 9 300 | 7210 D 107 500,00; 2710 K 33 090,00; 1930 K 74 410,00 |
| A15 | 25 feb | Arbetsgivaravgifter 107 500 × 31,42 % = 33 776,50 | 7510 D 33 776,50; 2731 K 33 776,50 |
| A16 | 27 feb | Betalning KD-4502 | 2440 D 6 375,00; 1930 K 6 375,00 |
| A17 | 27 feb | Bankavgift | 6570 D 275,00; 1930 K 275,00 |
| A18 | 27 feb | Hyra för mars | 5010 D 18 500,00; 1930 K 18 500,00 |
| A19 | 28 feb | Marshyran till förutbetald kostnad | 1710 D 18 500,00; 5010 K 18 500,00 |
| A20 | 28 feb | Avskrivning 120 000 / 60 = 2 000 | 7832 D 2 000,00; 1229 K 2 000,00 |
| A21 | 28 feb | Momsomföring: utgående 8 800 + 38 150 = 46 950; ingående 6 700 + 354 + 1 275 = 8 329 | 2611 D 46 950,00; 2641 K 8 329,00; 2650 K 38 621,00 |
| A22 | 28 feb | Bankavstämning: avgift bankgirotjänst 55,00 and Tallbacka's payment of 1050, 44 000,00 | 6570 D 55,00; 1930 K 55,00; 1930 D 44 000,00; 1510 K 44 000,00 |

#### Results

**Företagskonto 1930:** 161 550,00 − 41 875,00 + 271 562,50 − 1 770,00 − 66 866,50 − 31 250,00 + 94 300,00 − 74 410,00 − 6 375,00 − 275,00 − 18 500,00 − 55,00 + 44 000,00 = **330 036,00**, the kontoutdrag's utgående saldo.

**Skattekontot 1630:** 66 866,50 − 66 866,50 = 0.

**Redovisningskonto för moms 2650:** January's 46 538,50 + February's 38 621,00 = 85 159,50 kredit. January's moms is declared and paid by 12 March, February's by 13 April (12 April is a Sunday).

**Resultaträkning för februari** (the month's movements):

| Rad | Belopp |
|---|---:|
| Nettoomsättning, 35 200 + 152 600 | 187 800,00 |
| Handelsvaror | −26 800,00 |
| Övriga externa kostnader: hyra 18 500 + 18 500 − 18 500; kontorsmateriel −5 000 + 1 416; IT 5 000 + 5 100; bank 275 + 55 | −25 346,00 |
| Personalkostnader, 107 500 + 33 776,50 | −141 276,50 |
| Av- och nedskrivningar | −2 000,00 |
| **Rörelseresultat** | **−7 622,50** |

**Momsrapport för februari:** utgående moms 25 % 46 950,00, ingående moms 8 329,00, moms att betala 38 621,00.

**Balansräkning 28 februari 2026:**

| Tillgångar | | Eget kapital och skulder | |
|---|---:|---|---:|
| Inventarier, 120 000 − 28 000 | 92 000,00 | Aktiekapital | 25 000,00 |
| Färdiga varor och handelsvaror | 85 000,00 | Balanserad vinst eller förlust | 423 250,00 |
| Kundfordringar: 1051 190 750,00 | 190 750,00 | Årets resultat, januari 90 132,50 and februari −7 622,50 | 82 510,00 |
| Förutbetalda kostnader (marshyran) | 18 500,00 | Leverantörsskulder (SM-20644) | 33 500,00 |
| Kassa och bank | 330 036,00 | Övriga skulder: moms 85 159,50, skatteavdrag 33 090,00, arbetsgivaravgifter 33 776,50 | 152 026,00 |
| **Summa tillgångar** | **716 286,00** | **Summa eget kapital och skulder** | **716 286,00** |

Årets resultat is the result accounts' utgående balanser: sales 439 450,00 + 94 300,00 = 533 750,00, less costs 451 240,00 = 82 510,00. This needs the engine change in `core.reports.balance_sheet` (section 3.7 and the CHANGELOG, W3.3).

#### Decisions

1. **Moms under the main rule.** A company with at most 40 miljoner kronor in beskattningsunderlag and monthly moms declares and pays on the 12th of the second month after the period. January's moms is therefore due on 12 March and is not paid in February; the momsomföring document says so. The earlier date, the 26th of the following month, needs the company's own request and was not chosen.
2. **The skattekonto in two steps.** The insättning (1630 against 1930) and Skatteverket's charge (2710 and 2731 against 1630) are separate verifikationer, as the app's existing recipes book them.
3. **The rättelse.** The planted error moves a cost between two cost accounts, so moms and the total result are unaffected; only the split of övriga externa kostnader changes.
4. **February starts from the app's January**, not from the learner's own bookings. Section 6 says so.

### 4.5 Hand calculated bokslut 2026 (status utkast)

The bokslut workspace's scenario (`content/bokslut_nordvik/bokslut.yaml`) for Nordvik Kontorsmiljö AB, räkenskapsåret 2026. Every figure below was calculated by hand from the råbalans and the uppgifter, then the engine was run on the same bokslut through the services (`scripts/simulate_year_end.py`, also in CI). **It agreed on every line:** the ten verifikationer, the resultaträkning, the balansräkning, the flerårsöversikt, the note on inventarier and the INK2S fields. The books are in whole kronor, so the årsredovisning in hela kronor (K2 punkt 3.9) needs no rounding, and the taxable income is a multiple of 500 kronor, so the skatt is whole kronor too.

#### The råbalans on 31 December 2026, before the bokslut

The result accounts hold the year so far. 2026 has the simulator's January and February salaries (107 500 kronor a month) and from March 110 000 kronor a month after a lönerevision, so arbetsgivaravgifterna for the year are 2 × 33 776,50 + 10 × 34 562 = 413 173 kronor, whole kronor. The råbalans balances with 1930 at 656 510 kronor.

| Konto | Debet | Kredit | | Konto | Debet | Kredit |
|---|---:|---:|---|---|---:|---:|
| 1220 | 120 000 | | | 3001 | | 3 881 373 |
| 1229 | | 46 000 | | 3108 | | 310 000 |
| 1460 | 85 000 | | | 4010 | 1 380 000 | |
| 1510 | 312 500 | | | 4075 | 95 000 | |
| 1630 | 1 250 | | | 5010 | 240 500 | |
| 1930 | 656 510 | | | 5410, 5460, 5800, 5910 | 104 100 | |
| 2081 | | 25 000 | | 6071, 6072 | 11 000 | |
| 2091 | | 423 250 | | 6110, 6212, 6230 | 43 500 | |
| 2440 | | 142 000 | | 6530 | 104 500 | |
| 2518 | 24 000 | | | 6540, 6570 | 64 800 | |
| 2611 | | 61 250 | | 7210 | 1 315 000 | |
| 2641 | 18 400 | | | 7510 | 413 173 | |
| 2650 | | 41 300 | | 7832 | 22 000 | |
| 2710 | | 33 860 | | 8314 | | 186 |
| 2731 | | 34 562 | | 8423 | 48 | |
| 2890 | | 12 500 | | | | |

The avstämning finds three differences: the skattekonto statement shows 1 138 kronor against 1 250 on 1630 (kostnadsränta 112 kronor for December), the inventering shows 92 400 kronor against 85 000 on 1460, and 12 500 kronor on 2890 is the buyer's payment for display furniture sold on 30 December.

#### The bokslutsposter

| Ver | Bokslutspost | Konton och belopp |
|---|---|---|
| B1 | Avskrivning december, 120 000 / 60 | 7832 D 2 000; 1229 K 2 000 |
| B2 | Avyttring: cost 20 000, two of five years written off 8 000, book value 12 000; price 10 000 + 25 % moms 2 500; loss 2 000 | 2890 D 12 500; 1229 D 8 000; 1220 K 20 000; 2611 K 2 500; 7973 D 2 000 |
| B3 | Lagerförändring, 92 400 − 85 000 | 1460 D 7 400; 4960 K 7 400 |
| B4 | Kostnadsränta på skattekontot | 8423 D 112; 1630 K 112 |
| B5 | Upplupen redovisningstjänst for December (at least 7 000 kronor, so it is periodised under K2) | 6530 D 9 500; 2990 K 9 500 |
| B6 | Hyran för januari 2027 | 1710 D 18 500; 5010 K 18 500 |
| B7 | Momsomföring: utgående 61 250 + 2 500 = 63 750; ingående 18 400 | 2611 D 63 750; 2641 K 18 400; 2650 K 45 350 |
| B8 | Periodiseringsfond: result before bokslutsdispositioner 397 938 − 2 000 − 2 000 + 7 400 − 112 − 9 500 + 18 500 = 410 226; överskott before the avsättning 410 226 + 7 960 (6072 7 800 and 8423 160) − 186 (8314) = 418 000; 25 % = 104 500 | 8811 D 104 500; 2126 K 104 500 |
| B9 | Skatt: överskott 418 000 − 104 500 = 313 500, already whole tiotal kronor; 20,6 % = 64 581 | 8910 D 64 581; 2512 K 64 581 |
| B10 | Årets resultat: 410 226 − 104 500 − 64 581 = 241 145 | 8999 D 241 145; 2099 K 241 145 |

#### The årsredovisning

**Resultaträkning:** nettoomsättning 3 881 373 + 310 000 = 4 191 373; handelsvaror 1 380 000 + 95 000 − 7 400 = −1 467 600; övriga externa kostnader 222 000 (hyra after B6) + 31 000 + 8 400 + 18 700 + 46 000 + 3 200 + 7 800 + 21 300 + 14 400 + 7 800 + 114 000 + 61 200 + 3 600 = −559 400; personalkostnader 1 315 000 + 413 173 = −1 728 173; av- och nedskrivningar −24 000; övriga rörelsekostnader −2 000. **Rörelseresultat 410 200.** Ränteintäkter 186 and räntekostnader −160 give **resultat efter finansiella poster 410 226**; bokslutsdispositioner −104 500 give resultat före skatt 305 726; skatt −64 581 gives **årets resultat 241 145**.

**Balansräkning 31 december 2026:**

| Tillgångar | | Eget kapital och skulder | |
|---|---:|---|---:|
| Inventarier, 100 000 − 40 000 | 60 000 | Aktiekapital | 25 000 |
| Färdiga varor och handelsvaror | 92 400 | Balanserad vinst eller förlust | 423 250 |
| Kundfordringar | 312 500 | Årets resultat | 241 145 |
| Övriga fordringar (skattekontot) | 1 138 | Periodiseringsfonder | 104 500 |
| Förutbetalda kostnader | 18 500 | Leverantörsskulder | 142 000 |
| Kassa och bank | 656 510 | Skatteskulder, 64 581 − 24 000 | 40 581 |
| | | Övriga skulder: moms 41 300 + 45 350, skatteavdrag 33 860, avgifter 34 562 | 155 072 |
| | | Upplupna kostnader | 9 500 |
| **Summa tillgångar** | **1 141 048** | **Summa eget kapital och skulder** | **1 141 048** |

**Flerårsöversikt 2026:** soliditet (689 395 + 0,794 × 104 500) / 1 141 048 = 67,7 procent, 68 rounded (K2 punkt 5.5 and example 5 a). **Fritt eget kapital** 304 547 + 118 703 + 241 145 = 664 395; with the board's proposed utdelning of 60 000, 604 395 is balanserat i ny räkning. **Noten om inventarier:** anskaffningsvärde 120 000, avyttring 20 000, utgående 100 000; avskrivningar ingående 24 000, avyttring 8 000, årets 24 000, utgående 40 000; redovisat värde 60 000, the balansräkning's amount.

**INK2S:** 4.1 241 145; 4.3 a 64 581; 4.3 c 7 960; 4.5 c 186; 4.15 = 241 145 + 64 581 + 7 960 − 186 = 313 500, the överskott the skatt was computed on, moved to 1.1.

**Last year (jämförelsetal):** the balansräkning for 2025 is the simulator's ingående balanser for 1 January 2026, line by line (the validator checks this); its årets resultat 118 703 and balanserat resultat 304 547 together are the 423 250 on 2091, as the stämma in 2026 balanced the 2025 result. The resultaträkning for 2025 (nettoomsättning 3 620 000, resultat efter finansiella poster 149 500, skatt 30 797 = 20,6 % of 149 500) and the flerårsöversikt for 2023 and 2024 are the scenario's own facts.

### 4.6 Hand calculated December 2026 (status utkast)

December for run seed 3, worked out by hand from the documents (`content/scenario_nordvik/december/`) and the bokslut's råbalans, in plain arithmetic outside the engine, then compared with the engine. Every amount is fixed except the two bank fees, 300 kronor (d12) and 50 kronor (the planted row) for seed 3. **The engine agreed on every account**, both the ingående balanser on 30 November and the utgående balanser after the bankavstämning.

| Verifikation | Debet | Kredit |
|---|---|---|
| d01 Kundfaktura 1190, 140 000 + 25 % | 1510 175 000 | 3001 140 000, 2611 35 000 |
| d02 Leverantörsfaktura SM-21305 | 4010 48 000, 2641 12 000 | 2440 60 000 |
| d03 Inbetalning faktura 1188 | 1930 45 000 | 1510 45 000 |
| d04 Kortköp 7 000 inklusive moms | 6110 5 600, 2641 1 400 | 1930 7 000 |
| d05 Leverantörsfaktura KD-4720 | 6540 20 000, 2641 5 000 | 2440 25 000 |
| d06 Till skattekontot, november | 1630 68 422 | 1930 68 422 |
| d07 Skatteverket drar november | 2710 33 860, 2731 34 562 | 1630 68 422 |
| d08 Betalning faktura SM-21240 | 2440 40 000 | 1930 40 000 |
| d09 Kundfaktura 1191, 105 000 + 25 % | 1510 131 250 | 3001 105 000, 2611 26 250 |
| d10 Löner: 43 000 + 35 500 + 31 500 | 7210 110 000 | 2710 33 860, 1930 76 140 |
| d11 Arbetsgivaravgifter 31,42 % | 7510 34 562 | 2731 34 562 |
| d12 Bankavgift | 6570 300 | 1930 300 |
| Bankavstämning: avgift 50, inbetalning 6 250 | 6570 50, 1930 6 250 | 1930 50, 1510 6 250 |

Moms for December: utgående 35 000 + 26 250 = 61 250 kronor, ingående 12 000 + 1 400 + 5 000 = 18 400 kronor, the råbalans's 2611 and 2641, so both are zero on 30 November. Bank: the råbalans's 656 510 kronor less December's movements (+45 000 − 7 000 − 68 422 − 40 000 − 76 140 − 300 − 50 + 6 250 = −140 662) gives 797 172 kronor on 30 November, the kontoutdrag's ingående saldo. Kundfordringar on 30 November: 312 500 − 175 000 + 45 000 − 131 250 + 6 250 = 57 500 kronor (item 1188); leverantörsskulder 142 000 − 60 000 + 40 000 − 25 000 = 97 000 kronor (item SM-21240). 2710 and 2731 hold November's 33 860 and 34 562 kronor. December's result: 245 000 − 48 000 − 5 600 − 20 000 − 110 000 − 34 562 − 350 = 26 488 kronor.

## 5. Source checks (källkontroll)

Every law, rate, threshold and BAS account used in the app is checked against the official source in the task that introduces it, and logged here: date, what, where, result. One row per check, newest last. Sources are riksdagen.se, skatteverket.se, bfn.se and bas.se. What cannot be checked gets status utkast and waits for the owner. Rates, parameters and rule entries are checked again every January and July.

| Date | What | Where | Result |
|---|---|---|---|
| 2026-11-11 | BAS-kontoplanen: numbers and names for the 58 accounts in `content/kontoplan.yaml` (D2.2) | Official publication "Kontoplan BAS 2026", file `BAS_kontoplan_2026_v2.xlsx` (sheet version v 1.1), linked from https://www.bas.se/kontoplaner/ ; direct file https://www.bas.se/wp-content/uploads/2026/04/BAS_kontoplan_2026_v2.xlsx ; SHA 256 a86b39937fab280d4e5db895c04c2af6e145695863d4845ff14eea5d0302328a | All 58 numbers exist; names copied from the file by script; none of them is marked # (not for K2). Found while checking: 4515 is "råvaror och material", so EU purchases of trade goods use 4075; account 4598 does not exist in BAS 2026. Kind, normal side, report line and moms role are the app's classification, not part of the BAS file; owner to review. |
| 2026-11-11 | Momssatser 25, 12 and 6 procent (D2.4) | Skatteverket, "Momssatser och undantag från moms", https://www.skatteverket.se/foretag/moms/saljavarorochtjanster/momssatserochundantagfranmoms.4.58d555751259e4d66168000409.html (page modified 2026-11-02) | Confirmed: 25 procent on almost all goods and services, 12 procent for example restaurang- and cateringtjänster and hotel rooms, 6 procent for example persontransporter, böcker and dagstidningar. Written to `content/momssatser.yaml`. |
| 2026-11-11 | Temporary rate on livsmedel (D2.4) | Skatteverket, Rättslig vägledning "Livsmedel", https://www4.skatteverket.se/rattsligvagledning/470410.html ; prop. 2025/26:55 "Tillfälligt sänkt mervärdesskatt på livsmedel" (PDF linked from that page) | 6 procent from 1 April 2026 up to and including 31 December 2027; 12 procent up to 31 March 2026 and again from 1 January 2028. The rate follows the date of the beskattningsgrundande händelse. Written as three dated rows for code `livsmedel`. |
| 2026-11-11 | (a) Köp av varor från annat EU-land (D2.5) | Skatteverket, "Köpa varor från andra EU-länder", https://www.skatteverket.se/foretag/moms/kopavarorochtjanster/inkopfranandraeulander/kopavarorfranandraeulander.4.3a7aab801183dd6bfd380005738.html (modified 2026-09-24) | Seller VAT registered in another EU country, goods transported between EU countries, buyer gives its VAT number. Seller charges no moms; buyer reports the purchase in ruta 20, calculates Swedish utgående moms in ruta 30 to 32 and deducts it as ingående moms in ruta 48 (if the purchase is for the momspliktig business). |
| 2026-11-11 | (b) Köp av tjänster från annat EU-land (D2.5) | Skatteverket, "Köpa tjänster från andra EU-länder", https://www.skatteverket.se/foretag/moms/kopavarorochtjanster/inkopfranandraeulander/kopatjansterfranandraeulander.4.361dc8c15312eff6fd1d011.html (modified 2026-10-30) | Huvudregel: buyer gives its VAT number, seller invoices without moms, buyer reports the base in ruta 21, utgående moms in ruta 30 to 32 and deducts it in ruta 48. |
| 2026-11-11 | (c) Försäljning av varor till företag i annat EU-land (D2.5) | Skatteverket, "Sälja varor till andra EU-länder", https://www.skatteverket.se/foretag/moms/saljavarorochtjanster/forsaljningtillandraeulander/saljavarortillandraeulander.4.18e1b10334ebe8bc8000782.html (modified 2026-07-20) | No Swedish moms if the buyer is VAT registered in another EU country and gives its number, and the goods are transported out of Sverige (seller needs proof). Invoice states the buyer's VAT number and a reason for no moms, for example "Undantagen från skatteplikt". Reported in ruta 35 and in the periodisk sammanställning. |
| 2026-11-11 | (d) Försäljning av tjänster till företag i annat EU-land (D2.5) | Skatteverket, "Sälja tjänster till andra EU-länder", https://www.skatteverket.se/foretag/moms/saljavarorochtjanster/forsaljningtillandraeulander/saljatjanstertillandraeulander.4.76a43be412206334b89800010696.html (modified 2026-10-23) | Huvudregel to a beskattningsbar person: no Swedish moms, the buyer reports moms in its country. Seller reports the amount in ruta 39 and in the periodisk sammanställning. |
| 2026-11-11 | Invoice requirements for (c) and (d) (D2.5) | Skatteverket, "Momslagens regler om fakturering", https://www.skatteverket.se/foretag/moms/saljavarorochtjanster/momslagensregleromfakturering.4.58d555751259e4d66168000403.html (modified 2026-11-06) | A full invoice has the seller's VAT number, and the buyer's VAT number when the buyer is liable (omvänd betalningsskyldighet). Goods to another EU country: "10 kap. 42 § ML", "Artikel 138 i mervärdesskattedirektivet" or another reason such as "Undantagen från skatteplikt". Services under the huvudregel: "Omvänd betalningsskyldighet" or "Reverse charge"; invoice no later than the 15th of the month after the service. |
| 2026-11-11 | Momsdeklaration rutor 20, 21, 30, 35, 39 and 48 (D2.5) | Skatteverket, "Fylla i momsdeklarationen", https://www.skatteverket.se/foretag/moms/deklareramoms/fyllaimomsdeklarationen.4.3a2a542410ab40a421c80004214.html ; "Lämna momsdeklaration via fil i e-tjänsten", https://www.skatteverket.se/foretag/moms/deklareramoms/lamnamomsdeklarationviafilietjansten.4.2fb39afe18dabf1e4d223cc.html | Ruta 20 inköp av varor från annat EU-land, 21 inköp av tjänster från annat EU-land, 30 to 32 utgående moms 25, 12 and 6 % on those purchases, 35 försäljning av varor till annat EU-land, 39 försäljning av tjänster enligt huvudregeln, 48 ingående moms att dra av. |
| 2026-11-11 | BAS accounts for EU trade (D2.5) | BAS kontoplan 2026 v 1.1 (same file as D2.2) | Names confirm 4075 "Inköp av handelsvaror från annat EU-land, 25 % moms", 4535 "Inköp av tjänster från annat EU-land, 25 %", 2645 "Beräknad ingående moms på förvärv från utlandet", 3108 "Försäljning varor till annat EU-land, momsfri", 3308 "Försäljning tjänster till annat EU-land". For utgående moms on an EU purchase of goods the app uses 2614 "Utgående moms omvänd betalskyldighet, 25 %" because 2615 is for import (outside the EU) and no other EU account exists; BAS konteringsinstruktioner are not freely published, so the owner should confirm this choice. All accounts were already in the subset; none added. |
| 2026-11-11 | Arbetsgivaravgifter, full general rate (D2.6) | Skatteverket, "Arbetsgivaravgifter", https://www.skatteverket.se/foretag/arbetsgivare/arbetsgivaravgifterochskatteavdrag/arbetsgivaravgifter.4.233f91f71260075abe8800020817.html ; Rättslig vägledning "Arbetsgivaravgifternas storlek", https://www4.skatteverket.se/rattsligvagledning/edition/2026.14/1333.html | Full arbetsgivaravgift is 31,42 procent of bruttolön and förmånsvärden; the table shows 31,42 procent for both 2026 and 2020 to 2025. Written to `content/parametrar.yaml` as `arbetsgivaravgift_full` from 2020-01-01. Reduced rates by age (for example 19 to 23 year olds from 1 April 2026 to 30 September 2027, and born 1958 or earlier) exist and are not modelled. |
| 2026-11-11 | Balansräkning line names (D2.8) | Årsredovisningslag (1995:1554), bilaga 1, https://www.riksdagen.se/sv/dokument-och-lagar/dokument/svensk-forfattningssamling/arsredovisningslag-19951554_sfs-1995-1554/ | Used: Inventarier, verktyg och installationer; Färdiga varor och handelsvaror; Kundfordringar; Övriga fordringar; Förutbetalda kostnader och upplupna intäkter; Kassa och bank; Aktiekapital; Balanserad vinst eller förlust; Årets resultat; Skulder till kreditinstitut; Leverantörsskulder; Skatteskulder; Övriga skulder; Upplupna kostnader och förutbetalda intäkter. ÅRL bilaga 2 has no separate Handelsvaror line, so the K2 schema below was checked as well. |
| 2026-11-11 | Resultaträkning line names under K2 (D2.8) | Bokföringsnämndens vägledning "Årsredovisning i mindre företag (K2)", konsoliderad version, https://www.bfn.se/wp-content/uploads/vl16-10-k2ar-kons2025.pdf , punkt 4.4 | K2 kostnadsslagsindelad: Nettoomsättning; Råvaror och förnödenheter; Handelsvaror (cost of sold handelsvaror); Övriga externa kostnader; Personalkostnader; Av- och nedskrivningar av materiella och immateriella anläggningstillgångar; Rörelseresultat; Övriga ränteintäkter och liknande resultatposter; Räntekostnader och liknande resultatposter; Resultat efter finansiella poster. "Skatt på årets resultat" and "Årets resultat" checked in ÅRL bilaga 2. |
| 2026-11-13 | Verifikationens innehåll, rule entry `bfl.5.7` (D3.1) | Bokföringslag (1999:1078) 5 kap. 6 to 9 §§ on riksdagen.se, https://www.riksdagen.se/sv/dokument-och-lagar/dokument/svensk-forfattningssamling/bokforingslag-19991078_sfs-1999-1078/ (ändrad t.o.m. SFS 2024:342) | 7 § confirmed: the verifikation states when it was compiled, when the affärshändelse occurred, what it concerns, the amount and the motpart, plus a verifikationsnummer or other identifier. Written in plain Swedish in `content/regler/bfl.yaml`. |
| 2026-11-13 | Candidate account for utlägg (D3.2) | BAS kontoplan 2026 v 1.1 (same file as D2.2, same SHA 256) | 2820 "Kortfristiga skulder till anställda" exists, with no K2 exclusion mark; 2890 "Övriga kortfristiga skulder" confirmed. 2820 was not added because D3.2 uses only accounts already in the subset; question for the owner. |
| 2026-11-13 | Hand calculated month, expected figures (D2.8, owner step done by an AI assistant with the owner's permission) | Hand arithmetic written in `tests/test_core.py` above `HAND_MONTH_CLOSING`; tables filled in `tests/hand_calculated_month.md` | Råbalans 395 447 both sides, årets resultat -58 947, summa tillgångar 278 500. The engine agreed on every line at the first run. |
| 2026-11-13 | Owner check of the kontoplan classification (D2.2) | `content/kontoplan.yaml`, ten accounts: 1229, 1630, 1650, 1710, 2099, 2641, 2645, 2910, 3740, 7832, 8310, 8910 | Kind, normal side and report line consistent with the kontoklass and with ÅRL bilaga 1 and K2 punkt 4.4 lines. 4535 under Råvaror och förnödenheter stays as noted in section 6.3. |
| 2026-11-13 | 2614 versus 2615 for EU purchases (D2.5 owner step) | BAS kontoplan 2026 v 1.1 (same file and SHA 256 as D2.2) | 2614 "Utgående moms omvänd betalskyldighet, 25 %"; 2615 "Utgående moms import av varor, 25 %". 2614 is the EU account; approved. Vendor guides (bokio.se help, forum.spiris.se) book EU purchases with 2614 and 2645 the same way. |
| 2026-11-13 | Utlägg account (D3.2 question) | BAS kontoplan 2026 v 1.1: 2820 "Kortfristiga skulder till anställda" (no K2 mark); https://www.bokio.se/hjalp/bokforing/bokforingshjalp/bokfora-inkop-med-privata-medel-anstallda/ | Bokio books the employee's claim on 2890. Decision: key 2890, 2820 accepted; 2820 added to the kontoplan. |
| 2026-11-13 | Momsbetalning through the skattekonto (D3.2 question) | Fortnox företagsguide, https://www.fortnox.se/fortnox-foretagsguide/bokforingstips/moms-pa-skattekonto | Two steps: debet 1630, kredit 1930 (transfer), then debet 2650, kredit 1630 (Skatteverket's debitering). The momsbetalning recipe is now the second step; the first is betalning_skattekonto. Same pattern as the payroll recipes, so the D2.6 three verifikation approach is confirmed by the same source. |
| 2026-11-14 | Bokföringslag rule entries `bfl.2.1`, `bfl.4.1`, `bfl.4.2`, `bfl.5.1`, `bfl.5.2`, `bfl.5.5`, `bfl.5.6`, `bfl.5.7`, `bfl.7.2` (D4.1) | Bokföringslag (1999:1078), official text from riksdagen.se (open data `data.riksdagen.se/dokument/sfs-1999-1078.text`, ändrad t.o.m. SFS 2024:342); page https://www.riksdagen.se/sv/dokument-och-lagar/dokument/svensk-forfattningssamling/bokforingslag-19991078_sfs-1999-1078/ | Confirmed: 2:1 a juridisk person is bokföringsskyldig unless 2 to 5 §§ say otherwise; 4:1 the five parts of the duty; 4:2 god redovisningssed; 5:1 registreringsordning and systematisk ordning; 5:2 kontanta in- och utbetalningar senast påföljande arbetsdag, others så snart det kan ske; 5:5 rättelse states when and by whom; 5:6 one verifikation per affärshändelse, gemensam verifikation allowed; 5:7 content of a verifikation; 7:2 bevarandetid to the end of the seventh year after the calendar year in which the räkenskapsår ended. |
| 2026-11-14 | Mervärdesskattelag rule entries `ml.16.5`, `ml.9.2`, `ml.13.6`, `ml.16.17`, `ml.7.14` (D4.1) | Mervärdesskattelag (2023:200), riksdagen.se open data `sfs-2023-200.text` (ändrad t.o.m. SFS 2026:1025); page https://www.riksdagen.se/sv/dokument-och-lagar/dokument/svensk-forfattningssamling/mervardesskattelag-2023200_sfs-2023-200/ | Confirmed: 3:1 transactions subject to moms; 16:5 the seller is betalningsskyldig (huvudregel); 9:2 25 procent; 9:4 and 9:5 12 procent for rumsuthyrning and restaurang- och cateringtjänster; 9:8 6 procent for persontransporter; 9:19 6 procent on livsmedel (marked to become 9:3 at 12 procent from 2028-01-01, matching `momssatser.yaml`); 13:6 avdragsrätt for beskattade transaktioner; 16:9 and 16:17 köparen betalningsskyldig for tjänster from a non-established seller and for unionsinterna förvärv; 7:14 utgående moms in the period when the sale is or should be bokförd under god redovisningssed. |
| 2026-11-14 | Skatteförfarandelag rule entry `sfl.26.10` and the legal basis of `skv.arbetsgivardeklaration` and `skv.skattekonto` (D4.1) | Skatteförfarandelag (2011:1244), riksdagen.se open data `sfs-2011-1244.text` (ändrad t.o.m. SFS 2026:1305) | Confirmed: 26:3 arbetsgivardeklaration per redovisningsperiod; 26:10 kalendermånad is the main rule; 26:11 kalenderkvartal for moms up to 40 miljoner kronor; 26:13 monthly on request; 26:26 and 26:27 table: arbetsgivardeklaration for a month due the 12th of the next month (17 January, 17 August), monthly momsdeklaration by the punktskatt column, the 12th of the second month after the period (17th in January and August); 61:1 what the skattekonto holds; 62:3 tax due on the deklaration day. |
| 2026-11-14 | Skatteverket pages for `skv.arbetsgivardeklaration` and `skv.skattekonto` (D4.1) | https://www.skatteverket.se/foretag/arbetsgivare/lamnaarbetsgivardeklaration/narskajaglamnaarbetsgivardeklaration.4.361dc8c15312eff6fd13c11.html ; https://www.skatteverket.se/foretag/skatterochavdrag/skattekontobetalaochfatillbaka.4.6a6688231259309ff1f800029122.html | Most employers declare by the 12th of the month after the salary payment, payment due the same day for turnover up to 40 miljoner kronor; zero declaration when nothing is paid. Skattekonto page describes inbetalningar and debiterade skatter. |
| 2026-11-14 | Årsredovisningslag rule entries `arl.2.1`, `arl.2.4`, `arl.3.1` (D4.1) | Årsredovisningslag (1995:1554), riksdagen.se open data `sfs-1995-1554.text`; page https://www.riksdagen.se/sv/dokument-och-lagar/dokument/svensk-forfattningssamling/arsredovisningslag-19951554_sfs-1995-1554/ | Confirmed: 2:1 the four parts of the årsredovisning (kassaflödesanalys for larger companies); 2:4 första stycket 4 intäkter och kostnader hänförliga till räkenskapsåret oavsett betalning; 3:1 to 3:3 content of balansräkning and resultaträkning and uppställningsformer in bilagor 1 to 3. |
| 2026-11-14 | K2 rule entry `bfnar.2016.10` (D4.1) | Bokföringsnämnden, "Beslutade redovisningsregler", https://www.bfn.se/redovisningsregler/beslutade-redovisningsregler/ ; vägledning https://www.bfn.se/wp-content/uploads/vl16-10-k2ar-kons2025.pdf | K2 is the simplified alternative to K3 for mindre företag. Changes decided 16 June 2025 apply to räkenskapsår that begin after 31 December 2025, among them the periodisering limit in punkt 2.4 raised to 7 000 kronor. |
| 2026-11-14 | Inventarier av mindre värde, rule entry `il.18.4`, and the prisbasbelopp for 2026 (D4.1, used in D4.3) | Inkomstskattelag (1999:1229) 18 kap. 4 §, riksdagen.se open data `sfs-1999-1229.text`; Skatteverket "Belopp och procent inkomstår 2026", https://www.skatteverket.se/privat/skatter/beloppochprocent/2026.4.1522bf3f19aea8075ba21.html (modified 2026-04-23) | 18:4: direct deduction for inventarier of mindre värde (anskaffningsvärde without moms below half a prisbasbelopp, related items counted together) or with an economic life of at most three years. Prisbasbelopp 2026: 59 200 kronor, so the limit is 29 600 kronor. |
| 2026-11-14 | Momsdeklaration fields for domestic sales (D4.4) | Skatteverket, "Fylla i momsdeklarationen", https://www.skatteverket.se/foretag/moms/deklareramoms/fyllaimomsdeklarationen.4.3a2a542410ab40a421c80004214.html (modified 2026-09-21) | Skatteverket now calls the boxes fält. Fält 05 momspliktig försäljning inom Sverige exklusive moms; fält 10, 11, 12 utgående moms 25, 12 and 6 %; fält 48 ingående moms att dra av; fält 49 moms att betala eller få tillbaka, the sum of fält 10 to 12, 30 to 32 and 60 to 62 minus fält 48. Lessons use "fält". |
| 2026-11-16 | Invented names in the simulator scenario (D5.1) | Web search (Firecrawl) for each company name in quotes: Fjällmo Arkitektkontor, Gransjö Tandvårdsklinik, Tallbacka Fastighetsförvaltning, Sörby Möbelgrossist, Kvarnby Datahjälp, Kvisthöjden, Ljusbergs Kontorshandel, Vibeholt Siddemøbler, Routakorpi, Nordvik Kontorsmiljö | No company with these names found; Routakorpi occurs only as a Finnish surname. "Sjöbrinken" and "Kuusirinne" were dropped because real companies and housing associations use them. Organisation numbers and momsregistreringsnummer are given a wrong check digit (Luhn for Sweden, modulus 11 for Denmark and Finland), which the loader checks. |
| 2026-12-07 | Content and accounting review (D7.1, owner step done by an AI assistant with the owner's permission) | All 25 recipes on seeds 1 to 5 against BAS 2026 v 1.1 and the treatments in the rows above; the 20 lessons, 22 rule entries and feedback against the rows above; Skatteverket's wording "göra skatteavdrag" on https://www.skatteverket.se/foretag/arbetsgivare/arbetsgivaravgifterochskatteavdrag.4.18e1b10334ebe8bc80005862.html and Rättslig vägledning "Vem ska göra skatteavdrag?", https://www4.skatteverket.se/rattsligvagledning/edition/2026.14/326179.html | No recipe or engine error. Nine content findings, listed and fixed in section 7.4; one was a fact error in text (m1.l2 example) and one a wrong tip (livsmedel rate by invoice date instead of delivery date). |
| 2026-12-08 | Due date of the arbetsgivardeklaration for January 2026 (W3.3) | Skatteverket, "När ska jag lämna arbetsgivardeklaration?", https://www.skatteverket.se/foretag/arbetsgivare/lamnaarbetsgivardeklaration/narskajaglamnaarbetsgivardeklaration.4.361dc8c15312eff6fd13c11.html | Turnover at most 40 miljoner kronor: pay paid out in January is declared by 12 February 2026; avdragen skatt and arbetsgivaravgifter are paid by the same day. Used for February's events f08 and f09. |
| 2026-12-08 | Due date of a monthly momsdeklaration (W3.3) | Skatteverket, "När ska jag deklarera moms?", https://www.skatteverket.se/foretag/moms/deklareramoms/narskajagdeklareramoms.4.6d02084411db6e252fe80008988.html ; "Deklarera moms", https://www.skatteverket.se/foretag/moms/deklareramoms.4.7459477810df5bccdd480006935.html | Kalendermånad with beskattningsunderlag at most 40 miljoner kronor: the 12th in the second month after the period (the 17th in January and August), unless the company on its own request has a decision on an earlier date; above 40 miljoner, or with such a decision, the 26th in the month after the period (the 27th in December). The moms is to be paid by the same day. The simulator uses the main rule: January's moms is due on 12 March 2026 and February's on 13 April 2026, because 12 April is a Sunday and Skatteverket moves a due date on a weekend or helgdag to the next weekday ("Viktiga datum", https://www.skatteverket.se/privat/etjansterochblanketter/viktigadatum.4.5d699354142b230302034e.html). The earlier date was not chosen (owner's decision, 9 December 2026). |
| 2026-12-16 | BAS-kontoplanen, all 59 accounts (external review) | The same file as D2.2, downloaded again from https://www.bas.se/wp-content/uploads/2026/04/BAS_kontoplan_2026_v2.xlsx | SHA 256 unchanged (a86b3993…328a). Every number and name in `content/kontoplan.yaml` equals the file, apart from line breaks inside five names in the file. |
| 2026-12-16 | Prisbasbelopp 2026, the K2 limit for periodisering, the moms on livsmedel and the full arbetsgivaravgift (external review) | SCB, "Prisbasbeloppet för år 2026"; Bokföringsnämnden's changes to BFNAR 2016:10 of 16 June 2025 as summarised by KPMG; regeringen.se on prop. 2025/26:55; https://www.skatteverket.se/arbetsgivaravgifter | Confirmed: 59 200 kronor (half 29 600); posts under 7 000 kronor need not be periodised from räkenskapsår 2026; livsmedel 6 procent from 1 April 2026 to 31 December 2027, 12 procent for restaurant and catering services; full avgift 31,42 procent in 2026. |
| 2026-12-16 | Lower arbetsgivaravgifter by age (external review, added to the förenkling of m5.l2) | Skatteverket, "Lägre arbetsgivaravgifter för ungdomar" (31 March 2026), https://skatteverket.se/omoss/pressochmedia/nyheter/2026/nyheter/lagrearbetsgivaravgifterforungdomar.5.70685bee19c85dd5dd02b10.html ; https://www.skatteverket.se/arbetsgivaravgifter | 20,81 procent for employees aged 19 to 23 (born 2003 to 2007 in 2026, 2004 to 2008 in 2027) on ersättning up to 25 000 kronor per kalendermånad, full avgift above it, for ersättning paid 1 April 2026 to 30 September 2027; from 1 January 2026 only the ålderspensionsavgift, 10,21 procent, for those who have turned 67 at the start of the year. Not modelled; the lesson says so. |
| 2026-12-18 | Bolagsskatt, beskattningsbar inkomst, periodiseringsfond, representation and ränta on the skattekonto (phase 1 of version 2.0) | Inkomstskattelag (1999:1229), riksdagen.se open data `sfs-1999-1229.text` (ändrad t.o.m. SFS 2026:2175), read in full locally | 65 kap. 10 §: 20,6 procent for juridiska personer (lag 2018:1206); 1 kap. 7 §: överskottet minus allmänna avdrag is rounded down to helt **tiotal** kronor (the app had first assumed hundratal; corrected before any code was written); 30 kap. 5 §: at most 25 procent of the överskott före avdraget; 30 kap. 6 a §: schablonintäkt = statslåneräntan at the end of November the year before the year the beskattningsår ends × the funds at the start of the year, at least 0,5 procent; 30 kap. 7 §: återföring senast det sjätte beskattningsåret; 16 kap. 2 §: representation, förtäring only as enklare förtäring that is not a måltid; 9 kap. 4 §: svenska allmänna skatter may not be deducted; 8 kap. 7 §: ränta on återbetald skatt under SFL 65 kap. 16 § is skattefri; 9 kap. 8 §: ränta under SFL 65 kap. may not be deducted. Used in `core/tax.py`, `content/parametrar.yaml`, the recipes for skatt and periodiseringsfond, the rules il.1.7, il.65.10, il.30, il.16.2 and il.skattekonto, and lessons M9 L1 to L3. |
| 2026-12-18 | Årsredovisningens delar, underskrifter, jämförelsetal, noter, förvaltningsberättelse and offentliggörande (phase 1) | Årsredovisningslag (1995:1554), riksdagen.se open data `sfs-1995-1554.text` (ändrad t.o.m. SFS 2026:780) | 2 kap. 1 § (delarna), 2 kap. 7 § (samtliga styrelseledamöter and the verkställande direktör sign; dated), 3 kap. 5 § (jämförelsetal), 4 kap. 4 och 9 §§ (systematic avskrivning; lägsta värdets princip), 5 kap. 1, 4, 8 och 20 §§ (notes of mindre företag: värderingsprinciper, anläggningstillgångar, medelantalet anställda), 6 kap. 1 och 2 §§ (förvaltningsberättelse, förslag till dispositioner, förändringar i eget kapital), 8 kap. 3 och 6 §§ (copies to Bolagsverket within one month of fastställelsen; förseningsavgift after seven months). Used in rules arl.2.7, arl.3.5, arl.4.9, arl.5.noter, arl.6.1, arl.8.3, lessons M7 and M8 and the checks in `simulator/year_end.py`. |
| 2026-12-18 | Årsstämma (phase 1) | Aktiebolagslag (2005:551), riksdagen.se open data `sfs-2005-551.text` (ändrad t.o.m. SFS 2026:783) | 7 kap. 10 §: årsstämma within six months of the end of the räkenskapsår; 7 kap. 11 §: fastställelse, dispositioner of the vinst or förlust, ansvarsfrihet. Rule abl.7.10, lessons M7 L3 and M8. |
| 2026-12-18 | K2 for the årsredovisning (phase 1) | Bokföringsnämndens vägledning Årsredovisning i mindre företag (K2), BFNAR 2016:10, konsoliderad version for räkenskapsår that begin after 31 December 2025, "Uppdaterad 2026-10-29", https://www.bfn.se/wp-content/uploads/vl16-10-k2-kons-2026.pdf | Punkt 3.2 (order: förvaltningsberättelse, resultaträkning, balansräkning, noter), 3.9 (hela kronor or tusental kronor), 3.10 (jämförelsetal in a column to the right; a post with an amount only last year is still shown), 5.5 (flerårsöversikt: nettoomsättning, resultat efter finansiella poster and soliditet for the year and the three before; soliditet with the egetkapitalandel of obeskattade reserver, example 5 a: (305 + 0,78 × 70) / 1 000 at 22 procent skatt), 5.8 (the resultatdisposition covers the sum of fritt eget kapital, always in hela kronor), 12.5 (97 procent schablon, not used), 18.2 to 18.4, 18.9 and 18.10 (notes), 2.4 (7 000 kronor periodisering). Rule bfnar.2016.10.k2, lessons M8, the årsredovisning in the bokslut workspace. |
| 2026-12-18 | Statslåneränta, bolagsskatt, representation, ränta on the skattekonto, INK2 deadline and preliminärskatt (phase 1) | Skatteverket: Belopp och procent 2026 (https://www.skatteverket.se/foretag/skatterochavdrag/beloppochprocent/2026.106.1522bf3f19aea8075ba3294.html), Avdrag för moms vid representation, Skattekonto: ränta, Deklarera för ett aktiebolag, Preliminärskatt för företag och föreningar; SKV 294 utgåva 25 (November 2026) | Statslåneräntan 30 november 2025: 2,55 procent; avsättningar 2026 återförs senast 2032; representation: måltider 0 kronor, enklare förtäring 60 kronor, moms on at most 300 kronor exklusive moms per person and tillfälle (36 kronor at 12 procent); intäktsränta skattefri, kostnadsränta ej avdragsgill; räkenskapsår ending September to December 2026: deklarera senast 2 augusti 2027; debiterad preliminärskatt usually by the 12th each month; SKV 294: INK2R amounts in hela kronor, 4.3 a for the skatt, 4.3 c for for example skattetillägg and förseningsavgifter, 4.5 c for intäktsränta on the skattekonto, 4.6 a for the schablonintäkt. Parameters statslaneranta_schablonintakt and statslaneranta_golv, rules skv.representation, skv.ink2, skv.preliminarskatt, recipe representation_maltid. |
| 2026-12-18 | Fields of Inkomstdeklaration 2 (phase 1) | Skatteverket, fältlistor INK2_SKV2002-34-01-26-04, INK2R_SKV2002-34-01-26-04 and INK2S_SKV2002-34-01-26-04 in "Ändringar från och med 2026P4", https://www.skatteverket.se/download/18.5fb2fa71a0b0adb74a564b/1794382662598/_Nyheter_from_beskattningsperiod_2026P4.zip | Field numbers, field codes and texts copied to `content/ink2.yaml` for the fields an aktiebolag like Nordvik uses (1.1, 1.2; 2.4 to 2.50; 3.1 to 3.27; 4.1 to 4.16). The list's text "Skattesskulder" for 2.49 is written Skatteskulder. |
| 2026-12-18 | BAS accounts for the bokslut (phase 1) | BAS kontoplan 2026 v 1.1, the same file and SHA 256 as D2.2 | 2126 Periodiseringsfond 2026, 2512 Beräknad inkomstskatt, 2518 Betald F-skatt, 2898 Outtagen vinstutdelning, 3973 Vinst vid avyttring av maskiner och inventarier, 4960 Förändring av lager av handelsvaror, 6072 Representation, ej avdragsgill, 7973 Förlust vid avyttring av maskiner och inventarier, 8314 Skattefria ränteintäkter, 8423 Räntekostnader för skatter och avgifter, 8811 Avsättning till periodiseringsfond and 8999 Årets resultat: all exist with these names and no K2 exclusion mark. Kind, normal side and report line are the app's classification. |
| 2026-12-19 | Kundförluster, dröjsmålsränta, påminnelseavgift and förseningsersättning, and the value of kundfordringar (phase 2) | Mervärdesskattelag (2023:200), riksdagen.se open data `sfs-2023-200.text` (ändrad t.o.m. SFS 2026:1918); räntelag (1975:635), `sfs-1975-635.text` (ändrad t.o.m. SFS 2013:55); lag (1981:739) om ersättning för inkassokostnader m.m., `sfs-1981-739.text` (ändrad t.o.m. SFS 2013:56); Riksbanken, Referensränta, https://www.riksbank.se/sv/statistik/rantor-och-valutakurser/referensranta/ ; BFNAR 2016:10 consolidated 2026 (same PDF as phase 1) | ML 8 kap. 16 § and 7 kap. 43 and 44 §§: a kundförlust reduces the beskattningsunderlag and the utgående moms already reported, in the period the loss is bokförd under god redovisningssed; moms is reported again if the customer pays. Räntelagen 1, 3, 6 and 9 §§: dispositive; interest from the due date when it is set in advance; referensräntan plus eight procentenheter; Riksbanken sets the referensränta per kalenderhalvår, 2,00 procent for both halves of 2026, so dröjsmålsränta is 10 procent. Lag 1981:739 2, 4 and 4 a §§: a påminnelse is paid only if agreed when the debt arose, at most 60 kronor; 450 kronor förseningsersättning between näringsidkare. The ordinance with 50 kronor (1981:1057) was repealed in 2013. K2 punkt 13.4 and ÅRL 4 kap. 9 §: a kortfristig fordran is not taken up above what is expected to come in. BAS 2026 has no account for påminnelseavgift, and whether dröjsmålsränta carries moms was not verified, so neither is booked. Rules ml.kundforlust, k2.13.4, rantelag.6, inkasso.4. |
| 2026-12-19 | Semesterlön, semesterlöneskuld, sjuklön, särskild löneskatt and avgiftspliktig ersättning (phase 2) | Semesterlag (1977:480), `sfs-1977-480.text` (ändrad t.o.m. SFS 2014:424); lag (1991:1047) om sjuklön, `sfs-1991-1047.text` (ändrad t.o.m. SFS 2025:938); lag (1991:687) om särskild löneskatt på pensionskostnader, `sfs-1991-687.text` (ändrad t.o.m. SFS 2019:874); socialavgiftslag (2000:980), `sfs-2000-980.text` (ändrad t.o.m. SFS 2026:493); BFNAR 2016:10 punkt 17.10 | Semesterlagen 16 a §: semestertillägg 0,43 procent of the månadslön per betald semesterdag; 16 b §: procentregeln 12 procent of the lön in the intjänandeår. Sjuklön 6 §: 80 procent of the lost lön and förmåner, karensavdrag 20 procent of the sjuklön for an average week; 7 §: the sjuklöneperiod is the first day and the following thirteen calendar days. Lag 1991:687 1 §: 24,26 procent on the cost of the pensionsutfästelse. Socialavgiftslag 2 kap. 10 §: löner, arvoden and förmåner are avgiftspliktiga, pension is not; 2 kap. 27 §: only the ålderspensionsavgift for those who had turned 67 at the start of the year. K2 17.10: semesterlöneskuld among upplupna kostnader, the lagstadgade arbetsgivaravgifter included, calculated for each employee. Parameters in `content/parametrar.yaml`; rules semesterlag.16, sjuklon.6, slp.1, saf.2, k2.17.10. |
| 2026-12-19 | Arbetsgivaravgifter by year of birth and kostförmån 2026 (phase 2) | Skatteverket, Belopp och procent 2026, https://www.skatteverket.se/foretag/skatterochavdrag/beloppochprocent/2026.106.1522bf3f19aea8075ba3294.html ; Skatteverket, "Lägre arbetsgivaravgifter för ungdomar" (31 March 2026), read again | 31,42 procent for those born 1959 to 2002; 10,21 procent (only the ålderspensionsavgift) for those born 1938 to 1958; no avgift for those born 1937 or earlier; 20,81 procent for those born 2003 to 2007 on ersättning up to 25 000 kronor a month, 31,42 procent above, for ersättning paid 1 April 2026 to 30 September 2027. Kostförmån 2026: frukost 62, lunch or middag 124, helt fri kost 310 kronor a day. **Correction to the row of 16 December 2026:** neither page names the birth years for 2027 ("2004 to 2008" was an inference), so the parameters hold the youth birth years for 2026 only. Rules skv.arbetsgivaravgifter.2026 and skv.kostforman.2026. |
| 2026-12-19 | BAS accounts for reskontra and payroll (phase 2) | BAS kontoplan 2026 v 1.1, the same file as D2.2, SHA 256 unchanged (a86b3993…328a), compared by script | 1519 Nedskrivning av kundfordringar, 6351 Konstaterade förluster på kundfordringar, 6352 Befarade förluster på kundfordringar, 2514 Beräknad särskild löneskatt på pensionskostnader, 2920 Upplupna semesterlöner, 7281 Sjuklöner till tjänstemän, 7285 Semesterlöner till tjänstemän, 7290 Förändring av semesterlöneskuld, 7412 Premier för individuella pensionsförsäkringar, 7512 Arbetsgivaravgifter för förmånsvärden, 7519 Arbetsgivaravgifter för semester- och löneskulder and 7533 Särskild löneskatt för pensionskostnader, and the existing 2940: names equal the file, none with a K2 exclusion mark. Kind, normal side and report line are the app's classification. |
| 2026-12-20 | The youth arbetsgivaravgift (step 1 after phase 2) | Lag (2026:100) om särskild beräkning av arbetsgivaravgifter och allmän löneavgift för personer som vid årets ingång fyllt 18 men inte 23 år, riksdagen.se open data `sfs-2026-100.text` and https://rkrattsbaser.gov.se/sfst?bet=2026:100 | 2 §: on avgiftspliktig ersättning to those who at the start of the year have turned 18 but not 23, the whole ålderspensionsavgift and half of the other avgifter, the percentage cut to two decimals (10,21 + 21,21 / 2 = 20,815, so 20,81), up to 25 000 kronor per kalendermånad; in force 1 April 2026, ends at the end of September 2027 and still applies to ersättning paid 1 April 2026 to 30 September 2027. The rule is modelled by age at the start of the year, which gives born 2003 to 2007 in 2026 (as Skatteverket's page says) and born 2004 to 2008 in 2027. |
| 2026-12-20 | Moms on dröjsmålsränta and påminnelseavgift, accounts for them, the referensränta (step 1) | Skatteverket, Rättslig vägledning 2026.14, "Vad ska ingå i beskattningsunderlaget?", https://www4.skatteverket.se/rattsligvagledning/edition/2026.14/394224.html ; Riksbanken, Referensränta (read again); BAS kontoplan 2026 v 1.1 (same file and SHA 256); Wist and Partners, "Bokföra påminnelseavgift", https://www.wistandpartners.se/hur-bokf%C3%B6ra-p%C3%A5minnelseavgift (secondary) | Dröjsmålsränta is not part of the beskattningsunderlag (C-222/81); neither are inkassoavgifter under lag 1981:739, "hela kedjan av kostnader för åtgärder från en betalningspåminnelse till rättegångskostnader" (prop. 1993/94:99 s. 194). Referensräntan: 3,00 procent from 1 January 2025, 2,00 procent from 1 July 2025, 1 January 2026 and 1 July 2026. BAS: 8313 Ränteintäkter från kortfristiga fordringar and 3590 Övriga fakturerade kostnader exist with these names and no K2 mark; no account names påminnelseavgifter or förseningsersättning. The guide books a påminnelseavgift charged to a customer in kontogrupp 35 without moms; the app uses 3590 on that basis. Rule skv.moms.drojsmalsranta; recipes paminnelseavgifter and drojsmalsranta. |
| 2026-12-20 | The individuppgift of the arbetsgivardeklaration (step 1) | Skatteverket, "Så fyller du i arbetsgivardeklarationen i e-tjänsten – ruta för ruta", https://www.skatteverket.se/foretag/arbetsgivare/lamnaarbetsgivardeklaration/safyllerduiarbetsgivardeklarationen.4.2cf1b5cd163796a5c8b66a8.html ; "Lämna arbetsgivardeklaration", https://www.skatteverket.se/foretag/arbetsgivare/lamnaarbetsgivardeklaration.4.41f1c61d16193087d7fcaeb.html | Ruta 001 avdragen preliminärskatt; 011 kontant ersättning för arbete, for example bruttolön, not förmåner; 012 övriga skattepliktiga förmåner, for example fri kost, fri parkering and telefon. The e-tjänst computes for each betalningsmottagare (011 + 012 + 013 + 018 / 1,2 − 019) × the person's procentsats and adds the sums. Rule skv.agi.individuppgift; recipe agi_individuppgift. |
| 2026-12-20 | December from the råbalans (step 2 after phase 2) | The bokslut scenario's råbalans (section 4.5), BAS kontoplan 2026 v 1.1 | The råbalans holds December's moms on 2611 (61 250 kronor) and 2641 (18 400 kronor), because the momsomföring for December is a bokslutspost, and December's skatteavdrag and arbetsgivaravgifter on 2710 and 2731 for a salary of 110 000 kronor. December's documents with moms have fixed amounts that give exactly 61 250 and 18 400 kronor, so 2611 and 2641 are zero on 30 November for every seed (checked by the content validator). The bokslut says the salaries were raised from 1 March; December raises the three employees to 43 000, 35 500 and 31 500 kronor, which at their tax percentages (32, 30, 30) give exactly 13 760 + 10 650 + 9 450 = 33 860 kronor skatteavdrag and 110 000 x 31,42 % = 34 562 kronor avgifter; November's, the same amounts, are paid on 14 December (12 December is a Saturday). |
| 2026-12-20 | Nyckeltal (phase 3) | Statistiska centralbyrån, Nyckeltalshandboken, https://www.scb.se/contentassets/be571d7719744bec99a4c8e8a6ced2d3/nyckeltalshandboken.pdf | Kassalikviditet = omsättningstillgångar exklusive lager och pågående arbeten i procent av kortfristiga skulder; soliditet = justerat eget kapital i procent av balansomslutningen; rörelsemarginal = rörelseresultat i procent av nettoomsättningen; avkastning på totalt kapital = rörelseresultat plus finansiella intäkter i procent av balansomslutningen; skuldsättningsgrad = avsättningar och skulder inklusive latent skatteskuld i procent av justerat eget kapital; eget kapital includes obeskattade reserver less deferred tax at the current rate, values at the year's end. Balanslikviditet, nettomarginal and avkastning på eget kapital were left out because the handbook's text read did not define the terms they need. Rule scb.nyckeltal, `core/cashflow.py`. |
| 2026-12-20 | Kassaflödesanalys and K3 (phase 3) | Bokföringsnämndens vägledning K3 (BFNAR 2012:1), consolidated, "Uppdaterad 2026-11-18", https://www.bfn.se/wp-content/uploads/vl12-1-k3-kons2026.pdf ; K2 (BFNAR 2016:10) punkt 1.1 | 7.1: the chapter applies to every kassaflödesanalys, a voluntary one too; a larger company's årsredovisning must include one (ÅRL 2 kap. 1 §). 7.4: likvida medel are kassa, disponibla banktillgodohavanden and short liquid placements. 7.7: finansieringsverksamhet. 7.9: the indirect method adjusts the result for non-cash items and the change in varulager, rörelsefordringar and rörelseskulder. 7.15 to 7.17: räntor in the löpande verksamhet, utdelning paid in finansieringsverksamheten, inkomstskatt in the löpande verksamhet. 1.3: K3 applies to every ÅRL company except IFRS companies and those that chose K2; K2 1.1: K2 only for mindre företag. 17.4, 17.5, 17.18: komponentavskrivning, replaced components capitalised, avskrivning from when the asset can be used. 29.11 to 29.13: uppskjuten skatt, skatteskuld and skattefordran. Rules k3.7, k3.1.3, k3.17.4, k3.29. |
| 2026-12-20 | Moms at export and import outside the EU and omvänd betalningsskyldighet in the byggsektor (phase 3) | Mervärdesskattelag (2023:200), riksdagen.se open data (same text as phase 2); Skatteverket, "Fylla i momsdeklarationen" (read again) | ML 10 kap. 64 §: a supply of goods to a place outside the EU is exempt; 7 kap. 13, 27 and 41 §§: import, the beskattningsgrundande händelse with the tullskuld, utgående and ingående moms for the period of the tullräkning; 16 kap. 13 §: the buyer of byggtjänster is betalningsskyldig when it supplies such services more than occasionally. Fields: 24 (other services bought in Sverige where the buyer is liable, byggtjänster), 30, 36 (varor sold outside the EU), 41 (sales where the buyer is liable in Sverige), 48, 50 (beskattningsunderlag vid import) and 60. Rules ml.export_import and ml.16.13. |
| 2026-12-20 | BAS accounts for phase 3 | BAS kontoplan 2026 v 1.1, same file and SHA 256, compared by script | 1110 Byggnader, 1119 Ackumulerade avskrivningar på byggnader, 2615 Utgående moms import av varor, 25 %, 2647 Ingående moms omvänd betalningsskyldighet varor och tjänster i Sverige, 3105 Försäljning varor till land utanför EU, 3231 Försäljning inom byggsektorn, omvänd betalningsskyldighet moms, 4085 Import av handelsvaror, 25 % moms, 4425 Inköp av tjänster i Sverige, omvänd betalningsskyldighet, 25 % moms, 7821 Avskrivningar på byggnader: names equal the file (the script caught one name typed wrong, 4425, before it was committed). The balansräkning has the line Byggnader och mark from ÅRL's schema, hidden while zero. |

## 6. Limitations

What the app does not do, what it simplifies, and the risks of running it, as of version 1.1. Each entry was written when the gap was found.

### 6.1 Not in the app

* **Outside the curriculum.** Import and export outside the EU, omvänd betalningsskyldighet for byggtjänster, kassaflödesanalys and nyckeltal, a second company with bokslutsmetoden and SIE export are on the roadmap (section 2.10). Bokslut, årsredovisning and Inkomstdeklaration 2 for an aktiebolag under K2 are built as phase 1 of version 2.0 with status utkast, so a published app does not show them yet; Kund- and leverantörsreskontra, payroll beyond the monthly salary and the bokslut from the learner's own books are built as phase 2 with status utkast; K3 and advanced moms are phase 3 (section 2.10).
* **Cut during the week.** "Nytt scenario" in the simulator was cut; the simulator keeps its own counterparties. The AI controls are under practice feedback (Övningar, lessons, Repetition) and, since version 1.1, Förklara med andra ord under a wrong booking in the simulator; the exams have none.
* **Phone form for the verifikation grid.** `st.data_editor` is hard to use on a phone, so every grid offers a form with one row at a time. The app cannot detect the screen width, so the learner chooses the form once per session. Rows typed in one mode are not carried over when the learner switches to the other.
* **Cleanup of inactive learners.** The architecture names a script that removes learners inactive for 18 months; it was not built. The 500 verifikationer limit per learner and simulator run is enforced.
* **Error reports.** "Rapportera fel" opens the GitHub issues page. The e-mail way for learners without a GitHub account appears only when `REPORT_EMAIL` is set (see Running the app).

### 6.2 Content status

* **Review.** The 20 lessons and the seven exams were reviewed and published on 7 December 2026 (section 7.4). The review was done by an AI assistant acting as the owner, at the owner's request, not by a qualified accountant. The content of version 1.1 was published after the same kind of review, and February after its hand calculation (section 4.4). An external review by an AI assistant on 15 and 16 December 2026 checked the published app again, also not by a qualified accountant (section 7.4). New content starts with status utkast and is shown only when `RA_SHOW_DRAFTS=1` is set.
* **Version 2.0, phase 1.** The modules M7 to M9, their rules, recipes, exams, skills and role target, and the bokslut workspace were built on 18 and 19 December 2026 by an AI assistant at the owner's request. Every rate, threshold, field and legal reference was checked against the primary source in the same task (section 5), and every amount is computed by the engine, but nothing has been reviewed by a qualified accountant. All of it has status utkast and is shown only with `RA_SHOW_DRAFTS=1` until such a review; an AI review is not a professional accounting review.
* **Version 2.0, phase 2.** The modules M10 and M11, their rules, recipes, exams and skills, the Reskontra tab and the bokslut from the learner's own books were built on 19 and 20 December 2026 by an AI assistant at the owner's request, with every rate, amount, account and legal reference checked against the primary source (section 5). Nothing has been reviewed by a qualified accountant; all of it has status utkast. Dated figures in their text: the referensränta 2,00 procent and dröjsmålsränta 10 procent for 2026, påminnelseavgift 60 and förseningsersättning 450 kronor, the arbetsgivaravgifter by year of birth and the kostförmån for 2026, and the youth rate's end on 30 September 2027.
* **Account texts.** The sentence on what each account is used for (`content/kontoanvandning.yaml`) and the four resonemang exercises on choosing an account (m1.l4.e6 to e9) were written on 14 December 2026 by an AI assistant at the owner's request and published on the owner's authority. They were reviewed in the external review of 16 December 2026 (section 7.4), which corrected four texts, but not by a qualified accountant. They hold no legal references; the only figures are the moms rates in the texts for 2631 and 2621.
* **Fixed items without new numbers.** Klassificering and resonemang items are written in the content files and give the same question every time; only recipe based exercises get new numbers. The order of the resonemang alternativ is drawn from the instance, but the alternativ themselves do not change. Klassificering feedback marks each item, but the item is still graded all or nothing. Their illustrative amounts (for example in the förbrukningsinventarier classification) are not keys computed by the engine.
* **Dated figures in lesson text.** The arbetsgivaravgift 31,42 procent, the prisbasbelopp 59 200 kronor and the K2 periodisering limit of 7 000 kronor are written in lesson and rule text for 2026. The engine reads rates from the dated content files, but this text has to be updated by hand when the figures change.

* **Kedja and report reading.** A kedja is graded all or nothing over its steps. Its dates are the first step's date plus fixed days, so a payment falls a set number of days after the invoice, not on a due date, and a periodisering is not dated at a month's end. The two report reading exercises for E1 show a short report built from a few verifikationer (one sale, rent, a salary and an avskrivning, or a first month with aktiekapital, one sale, one purchase and rent), not a full month, and ask for one figure.

### 6.3 Accounting simplifications

* **Moms rate date.** The legal rule uses the date of the beskattningsgrundande händelse; the engine uses the date of the transaction given to it. For the exercises these are the same date.
* **Momsomföring in öre.** `vat.settlement` moves the exact amount in öre to 2650. Rounding the momsdeklaration to whole kronor with öresutjämning on 3740 is not modelled.
* **Moms report period.** `vat.report` and `vat.settlement` count verifikationer by date within the given period and leave out omföringar; the caller must pass the period bounds, otherwise the whole journal is one period.
* **EU trade.** Only purchases and sales between businesses under the huvudregel, at 25 procent, are modelled. Trepartshandel, kedjetransaktioner, sales to private persons (OSS), the periodisk sammanställning and the 12 and 6 procent rates on EU purchases are not.
* **Payroll.** Skatteavdrag is an input; tax tables are not modelled. Only the full arbetsgivaravgift is used; age based reductions and växa-stöd are not. Avgifter are computed in öre on the summed bruttolön, while the arbetsgivardeklaration works in whole kronor. The payment voucher moves money from the bank to the skattekonto (1630); the debitering of 2710 and 2731 against 1630 is a separate verifikation. Semesterlön, förmåner and pension are not included in M5 and the simulator. Phase 2 (M11) adds them as separate calculations: sjuklön for a månadsavlönad is worked out from a weekly salary of månadslön × 12 / 52 and five working days, with the sick days at the start of a sickness period (the law gives the percentages; the value of a day follows the contract or the collective agreement); the semesterlöneskuld uses the procentregel for one employee; a förmånsvärde is booked only with its arbetsgivaravgifter. The individuppgift is trained for rutor 001, 011 and 012 of one employee in an exercise, with the avgifter in öre while the deklaration is in whole kronor; the simulator's salaries have no arbetsgivardeklaration view. Collective agreements are not modelled.
* **Depreciation.** Straight line per month only, with each month rounded down to whole öre and the remainder in the last month. Residual value, half year conventions and degressive plans are not modelled.
* **Bankavstämning matching.** Lines match only one to one on an equal amount within three days. A bank line that covers several ledger entries (or the reverse) is reported as unmatched.
* **Reports before the bokslut.** `balance_sheet` adds the year's result so far (the result accounts' utgående balanser) to Årets resultat because no closing entries (bokslutsverifikationer) are made. Lagerförändring is not booked: purchases of handelsvaror are expensed in full and the varulager keeps its ingående balans. Subheadings such as Anläggningstillgångar, Omsättningstillgångar and Kortfristiga skulder are not part of the report objects. Account 4535 (tjänster från EU) is placed under Råvaror och förnödenheter by its kontoklass; a service that is an overhead would belong under Övriga externa kostnader.
* **Recipe simplifications.** The skatteavdrag in the payroll recipes is a chosen share of the bruttolön (28, 30 or 32 procent) rounded down to whole kronor, not a skattetabell. The hyra recipe has no moms (a landlord that is not frivilligt skattskyldig). Momsbetalning is the debitering on the skattekonto (debet 2650, kredit 1630); the transfer from the bank to the skattekonto is the betalning_skattekonto recipe. Utlägg is credited to 2890 Övriga kortfristiga skulder, with 2820 Kortfristiga skulder till anställda accepted. Exercise dates fall in 2026.
* **Reskontra.** Påminnelseavgifter are booked on 3590 Övriga fakturerade kostnader: BAS has no account for them, and an accounting firm's guide puts them in kontogrupp 35, so the account is the app's choice and should be confirmed by a reviewer. Dröjsmålsränta is booked on 8313 and counted from the due date to the payment date with 365 days in a year, which räntelagen does not specify. The förseningsersättning of 450 kronor is taught but not booked, since no source names an account for it. A partial payment in a recipe is a whole share of the invoice rounded down to whole kronor. A konstaterad kundförlust removes the whole receivable; recovered kundförluster and the reversal of a befarad kundförlust are not included. In the simulator a payment belongs to an invoice by the document it settles, or for a planted bank row by its `avser`, never by guessing from the amount.
* **Phase 3 simplifications.** The kassaflödesanalys groups accounts by BAS kontoklass and leaves a gain or loss on a sold inventarie in the result instead of moving the proceeds to investeringsverksamheten; it covers one year without comparison over periods. Import in M13 has no tull, so the beskattningsunderlag is the invoice amount, and the simulator's momsrapport does not show fields 24, 36, 41, 50 and 60. OSS, the periodisk sammanställning, currency and the rättelse of a momsdeklaration are not built. M14 is an introduction to K3 with one lesson; uppskjuten skatt is taught by its definition, with no booking.
* **Hitta felet and Avstämning.** A planted wrong amount changes two rows, the largest row and its counterpart on the other side, because a booked verifikation must balance. Avstämning uses only customer and supplier payments plus one bank fee, one month at a time, and its differences are always one missing fee and one transposed amount.

* **Bokslut scenario.** The råbalans on 31 December 2026 is a fixed scenario; December's löpande bokföring is not part of it. Since phase 2 the learner can instead start from their own January and February (section 6.4). Its books are whole kronor so the årsredovisning needs no rounding. Last year's årsredovisning, the flerårsöversikt for 2023 and 2024 and the board's proposed utdelning are the scenario's own facts; the 2025 skatt is shown in the resultaträkning but the simulator's ingående balanser hold no skatteskuld for it. The company has no revisor, no ställda säkerheter or eventualförpliktelser and no periodiseringsfonder before 2026, so there is no schablonintäkt in the scenario (the lessons train it). The försiktighetsregel for utdelning, the fastställelseintyg and filing with Bolagsverket are explained but not done. The scenario has no befarade kundförluster; M10 trains them, with the moms checked in section 5. INK2 holds only the fields such a company uses. Representation recipes use måltider over 300 kronor per person without alcohol. Soliditet uses the bolagsskatt as the skattesats for the obeskattade reserver, as K2's example 5 a does with its own rate.

### 6.4 Simulator

* **Two months.** January and February 2026. February opens from the app's reference solution for January in the same run, not from the learner's own January bookings, so January's mistakes do not carry over and a learner can start with February. Voucher numbers continue through the run, so a learner who books February first gets lower numbers in February than in January. Moms follows the main rule, so January's moms is due on 12 March and no moms is paid within the two months; 2650 ends February with both months' moms. The rättelse in February corrects a misbooking planted in the carried January, which the learner did not make.
* **December and the bokslut from the learner's own books (phase 2).** December opens from the bokslut's råbalans minus December's reference bookings for the run seed, so it does not follow February and its open kundfordringar and leverantörsskulder are one item each in the reskontra. December's documents with moms and its salaries have fixed amounts that meet the råbalans (section 5); the salaries are raised from March, so December's employees earn more than in January and February. The learner's own books at the year end are the råbalans plus each month's deviation from its reference; the planted misbooking in February is therefore part of everyone's books. March to November are given, not booked. The start is offered once every document and bankavstämning of the run is booked, right or wrong, and is kept as a snapshot, so later changes in the simulator do not move it. A mistake from January or February is not one of the bokslutsposter: it shows in the avstämning, the reports and the keys computed from the books, but there is no uppgift to correct it. The learner's own books can hold öre; the årsredovisning rounds each line to whole kronor, so a sum can differ from its lines by a krona.
* **January.** The ingående balanser on 1 January hold no result accounts. They also hold no skulder for December's moms or December's skatteavdrag and arbetsgivaravgifter, so no payment to the skattekonto falls in the month; January's skatteavdrag and arbetsgivaravgifter stay as skulder at the month's end. Lagerförändring is not booked (see Reports before the bokslut). Salaries are fixed and the skatteavdrag follows the payroll recipes' simplification. The customer in Finland and the supplier in Denmark invoice in Swedish kronor, so there are no exchange differences. One verifikationsserie, A, is used for everything. Organisation numbers and momsregistreringsnummer are invented with a deliberately wrong check digit.
* **Grading.** A booking is graded on accounts, sides and amounts; the verifikation date only has to fall in the month and the text only has to be present. The documents arrive one day at a time: a later document is shown only when every earlier one has a verifikation, even a wrong one. A rättelse is graded on the net effect of the original and all its rättelser, so a reversal and a new entry and a single difference entry are both accepted. Only the first booking of a document gives XP and counts for mastery. Återställ starts a new run with new amounts; the old run's verifikationer stay stored but are not shown.
* **Mot facit.** The comparison posts the app's key for every document the learner has booked; an accepted alternative account therefore shows as a difference although the booking was graded right, and the page says so. A momsomföring booked on the learner's own wrong moms is compared with the key's momsomföring, so an earlier moms error shows twice.
* **Bankavstämning and month end.** The month end documents arrive by date and are not held back until the bank is reconciled; the missions only show the order. The marking is graded against the lines core's reconciliation leaves unmatched; ledger entries without a kontoutdrag line (a payment booked with a wrong amount) are fixed with a rättelse of that document, not in the avstämning. Accuracy per skill counts the first booking of each document.

### 6.5 Learning and progress

* **Mastery and XP choices.** Only the first attempt on an exercise instance counts for mastery and XP, because the feedback after it shows the solution. A miss resets the repetition count, so a Befäst skill can fall back to Kompetent. The XP thresholds for the levels (250, 750, 1 500, 3 000) are the app's own choice; section 2.6 names the levels only. Today's date for due dates and the svit is taken in Swedish time (Europe/Stockholm).
* **Lesson completion.** A lesson counts as done when every Kontroll item has been answered correctly at least once, in any attempt. Reading the lesson or doing the Gör exercises does not mark it done.
* **Prov.** The answers per item are stored at submission, so an attempt can be reviewed later; attempts submitted before version 1.1 have only the score and cannot be reviewed. The review grades the stored answers again with the current content and shows the feedback in the language chosen now. Answers typed during an exam live in the browser session until it is handed in; a reload starts the same exam again with empty answers, and leaving with "Avbryt provet" stores nothing. An exam can be taken any number of times; only a passed attempt counts for mastery, and the best result is shown.
* **Placeringstest.** The ten items are fixed; only their figures change. The recommendation follows the first wrong answer in course order, so a learner who misses an early item is sent back to it even when later items are right. The result is a suggestion and is not stored as an attempt.
* **Översikt and profile.** The weakest skills are the practised skills below Kompetent with the lowest share right among the latest eight, so a skill tried once can count as weak or strong after a single answer. Activity counts every graded answer in every context, including prov and the simulator.
* **Märken and Dagens utmaning.** Märken are derived from right answers per skill, so "Felet är rättat" comes from a right answer in B5 (Hitta felet and the lessons on rättelser); a rättelse in the simulator is graded under the document's own skill and does not count for it. A märke has no date, because it is derived and not stored. Dagens utmaning draws from the published exercises; an item answered in an earlier browser session is answered again as a new attempt without XP.

### 6.6 Interface and language

* **Streamlit internals.** The design styles some of Streamlit's own elements through `data-testid` selectors, collected in one marked block in `ui/theme.py`. Streamlit is pinned to 1.68 for this reason; an upgrade needs a check of every page at laptop and phone width.
* **Wide tables on a phone.** Report tables, the skill matrix and the Inkorg scroll sideways inside their own box on a phone instead of being redrawn as cards; the page itself never scrolls sideways.
* **English mode.** Lessons, rules, feedback, exams, modules, skills and märken have English versions. The simulator's story, missions and documents stay in Swedish, and so do the kontoplan, account names and law names. Dates follow the chosen language ("5 December 2026" in English), except inside the simulator's documents, whose texts and dates stay Swedish like the rest of the scenario. A classification answer is graded against the categories of the language it is submitted in, so switching language with an exercise open and then submitting it counts the answer as wrong.

### 6.7 AI layer

* **Guard reach.** The guard checks figures, legal references, length and language; it cannot check a claim that contains none of these, such as calling a balanced answer unbalanced. The system prompt forbids such claims, and the text is labelled as AI. English is recognised by common function words, so a short English phrase can pass. The daily count is advisory: two simultaneous first calls of a day may both be counted as the first. The cache lives in the process and is lost when the app restarts.
* **Model wording.** Qwen3-14B writes mostly correct but uneven Swedish; a sentence can lose its link to the one before ("Annars blir kostnaden för stor. Momsen kommer inte med i momsredovisningen."). The prompts ask for short answers built from the feedback's own reasons to keep this small; the text is labelled as AI and the built in feedback is always shown above it.
* **AI in the simulator.** Only Förklara med andra ord, under a wrong booking or rättelse of a document; not Fråga handledaren and not under the bankavstämning. The live model text in the simulator was not tried during the build, because no model token was set locally; the facts, the guard path and the hidden button without a model were checked.
* **Nytt scenario.** Only on Övningar and only for ten domestic recipes. The model's Swedish in the story is uneven: in a test of ten, one had a misspelling, and names can sound odd. The detail after the recipe's description can still be a poor fit for the category; only furniture, machines and computers under kontorsmateriel are refused automatically. The block list of well known companies is short, so a name can resemble a real company. Stories live in the session and are gone after a reload.

### 6.8 Running the app

* **Rapportera fel by e-mail.** The e-mail way appears only when the owner sets `REPORT_EMAIL`; no address is set in the repository. It opens the learner's own mail program, so a learner without one, for example on a shared computer, still needs GitHub.
* **Sparkod in the address.** Anyone who gets the link can open that progress. Accepted because no personal data is stored; the "Om appen och integritet" page and Inställningar say so. After the first answer a notice on every page asks the learner to bookmark the page; a learner who closes the tab before that still loses the progress.
* **PostgreSQL not verified end to end by the build.** Storage and the learner flow were verified locally on SQLite. The check against Supabase PostgreSQL is the owner's deployment step.
* **Free hosting.** Streamlit Community Cloud puts the app to sleep when it is idle, so the first visit after a quiet period waits for a cold start. `keep_warm.yml` requests the app during European daytime to reduce this, once the `APP_URL` secret is set.
* **Incorrect content.** Keys come from the engine and every rule entry has an official source, but the lesson text and the app's classification of accounts (kind, normal side, report line) are the owner's responsibility. Errors are fixed first when reported.
* **Rule changes.** Rates and parameters are dated data, and the temporary 6 procent on livsmedel ends on 31 December 2027. Rates, parameters and rule entries have to be checked again every January and July; nothing in the app warns when a source changes.
* **BAS rights.** BAS keeps the copyright to the kontoplan. The app credits BAS on the Kontoplan page; the question to BAS about educational use is the owner's step.

## 7. How the app was built and reviewed

### 7.1 Version 1.0: one week of planned tasks

The first version was planned as seven days of small tasks, each with a prompt and a "Done when" list, and built one task at a time with a commit per task (`area: summary (task id)`). Before each task: read the task, state a plan and the files to touch. After it: run `pytest`, `ruff check .` and `python scripts/validate_content.py`, tick the task with one result line, and update the architecture, limitations and source log. Steps that needed the owner were marked and done by the owner or, with permission, by an AI assistant acting as the owner.

| Day | Focus | Tasks |
|---|---|---|
| 1 | Foundation and deployment | Repository and accounts, scaffold and tooling, design system and language switch, database and sparkod, navigation and first deployment |
| 2 | Accounting engine | Money and verifikation, BAS as data, journal, huvudbok and råbalans, moms inom Sverige and vid EU-handel, löner and avskrivning, bankavstämning, reports and the hand calculated month |
| 3 | Learning engine | Content schemas and validator, recipes, grading and feedback, mastery, repetition and XP, Hitta felet and Avstämning, the Övningar page |
| 4 | Content | Glossary, skills and rule entries, the 20 lessons of M1 to M6, Regelbibliotek, Kontoplan and Repetition |
| 5 | Simulator | The Nordvik scenario, simulator logic and service, Inkorg and bokföring, reports, bankavstämning and month end |
| 6 | AI, exams and progress | Model client, guard and budget, the two tutor controls, Nytt scenario, Prov, Översikt, Kompetensprofil, Prestationer, Inställningar and Dagens utmaning |
| 7 | Review and presentation | Content and accounting review, fix pass, English, polish, presentation for employers |

Version 1.0 was released on 7 December 2026.

### 7.2 Version 1.1: three waves on the learning experience

| Wave | Tasks |
|---|---|
| 1. Quick wins | Bookmark notice after the first answer; next lesson and practice at the end of a lesson; done marks in the exercise picker; calculation steps in beräkning feedback; item marks in klassificering feedback; explanations of wrong alternatives and a shuffled order in resonemang |
| 2. Learning aids | Ordlista page; Konteringsguide page; T-konton; a reason for every row in worked examples; three key points per lesson; the kedja exercise type and avancerad exercises for every skill, with report reading exercises for E1 |
| 3. Larger improvements | Phone form for the verifikation grid; placeringstest; the second simulator month; AI explanation in the simulator; review of exam answers; anonymous error statistics; error reports by e-mail; English dates in English mode |

### 7.3 Interface redesign

Between 12 and 14 December 2026 the interface was redesigned in seven phases from a working plan, which is summarised here and removed: preparation (CI green again, Streamlit pinned to `~=1.68.0`), the design foundation (tokens, typography, shared primitives, section 2.8), navigation and Översikt (the grouped sidebar with an active marker, the `/oversikt` address fixed, one recommended next step), the learning experience (the exercise workspace, the feedback emphasis, the lesson stepper, the exam start screen and navigator, the repetition planner), the simulator (overview strip, workflow missions, the Inkorg table, the booking workspace, the rättelse panel, the bankavstämning workspace, report tables and charts), the progress and reference pages, and verification. The engine, grading, recipes, content, AI guard and storage did not change: `git diff 7328c11` over `src/ra/core`, `src/ra/learning`, `src/ra/simulator`, `src/ra/llm`, `src/ra/storage`, `content` and the hand calculated tests is empty, the 90 tests pass unchanged, the content validator reports 0 problems, and `scripts/simulate_month.py` books January and February.

Decisions. **D1** Read only service additions, each copying existing data or built by existing engine functions: the document total in the Inkorg, `simulator.overview`, `simulator.correction_view`, the next repetition and successful repetitions per skill, the skill per exam item, `practice.repetition_plan`, and amounts in öre beside the formatted report figures for the charts; activity per day by context was not made. **D2** No new interface tests: the smoke test loads every page in both languages, and a scripted pass loaded every page at 1440, 1024, 768 and 390 pixels in both languages for a new and a seeded learner and found no error and no sideways page scroll. **D3** Status glyphs (★ ☆ ○ ◐ ●) replaced by CSS shapes beside words; ✓ and ✗ stay beside "Rätt" and "Fel". **D4** System serif, no new font file. **D5** The rule entries show their check date; effective dates are a separate content task. **D6** The result chart, first deferred, was added at the owner's request on 14 December as the bridge from intäkter to periodens resultat, with a moms chart. **D7** No screenshots in the README for now. **D8** Streamlit pinned to 1.68. **D9** The lesson shows one step at a time, so an answer typed but not graded is lost when the learner changes step, and the lesson says so.

Open work outside the redesign, as listed in the plan: deployment to Streamlit Community Cloud and the first end to end check on Supabase PostgreSQL, the `APP_URL` secret for `keep_warm.yml` (or an external uptime check, since GitHub delays scheduled runs and Supabase pauses idle projects), `REPORT_EMAIL`, a content review by a qualified accountant, the question to BAS, the January 2027 check of rates, parameters and dated figures in lesson text, cleanup of inactive learners, a migration tool and backups, `scripts/simulate_month.py` in CI, and the roadmap in section 2.10.

### 7.4 Reviews

Four reviews were made, each recorded with its findings and fixes, and are summarised here.

* **After days 1 to 3 (13 November 2026).** Everything built so far was checked against the specification and the rules, every limitation and gap was listed and ranked by how much it threatened the goal, and each got a concrete fix. The owner's checks (the BAS file, rates, the hand calculated month) were done and logged in section 5; the hand calculated month matched the engine on every line. All fixes were implemented; one extra finding from CI (content paths derived from the package location) was fixed with `ra/paths.py`.
* **Content and accounting review before publication (5 to 7 December 2026, D7.1 and D7.2).** By an AI assistant acting as the owner, at the owner's request. Method: every recipe on five seeds checked by hand against BAS and the source log; every exercise answered with its key on five seeds in both languages through the grading service, and every kontering answered with debet and kredit swapped to confirm `FEL_SIDA`; every worked example rendered and checked to balance; all Swedish text read for facts, grammar, terms and dashes; a first visit without drafts. No recipe was wrong. Nine content findings were fixed, among them a lesson text that contradicted its own report effect, tips that tied the livsmedel rate to the invoice date instead of the delivery date, upplupen kostnad amounts below the K2 limit the lesson had just taught, märken that promised more than their conditions checked, and three wording fixes. The lessons and exams were then published.
* **Version 1.1 content (8 December 2026).** The owner chose to publish after the AI assistant's review. Every new text (explanations of wrong alternatives, calculation step phrases, the English glossary, the konteringsguide, row reasons, key points and the new exercises) was read against its lesson, tip and rule; every beräkning was recalculated by hand; every guide example and T-konto checked; every new exercise graded right with its key on five seeds in both languages. Nothing introduced a new rate, account or legal reference. February 2026 was published after its hand calculation (section 4.4).
* **External review (15 and 16 December 2026).** By an AI assistant at the owner's request, as a second reader of the finished app. Method: the BAS file downloaded again and all 59 accounts compared; prisbasbelopp, the K2 limit, the moms on livsmedel and the arbetsgivaravgifter checked against official sources (section 5); all 30 recipes run on 300 seeds each with moms, bruttobelopp, löner, arbetsgivaravgifter and avskrivningar recalculated independently; the grader given the key, the key split over more rows and in another order, and more than 50 000 wrong answers (sides swapped, a row missing, moms on the gross, another account), all graded as expected; the 45 fixed resonemang and klassificering items, the 22 rule entries, the 59 account texts in both languages and the four new exercises read for correctness; the module exams and the slutprov drawn and submitted through the services; January and February 2026 for run seed 3 derived again from the document figures with plain arithmetic, outside the engine, which agreed with the engine on all 48 verifikationer and with section 4.4 on every balance and report line; and every page loaded at 1440 and 390 pixels in Swedish and English with a learner who has history, with no exception and no sideways scroll. Findings and fixes, on the owner's decision: the claim that no key is typed by hand was too wide and now names the 45 fixed items (README, section 4, Om appen); Plotly was an unused dependency and was removed; an answer that leaves out a row, such as the skatteavdrag, was worded as Fel belopp and now leads with En rad saknas (section 3.8); the lower arbetsgivaravgifter by age were not mentioned and are now in the förenkling of m5.l2; four account texts were corrected (1220 named datorer, which BAS keeps on their own account; 2510 named debiterad preliminärskatt; 2621 and 2631 now name restaurang- och cateringtjänster and the moms on livsmedel). No answer key or amount was wrong.

### 7.5 Version 2.0, phase 1

The owner's brief for version 2.0 (18 December 2026) was assessed against the project first: the direction fits the roadmap and the limits in section 6, but six points did not fit as written (implementation without the owner's approval, a qualified review before publication with no reviewer, the simulator's reference opening, twelve hand calculated months, K3 first, Skatteverket's tax tables). The owner approved the recommended order the same day. Before phase 1: the highest nivå was renamed Avancerad nivå and the notice that levels and role targets are no qualification was added. Phase 1, in this order: the sources (the three laws read in full from riksdagen.se open data, K2 from Bokföringsnämndens consolidated PDF, Skatteverket's pages, SKV 294 and the INK2 field lists, the BAS file again), then the engine (`closing`, `tax`, `ink2`, the report lines), the recipes with hand calculated tests, the rule entries, modules, skills and role target, the eight lessons in Swedish and English with three exams, the bokslut scenario with its hand calculation (section 4.5), its logic in `simulator/year_end.py`, the service, the page and `simulate_year_end.py` in CI. One assumption was caught by the sources before any code: a juridisk person's överskott is rounded down to tiotal kronor, not hundratal. Everything has status utkast until a qualified accountant has read it.

### 7.6 Version 2.0, phase 2

Built on 19 and 20 December 2026 on the branch `expanding-phase`, in the order the owner approved: kund- and leverantörsreskontra, payroll, and the simulator from the learner's own books. Each part began with its sources (section 5) and then went engine, recipes with hand calculated tests, rule entries, lessons in Swedish and English, exam, validation. The reskontra came first in the engine (`core/subledger.py`) and the simulator's Reskontra tab, reconciled for both months on run seeds 0 and 3, then M10 with five recipes. Payroll began with the laws (semesterlagen, lagen om sjuklön, lagen om särskild löneskatt, socialavgiftslagen) and Skatteverket's 2026 page, then `core/payroll_rules.py`, six recipes and M11. The bokslut from the learner's own books came last, with `simulator/own_books.py`, the service and the page, `tests/test_own_books.py` and `scripts/simulate_own_books.py` in CI. Three things were caught by checking: the påminnelseavgift is 60 kronor in the law, the 50 kronor ordinance having been repealed in 2013; Skatteverket's 2026 page has a group with no avgift at all (born 1937 or earlier), which the first version of the age rule missed; and the birth years for the youth rate in 2027 were an inference in the source log of 16 December, so they were left out. A design point was changed before it was built: the start from the learner's own books first required every uppdrag to be klart, which needs every booking right and would have made the learner's books equal the reference; it now needs every document booked, right or wrong. Everything has status utkast until a qualified accountant has read it.

After phase 2 the owner approved three small steps that remove limitations of phase 2 (20 December 2026). The youth arbetsgivaravgift is now modelled as lag (2026:100) states it, by age at the start of the year, which gives the birth years for 2027 from the law rather than from an inference. Påminnelseavgifter and dröjsmålsränta are booked, without moms after Skatteverket's rättsliga vägledning, the ränta at the referensränta of each kalenderhalvår through a new calculation step in days. The individuppgift of the arbetsgivardeklaration is trained with rutor 001, 011 and 012. The förseningsersättning stays a rule only, because no source names an account for it.

### 7.7 December and version 2.0, phase 3

Built on 20 December 2026 on the branch `expanding-phase`, with the owner's permission to continue without interruption. December came first: a month that opens from the bokslut's råbalans minus its own reference bookings, so the shorter year meets the bokslut by construction, with the råbalans's December moms met exactly by fixed amounts; `simulate_month.py --manad 2026-12` runs in CI and `simulate_own_books.py` now books January, February and December. Phase 3 followed in the roadmap's order where the sources allowed: nyckeltal from SCB's Nyckeltalshandboken and a kassaflödesanalys by K3 kapitel 7 (`core/cashflow.py`, reconciled with kassa och bank, hand checked on the reference bokslut: årets kassaflöde 416 510 kronor, soliditet 67,69 procent), then M13 on export, import and the byggsektor from the VAT Act and Skatteverket, then M14 as an introduction to K3. Ratios and parts whose sources were not read in full were left out rather than written from memory: balanslikviditet, nettomarginal, avkastning på eget kapital, OSS, the periodisk sammanställning and deferred tax bookings. Everything has status utkast until a qualified accountant has read it.
