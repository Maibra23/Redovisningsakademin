# Hand calculated February 2026 (W3.3)

The simulator's second month for Nordvik Kontorsmiljö AB, run seed 3. February is published only after the owner has read this page; until then `content/scenario_nordvik/februari/manad.yaml` has `status: utkast` and the month is offered only with `RA_SHOW_DRAFTS=1`.

Amounts are in kronor. Every figure below was calculated by hand from the document figures: moms 25 procent of the amount without moms, moms in a receipt total × 25 / 125, skatteavdrag rounded down to whole kronor, arbetsgivaravgifter 31,42 procent of the summed bruttolön. The engine was then run on the same month through the services (every document booked, then the bankavstämning). **It agreed on every line at the first run:** 24 utgående balanser, the five resultaträkning lines, the rörelseresultat, årets resultat, both balansräkning totals and the momsrapport.

## Where February starts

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

## The month's verifikationer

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
| A16 | 25 feb | Insättning för januarimomsen | 1630 D 46 538,50; 1930 K 46 538,50 |
| A17 | 26 feb | Skatteverket drar januarimomsen | 2650 D 46 538,50; 1630 K 46 538,50 |
| A18 | 27 feb | Betalning KD-4502 | 2440 D 6 375,00; 1930 K 6 375,00 |
| A19 | 27 feb | Bankavgift | 6570 D 245,00; 1930 K 245,00 |
| A20 | 27 feb | Hyra för mars | 5010 D 18 500,00; 1930 K 18 500,00 |
| A21 | 28 feb | Marshyran till förutbetald kostnad | 1710 D 18 500,00; 5010 K 18 500,00 |
| A22 | 28 feb | Avskrivning 120 000 / 60 = 2 000 | 7832 D 2 000,00; 1229 K 2 000,00 |
| A23 | 28 feb | Momsomföring: utgående 8 800 + 38 150 = 46 950; ingående 6 700 + 354 + 1 275 = 8 329 | 2611 D 46 950,00; 2641 K 8 329,00; 2650 K 38 621,00 |
| A24 | 28 feb | Bankavstämning: avgift bankgirotjänst 55,00 and Tallbacka's payment of 1050, 44 000,00 | 6570 D 55,00; 1930 K 55,00; 1930 D 44 000,00; 1510 K 44 000,00 |

## Results

**Företagskonto 1930:** 161 550,00 − 41 875,00 + 271 562,50 − 1 770,00 − 66 866,50 − 31 250,00 + 94 300,00 − 74 410,00 − 46 538,50 − 6 375,00 − 245,00 − 18 500,00 − 55,00 + 44 000,00 = **283 527,50**, the kontoutdrag's utgående saldo.

**Skattekontot 1630:** 66 866,50 − 66 866,50 + 46 538,50 − 46 538,50 = 0.

**Resultaträkning för februari** (the month's movements):

| Rad | Belopp |
|---|---:|
| Nettoomsättning, 35 200 + 152 600 | 187 800,00 |
| Handelsvaror | −26 800,00 |
| Övriga externa kostnader: hyra 18 500 + 18 500 − 18 500; kontorsmateriel −5 000 + 1 416; IT 5 000 + 5 100; bank 245 + 55 | −25 316,00 |
| Personalkostnader, 107 500 + 33 776,50 | −141 276,50 |
| Av- och nedskrivningar | −2 000,00 |
| **Rörelseresultat** | **−7 592,50** |

**Momsrapport för februari:** utgående moms 25 % 46 950,00, ingående moms 8 329,00, moms att betala 38 621,00.

**Balansräkning 28 februari 2026:**

| Tillgångar | | Eget kapital och skulder | |
|---|---:|---|---:|
| Inventarier, 120 000 − 28 000 | 92 000,00 | Aktiekapital | 25 000,00 |
| Färdiga varor och handelsvaror | 85 000,00 | Balanserad vinst eller förlust | 423 250,00 |
| Kundfordringar: 1051 190 750,00 | 190 750,00 | Årets resultat, januari 90 132,50 and februari −7 592,50 | 82 540,00 |
| Förutbetalda kostnader (marshyran) | 18 500,00 | Leverantörsskulder (SM-20644) | 33 500,00 |
| Kassa och bank | 283 527,50 | Övriga skulder: moms 38 621,00, skatteavdrag 33 090,00, arbetsgivaravgifter 33 776,50 | 105 487,50 |
| **Summa tillgångar** | **669 777,50** | **Summa eget kapital och skulder** | **669 777,50** |

Årets resultat is the result accounts' utgående balanser: sales 439 450,00 + 94 300,00 = 533 750,00, less costs 451 210,00 = 82 540,00. This needs the engine change in `core.reports.balance_sheet` (CHANGELOG, version 1.1, W3.3).

## What the owner should check

1. **The moms payment in February.** The task asked for January's moms to be paid in February. Under the main rule, a company with at most 40 miljoner kronor in beskattningsunderlag and monthly moms declares on the 12th of the second month after the period, so January's moms would be due on 12 March. Skatteverket's page also lets such a company get an earlier date, the 26th of the following month, on its own request. Nordvik is given that decision as a redovisningsval, so January's moms is due on 26 February. The alternative is to drop A16 and A17 and leave 2650 with both months' moms.
2. **The skattekonto in two steps.** The insättning (1630 against 1930) and Skatteverket's charge (2710, 2731 or 2650 against 1630) are separate verifikationer, as the app's existing recipes already book them.
3. **The rättelse.** The planted error moves a cost between two cost accounts, so moms and the total result are unaffected; only the split of övriga externa kostnader changes.
4. **February starts from the app's January**, not from the learner's own bookings. LIMITATIONS says so.
