# Content added in version 1.1 (Wave 1 and Wave 2)

**Date:** 8 December 2026
**Reviewer:** the assistant, acting as the owner at the owner's request, as for D7.1. Not reviewed by a qualified accountant.

The owner asked for new content to be published after this review rather than held as utkast. Everything below is in Swedish and English. Nothing introduces a new rate, threshold, account or legal reference: every figure comes from a recipe, and every statement restates a lesson, a tip or a rule entry already checked in `docs/KALLKONTROLL.md`.

## What to spot check

| Where | What | How it was checked |
|---|---|---|
| `forklaringar` in the 28 resonemang exercises | Why each of the 55 wrong alternativ is wrong (W1.6) | Read against the lesson, tip and rule of each exercise |
| `content/feedback.yaml` | Calculation step phrases and figure names (W1.4), klassificering marks (W1.5), kedja phrases (W2.6) | All 14 beräkning exercises recalculated by hand in both languages |
| `content/en/ordlista.yaml` | English definitions of the 94 terms (W2.1) | Each compared with the Swedish definition |
| `content/konteringsguide.yaml` | 21 entries with text, lesson, rule and example (W2.2) | Every example verifikation recalculated by hand |
| `motivering` in the 20 worked examples | One reason per row (W2.4) | Each side checked against the debet and kredit rules of m1.l3 |
| `sammanfattning` in the 20 lessons | Three key points (W2.5) | Each point traced to the lesson's own text |
| 16 new exercises | See below (W2.6) | Key graded right on seeds 0 to 4 in both languages; a swapped kedja step gives FEL_SIDA |

## New exercises (W2.6)

| Id | Skill | Type | Content |
|---|---|---|---|
| m1.l2.e5 | A1 | kedja | Inventarier on invoice, then the payment of the total |
| m1.l3.e5 | A2 | hitta_felet | Kortköp |
| m1.l4.e5 | A3 | kontering | Supplier invoice; the cost account must be chosen (IT, redovisning or annonsering) |
| m2.l1.e6 | A4 | hitta_felet | Utlägg |
| m2.l2.e7 | B5 | hitta_felet | Kreditfaktura at 25 procent |
| m3.l1.e6 | B1 | kedja | Kundfaktura, the customer's payment of the total, then a bankavgift |
| m3.l2.e5 | B2 | kedja | Leverantörsfaktura, then the payment of the total |
| m3.l3.e6 | B3 | hitta_felet | Lokalhyra without moms |
| m3.l4.e6 | B4 | kedja | Inventarier, then the first month's avskrivning on the amount without moms |
| m4.l1.e6 | C2 | kontering | Livsmedel; the new underlag `faktureringsunderlag_livsmedel` shows only the amount without moms, so the rate follows from the date |
| m4.l3.e7 | C4 | kedja | Service from another EU country, then the payment of the amount without moms |
| m4.l4.e6 | C3 | kedja | Momsomföring, then the moms charged to the skattekonto |
| m5.l1.e5 | L1 | hitta_felet | Löneverifikation |
| m5.l2.e6 | L2 | kedja | Lön, arbetsgivaravgifter, then the payment to the skattekonto |
| m6.l2.e5 | D1 | kedja | Förutbetald hyra at the month's end, then its release |
| m6.l4.e6 | E1 | resonemang | How buying inventarier affects the resultaträkning, with forklaringar |
| m6.l4.e7 | E1 | berakning | Read a month's resultaträkning (new recipe `resultatrakning_manad`) and give the rörelseresultat |
| m6.l4.e8 | E1 | berakning | Årets resultat is hidden in a balansräkning (new recipe `balansrakning_manad`); summa tillgångar less skulder and aktiekapital |

## Result

After the E1 follow-up: `pytest` 84 passed, `ruff check .` clean, `python scripts/validate_content.py` 0 problems with 151 exercises. Both report recipes were checked against a hand calculation (one test) and graded right on seeds 0 to 4 in both languages.
