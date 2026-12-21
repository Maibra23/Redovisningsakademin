"""One test per recipe with hand calculated figures (arithmetic in each comment).

Amounts are öre: 1 000 000 öre is 10 000,00 kr. Dates are in June 2026.
"""

import datetime as dt
from dataclasses import replace
from pathlib import Path

import pytest

from ra.core.money import Money
from ra.core.voucher import Side, VoucherLine
from ra.learning import avstamning, recipes
from ra.learning.grading import ErrorCode, grade_kontering
from ra.learning.hitta_felet import (
    ErrorKind,
    PlantedError,
    grade_correction,
    plant,
    suggested_correction,
)
from ra.learning.mastery import Outcome, SkillLevel, SkillProgress
from ra.learning.mastery import update as mastery_update

CONTENT = Path(__file__).resolve().parents[1] / "content"
ON = dt.date(2026, 6, 15)
D, K = Side.DEBET, Side.KREDIT

# (recipe, parameters, expected key lines as (account, side, öre))
CASES: list[tuple[str, dict[str, int | str], set[tuple[int, Side, int]]]] = [
    # 10 000 kr x 25 % = 2 500 kr moms; 10 000 + 2 500 = 12 500 kr to 1510.
    ("forsaljning_faktura", {"netto_ore": 1_000_000, "momskod": "moms_25"},
     {(1510, D, 1_250_000), (3001, K, 1_000_000), (2611, K, 250_000)}),
    # 2 000 kr x 25 % = 500 kr; the sale reversed: 2 000 + 500 = 2 500 kr off 1510.
    ("kreditfaktura", {"netto_ore": 200_000, "momskod": "moms_25"},
     {(3001, D, 200_000), (2611, D, 50_000), (1510, K, 250_000)}),
    # 12 500 kr received from the customer.
    ("inbetalning_kund", {"belopp_ore": 1_250_000}, {(1930, D, 1_250_000), (1510, K, 1_250_000)}),
    # 4 000 kr x 25 % = 1 000 kr moms; 4 000 + 1 000 = 5 000 kr to 2440.
    ("leverantorsfaktura_kostnad", {"netto_ore": 400_000, "kostnad": "kontorsmateriel"},
     {(6110, D, 400_000), (2641, D, 100_000), (2440, K, 500_000)}),
    # 12 345 kr x 25 % = 3 086,25 kr; 12 345 + 3 086,25 = 15 431,25 kr.
    ("leverantorsfaktura_varor", {"netto_ore": 1_234_500},
     {(4010, D, 1_234_500), (2641, D, 308_625), (2440, K, 1_543_125)}),
    # 15 431,25 kr paid to the supplier.
    ("utbetalning_leverantor", {"belopp_ore": 1_543_125},
     {(2440, D, 1_543_125), (1930, K, 1_543_125)}),
    # Gross 499 kr; moms = 499 x 25 / 125 = 99,80 kr; netto 499 - 99,80 = 399,20 kr.
    ("kortkop_kvitto", {"brutto_ore": 49_900},
     {(6110, D, 39_920), (2641, D, 9_980), (1930, K, 49_900)}),
    # Gross 312,50 kr; moms = 312,50 x 25 / 125 = 62,50 kr; netto 250 kr; owed to the employee.
    ("utlagg", {"brutto_ore": 31_250},
     {(6110, D, 25_000), (2641, D, 6_250), (2890, K, 31_250)}),
    # 125 kr bank fee, no moms.
    ("bankavgift", {"belopp_ore": 12_500}, {(6570, D, 12_500), (1930, K, 12_500)}),
    # 15 000 kr rent without moms paid from the bank.
    ("hyra", {"belopp_ore": 1_500_000}, {(5010, D, 1_500_000), (1930, K, 1_500_000)}),
    # 40 000 kr x 25 % = 10 000 kr; 40 000 + 10 000 = 50 000 kr.
    ("inkop_inventarie", {"netto_ore": 4_000_000},
     {(1220, D, 4_000_000), (2641, D, 1_000_000), (2440, K, 5_000_000)}),
    # 6 000 kr x 25 % = 1 500 kr; 6 000 + 1 500 = 7 500 kr.
    ("inkop_forbrukningsinventarie", {"netto_ore": 600_000},
     {(5410, D, 600_000), (2641, D, 150_000), (2440, K, 750_000)}),
    # 36 000 kr over 3 years = 36 months; 36 000 / 36 = 1 000 kr per month.
    ("manadsavskrivning", {"anskaffning_ore": 3_600_000, "ar": 3},
     {(7832, D, 100_000), (1229, K, 100_000)}),
    # 34 567 kr x 30 % = 10 370,10 kr, rounded down to whole kronor 10 370 kr;
    # nettolön 34 567 - 10 370 = 24 197 kr.
    ("loneverifikation", {"bruttolon_ore": 3_456_700, "skatt_procent": 30},
     {(7210, D, 3_456_700), (2710, K, 1_037_000), (1930, K, 2_419_700)}),
    # 34 567 kr x 31,42 % = 10 860,9514 kr, rounded to 10 860,95 kr.
    ("arbetsgivaravgifter", {"bruttolon_ore": 3_456_700, "skatt_procent": 30},
     {(7510, D, 1_086_095), (2731, K, 1_086_095)}),
    # Skatteavdrag 10 370 kr + arbetsgivaravgifter 10 860,95 kr = 21 230,95 kr.
    ("betalning_skattekonto", {"bruttolon_ore": 3_456_700, "skatt_procent": 30},
     {(1630, D, 2_123_095), (1930, K, 2_123_095)}),
    # Next month's rent 15 000 kr moved from 5010 to the balansräkning.
    ("forutbetald_kostnad", {"belopp_ore": 1_500_000},
     {(1710, D, 1_500_000), (5010, K, 1_500_000)}),
    # This month's rent 18 500 kr, paid last month and held on 1710, becomes cost on 5010.
    ("upplosning_forutbetald_hyra", {"belopp_ore": 1_850_000},
     {(5010, D, 1_850_000), (1710, K, 1_850_000)}),
    # 4 500 kr of this month's redovisningstjänster, invoice not yet received.
    ("upplupen_kostnad", {"belopp_ore": 450_000}, {(6530, D, 450_000), (2990, K, 450_000)}),
    # Utgående 80 000 kr x 25 % = 20 000 kr; ingående 20 000 kr x 25 % = 5 000 kr;
    # to pay 20 000 - 5 000 = 15 000 kr.
    ("momsomforing", {"forsaljning_netto_ore": 8_000_000, "inkop_netto_ore": 2_000_000},
     {(2611, D, 2_000_000), (2641, K, 500_000), (2650, K, 1_500_000)}),
    # 21 230,95 kr paid from the bank into the skattekonto.
    ("insattning_skattekonto", {"belopp_ore": 2_123_095},
     {(1630, D, 2_123_095), (1930, K, 2_123_095)}),
    # Skatteavdrag 10 370 kr + arbetsgivaravgifter 10 860,95 kr = 21 230,95 kr charged.
    ("dragning_arbetsgivardeklaration",
     {"skatteavdrag_ore": 1_037_000, "arbetsgivaravgifter_ore": 1_086_095},
     {(2710, D, 1_037_000), (2731, D, 1_086_095), (1630, K, 2_123_095)}),
    # IT support of 5 000 kr without moms booked on 6110 is moved to 6540.
    ("rattelse_kostnadskonto", {"belopp_ore": 500_000, "fel": "it_pa_kontorsmateriel"},
     {(6540, D, 500_000), (6110, K, 500_000)}),
    # 15 000 kr moms charged on the skattekonto (the transfer to it is its own verifikation).
    ("momsbetalning", {"belopp_ore": 1_500_000}, {(2650, D, 1_500_000), (1630, K, 1_500_000)}),
    # 20 000 kr x 25 % = 5 000 kr calculated moms, booked both as ingående and utgående.
    ("eu_inkop_varor", {"netto_ore": 2_000_000},
     {(4075, D, 2_000_000), (2645, D, 500_000), (2614, K, 500_000), (2440, K, 2_000_000)}),
    # 8 000 kr x 25 % = 2 000 kr calculated moms.
    ("eu_inkop_tjanst", {"netto_ore": 800_000},
     {(4535, D, 800_000), (2645, D, 200_000), (2614, K, 200_000), (2440, K, 800_000)}),
    # 30 000 kr without moms.
    ("eu_forsaljning_varor", {"netto_ore": 3_000_000},
     {(1510, D, 3_000_000), (3108, K, 3_000_000)}),
    # 12 000 kr without moms.
    ("eu_forsaljning_tjanst", {"netto_ore": 1_200_000},
     {(1510, D, 1_200_000), (3308, K, 1_200_000)}),
    # Bokslut. Counted stock 85 000 + 7 400 kr: the larger stock is debet 1460.
    ("lagerforandring", {"bokfort_ore": 8_500_000, "skillnad_ore": 740_000, "riktning": "okning"},
     {(1460, D, 740_000), (4960, K, 740_000)}),
    # Counted stock 60 000 - 2 500 kr: the smaller stock is kredit 1460.
    ("lagerforandring", {"bokfort_ore": 6_000_000, "skillnad_ore": 250_000,
                         "riktning": "minskning"},
     {(4960, D, 250_000), (1460, K, 250_000)}),
    # Cost 20 000 kr, two of five years written off: 8 000 kr; book value 12 000 kr. Sold for
    # 10 000 + 25 % moms 2 500 = 12 500 kr to the bank; loss 12 000 - 10 000 = 2 000 kr.
    ("avyttring_inventarie", {"anskaffning_ore": 2_000_000, "avskrivna_ar": 2,
                              "pris_ore": 1_000_000, "motkonto": "bank"},
     {(1930, D, 1_250_000), (1229, D, 800_000), (1220, K, 2_000_000), (2611, K, 250_000),
      (7973, D, 200_000)}),
    # Cost 30 000 kr, four years written off: 24 000 kr; book value 6 000 kr. Sold for
    # 9 000 + 2 250 moms = 11 250 kr on invoice; gain 9 000 - 6 000 = 3 000 kr.
    ("avyttring_inventarie", {"anskaffning_ore": 3_000_000, "avskrivna_ar": 4,
                              "pris_ore": 900_000, "motkonto": "kundfordran"},
     {(1510, D, 1_125_000), (1229, D, 2_400_000), (1220, K, 3_000_000), (2611, K, 225_000),
      (3973, K, 300_000)}),
    # Kostnadsränta 112 kr and intäktsränta 186 kr on the skattekonto.
    ("ranta_skattekonto", {"belopp_ore": 11_200, "typ": "kostnadsranta"},
     {(8423, D, 11_200), (1630, K, 11_200)}),
    ("ranta_skattekonto", {"belopp_ore": 18_600, "typ": "intaktsranta"},
     {(1630, D, 18_600), (8314, K, 18_600)}),
    # Utgående 61 250 kr, ingående 18 400 kr: 42 850 kr to pay on 2650.
    ("momsomforing_belopp", {"utgaende_ore": 6_125_000, "ingaende_ore": 1_840_000},
     {(2611, D, 6_125_000), (2641, K, 1_840_000), (2650, K, 4_285_000)}),
    # 412 345 + 7 960 - 186 = 420 119 kr; 25 % = 105 029,75, whole kronor 105 029 kr.
    ("avsattning_periodiseringsfond", {"resultat_ore": 41_234_500,
                                       "ej_avdragsgilla_ore": 796_000, "skattefria_ore": 18_600},
     {(8811, D, 10_502_900), (2126, K, 10_502_900)}),
    # 300 000 + 7 960 - 186 = 307 774 kr; rounded down to tiotal 307 770 kr;
    # 20,6 %: 61 554 + 1 846,62 = 63 400,62 kr.
    ("beraknad_skatt", {"resultat_ore": 30_000_000, "ej_avdragsgilla_ore": 796_000,
                        "skattefria_ore": 18_600},
     {(8910, D, 6_340_062), (2512, K, 6_340_062)}),
    # Schablonintäkt 100 000 x 2,55 % = 2 550 kr; 200 000 + 2 550 = 202 550 kr;
    # 20,6 %: 40 510 + 1 215,30 = 41 725,30 kr.
    ("skatt_med_schablonintakt", {"resultat_ore": 20_000_000, "fond_ore": 10_000_000},
     {(8910, D, 4_172_530), (2512, K, 4_172_530)}),
    # 2 960 000 - 2 700 000 = 260 000 kr vinst: debet 8999, kredit 2099.
    ("arets_resultat", {"intakter_ore": 296_000_000, "kostnader_ore": 270_000_000},
     {(8999, D, 26_000_000), (2099, K, 26_000_000)}),
    # 1 500 000 - 1 600 000 = 100 000 kr förlust: debet 2099, kredit 8999.
    ("arets_resultat", {"intakter_ore": 150_000_000, "kostnader_ore": 160_000_000},
     {(2099, D, 10_000_000), (8999, K, 10_000_000)}),
    # Vinst 118 400 kr, utdelning 40 000 kr: 118 400 - 40 000 = 78 400 kr to 2091.
    ("resultatdisposition", {"vinst_ore": 11_840_000, "utdelning_ore": 4_000_000},
     {(2099, D, 11_840_000), (2898, K, 4_000_000), (2091, K, 7_840_000)}),
    # Lunch 4 x 450 = 1 800 kr + 12 % moms 216 = 2 016 kr. Moms deductible on 4 x 300 =
    # 1 200 kr: 144 kr; the other 72 kr is cost. 6072: 1 800 + 72 = 1 872 kr.
    ("representation_maltid", {"personer": 4, "pris_per_person_ore": 45_000},
     {(6072, D, 187_200), (2641, D, 14_400), (1930, K, 201_600)}),
    # Balanserat 304 850 + årets vinst 118 400 = 423 250 kr fritt eget kapital; no
    # utdelning, so the whole vinst moves from 2099 to 2091.
    ("fritt_eget_kapital", {"balanserat_ore": 30_485_000, "vinst_ore": 11_840_000},
     {(2099, D, 11_840_000), (2091, K, 11_840_000)}),
    # Reskontra. 40 % of 25 000 kr = 10 000 kr paid; 15 000 kr stays open.
    ("delbetalning_kund", {"faktura_ore": 2_500_000, "andel": 40},
     {(1930, D, 1_000_000), (1510, K, 1_000_000)}),
    # 25 % of 12 345 kr = 3 086,25, whole kronor down 3 086 kr paid.
    ("delbetalning_leverantor", {"faktura_ore": 1_234_500, "andel": 25},
     {(2440, D, 308_600), (1930, K, 308_600)}),
    # Credit 4 000 kr + 25 % moms 1 000 = 5 000 kr off 2440.
    ("kreditfaktura_leverantor", {"netto_ore": 400_000, "avser": "handelsvaror"},
     {(2440, D, 500_000), (4010, K, 400_000), (2641, K, 100_000)}),
    # Lost invoice 8 000 + 2 000 moms = 10 000 kr: the moms comes back, 8 000 kr is the loss.
    ("konstaterad_kundforlust", {"netto_ore": 800_000},
     {(6351, D, 800_000), (2611, D, 200_000), (1510, K, 1_000_000)}),
    # Doubtful 10 000 kr incl. moms: written down by 8 000 kr, the moms not yet reduced.
    ("befarad_kundforlust", {"netto_ore": 800_000}, {(6352, D, 800_000), (1519, K, 800_000)}),
    # Semesterlöneskuld on 400 000 kr earned: 12 % = 48 000 kr, avgifter 31,42 % of it
    # = 15 081,60 kr.
    ("semesterloneskuld", {"intjanad_lon_ore": 40_000_000},
     {(7290, D, 4_800_000), (7519, D, 1_508_160), (2920, K, 4_800_000), (2940, K, 1_508_160)}),
    # Månadslön 35 000 kr with five semesterdagar: tillägg 0,43 % x 5 = 752,50 kr; brutto
    # 35 752,50, skatt 30 % = 10 725,75 rounded down to 10 725, netto 25 027,50.
    ("semestertillagg_lon", {"manadslon_ore": 3_500_000, "dagar": 5, "skatt_procent": 30},
     {(7210, D, 3_500_000), (7285, D, 75_250), (2710, K, 1_072_500), (1930, K, 2_502_750)}),
    # Månadslön 35 100 kr, three sick days: week 35 100 x 12 / 52 = 8 100; lost 8 100 / 5 x 3
    # = 4 860; sjuklön 80 % = 3 888; karensavdrag 20 % x 80 % x 8 100 = 1 296; paid 2 592.
    # Lön worked 30 240, brutto 32 832, skatt 30 % = 9 849,60 rounded down to 9 849.
    ("sjuklon_manad", {"manadslon_ore": 3_510_000, "sjukdagar": 3, "skatt_procent": 30},
     {(7210, D, 3_024_000), (7281, D, 259_200), (2710, K, 984_900), (1930, K, 2_298_300)}),
    # Born 2005, paid in June 2026: 25 000 x 20,81 % + 5 000 x 31,42 % = 6 773,50 kr.
    ("arbetsgivaravgifter_alder", {"bruttolon_ore": 3_000_000, "fodelsear": 2005},
     {(7510, D, 677_350), (2731, K, 677_350)}),
    # Fri lunch ten days: 10 x 124 = 1 240 kr, avgifter 31,42 % = 389,608, so 389,61 kr.
    ("kostforman_lunch", {"dagar": 10}, {(7512, D, 38_961), (2731, K, 38_961)}),
    # Premie 2 000 kr, särskild löneskatt 24,26 % = 485,20 kr.
    ("pensionspremie", {"premie_ore": 200_000},
     {(7412, D, 200_000), (7533, D, 48_520), (1930, K, 200_000), (2514, K, 48_520)}),
    # Three påminnelser at the legal maximum 60 kr = 180 kr, no moms.
    ("paminnelseavgifter", {"antal": 3}, {(1510, D, 18_000), (3590, K, 18_000)}),
    # A supplier's påminnelseavgift of 60 kr and förseningsersättning of 450 kr, no moms.
    ("avgift_till_leverantor", {"avgift": "paminnelseavgift"},
     {(6991, D, 6_000), (2440, K, 6_000)}),
    ("avgift_till_leverantor", {"avgift": "forseningsersattning"},
     {(6991, D, 45_000), (2440, K, 45_000)}),
    # Two late business invoices: 2 x 450 kr förseningsersättning, no moms.
    ("forseningsersattning", {"antal": 2}, {(1510, D, 90_000), (3590, K, 90_000)}),
    # 50 000 kr paid 30 days late in May and June 2026: referensräntan 2,00 + 8 = 10 %;
    # 5 000 kr a year x 30 / 365 = 410,958..., so 410,96 kr, no moms.
    ("drojsmalsranta", {"faktura_ore": 5_000_000, "dagar": 30},
     {(1510, D, 41_096), (8313, K, 41_096)}),
    # Individuppgift: ruta 011 30 000 + ruta 012 10 x 124 = 1 240, underlag 31 240 kr;
    # born 1985: 31,42 % = 9 815,608, so 9 815,61 kr; born 1958: 10,21 % = 3 189,604, so
    # 3 189,60 kr.
    ("agi_individuppgift", {"manadslon_ore": 3_000_000, "lunchdagar": 10, "fodelsear": 1985},
     {(7510, D, 981_561), (2731, K, 981_561)}),
    ("agi_individuppgift", {"manadslon_ore": 3_000_000, "lunchdagar": 10, "fodelsear": 1958},
     {(7510, D, 318_960), (2731, K, 318_960)}),
    # Export 50 000 kr outside the EU: no moms.
    ("export_varor", {"netto_ore": 5_000_000}, {(1510, D, 5_000_000), (3105, K, 5_000_000)}),
    # Import 40 000 kr: import moms 25 % = 10 000 kr, both output (2615) and input (2645).
    ("import_varor", {"netto_ore": 4_000_000},
     {(4085, D, 4_000_000), (2645, D, 1_000_000), (2615, K, 1_000_000), (2440, K, 4_000_000)}),
    # Byggtjänst 50 000 kr to a byggföretag: the buyer reports 12 500 kr both ways.
    ("byggtjanst_kop_omvand", {"netto_ore": 5_000_000},
     {(4425, D, 5_000_000), (2647, D, 1_250_000), (2614, K, 1_250_000), (2440, K, 5_000_000)}),
    # The seller's invoice of 30 000 kr has no moms.
    ("byggtjanst_forsaljning_omvand", {"netto_ore": 3_000_000},
     {(1510, D, 3_000_000), (3231, K, 3_000_000)}),
    # EC sales list voucher: the kreditfaktura of 4 000 kr to the EU customer.
    ("periodisk_sammanstallning", {"faktura1_ore": 5_000_000, "faktura2_ore": 2_000_000,
                                   "kredit_ore": 400_000},
     {(3108, D, 400_000), (1510, K, 400_000)}),
    # OSS: 4 000 kr to a consumer in Finland, Finnish moms 25,5 % = 1 020 kr.
    ("oss_forsaljning", {"netto_ore": 400_000},
     {(1510, D, 502_000), (3106, K, 400_000), (2670, K, 102_000)}),
    # 2 000 EUR at 11,20 = 22 400 kr; paid at 11,35 = 22 700 kr; gain 300 kr.
    ("valutakursdifferens", {"belopp_eur": 2000, "kurs_faktura": "11.20",
                             "kurs_betalning": "11.35"},
     {(1930, D, 2_270_000), (1510, K, 2_240_000), (3960, K, 30_000)}),
    # Paid at 11,05 = 22 100 kr instead: loss 300 kr.
    ("valutakursdifferens", {"belopp_eur": 2000, "kurs_faktura": "11.20",
                             "kurs_betalning": "11.05"},
     {(1930, D, 2_210_000), (7960, D, 30_000), (1510, K, 2_240_000)}),
    # K3 fixed price 1 000 000 kr, 50 % complete: income 500 000 kr, nothing invoiced.
    ("successiv_vinstavrakning", {"pris_ore": 100_000_000, "fardigstallandegrad": 50},
     {(1620, D, 50_000_000), (3001, K, 50_000_000)}),
    # Underskott 200 000 kr x 20,6 % = 41 200 kr uppskjuten skattefordran.
    ("uppskjuten_skattefordran", {"underskott_ore": 20_000_000},
     {(1370, D, 4_120_000), (8940, K, 4_120_000)}),
    # Utvecklingsutgifter 300 000 kr capitalised, the same to the fond.
    ("aktivering_utvecklingsutgifter", {"utgifter_ore": 30_000_000},
     {(1010, D, 30_000_000), (3870, K, 30_000_000), (2091, D, 30_000_000),
      (2089, K, 30_000_000)}),
    # Bokslutsmetoden: a customer pays 20 000 + 25 % = 25 000 kr, booked only now.
    ("bokslutsmetoden_kundbetalning", {"netto_ore": 2_000_000},
     {(1930, D, 2_500_000), (3001, K, 2_000_000), (2611, K, 500_000)}),
    ("bokslutsmetoden_leverantorsbetalning", {"netto_ore": 800_000},
     {(4310, D, 800_000), (2641, D, 200_000), (1930, K, 1_000_000)}),
    # Year end: unpaid customer invoices 40 000 + 10 000 moms, supplier 8 000 + 2 000.
    ("bokslutsmetoden_obetalda_kundfakturor", {"netto_ore": 4_000_000},
     {(1510, D, 5_000_000), (3001, K, 4_000_000), (2611, K, 1_000_000)}),
    ("bokslutsmetoden_obetalda_leverantorsfakturor", {"netto_ore": 800_000},
     {(4310, D, 800_000), (2641, D, 200_000), (2440, K, 1_000_000)}),
    # K3 komponenter: stomme 6 000 000 / 50 = 120 000, tak 600 000 / 25 = 24 000 kr a year.
    ("komponentavskrivning", {"stomme_ore": 600_000_000, "tak_ore": 60_000_000},
     {(7821, D, 14_400_000), (1119, K, 14_400_000)}),
]


