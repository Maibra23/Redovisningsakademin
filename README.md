# Redovisningsakademin

[![CI](https://github.com/Maibra23/Redovisningsakademin/actions/workflows/ci.yml/badge.svg)](https://github.com/Maibra23/Redovisningsakademin/actions/workflows/ci.yml)

**Öva svensk bokföring så som den görs på jobbet, med BAS-kontoplanen, moms och löner, och med återkoppling som lär dig något.**

Redovisningsakademin är en gratis app på svenska för dig som vill lära dig extern redovisning. Du bokför verklighetstrogna underlag för ett påhittat aktiebolag. Appen säger exakt vad som blev fel, varför det blev fel och vilken regel som gäller. Du behöver ingen inloggning, och appen sparar inga personuppgifter.

**Prova appen:** https://redovisningsakademin.streamlit.app/

![Bokföringssimulatorn som ett skrivbord med inkorgen till vänster, underlaget i mitten och konteringsstämpeln till höger](docs/images/skrivbordet.png)

*Skrivbordet i bokföringssimulatorn. Du öppnar ett dokument i inkorgen och bokför det i konteringsstämpeln.*

![En rättelselapp under konteringsstämpeln som säger att kontot är fel, varför och hur den rätta verifikationen ser ut](docs/images/rattelselapp.png)

*En rättelselapp när hyran har bokförts på fel konto.*

![Steget Visa i en lektion med en kundfaktura](docs/images/lektion.png)

*En lektion visar ett genomräknat exempel innan du övar själv.*

## In English

Redovisningsakademin is a free training app for Swedish financial accounting. Learners book realistic documents for a fictional limited company using the official BAS chart of accounts, and get precise feedback in five parts: what was wrong, why, the correct entry, the rule with its official source, and a tip. A pure Python accounting engine computes every amount and every booking key, so the feedback is always consistent with the books; the keys of the fixed multiple choice and sorting questions are written in the content files and were reviewed by hand. An optional language model only rephrases feedback and writes story text, behind a guard that rejects any amount, account or legal reference the engine did not supply. The interface and lessons are also available in English. Version 1.0 was built in one week as a portfolio piece; version 1.1 added a second simulator month, a placement test, a konteringsguide, a glossary, exam review and more feedback. The test suite is small and targeted, every legal reference is checked against its official source, and the method behind it all is documented in [docs/METHODOLOGY.md](docs/METHODOLOGY.md).

## Vad appen innehåller

* **20 lektioner i sex moduler:** grunderna, regler för bokföringen, löpande bokföring, moms, löner samt månadsbokslut och rapporter. Varje lektion förklarar vad, varför, hur och när, visar ett genomräknat exempel och slutar med en kontroll.
* **116 övningar och 39 kontrollfrågor** av sju typer: kontering, beräkning, klassificering, hitta felet, avstämning, resonemang och kedja, där flera affärshändelser bokförs i ordning. Övningar som bygger på ett recept får nya siffror varje gång.
* **Bokföringssimulatorn:** du är redovisningsansvarig för Nordvik Kontorsmiljö AB i januari och februari 2026. Du bokför underlagen, rättar fel med nya verifikationer, stämmer av banken och gör månadens avslut. I februari betalar du skatt och avgifter till skattekontot och rättar ett fel från januari. Huvudbok, råbalans, resultaträkning, balansräkning och momsrapport räknas fram ur dina egna verifikationer.
* **Prov:** ett prov per modul och ett slutprov, utan ledtrådar. Godkänt kräver 80 procent.
* **Placeringstest:** tio uppgifter från hela kursen föreslår vilken lektion du ska börja med. Testet ändrar inte din nivå.
* **Regelbibliotek och kontoplan:** 22 regelposter med officiell källa och kontrolldatum, och 71 konton ur BAS-kontoplanen 2026, vart och ett med en mening om vad det används till.
* **Konteringsguide och ordlista:** 21 vanliga affärshändelser, var och en med en verifikation som motorn räknar fram, och 94 begrepp med förklaring och engelsk term.
* **Kompetensprofil:** 19 kompetenser mot två rollmål, ekonomiassistent och redovisningsassistent. En kompetens blir Kompetent först efter rättade försök, och repetition kommer tillbaka efter en, tre och sju dagar.
* **Engelska som alternativt språk.** Kontonamn, underlag och svenska facktermer står kvar på svenska med en engelsk förklaring bredvid.

### Version 2.0, fas 1: bokslut, årsredovisning och bolagsskatt

Den första delen av version 2.0 är publicerad. Innehållet är kontrollerat mot källorna men inte granskat av en kvalificerad redovisningskonsult.

* **Tre nya moduler och åtta lektioner:** M7 Bokslut, M8 Årsredovisning enligt K2 och M9 Bolagsskatt och inkomstdeklaration, med 61 övningar, tre prov och åtta nya färdigheter.
* **Bokslut och årsredovisning:** en egen arbetsyta där du gör bokslutet för Nordvik 2026. Du stämmer av råbalansen mot underlagen, bokför tio bokslutsposter med rättelser som i simulatorn, ser årsredovisningen enligt K2 räknas fram ur din bokföring med tio kontroller, fyller i Inkomstdeklaration 2 och ser nästa års ingående balanser.
* **Rollmålet Redovisningsekonom (K2):** kräver alla färdigheter i kursen på nivån Kompetent, 31 med fas 2, och nås aldrig med XP enbart.
* **Källor:** bolagsskatt, periodiseringsfond, representation och avrundning från inkomstskattelagen, årsredovisningens delar från årsredovisningslagen och aktiebolagslagen, K2 från Bokföringsnämndens vägledning och fälten i Inkomstdeklaration 2 från Skatteverkets fältlistor, alla kontrollerade den 18 december 2026.

### Version 2.0, fas 2: reskontror, lön och bokslut från egen bokföring

Fas 2 är publicerad på samma villkor.

* **M10 Kund- och leverantörsreskontra:** delbetalningar, kreditfakturor, befarade och konstaterade kundförluster, påminnelseavgifter och dröjsmålsränta utan moms. I simulatorn finns fliken Reskontra med varje obetald faktura, förfallodag och avstämning mot 1510 och 2440.
* **M11 Lön: semester, sjukdom, förmåner och pension:** semestertillägg och semesterlöneskuld, sjuklön med karensavdrag, arbetsgivaravgifter efter födelseår, kostförmån, särskild löneskatt på pension och arbetsgivardeklarationen per person (ruta 001, 011 och 012). Skatteavdraget är fortfarande en given procent.
* **Bokslut från din egen bokföring:** när alla dokument och bankavstämningar i simulatorn är bokförda kan bokslutet börja från din egen januari och februari, med mars till december som ett givet underlag. Ett fel som står kvar i simulatorn följer med in i bokslutet.
* **Källor:** mervärdesskattelagen, räntelagen, lagen om ersättning för inkassokostnader, semesterlagen, lagen om sjuklön, socialavgiftslagen och lagen om särskild löneskatt från riksdagen.se, Riksbankens referensränta, K2 och Skatteverkets belopp för 2026, alla kontrollerade den 19 december 2026.

### December och version 2.0, fas 3

* **December 2026 i simulatorn:** månaden öppnar från bokslutets råbalans, så att januari, februari och december leder in i bokslutet från din egen bokföring.
* **M12 Nyckeltal och kassaflödesanalys:** fem nyckeltal enligt SCB och kassaflödesanalys med indirekt metod enligt K3, också i bokslutets arbetsyta.
* **M13 Moms vid export, import och i byggsektorn:** fälten 24, 30, 36, 41, 48, 50 och 60.
* **M14 K3 för större företag:** när K3 gäller, komponentavskrivning och uppskjuten skatt.

### Faserna 2 och 3 färdigbyggda

* **December med löner och handräkning**, arbetsgivardeklarationen per person i simulatorn och förseningsersättning i reskontran.
* **Avancerad moms:** periodisk sammanställning, OSS, utländsk valuta, rättelse av momsdeklaration och alla fält för de transaktioner som stöds.
* **Nyckeltal för två år**, **K3 som eget spår** med tre lektioner och **M15 Bokslutsmetoden** med ett andra företag, Ljungdals Måleri.
* **SIE-export** av månaden och bokslutet, och `python scripts/cleanup_inactive_learners.py` för att ta bort elever som inte har synts på 18 månader.

## Arkitektur

```mermaid
flowchart TB
    Browser["Webbläsare (sparkod i adressen)"]
    UI["ui: sidor och komponenter i Streamlit"]
    SVC["services: användningsfall"]
    LRN["learning: innehåll, recept, rättning, kompetens, XP"]
    SIM["simulator: företag, underlag, uppdrag"]
    CORE["core: bokföringsmotor i ren Python"]
    LLM["llm: Qwen, promptar, vakt, budget"]
    DB["storage: modeller och frågor"]
    PG[("PostgreSQL (SQLite lokalt)")]
    CONTENT[("content: YAML-filer")]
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

Beroenden pekar inåt. Gränssnittet anropar bara `services`, och bokföringsmotorn i `core` importerar ingenting från resten av projektet. Lektioner, övningar, regler, momssatser, kontoplanen och simulatorns företag är data i YAML. Detaljerna finns i [docs/METHODOLOGY.md](docs/METHODOLOGY.md), avsnitt 3.

## Så räknas facit fram

Inget facit med belopp eller kontering är inskrivet för hand. Varje sådan övning pekar på ett **recept** i `src/ra/learning/recipes.py`. Receptet drar parametrar från ett slumpfrö, anropar bokföringsmotorn och får tillbaka underlagets belopp, den godkända verifikationen och eventuella alternativa konton som också godtas. Därför stämmer facit alltid med motorn, och varje försök får nya siffror. Undantaget är 33 resonemangsfrågor och 12 klassificeringar utan belopp, där rätt svar står i innehållsfilen tillsammans med en förklaring till varje fel alternativ. De är granskade för hand.

* **Belopp** lagras som heltal i öre. Procent räknas bara genom `Money.percent` och avrundas till hela öre, där hälften avrundas uppåt.
* **Momssatser och avgifter** läses efter transaktionens datum ur `content/momssatser.yaml` och `content/parametrar.yaml`. Den tillfälliga momsen på 6 procent för livsmedel från 1 april 2026 till 31 december 2027 är därför en datarad och ingen kod.
* **Konton** finns bara i `content/kontoplan.yaml`, med nummer och namn kopierade med ett skript från BAS publicerade fil.
* **Kontrollen:** `scripts/validate_content.py` kör varje recept på fem slumpfrön och prövar facit mot kontoplanen. Varje recept har ett test med handräknade siffror. Motorn har en hel månad som är räknad för hand i `tests/hand_calculated_month.md`, och simulatorns februari är räknad för hand rad för rad i metoddokumentets avsnitt 4.4. `scripts/simulate_month.py` bokför en hel simulatormånad genom tjänstelagret och kontrollerar att allt blir rätt och att balansräkningen balanserar.
* **Rättningen** är deterministisk. Den slår ihop rader, bortser från ordningen och känner igen elva vanliga fel, till exempel debet och kredit omkastade, moms räknad på bruttobeloppet och fel momskonto. Felet styr de två första delarna av återkopplingen.

## Så fungerar AI-vakten

En språkmodell (Qwen3-14B via Hugging Face) gör tre saker: förklarar återkopplingen med andra ord, svarar på frågor om den aktuella övningen och skriver berättelsen kring en ny övning. Modellen rättar aldrig, räknar aldrig, väljer aldrig konton och citerar aldrig regler.

```mermaid
flowchart LR
    F["Fakta från motorn"] ==> P["Prompt med ordlistan"]
    P ==> Q["Qwen"]
    Q ==> C["Rensning"]
    C ==> G{"Vakt"}
    G == "godkänd" ==> OK["Visas, märkt som AI"]
    G == "underkänd eller ingen modell" ==> FB["Appens egen förklaring"]
```

* **Vakten** (`src/ra/llm/guard.py`) godkänner bara ett svar där varje belopp och varje kontonummer finns i de fakta modellen fick. Lagnamn, kapitel och paragrafer som inte fanns i fakta stoppas, liksom för långa svar och svar på fel språk.
* **Underkänt svar:** appen visar sin egen förklaring och loggar felet. Den inbyggda återkopplingen visas alltid, och AI-texten står under den med etiketten "Förklaring skapad av AI. Facit och belopp kommer från appens bokföringsmotor."
* **Berättelser** till nya övningar kommer som JSON och prövas mot ett strikt schema som stoppar siffror, belopp, kontonummer och kända företagsnamn. Belopp och konton fyller receptet i efteråt.
* **Budget:** 30 anrop per session, ett tak per dag för hela appen och en cache för identiska frågor. Utan token fungerar appen fullt ut, och AI-knapparna döljs.

## Källkontroll

Varje lag, momssats, gränsvärde och BAS-konto kontrolleras mot den officiella källan i samma uppgift som inför det. Kontrollen loggas i [metoddokumentets avsnitt 5](docs/METHODOLOGY.md#5-source-checks-källkontroll) med datum, vad som kontrollerades, var och resultatet. Källorna är riksdagen.se, skatteverket.se, bfn.se och bas.se. Kontoplanens fil loggas med sin kontrollsumma (SHA 256). Det som inte kan kontrolleras får status utkast och väntar på ägarens granskning. Satser, parametrar och regelposter kontrolleras igen varje januari och juli.

## Kör lokalt

Kräver Python 3.12.

```
pip install .[dev]
streamlit run app.py
```

Kontrollerna som CI kör vid varje push:

```
pytest
ruff check .
python scripts/validate_content.py
python scripts/simulate_month.py --manad 2026-02
python scripts/simulate_month.py --manad 2026-12
python scripts/simulate_year_end.py
python scripts/simulate_own_books.py
```

Utan `DATABASE_URL` sparar appen i en lokal SQLite-fil. Utan `HF_TOKEN` körs appen utan AI. Med `REPORT_EMAIL` visas också "Rapportera fel via e-post", en e-postlänk med sidan och övningen ifylld för den som saknar GitHub-konto. Inställningarna finns i `.streamlit/secrets.toml.example`. Innehåll med status utkast visas bara med `RA_SHOW_DRAFTS=1`. `python scripts/simulate_month.py` bokför simulatorns hela månad genom tjänstelagret och kontrollerar resultatet (`--manad 2026-02` för februari). `python scripts/simulate_year_end.py` gör hela bokslutet för Nordvik 2026 på samma sätt och kontrollerar årsredovisningen och deklarationen. `python scripts/simulate_own_books.py` bokför simulatorns månader med ett fel kvar och gör bokslutet från den egna bokföringen.

Felstatistik för ägaren: `python scripts/error_stats.py` läser alla sparade försök i databasen i `DATABASE_URL` (annars den lokala SQLite-filen) och skriver en tabell med antal försök, andel rätt och de vanligaste felkoderna per övning, de svåraste först. Skriptet läser varken elev-id, sparkod eller datum, och en övning med färre än fem försök visas inte, så att ingen enskild elev kan pekas ut. `--kontext ovning` begränsar till ett sammanhang (ovning, kontroll, repetition, utmaning, prov eller simulator), `--min` ändrar gränsen och `--koder` antalet felkoder per övning.

**Teknik:** Python 3.12, Streamlit, SQLAlchemy 2 med PostgreSQL (Supabase) i produktion, Pydantic 2, PyYAML, huggingface_hub, pytest och ruff.

## Dokument

[docs/METHODOLOGY.md](docs/METHODOLOGY.md) är projektets enda referensdokument, på engelska:

1. **Appen i siffror:** lektioner, övningar, recept, regler, konton och tester.
2. **Produktspecifikation:** målgrupp, språk och redovisningsstandard, lärdesign, kursplan med de 19 kompetenserna, simulatorn, spelmoment, AI-lagret, navigering, krav och färdplan.
3. **Arkitektur:** lager, katalogstruktur, databas, identitet utan konto, bokföringsmotorn, lärmotorn, simulatorn, AI-lagret, tester, säkerhet och drift.
4. **Hur bokföringen kontrolleras:** recept, handräknade tester, innehållskontrollen och den handräknade februarimånaden.
5. **Källkontroll:** logg över varje kontrollerad källa med datum, vad, var och resultat.
6. **Begränsningar:** vad appen inte gör, förenklingar och risker.
7. **Hur appen byggdes och granskades:** veckoplanen, version 1.1, granskningarna, version 2.0 och den nya formen i version 2.1.

Dessutom [CHANGELOG.md](CHANGELOG.md) med ändringar per dag och version, och [DEVELOPMENT.md](DEVELOPMENT.md) med arbetsreglerna för koden och språket.

## Ansvar och rättigheter

Materialet är till för utbildning och är inte professionell rådgivning. Appen är en utbildnings- och övningsplattform: nivåer, rollmål och märken är appens egen bedömning och ingen examen, certifiering eller behörighet. Kontonummer och kontonamn kommer från BAS-kontoplanen 2026, och upphovsrätten till kontoplanen tillhör BAS. Kända luckor står i [metoddokumentets avsnitt 6](docs/METHODOLOGY.md#6-limitations). Har du hittat ett fel? [Rapportera det här](https://github.com/Maibra23/Redovisningsakademin/issues).

## Licens

MIT, se [LICENSE](LICENSE).
