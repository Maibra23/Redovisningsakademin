# Content and accounting review (D7.1) and fix pass (D7.2)

**Date:** 5 to 7 December 2026
**Reviewer:** the assistant, acting as the owner at the owner's request.
**Scope:** every lesson, exercise, exam, rule entry, feedback text, märke and document template in Swedish, the English versions of what changed, and every recipe.

## 1. How the review was done

1. **Every recipe, five variants each.** All 25 recipes were generated on seeds 1 to 5 and every verifikation was checked by hand: the accounts against BAS 2026 and the treatments logged in `docs/KALLKONTROLL.md`, and the figures by recalculation. Checked among others: moms at 25, 12 and 6 procent on the net and 20 procent of the gross on receipts; arbetsgivaravgifter at 31,42 procent; nettolön as bruttolön minus skatteavdrag; avskrivning as the cost over 36 or 60 months rounded to whole öre; momsomföring with utgående minus ingående moms on 2650; the EU purchases with 2614 and 2645 cancelling out; förbrukningsinventarier below and inventarier above half a prisbasbelopp (29 600 kronor). No recipe was wrong.
2. **Every exercise as a learner.** All 133 exercises were answered with their key on five seeds, in Swedish and in English, through the same grading service the pages use: every answer was graded right. Every kontering exercise was also answered with debet and kredit swapped: every one was graded wrong with `FEL_SIDA`.
3. **Every lesson's worked example.** The example verifikation and its effect on the resultaträkning and the balansräkning were rendered for all 20 lessons; every one balances (summa tillgångar equals summa eget kapital och skulder). Each example text was compared with the effect shown below it.
4. **All Swedish text read** for facts, grammar, å, ä and ö, compounds, terms from the glossary and dashes: the 20 lessons, the 22 rule entries, `feedback.yaml`, the modules, skills, märken, exam titles, document templates and the simulator texts.
5. **First visit without drafts.** After publication the start page, Lektioner, Övningar, Repetition and Prov were loaded headlessly with `RA_SHOW_DRAFTS` unset, as a new visitor sees them.

## 2. Findings and what was done

| # | Where | Finding | Fix |
|---|---|---|---|
| 1 | `m1.l2` worked example | The text said the assets grow by the furniture **and by the deductible moms**, while the report effect shown below it (from the engine) puts the ingående moms as a reduction of Övriga skulder and the assets grow by the furniture only. The text contradicted the figures on the same page. | Text rewritten: the assets grow by the furniture, the supplier debt by the whole invoice, and the deductible moms reduces the debt to the state. Swedish and English. |
| 2 | `m4.l1.e4`, `m4.l1.k2` | The tips said the **invoice date** decides the livsmedel rate; the lesson and rule `ml.9.2` correctly say the **delivery date** (the beskattningsgrundande händelse, see KALLKONTROLL 2026-11-11). | Tips now say the delivery date decides and that the invoice is sent on the day of delivery in the exercise. Swedish and English. |
| 3 | `m6.l2.e2`, `m6.l2.k2` | The upplupen kostnad exercises drew amounts from 2 000 kronor, right after the lesson says a K2 company need not accrue items under 7 000 kronor. Not wrong (accruing is allowed), but confusing. | The two exercises draw 7 000 to 15 000 kronor through their `parametrar`; the recipe is unchanged. |
| 4 | `content/marken.yaml` | Four märken described more than their condition checks: "Momsen stämmer", "Lönen är bokförd", "Banken är avstämd" and "Felet är rättat" are awarded for any right answer in their skill, but said the learner had booked or reconciled. | Descriptions now say a task on the subject was answered right. Swedish and English. The conditions are unchanged. |
| 5 | `m1.l4` vad | "nästan alla svenska företag" is a claim the app has no source for. | "de flesta svenska företag". |
| 6 | `m3.l1` när | "bokför du försäljningen baklänges" is informal. | "med samma konton och omvända sidor". |
| 7 | `m6.l3.k2` | "felbokad" is colloquial. | "felbokförd". |
| 8 | `m5.l2` vad | "Den fulla avgiften är 31,42 procent av bruttolönen 2026" reads as if 2026 belongs to bruttolönen. | "År 2026 är den fulla avgiften 31,42 procent av bruttolönen." |
| 9 | `m5.l1` vad | "drar skatteavdrag från bruttolönen"; Skatteverket's phrase is "göra skatteavdrag". | "gör skatteavdrag på bruttolönen". |

No finding concerned the accounting engine or a recipe, so no test was added and no engine rule changed.

## 3. Checked and left as it is

* The rule entries agree with the checked sources in KALLKONTROLL (dates, sections, rates, deadlines, the K2 limit of 7 000 kronor, the prisbasbelopp 59 200 kronor).
* Ingående moms on 2641 in kontoklass 2: the lessons treat it as reducing the debt to the state, which matches the reports; the classification exercises do not ask about 2641.
* Exercise dates fall on any day of a month, also for periodiseringar that are normally booked at the month's end; grading does not check the date.
* The verifikation grid on a phone stays as described in `docs/LIMITATIONS.md`. A form for narrow screens would be a new feature, and D7.4 is polish without new features.

## 4. Result

All 20 lessons and the seven exams, in Swedish and English, have status `publicerad`. A first time visitor now finds the lessons, a drawn exercise on Övningar, Dagens utmaning with five items and the seven exams; Repetition shows its empty state until something has been practised. `pytest` 78 passed, `ruff check .` clean, `python scripts/validate_content.py` 0 problems.