@pytest.fixture(scope="module")
def ctx() -> recipes.RecipeContext:
    return recipes.load_context(CONTENT)


@pytest.mark.parametrize(("name", "parameters", "expected"), CASES, ids=[c[0] for c in CASES])
def test_recipe_key(ctx: recipes.RecipeContext, name: str, parameters: dict[str, int | str],
                    expected: set[tuple[int, Side, int]]) -> None:
    voucher = recipes.run(ctx, name, ON, parameters).voucher
    assert {(line.account, line.side, line.amount.ore) for line in voucher.lines} == expected


def test_livsmedel_rate_follows_the_sale_date(ctx: recipes.RecipeContext) -> None:
    # 10 000 kr livsmedel: 12 % = 1 200 kr before 1 April 2026 (accounts 3002 and 2621),
    # 6 % = 600 kr from 1 April 2026 (accounts 3003 and 2631).
    before = recipes.run(ctx, "forsaljning_faktura", dt.date(2026, 3, 15),
                         {"netto_ore": 1_000_000, "momskod": "livsmedel"}).voucher
    after = recipes.run(ctx, "forsaljning_faktura", dt.date(2026, 4, 1),
                        {"netto_ore": 1_000_000, "momskod": "livsmedel"}).voucher
    assert {(ln.account, ln.side, ln.amount.ore) for ln in before.lines} == {
        (1510, D, 1_120_000), (3002, K, 1_000_000), (2621, K, 120_000)}
    assert {(ln.account, ln.side, ln.amount.ore) for ln in after.lines} == {
        (1510, D, 1_060_000), (3003, K, 1_000_000), (2631, K, 60_000)}


def test_sale_at_12_and_6_procent(ctx: recipes.RecipeContext) -> None:
    # 10 000 kr x 12 % = 1 200 kr, total 11 200 kr; 10 000 kr x 6 % = 600 kr, total 10 600 kr.
    at_12 = recipes.run(ctx, "forsaljning_faktura", ON, {"netto_ore": 1_000_000,
                                                         "momskod": "moms_12"}).voucher
    at_6 = recipes.run(ctx, "forsaljning_faktura", ON, {"netto_ore": 1_000_000,
                                                        "momskod": "moms_6"}).voucher
    assert {(ln.account, ln.side, ln.amount.ore) for ln in at_12.lines} == {
        (1510, D, 1_120_000), (3002, K, 1_000_000), (2621, K, 120_000)}
    assert {(ln.account, ln.side, ln.amount.ore) for ln in at_6.lines} == {
        (1510, D, 1_060_000), (3003, K, 1_000_000), (2631, K, 60_000)}


def test_calculation_steps_use_the_key_figures(ctx: recipes.RecipeContext) -> None:
    # Gross 499 kr: moms 499 x 25 / 125 = 99,80 kr, netto 499 - 99,80 = 399,20 kr.
    # Bruttolön 34 567 kr: avgifter 34 567 x 31,42 % = 10 860,95 kr; skatteavdrag 10 370 kr;
    # to the skattekonto 10 370 + 10 860,95 = 21 230,95 kr.
    receipt = recipes.run(ctx, "kortkop_kvitto", ON, {"brutto_ore": 49_900}).steps
    assert [(s.left.ore, s.right, s.result.ore) for s in receipt["netto"]] == [
        (49_900, 25, 9_980), (49_900, Money(9_980), 39_920)]
    payment = recipes.run(ctx, "betalning_skattekonto", ON,
                          {"bruttolon_ore": 3_456_700, "skatt_procent": 30}).steps
    assert [(s.left.ore, s.right, s.result.ore) for s in payment["summa"]] == [
        (1_037_000, Money(1_086_095), 2_123_095)]


def test_report_recipes_read_the_engine_reports(ctx: recipes.RecipeContext) -> None:
    # Resultaträkning: nettoomsättning 300 000 kr; hyra 15 000 kr; personalkostnader
    # 34 567 + 10 860,95 = 45 427,95 kr; avskrivning 36 000 / 60 = 600 kr.
    # Rörelseresultat 300 000 - (15 000 + 45 427,95 + 600) = 238 972,05 kr.
    income = recipes.run(ctx, "resultatrakning_manad", ON, {
        "forsaljning_netto_ore": 30_000_000, "hyra_ore": 1_500_000,
        "bruttolon_ore": 3_456_700, "skatt_procent": 30, "anskaffning_ore": 3_600_000,
        "ar": 5})
    assert income.figures["personalkostnader"] == Money(-4_542_795)
    assert income.figures["rorelseresultat"] == Money(23_897_205)
    # Balansräkning: kundfordringar 200 000 x 1,25 = 250 000 kr; bank 100 000 - 15 000
    # = 85 000 kr; summa tillgångar 335 000 kr. Leverantörsskulder 20 000 x 1,25 = 25 000 kr;
    # övriga skulder (moms) 50 000 - 5 000 = 45 000 kr. Årets resultat
    # 335 000 - 25 000 - 45 000 - 100 000 = 165 000 kr = 200 000 - 20 000 - 15 000.
    balance = recipes.run(ctx, "balansrakning_manad", ON, {
        "aktiekapital_ore": 10_000_000, "forsaljning_netto_ore": 20_000_000,
        "inkop_netto_ore": 2_000_000, "hyra_ore": 1_500_000})
    assert balance.figures["summa_tillgangar"] == Money(33_500_000)
    assert balance.figures["ovriga_skulder"] == Money(4_500_000)
    assert balance.figures["arets_resultat"] == Money(16_500_000)
    assert balance.steps["arets_resultat"][-1].result == Money(16_500_000)


def test_swapped_debet_and_kredit_gives_fel_sida(ctx: recipes.RecipeContext) -> None:
    # Key: debet 6110 4 000 kr and 2641 1 000 kr, kredit 2440 5 000 kr. Every row swapped.
    key = recipes.run(ctx, "leverantorsfaktura_kostnad", ON,
                      {"netto_ore": 400_000, "kostnad": "kontorsmateriel"})
    swapped = [VoucherLine(ln.account, K if ln.side is D else D, ln.amount)
               for ln in key.voucher.lines]
    grade = grade_kontering(ctx.chart, swapped, key)
    assert not grade.correct and grade.primary is ErrorCode.FEL_SIDA


def test_moms_on_gross_gives_moms_pa_brutto(ctx: recipes.RecipeContext) -> None:
    # Netto 4 000 kr, brutto 5 000 kr. Moms on the gross: 5 000 x 25 % = 1 250 kr;
    # the learner keeps the total and books 5 000 - 1 250 = 3 750 kr as cost.
    key = recipes.run(ctx, "leverantorsfaktura_kostnad", ON,
                      {"netto_ore": 400_000, "kostnad": "kontorsmateriel"})
    answer = [VoucherLine(6110, D, Money(375_000)), VoucherLine(2641, D, Money(125_000)),
              VoucherLine(2440, K, Money(500_000))]
    grade = grade_kontering(ctx.chart, answer, key)
    assert not grade.correct and grade.primary is ErrorCode.MOMS_PA_BRUTTO


def test_hitta_felet_correction_is_graded_by_ledger_effect(ctx: recipes.RecipeContext) -> None:
    # Correct: debet 6110 4 000 kr, 2641 1 000 kr, kredit 2440 5 000 kr. Booked with the sides
    # swapped. Reversing it and booking it right doubles each row: debet 6110 8 000 kr,
    # 2641 2 000 kr, kredit 2440 10 000 kr.
    key = recipes.run(ctx, "leverantorsfaktura_kostnad", ON,
                      {"netto_ore": 400_000, "kostnad": "kontorsmateriel"}).voucher
    swapped = replace(key, lines=tuple(VoucherLine(ln.account, K if ln.side is D else D,
                                                   ln.amount) for ln in key.lines))
    planted = PlantedError(ErrorKind.SWAPPED_SIDES, key, swapped)
    doubled = [VoucherLine(6110, D, Money(800_000)), VoucherLine(2641, D, Money(200_000)),
               VoucherLine(2440, K, Money(1_000_000))]
    assert grade_correction(ctx.chart, planted, doubled).correct
    # Booking the correct verifikation once more only cancels the error: every balance is zero.
    assert not grade_correction(ctx.chart, planted, key.lines).correct
    for seed in range(30):
        found = plant(ctx.chart, key, seed)
        assert found.booked != found.correct
        assert grade_correction(ctx.chart, found, suggested_correction(ctx.chart, found)).correct


def test_avstamning_marks_and_bookings(ctx: recipes.RecipeContext) -> None:
    task = avstamning.generate(ctx, seed=7)
    marked = {task.statement[i].text for i in task.differing}
    # Two lines differ: the bank fee missing in the huvudbok and one payment with digits swapped.
    assert len(task.differing) == 2 and "Bankavgift" in marked
    result = avstamning.grade(ctx.chart, task, task.differing, task.key.lines)
    assert result.correct and result.remaining_difference == Money(0)
    fee_only = [ln for ln in task.key.lines if ln.account == 6570]
    fee_only += [VoucherLine(1930, K, fee_only[0].amount)]
    partial = avstamning.grade(ctx.chart, task, task.differing, fee_only)
    assert not partial.correct and partial.remaining_difference != Money(0)
    assert not avstamning.grade(ctx.chart, task, {0}, task.key.lines).correct


def test_daily_practice_reaches_befast() -> None:
    # Day 1: five successes (one kontering) make the skill Kompetent, due day 2.
    # Day 2 success is due (repetition 1), next due day 5. Days 3 and 4 are early successes
    # and must not move the due date. Day 5 success is due (repetition 2): Befäst.
    start = dt.date(2026, 6, 1)
    progress = SkillProgress()
    for _ in range(5):
        progress = mastery_update(progress, Outcome(True, 0, "kontering", start))
    assert progress.state is SkillLevel.KOMPETENT and progress.due_on == start + dt.timedelta(1)
    states = []
    for day in range(1, 5):
        progress = mastery_update(progress, Outcome(True, 0, "kontering",
                                                    start + dt.timedelta(day)))
        states.append((progress.repetitions_ok, progress.due_on.day, progress.state.value))
    assert states == [(1, 5, "kompetent"), (1, 5, "kompetent"), (1, 5, "kompetent"),
                      (2, 12, "befast")]
