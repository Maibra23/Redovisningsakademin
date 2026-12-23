"""English interface texts, keyed by the Swedish source text.

See ra/ui/i18n.py. Numbered placeholders ({0}, {1}, ...) must appear in the
English text too. Account names, document contents and Swedish accounting
terms stay in Swedish, with the English explanation beside them.
"""

EN: dict[str, str] = {
    # Top bar and footer
    "Språk": "Language",
    "Rapportera fel": "Report an error",
    # Shared components
    "Så använder du sidan": "How to use this page",
    "Avbryt": "Cancel",
    "{0} av {1}": "{0} of {1}",
    "Uppgift": "Task",
    "Återkoppling": "Feedback",
    "Steg": "Step",
    "Klara steg: {0}.": "Steps done: {0}.",
    # Prov and Placeringstest
    "Gå till uppgift": "Go to task",
    "Resultat per färdighet": "Result per skill",
    "Uppgifter": "Tasks",
    "Bästa resultat": "Best result",
    "Godkänt från": "Pass mark",
    "Antal försök": "Attempts",
    "Svaren finns bara i webbläsaren tills du lämnar in. Om du laddar om sidan börjar provet "
    "om med tomma svar.":
        "Your answers exist only in the browser until you hand in. If you reload the page, "
        "the exam starts again with empty answers.",
    "Inga tips och ingen återkoppling förrän du lämnar in.":
        "No tips and no feedback until you hand in.",
    "Avbryt provet?": "Cancel the exam?",
    "Dina svar sparas inte och provet räknas inte som ett försök.":
        "Your answers are not saved and the exam does not count as an attempt.",
    "Avbryt testet?": "Cancel the test?",
    "Dina svar sparas inte.": "Your answers are not saved.",
    "Efter inlämningen": "After you hand in",
    "Påverkar din nivå": "Affects your level",
    "Nej": "No",
    # Repetition planner
    "I dag": "Today",
    "I morgon": "Tomorrow",
    "De kommande sex dagarna": "The next six days",
    "Inget planerat": "Nothing planned",
    "{0} lyckad repetition": "{0} successful review",
    "{0} lyckade repetitioner": "{0} successful reviews",
    "I dag är det dags att repetera en färdighet.": "Today one skill is due for review.",
    "Föregående steg": "Previous step",
    "Ett svar som du inte har rättat sparas inte när du byter steg.":
        "An answer you have not checked is not kept when you change step.",
    "Klar": "Done",
    "Lektioner klara": "Lessons done",
    "Bokföringsekvationen": "The accounting equation (bokföringsekvationen)",
    "Tillgångarna är alltid lika stora som eget kapital och skulder tillsammans, "
    "efter varje verifikation.":
        "Assets (tillgångar) always equal equity and liabilities (eget kapital och skulder) "
        "together, after every verifikation.",
    # Navigation groups and pages
    "Lär": "Learn",
    "Praktik": "Practice",
    "Min utveckling": "My progress",
    "Översikt": "Overview",
    "Lektioner": "Lessons",
    "Övningar": "Exercises",
    "Repetition": "Review",
    "Prov": "Exams",
    "Bokföringssimulatorn": "Bookkeeping simulator",
    "Regelbibliotek": "Rule library",
    "Kontoplan": "Chart of accounts (kontoplan)",
    "Kompetensprofil": "Skills profile",
    "Prestationer": "Achievements",
    "Inställningar": "Settings",
    # Start view
    "Välkommen tillbaka": "Welcome back",
    "Här ser du ditt nästa steg, dina repetitioner och hur det går.":
        "Here you see your next step, your reviews and how you are doing.",
    "Fortsätt där du slutade": "Pick up where you left off",
    "Lektionerna förklarar varje moment med ett exempel. Den första lektionen heter ”{0}”.":
        "The lessons explain each topic with an example. The first lesson is called “{0}”.",
    "Börja med första lektionen": "Start the first lesson",
    "Andra vägar in": "Other ways in",
    "Moduler": "Modules",
    "Öva": "Practise",
    "{0}: {1} rätt och {2} fel": "{0}: {1} right and {2} wrong",
    "{0} aktiv dag av {1}. {2} rätt och {3} fel.":
        "{0} active day out of {1}. {2} right and {3} wrong.",
    "{0} aktiva dagar av {1}. {2} rätt och {3} fel.":
        "{0} active days out of {1}. {2} right and {3} wrong.",
    "Färre svar": "Fewer answers",
    "Fler svar": "More answers",
    "Fler fel än rätt": "More wrong than right",
    "Välkommen till Redovisningsakademin": "Welcome to Redovisningsakademin",
    "Öva svensk bokföring med BAS-kontoplanen och få veta exakt vad som blev fel "
    "och varför.":
        "Practise Swedish bookkeeping with the BAS chart of accounts (BAS-kontoplanen) "
        "and learn exactly what went wrong and why.",
    "Jag är ny": "I am new",
    "Börja med grunderna. Lektionerna förklarar varje moment med ett exempel.":
        "Start with the basics. The lessons explain each topic with an example.",
    "Till lektionerna": "Go to the lessons",
    "Skrivbordet": "The desk",
    "Till skrivbordet": "Go to the desk",
    "Bokför Nordviks dokument ett i taget och få en rättelselapp när något blir fel.":
        "Book Nordvik's documents one at a time and get a correction slip when something "
        "goes wrong.",
    "Bokför Nordviks dokument ett i taget och få en rättelselapp när något blir fel. Är du ny på "
    "bokföring är det lättare att börja med en lektion.":
        "Book Nordvik's documents one at a time and get a correction slip when something "
        "goes wrong. If you are new to bookkeeping, a lesson is an easier start.",
    "Jag har erfarenhet": "I have experience",
    "Gå direkt till övningarna och träna det du behöver.":
        "Go straight to the exercises and practise what you need.",
    "Till övningarna": "Go to the exercises",
    # About and privacy
    "Om appen": "About",
    "Om appen och integritet": "About and privacy",
    "Vad appen är": "What the app is",
    "Redovisningsakademin är en gratis övningsapp i extern redovisning. Du lär dig "
    "bokföra med BAS-kontoplanen och får återkoppling på varje svar.":
        "Redovisningsakademin is a free practice app for financial accounting (extern "
        "redovisning). You learn bookkeeping with the BAS chart of accounts and get "
        "feedback on every answer.",
    "Vad som sparas": "What is stored",
    "Appen sparar bara din progression: dina svar på övningar, dina verifikationer i "
    "simulatorn och dina provresultat. Du behöver inget konto och ingen inloggning. "
    "Appen sparar inga personuppgifter och använder ingen spårning.":
        "The app stores only your progress: your answers to exercises, your vouchers "
        "(verifikationer) in the simulator and your exam results. You need no account "
        "and no login. The app stores no personal data and uses no tracking.",
    "Din sparkod": "Your save code (sparkod)",
    "Din progression sparas under en slumpmässig sparkod som står i sidans adress. Spara "
    "adressen som bokmärke för att komma tillbaka. Samma länk fungerar på en annan enhet. "
    "Den som får länken kan öppna din progression, så dela den bara med den du vill. "
    "Databasen sparar ett hashvärde av koden och aldrig själva koden.":
        "Your progress is saved under a random save code that appears in the page "
        "address. Bookmark the address to come back. The same link works on another "
        "device. Anyone who gets the link can open your progress, so share it only with "
        "people you choose. The database stores a hash of the code and never the code "
        "itself.",
    "AI-handledaren": "The AI tutor",
    "Frågor som du ställer till AI-handledaren behandlas av Hugging Face. Frågan skickas "
    "med fakta om övningen men utan din sparkod. Skriv inga personuppgifter i dina frågor. "
    "Facit och belopp kommer alltid från appen själv, aldrig från AI.":
        "Questions you ask the AI tutor are processed by Hugging Face. The question is "
        "sent with facts about the exercise but without your save code. Do not write "
        "personal data in your questions. Answer keys and amounts always come from the "
        "app itself, never from the AI.",
    "Materialet är avsett för utbildning och är inte professionell rådgivning. "
    "Kontrollera alltid aktuella regler innan du tillämpar dem i ett företag.":
        "The material is for education and is not professional advice. Always check "
        "the current rules before you apply them in a business.",
    # Övningar page
    "Öva med nya siffror varje gång. Du får återkoppling på varje svar.":
        "Practise with new figures every time. You get feedback on every answer.",
    "Det finns inga publicerade övningar ännu.": "There are no published exercises yet.",
    "Det finns ingen övning på den här nivån ännu.":
        "There is no exercise at this level yet.",
    "Område": "Topic",
    "Nivå": "Level",
    "Grund": "Basic",
    "Medel": "Intermediate",
    "Avancerad": "Advanced",
    "Din nivå": "Your level",
    "Ej påbörjad": "Not started (ej påbörjad)",
    "Övar": "Practising (övar)",
    "Kompetent": "Competent (kompetent)",
    "Befäst": "Consolidated (befäst)",
    "{0} av {1} Kompetent eller Befäst":
        "{0} of {1} Kompetent or Befäst",
    "Rätt bland de senaste": "Correct among the latest",
    "{0} % av {1} försök": "{0} % of {1} attempts",
    "Inga försök ännu": "No attempts yet",
    "Nästa repetition": "Next review",
    "Inte planerad": "Not scheduled",
    "Bokför underlaget.": "Book the source document (underlag).",
    "Beräkna beloppet som saknas.": "Calculate the missing amount.",
    "Placera varje post i rätt grupp.": "Place each item in the right group.",
    "Välj det bästa svaret.": "Choose the best answer.",
    "Verifikationen nedan innehåller ett fel. Bokför en rättelseverifikation.":
        "The voucher (verifikation) below contains an error. Book a correcting voucher "
        "(rättelseverifikation).",
    "Jämför kontoutdraget med bankkontot i huvudboken. Markera raderna som skiljer sig och "
    "bokför det som behövs för att saldona ska stämma.":
        "Compare the bank statement (kontoutdrag) with the bank account in the general ledger "
        "(huvudbok). Mark the lines that differ and book what is needed for the balances to "
        "agree.",
    "Ditt svar i kronor": "Your answer in kronor",
    "Till exempel 1 250,50": "For example 1 250,50",
    "Välj grupp": "Choose a group",
    "Alternativ": "Options",
    "Bokförd verifikation": "Booked voucher (verifikation)",
    "Din rättelseverifikation": "Your correcting voucher (rättelseverifikation)",
    "Kontoutdrag": "Bank statement (kontoutdrag)",
    "Bankkontot i huvudboken": "The bank account in the general ledger (huvudbok)",
    "Dina verifikationer": "Your vouchers (verifikationer)",
    "Rätta svaret": "Check the answer",
    "Rätta igen (räknas inte)": "Check again (does not count)",
    "Markera en cell och tryck Enter för att skriva. Skriv kontonumret för att hitta kontot. "
    "Lägg till rader med plustecknet.":
        "Select a cell and press Enter to type. Type the account number to find the account. "
        "Add rows with the plus sign.",
    "Skriv raderna i": "Write the rows in",
    "Tabell": "Table",
    "Formulär, en rad i taget": "Form, one row at a time",
    "inget konto": "no account",
    "debet {0}": "debet {0}",
    "kredit {0}": "kredit {0}",
    "Rad {0}: {1}": "Row {0}: {1}",
    "Ta bort": "Remove",
    "Skriv kontonummer eller kontonamn": "Type an account number or name",
    "Lägg till rad": "Add row",
    "Skriv en rad i taget och tryck Lägg till rad. Raden du skriver på räknas med när du "
    "svarar, även om du inte har lagt till den.":
        "Write one row at a time and press Add row. The row you are writing counts when you "
        "answer, even if you have not added it.",
    "Ny uppgift": "New exercise",
    "Visa tips": "Show hint",
    "Ett belopp kunde inte läsas. Skriv beloppet med siffror, till exempel 1 250,50.":
        "An amount could not be read. Write the amount in figures, for example 1 250,50.",
    "En rad har ett belopp men inget konto. Välj ett konto för varje rad med belopp.":
        "A row has an amount but no account. Choose an account for every row with an amount.",
    "En rad har belopp i både debet och kredit. Skriv varje belopp på en egen rad.":
        "A row has amounts in both debet and kredit. Write each amount on its own row.",
    "Du har inte skrivit något svar ännu.": "You have not written an answer yet.",
    "Försök {0} på samma uppgift ger ingen XP och räknas inte för din nivå.":
        "Attempt {0} on the same exercise gives no XP and does not count towards your level.",
    "Du fick {0} XP. Totalt har du {1} XP.": "You earned {0} XP. Your total is {1} XP.",
    "Du fick {0} XP. Totalt har du {1} XP. Fler rätt på samma övning i dag ger mindre eller "
    "ingen XP.":
        "You earned {0} XP. Your total is {1} XP. More correct answers on the same exercise "
        "today give less or no XP.",
    # Verifikation component
    "Konto": "Account (konto)",
    "Kontonamn": "Account name (kontonamn)",
    "Konto och kontonamn": "Account and account name",
    "Debet": "Debet (debit)",
    "Kredit": "Kredit (credit)",
    "Summa": "Total (summa)",
    "Skriv kontonummer eller kontonamn för att söka.":
        "Type an account number or account name to search.",
    "Belopp i kronor, till exempel 1 250,50.": "Amount in kronor, for example 1 250,50.",
    "Skriv in verifikationens rader. Summorna visas här.":
        "Enter the rows of the voucher. The totals appear here.",
    "✓ Verifikationen balanserar. Summa debet {0}, summa kredit {1}.":
        "✓ The voucher balances. Total debet {0}, total kredit {1}.",
    "✗ Verifikationen balanserar inte. Summa debet {0}, summa kredit {1}, differens {2}.":
        "✗ The voucher does not balance. Total debet {0}, total kredit {1}, difference {2}.",
    # Document viewer and statement
    "Underlag": "Source document (underlag)",
    "Att beräkna": "To calculate",
    "Datum": "Date",
    "Text": "Text",
    "Belopp": "Amount",
    "Skiljer sig": "Differs",
    # Feedback panel
    "Vad som blev fel": "What went wrong",
    "Varför": "Why",
    "Rätt hantering": "Correct treatment",
    "Regel": "Rule",
    "Tips": "Tip",
    "Läs regeln hos källan": "Read the rule at the source",
    # Lessons
    "Varje lektion förklarar, visar ett exempel, låter dig öva och avslutas med en kontroll.":
        "Each lesson explains, shows a worked example, lets you practise and ends with a check.",
    "Det finns inga publicerade lektioner ännu.": "There are no published lessons yet.",
    "{0} av {1} lektioner klara": "{0} of {1} lessons done",
    "Inte klar": "Not done",
    "Öppna": "Open",
    "Till alla lektioner": "All lessons",
    "Du har klarat kontrollen i den här lektionen.": "You have passed the check in this lesson.",
    "1 Förklara": "1 Explain",
    "2 Visa": "2 Show",
    "3 Gör": "3 Do",
    "4 Kontroll": "4 Check",
    "Vad": "What (vad)",
    "Hur": "How (hur)",
    "När": "When (när)",
    "Regler": "Rules",
    "Förenklat exempel: {0}": "Simplified example: {0}",
    "Verifikation": "Voucher (verifikation)",
    "Effekt på rapporterna": "Effect on the reports",
    "Resultaträkning": "Income statement (resultaträkning)",
    "Tillgångar": "Assets (tillgångar)",
    "Eget kapital och skulder": "Equity and liabilities (eget kapital och skulder)",
    "Summa tillgångar": "Total assets",
    "Summa eget kapital och skulder": "Total equity and liabilities",
    "Förändring": "Change",
    "Ingen förändring": "No change",
    "Övning": "Exercise",
    "Övning {0}": "Exercise {0}",
    "Kontrollen har inga tips. Lektionen är klar när du har svarat rätt på varje fråga i "
    "kontrollen.":
        "The check has no tips. The lesson is done when you have answered every question in "
        "the check correctly.",
    "Fråga {0}": "Question {0}",
    "Rätt på kontrollen.": "Correct on the check.",
    "Materialet är till för utbildning och är inte juridisk eller skattemässig rådgivning.":
        "The material is for education and is not legal or tax advice.",
    # Rule library
    "Reglerna som lektionerna och övningarna hänvisar till, med källa och datum för den "
    "senaste kontrollen.":
        "The rules that the lessons and exercises refer to, with the source and the date of "
        "the latest check.",
    "Materialet är till för utbildning och är inte juridisk eller skattemässig rådgivning. "
    "Läs alltid den aktuella texten hos källan.":
        "The material is for education and is not legal or tax advice. Always read the "
        "current text at the source.",
    "Sök": "Search",
    "Till exempel verifikation eller moms": "For example verifikation or moms",
    "Normtyp": "Type of norm",
    "Lag": "Act (lag)",
    "Förordning": "Ordinance (förordning)",
    "Allmänt råd": "General guidance (allmänt råd)",
    "Vägledning": "Guide (vägledning)",
    "Myndighetsinformation": "Agency information (myndighetsinformation)",
    "{0} regler": "{0} rules",
    "Ingen regel matchar sökningen.": "No rule matches the search.",
    "Källa": "Source",
    "Lagrum": "Section (lagrum)",
    "Förklaring": "Explanation",
    "Exempel": "Example",
    "I praktiken": "In practice",
    # Chart of accounts
    "Kontona i BAS-kontoplanen som appen använder, ordnade efter kontoklass.":
        "The accounts in the BAS chart of accounts that the app uses, grouped by account "
        "class (kontoklass).",
    "Kontonummer och kontonamn kommer från {0}, utgiven av BAS. Upphovsrätten till "
    "kontoplanen tillhör BAS. Appen visar bara de konton som lektionerna och övningarna "
    "använder. Kontrollerad mot källan {1}.":
        "Account numbers and names come from {0}, published by BAS. The copyright to the chart "
        "of accounts belongs to BAS. The app shows only the accounts that the lessons and "
        "exercises use. Checked against the source on {1}.",
    "BAS-kontoplanen hos BAS": "The BAS chart of accounts at BAS",
    "Sök konto": "Search account",
    "Kontonummer eller kontonamn, till exempel 1930 eller moms":
        "Account number or account name, for example 1930 or moms",
    "Inget konto matchar sökningen.": "No account matches the search.",
    "Kontoklass {0}: {1}": "Account class (kontoklass) {0}: {1}",
    "Kostnader för varor och material": "Costs of goods and materials",
    "Övriga externa kostnader": "Other external costs",
    "Kostnader för personal och avskrivningar": "Personnel costs and depreciation",
    "Finansiella poster och skatt": "Financial items and tax",
    "Rörelsens inkomster": "Operating income",
    "Typ": "Type",
    "Ökar i": "Increases on",
    "Tillgång": "Asset (tillgång)",
    "Eget kapital": "Equity (eget kapital)",
    "Skuld": "Liability (skuld)",
    "Intäkt": "Revenue (intäkt)",
    "Kostnad": "Expense (kostnad)",
    "Typ och sidan där kontot ökar är appens egen indelning och ingår inte i BAS publikation.":
        "The type and the side on which the account increases are the app's own "
        "classification and are not part of the BAS publication.",
    # Review
    "Det du har övat kommer tillbaka efter en, tre och sju dagar, med nya siffror.":
        "What you have practised comes back after one, three and seven days, with new figures.",
    "Du har inget att repetera i dag. När du har övat på en färdighet kommer den tillbaka här "
    "efter en dag.":
        "You have nothing to review today. When you have practised a skill it comes back here "
        "after one day.",
    "I dag är det dags att repetera {0} färdigheter.": "Today {0} skills are due for review.",
    "Starta repetitionen": "Start the review",
    "En repetition tar högst {0} färdigheter åt gången. De övriga finns kvar nästa gång du "
    "öppnar sidan.":
        "A review takes at most {0} skills at a time. The others remain for the next time you "
        "open the page.",
    "Uppgift {0} av {1}": "Task {0} of {1}",
    "Nästa uppgift": "Next task",
    "Visa sammanfattningen": "Show the summary",
    "Sammanfattning": "Summary",
    "Du svarade rätt på {0} av {1} uppgifter.": "You answered {0} of {1} tasks correctly.",
    "✓ Rätt": "✓ Correct",
    "✗ Fel": "✗ Wrong",
    "{0} {1} {2}. Nästa repetition: {3}.": "{0} {1} {2}. Next review: {3}.",
    "Avsluta repetitionen": "End the review",
    # Bokföringssimulatorn (D5.3)
    "Alla dokument för {0} är bokförda. Fortsätt med rapporterna och månadens avslut.":
        "Every document for {0} is booked. Continue with the reports and the month end.",
    "Bokför": "Book (bokför)",
    "Bokför rättelsen": "Book the correction",
    "Bokfört som verifikation {0}.": "Booked as voucher (verifikation) {0}.",
    "Du är redovisningsansvarig på Nordvik Kontorsmiljö AB och bokför en hel månad.":
        "You are the accountant of Nordvik Kontorsmiljö AB and keep the books for a whole month.",
    "Företaget, personerna och alla nummer är påhittade.":
        "The company, the people and all numbers are invented.",
    "Nordvik bokför allt i en verifikationsserie, A.":
        "Nordvik books everything in one voucher series (verifikationsserie), A.",
    "Nästa dokument": "Next document",
    "Om företaget och redovisningsvalen": "About the company and its accounting choices",
    "Organisationsnummer {0}. Momsregistreringsnummer {1}. Du bokför {2}.":
        "Organisation number {0}. VAT number {1}. You keep the books for {2}.",
    "Rättar verifikation {0}.": "Corrects voucher {0}.",
    "Rättas av verifikation {0}.": "Corrected by voucher {0}.",
    "Rättelse": "Correction (rättelse)",
    "Rättelse av {0}": "Rättelse av {0}",
    "Rättelser ger ingen XP. Totalt har du {0} XP.":
        "Corrections give no XP. You have {0} XP in total.",
    "Serie": "Series",
    "Verifikation att rätta": "Voucher to correct",
    "Verifikation {0}": "Voucher (verifikation) {0}",
    "Verifikationen balanserar inte: summa debet {0} och summa kredit {1} skiljer sig med {2}. Ett "
    "bokföringsprogram tar inte emot en verifikation som inte balanserar, så ingenting har "
    "bokförts.":
        "The voucher does not balance: total debit (debet) {0} and total credit (kredit) {1} "
        "differ by {2}. Accounting software does not accept a voucher that does not balance, so "
        "nothing has been booked.",
    "Verifikationen har inga rader ännu.": "The voucher has no rows yet.",
    "Verifikationen saknar text. Skriv kort vad affärshändelsen gäller.":
        "The voucher has no text. Write briefly what the business event is.",
    "Datumet ligger utanför månaden du bokför.":
        "The date is outside the month you are keeping the books for.",
    "Dokumentet är redan bokfört. Rätta verifikationen i stället för att bokföra igen.":
        "The document is already booked. Correct the voucher instead of booking it again.",
    "Dokumentet finns inte i inkorgen ännu.": "The document is not in the inbox yet.",
    "Du har nått gränsen för antalet verifikationer. Återställ simulatorn för att börja om.":
        "You have reached the limit on the number of vouchers. Reset the simulator to start over.",
    "Ny": "New",
    "Bokförd": "Booked",
    "Rättad": "Corrected",
    "Dokument": "Document",
    "Motpart": "Counterparty",
    "Status": "Status",
    # Simulator reports (D5.4)
    "Balanser med minustecken är kreditsaldon.":
        "Balances with a minus sign are credit balances (kreditsaldon).",
    "Balansräkning": "Balance sheet (balansräkning)",
    "Balansräkningen balanserar inte.": "The balance sheet does not balance.",
    "Balansräkningen balanserar: tillgångarna är lika stora som eget kapital och skulder.":
        "The balance sheet balances: assets equal equity and liabilities.",
    "Huvudbok": "General ledger (huvudbok)",
    "Ingående balans": "Opening balance (ingående balans)",
    "Intäkter visas med plustecken och kostnader med minustecken.":
        "Revenue is shown with a plus sign and expenses with a minus sign.",
    "Moms att betala": "VAT to pay (moms att betala)",
    "Moms att få tillbaka": "VAT to get back (moms att få tillbaka)",
    "Momsrapport": "VAT report (momsrapport)",
    "Momsrapporten gäller månadens verifikationer utom momsomföringen.":
        "The VAT report covers the month's vouchers except the VAT transfer (momsomföring).",
    "Periodens resultat": "Result for the period",
    "Årets resultat är resultatet hittills i år, alla bokförda månader. Det står kvar på "
    "resultatkontona tills bokslutet är gjort.":
        "Årets resultat (profit for the year) is the result so far this year, every booked "
        "month. It stays on the result accounts until the bokslut (year end closing).",
    "Resultat efter finansiella poster":
        "Result after financial items (resultat efter finansiella poster)",
    "Råbalans": "Trial balance (råbalans)",
    "Rörelseresultat": "Operating result (rörelseresultat)",
    "Summa debet och summa kredit skiljer sig åt.": "Total debit and total credit differ.",
    "Summa debet är lika med summa kredit.": "Total debit equals total credit.",
    "Summa rörelser": "Total movements",
    "Utgående balans": "Closing balance (utgående balans)",
    "Verifikationslista": "Voucher list (verifikationslista)",
    "Visa": "Show",
    "Inkorg": "Inbox (inkorg)",
    "Rapporter": "Reports",
    "Ver": "Ver",
    "Post": "Item",
    "Fält": "Field (fält)",
    # Simulator missions and month end (D5.5)
    "1930 Företagskonto, utgående balans {0}.":
        "1930 Företagskonto (business account), closing balance {0}.",
    "Andelen dokument du bokförde rätt på första försöket, innan någon rättelse.":
        "The share of documents you booked correctly at the first attempt, before any correction.",
    "Bankavstämning": "Bank reconciliation (bankavstämning)",
    "Banken är avstämd: bankkontot och kontoutdraget har samma saldo, {0}.":
        "The bank is reconciled: the bank account and the bank statement have the same balance, "
        "{0}.",
    "Bokför avstämningen": "Book the reconciliation",
    "Bokför först alla dokument som rör företagskontot. Sedan kan du jämföra kontoutdraget med "
    "bankkontot.":
        "First book every document that concerns the business account. Then you can compare the "
        "bank statement with the bank account.",
    "Börja om": "Start over",
    "Börja om med nya siffror": "Start over with new figures",
    "Du får en ny månad för samma företag med nya belopp. Det du har bokfört hittills sparas men "
    "visas inte längre.":
        "You get a new month for the same company with new amounts. What you have booked so far "
        "is kept but no longer shown.",
    "Märke: Månaden avslutad. Du har bokfört, stämt av och avslutat hela månaden.":
        "Badge: Månaden avslutad (month closed). You have booked, reconciled and closed the "
        "whole month.",
    "Månaden är avslutad": "The month is closed",
    "Pågår": "In progress",
    "Skillnad mellan kontoutdraget och bankkontot: {0}. Markera raderna som skiljer sig och bokför "
    "det som saknas.":
        "Difference between the bank statement and the bank account: {0}. Mark the lines that "
        "differ and book what is missing.",
    "Stäm av banken": "Reconcile the bank",
    "Träffsäkerhet per färdighet": "Accuracy per skill",
    "Uppdrag": "Missions (uppdrag)",
    "Väntar": "Waiting",
    "{0} % ({1} av {2})": "{0} % ({1} of {2})",
    "{0} av {1} dokument rätt bokförda.": "{0} of {1} documents booked correctly.",
    "Öppna nästa dokument": "Open the next document",
    # Handledaren (D6.2)
    "Förklara med andra ord": "Explain in other words",
    "Förklaring skapad av AI. Facit och belopp kommer från appens bokföringsmotor.":
        "Explanation created by AI. The key and the amounts come from the app's own accounting "
        "engine.",
    "Handledaren skriver ett svar.": "The tutor is writing an answer.",
    "Fråga handledaren om den här uppgiften": "Ask the tutor about this exercise",
    "Fråga handledaren": "Ask the tutor",
    "Din fråga": "Your question",
    "Handledaren svarar bara på frågor om den här uppgiften. Fråga gärna om konteringen, beloppen "
    "eller regeln.":
        "The tutor only answers questions about this exercise. Ask about the kontering (account "
        "allocation), the amounts or the rule.",
    "Handledaren kunde inte ge ett säkert svar just nu. Återkopplingen ovan gäller som vanligt.":
        "The tutor could not give a reliable answer right now. The feedback above applies as "
        "usual.",
    "Du har använt alla AI-förklaringar för den här sessionen. Återkopplingen fungerar som "
    "vanligt.":
        "You have used all AI explanations for this session. The feedback works as usual.",
    "Dagens AI-förklaringar är slut för hela appen och kommer tillbaka i morgon. Återkopplingen "
    "fungerar som vanligt.":
        "Today's AI explanations for the whole app are used up and return tomorrow. The feedback "
        "works as usual.",
    # Nytt scenario (D6.3)
    "Nytt scenario": "New scenario",
    "Sammanhanget i underlaget är skrivet av AI. Belopp och konton kommer från appens "
    "bokföringsmotor.":
        "The story around the document is written by AI. Amounts and accounts come from the "
        "app's own accounting engine.",
    # Prov (D6.4)
    "Avbryt provet": "Cancel the exam",
    "Det finns inga publicerade prov ännu.": "There are no published exams yet.",
    "Godkänt": "Passed",
    "Godkänt från {0} %": "Pass mark {0} %",
    "Inte gjort ännu.": "Not taken yet.",
    "Inte godkänt ännu": "Not passed yet",
    "Lämna in provet": "Submit the exam",
    "Märke: {0}. Du har klarat slutprovet.":
        "Badge: {0} (final exam passed). You have passed the final exam.",
    "Proven visar vad du kan utan ledtrådar. Varje prov har nya siffror.":
        "The exams (prov) show what you can do without hints. Every exam has new figures.",
    "Provet är godkänt och räknas in i din nivå för varje färdighet.":
        "The exam is passed and counts toward your level for each skill.",
    "Resultat": "Result",
    "Resultatet är sparat. Ett prov räknas in i din nivå först när det är godkänt.":
        "The result is saved. An exam counts toward your level only once it is passed.",
    "Starta provet": "Start the exam",
    "Tillbaka till proven": "Back to the exams",
    "Under provet finns inga tips, ingen AI-hjälp och ingen återkoppling. Du ser resultatet när du "
    "lämnar in. Godkänt från {0} %.":
        "During the exam there are no hints, no AI help and no feedback. You see the result when "
        "you submit. Pass mark {0} %.",
    "Uppgift {0}": "Item {0}",
    "{0} av {1} rätt ({2} %)": "{0} of {1} right ({2} %)",
    "{0} uppgifter. Godkänt från {1} %.": "{0} items. Pass mark {1} %.",
    "✓ Godkänt": "✓ Passed",
    "✗ Inte godkänt": "✗ Not passed",
    # Översikt and Kompetensprofil (D6.5)
    "Aktivitet de senaste 30 dagarna": "Activity over the last 30 days",
    "Alla färdigheter för rollen är Kompetent eller Befäst.":
        "Every skill for the role is Kompetent (competent) or Befäst (consolidated).",
    "Dagens repetition": "Today's repetition",
    "Din profil fylls i när du svarar på övningar. Varje rättat svar räknas, och nivån för en "
    "färdighet ändras bara genom svar.":
        "Your profile fills in as you answer exercises. Every graded answer counts, and a "
        "skill's level changes only through answers.",
    "Din svagaste färdighet just nu är {0}. Öva på den med nya siffror.":
        "Your weakest skill right now is {0}. Practise it with new figures.",
    "Du har gått igenom lektionerna. Bokför en hel månad i simulatorn.":
        "You have worked through the lessons. Book a whole month in the simulator.",
    "Du har {0} färdigheter att repetera i dag. Börja med {1}.":
        "You have {0} skills to repeat today. Start with {1}.",
    "Färdighet": "Skill",
    "Färdigheter": "Skills",
    "Försök": "Attempts",
    "Godkända prov": "Passed exams",
    "Här ser du hur säker du är på varje färdighet och hur nära du är rollmålen.":
        "See how confident you are in each skill and how close you are to the role targets.",
    "Här ser du snart ditt nästa steg, dina repetitioner och hur det går. Allt fylls i när du "
    "svarar på dina första övningar.":
        "Soon you will see your next step, your repetitions and how you are doing here. It all "
        "fills in when you answer your first exercises.",
    "Inga färdigheter övade ännu.": "No skills practised yet.",
    "Inga godkända prov ännu. Proven finns under Prov.":
        "No passed exams yet. The exams are under Prov.",
    "Kvar till Kompetent: {0}": "Still to reach Kompetent: {0}",
    "Mot rollmålen": "Toward the role targets",
    "Mot {0}": "Toward {0}",
    "Nästa lektion är {0}.": "The next lesson is {0}.",
    "Nästa nivå, {0}, kräver också att alla färdigheter för {1} är Kompetent.":
        "The next level, {0}, also needs every skill for {1} at Kompetent.",
    "Nästa steg": "Next step",
    "Senast övad": "Last practised",
    "Svagaste färdigheterna": "Weakest skills",
    "Svit": "Streak (svit)",
    "Till lektionen": "Go to the lesson",
    "Till repetitionen": "Go to repetition",
    "Till simulatorn": "Go to the simulator",
    "XP": "XP",
    "{0} % rätt bland de senaste": "{0} % right among the latest",
    "{0} XP kvar till nivån {1}. Längsta svit: {2}.":
        "{0} XP left to the level {1}. Longest streak: {2}.",
    "{0} av {1} färdigheter": "{0} of {1} skills",
    "{0} dagar": "{0} days",
    "{0} färdigheter": "{0} skills",
    "Öva på {0}": "Practise {0}",
    "Du har en färdighet att repetera i dag: {0}.": "You have one skill to repeat today: {0}.",
    "{0} färdighet": "{0} skill",
    "{0} dag": "{0} day",
    # Prestationer, Inställningar and Dagens utmaning (D6.6)
    "Allt du har gjort raderas: svar, nivåer, XP, prov och simulatorn. Sparkoden slutar att "
    "fungera och du får en ny.":
        "Everything you have done is deleted: answers, levels, XP, exams and the simulator. The "
        "sparkod (progress code) stops working and you get a new one.",
    "Appen sparar inga personuppgifter. Det som sparas är dina svar och din progression, kopplade "
    "till sparkoden.":
        "The app stores no personal data. What is stored is your answers and your progress, "
        "linked to the sparkod.",
    "Avsluta utmaningen": "Finish the challenge",
    "Dagens utmaning": "Today's challenge",
    "Dagens utmaning kommer när övningarna är publicerade.":
        "Today's challenge appears once the exercises are published.",
    "Du får XP för rätta svar: full XP utan tips på första försöket, halv XP med tips. Ett fel "
    "svar och ett nytt försök på samma uppgift ger ingen XP.":
        "You earn XP for right answers: full XP without hints on the first attempt, half XP with "
        "hints. A wrong answer and a new attempt on the same item give no XP.",
    "Du har gjort dagens utmaning. Kom tillbaka i morgon för fem nya.":
        "You have done today's challenge. Come back tomorrow for five new ones.",
    "Fem uppgifter från olika färdigheter, samma för alla den {0}. {1} av {2} gjorda, {3} rätt.":
        "Five items from different skills, the same for everyone on {0}. {1} of {2} done, {3} "
        "right.",
    "Fortsätt utmaningen": "Continue the challenge",
    "Inte uppnått ännu": "Not earned yet",
    "Kopiera länken med knappen till höger i rutan.":
        "Copy the link with the button at the right of the box.",
    "Kräver Kompetent i": "Needs Kompetent in",
    "Länken nedan ger tillgång till din progression. Spara den som bokmärke, eller öppna den på en "
    "annan enhet för att fortsätta där. Den som får länken kan se och ändra din progression, så "
    "dela den inte.":
        "The link below gives access to your progress. Save it as a bookmark, or open it on "
        "another device to continue there. Anyone who gets the link can see and change your "
        "progress, so do not share it.",
    "Märken": "Badges (märken)",
    "Märken och nivåer visar vad du har visat att du kan.":
        "Badges and levels show what you have shown you can do.",
    "Radera min progression": "Delete my progress",
    "Simulatorn börjar om med samma företag och nya belopp. Din övriga progression påverkas inte.":
        "The simulator starts over with the same company and new amounts. Your other progress is "
        "not affected.",
    "Språk, din sparkod och att börja om.": "Language, your sparkod and starting over.",
    "Starta dagens utmaning": "Start today's challenge",
    "Uppnått": "Earned",
    "XP från": "XP from",
    "{0} av {1} märken": "{0} of {1} badges",
    "Återställ simulatorn": "Reset the simulator",
    "Simulatorn har börjat om med nya belopp.": "The simulator has started over with new amounts.",
    "Din progression är raderad. Du har fått en ny sparkod.":
        "Your progress is deleted. You have a new sparkod.",
    # Bookmark notice
    "Spara din progression": "Save your progress",
    "Det du gör sparas i adressen till den här sidan. Spara sidan som bokmärke nu, annars hittar "
    "du inte tillbaka till din progression. Länken finns också under Inställningar.":
        "What you do is saved in the address of this page. Bookmark the page now, or you will "
        "not find your way back to your progress. The link is also under Settings.",
    "Jag har sparat länken": "I have saved the link",
    # Lesson marks and next steps
    "{0} (✓ rätt)": "{0} (✓ right)",
    "Lektionen är klar": "The lesson is done",
    "Det här var den sista lektionen. Öva vidare med nya siffror.":
        "This was the last lesson. Keep practising with new numbers.",
    "Nästa lektion": "Next lesson",
    "Öva på färdigheten": "Practise the skill",
    # Ordlista
    "Ordlista": "Glossary (ordlista)",
    "Begreppen som lektionerna och övningarna använder, med en kort förklaring och den engelska "
    "termen.":
        "The terms the lessons and exercises use, with a short explanation and the English term.",
    "Till exempel moms eller periodisering": "For example moms or periodisering",
    "{0} begrepp": "{0} terms",
    "Inget begrepp matchar sökningen.": "No term matches the search.",
    # Konteringsguide
    "Konteringsguide": "Booking guide (konteringsguide)",
    "Vanliga affärshändelser och hur de bokförs, med ett exempel på varje verifikation.":
        "Common business transactions and how they are booked, with an example of each "
        "verifikation.",
    "Till exempel lön eller kundfaktura": "For example lön or kundfaktura",
    "Ingen affärshändelse matchar sökningen.": "No business transaction matches the search.",
    "Exempel daterat {0}. Beloppen räknas fram av appens bokföringsmotor.":
        "Example dated {0}. The amounts are calculated by the app's bookkeeping engine.",
    "Lektion: {0}": "Lesson: {0}",
    # T-konton
    "Som T-konton": "As T-konton (T-accounts)",
    "Varje konto som en T: debet till vänster och kredit till höger.":
        "Each account as a T: debet on the left and kredit on the right.",
    "Samma verifikation som T-konton:": "The same verifikation as T-konton (T-accounts):",
    # Row reasons
    "Varför varje rad": "Why each row",
    "debet": "debet (debit)",
    "kredit": "kredit (credit)",
    "Det viktigaste i lektionen": "Key points of the lesson",
    # Kedja
    "Bokför händelserna i ordning, med en verifikation för varje händelse.":
        "Book the events in order, with one verifikation for each event.",
    "Händelse {0}": "Event {0}",
    # Placeringstest
    "Placeringstest": "Placement test",
    "Tio uppgifter som visar var i kursen du kan börja.":
        "Ten items that show where in the course you can start.",
    "Placeringstestet finns inte ännu.": "The placement test is not available yet.",
    "Testet har tio uppgifter från hela kursen, från grunderna till rapporterna. Svara så gott "
    "du kan och hoppa över det du inte kan. Resultatet föreslår vilken lektion du ska börja "
    "med. Det ändrar inte din nivå för någon färdighet.":
        "The test has ten items from the whole course, from the basics to the reports. Answer "
        "as well as you can and skip what you do not know. The result suggests which lesson to "
        "start with. It does not change your level for any skill.",
    "Din startpunkt från förra testet: {0}.": "Your starting point from the last test: {0}.",
    "Starta testet": "Start the test",
    "Lämna in testet": "Hand in the test",
    "Avbryt testet": "Cancel the test",
    "{0} av {1} rätt": "{0} of {1} right",
    "Börja med": "Start with",
    "Du klarade alla uppgifter. Gå igenom den sista lektionen och pröva sedan "
    "Bokföringssimulatorn eller slutprovet.":
        "You got every item right. Go through the last lesson, then try the bookkeeping "
        "simulator or the final exam.",
    "Börja med lektionen {0}. De lektioner som kommer före den visade du att du redan kan.":
        "Start with the lesson {0}. You showed that you already know the lessons before it.",
    "Startpunkten är sparad och används för ditt nästa steg på Översikt. Testet räknas inte "
    "in i din nivå.":
        "The starting point is saved and used for your next step on the Overview. The test "
        "does not count toward your level.",
    "Öppna lektionen": "Open the lesson",
    "Dina svar": "Your answers",
    "Gör testet igen": "Take the test again",
    "Osäker på var du ska börja?": "Not sure where to start?",
    "Gör placeringstestet. Tio uppgifter visar vilken lektion du ska börja med.":
        "Take the placement test. Ten items show which lesson to start with.",
    "Till placeringstestet": "To the placement test",
    # Prov review
    "Tidigare försök": "Earlier attempts",
    "{0}: {1} av {2} rätt ({3} %). {4}.": "{0}: {1} of {2} right ({3} %). {4}.",
    "Inte godkänt": "Not passed",
    "Granska": "Review",
    "Svaren sparades inte.": "The answers were not saved.",
    "Ditt svar": "Your answer",
    "Inget svar.": "No answer.",
    "Försöket gjordes {0}.": "The attempt was made on {0}.",
    # Rapportera fel by e-mail
    "Rapportera fel via e-post": "Report an error by e-mail",
    "Rapportera fel i övningen": "Report an error in this exercise",
    "Har du hittat ett fel? Skriv ett ärende på GitHub. Har du inget konto där kan du skicka "
    "ett e-postmeddelande i stället. Meddelandet innehåller sidan men inte din sparkod.":
        "Found an error? Open an issue on GitHub. If you have no account there, you can send "
        "an e-mail instead. The message names the page but not your sparkod.",
    # Simulator months
    "Månad": "Month",
    "{0} börjar där förra månaden slutade. De ingående balanserna är appens facit för förra "
    "månaden i den här omgången, inte dina egna verifikationer.":
        "{0} starts where the month before ended. The ingående balanser (opening balances) are "
        "the app's solution for the month before in this run, not your own verifikationer.",
    "Din startpunkt": "Your starting point",
    "Placeringstestet föreslår att du börjar med lektionen {0}.":
        "The placement test suggests that you start with the lesson {0}.",
    # Simulator redesign (U4.1 to U4.7)
    "Alla dokument som rör företagskontot är bokförda. Jämför kontoutdraget med bankkontot och "
    "bokför det som saknas.":
        "Every document that moves the företagskonto (business account) is booked. Compare the "
        "kontoutdrag (bank statement) with the bank account and book what is missing.",
    "Alla uppdrag är klara. Månadens resultat står nedanför, och rapporterna visar hela "
    "bokföringen.":
        "Every uppdrag (mission) is done. The month's result is below, and the reports show all "
        "the bookkeeping.",
    "Alla verifikationer i nummerordning, med sina rader. En rättelse visar vilken verifikation "
    "den rättar.":
        "Every verifikation in number order, with its rows. A rättelse (correction) shows which "
        "verifikation it corrects.",
    "Bankkontot 1930 i huvudboken":
        "Bank account 1930 in the huvudbok",
    "Bokför en rättelse":
        "Book a rättelse",
    "Börja om med nya siffror?":
        "Start again with new figures?",
    "Delsumma":
        "Subtotal",
    "Dokument kvar":
        "Documents left",
    "Dokument rätt bokförda":
        "Documents booked right",
    "Dokumentet är daterat {0}. Öppna det och bokför det.":
        "The document is dated {0}. Open it and book it.",
    "Du kan vända den felaktiga verifikationen och bokföra rätt, eller bokföra bara skillnaden. "
    "Båda sätten godtas.":
        "You can reverse the wrong verifikation and book it right, or book only the difference. "
        "Both ways are accepted.",
    "En bokförd verifikation får inte ändras. En rättelse är en ny verifikation som hänvisar till"
    " den gamla. Dokumentet bedöms på vad verifikationerna gör tillsammans.":
        "A booked verifikation must not be changed. A rättelse (correction) is a new verifikation"
        " that refers to the old one. The document is graded on what the verifikationer do "
        "together.",
    "Ett konto i taget: ingående balans, varje bokning på kontot och utgående balans.":
        "One account at a time: ingående balans (opening balance), every entry on the account and"
        " utgående balans (closing balance).",
    "Finansiella poster":
        "Financial items",
    "Från intäkter till periodens resultat":
        "From revenue to the result for the period",
    "Företag":
        "Company",
    "Inga dokument med den statusen ännu.":
        "No documents with that status yet.",
    "Ingående moms":
        "Ingående moms (input VAT)",
    "Ingående saldo {0}. Utgående saldo {1}. Markera raderna som saknas i bokföringen.":
        "Opening balance {0}. Closing balance {1}. Mark the lines that are missing in the books.",
    "Inkorg ({0} nya)":
        "Inbox ({0} new)",
    "Inte rätt ännu":
        "Not right yet",
    "Kontoutdraget, utgående saldo":
        "Bank statement, closing balance",
    "Minskar resultatet":
        "Lowers the result",
    "Moms att dra av":
        "Moms to deduct",
    "Moms på försäljning och EU-inköp":
        "Moms on sales and EU purchases",
    "Momsen som månadens verifikationer ger, i momsdeklarationens fält.":
        "The moms (VAT) from the month's verifikationer, in the fields of the momsdeklaration "
        "(VAT return).",
    "Månadens resultat":
        "The month's result",
    "Period":
        "Period",
    "Periodens intäkter minus kostnader, steg för steg ned till periodens resultat.":
        "The period's revenue minus costs, step by step down to the result for the period.",
    "Rätt bokfört":
        "Booked right",
    "Rättelser":
        "Rättelser (corrections)",
    "Rörelsens intäkter och kostnader":
        "Operating revenue and costs",
    "Samlad effekt på kontona":
        "Combined effect on the accounts",
    "Simulatorn börjar om med nya belopp. Det du har bokfört sparas men visas inte längre.":
        "The simulator starts again with new amounts. What you have booked is kept but no longer "
        "shown.",
    "Simulatorns datum":
        "Simulator date",
    "Skatt":
        "Tax",
    "Skillnad":
        "Difference",
    "Skriv en text. En verifikation utan text tas inte emot.":
        "Write a text. A verifikation without a text is not accepted.",
    "Stäng rättelsen":
        "Close the rättelse",
    "Uppdrag klara":
        "Missions done",
    "Ursprunglig verifikation":
        "Original verifikation",
    "Utgående moms":
        "Utgående moms (output VAT)",
    "Utgående moms minus ingående moms":
        "Output VAT minus input VAT",
    "Vad företaget äger och hur det är finansierat, med eget kapital och skulder, när perioden "
    "slutar.":
        "What the company owns and how it is financed, with equity and liabilities, when the "
        "period ends.",
    "Varje kontos utgående balans i debet eller kredit. Summa debet och summa kredit ska vara "
    "lika stora.":
        "Every account's closing balance in debet or kredit. Total debet and total kredit must be"
        " equal.",
    "Verifikationen för dokumentet är inte rätt. Rätta den med en ny verifikation.":
        "The verifikation for the document is not right. Correct it with a new verifikation.",
    "Verifikationer":
        "Verifikationer",
    "Verifikationerna för dokumentet":
        "The document's verifikationer",
    "Verifikationerna tar ut varandra helt, så de påverkar inget konto.":
        "The verifikationer cancel each other out completely, so they change no account.",
    "Visa dokument":
        "Show documents",
    "Visa rapporterna":
        "Show the reports",
    "Välj en rad för att öppna dokumentet.":
        "Choose a row to open the document.",
    "{0} av {1} dokument":
        "{0} of {1} documents",
    "{0} till {1}":
        "{0} to {1}",
    "Ökar resultatet":
        "Lifts the result",
    "Öppna dokumentet":
        "Open the document",
    "Öppna och rätta":
        "Open and correct",
    "Klart":
        "Done",
    "Alla ({0})":
        "All ({0})",
    "Nya ({0})":
        "New ({0})",
    "Bokförda ({0})":
        "Booked ({0})",
    "Rättade ({0})":
        "Corrected ({0})",
    "I Inkorgen ligger dokumenten som väntar på dig. Välj en lapp för att lägga dokumentet på "
    "skrivbordet. Alla dokument i månaden finns i tabellen längst ned.":
        "The inbox holds the documents that wait for you. Choose a slip to lay its document on "
        "the desk. Every document of the month is in the table at the bottom.",
    "Uppdrag visar månadens steg i ordning. Knappen överst leder alltid till nästa steg.":
        "Missions shows the steps of the month in order. The button at the top always leads to "
        "the next one.",
    "Bokför dokumentet i konteringsstämpeln bredvid. En verifikation som inte balanserar tas "
    "inte emot, precis som i ett bokföringsprogram.":
        "Book the document in the posting stamp (konteringsstämpel) beside it. A verifikation "
        "that does not balance is not accepted, just as in accounting software.",
    "En bokförd verifikation kan inte ändras. Du rättar den med en ny verifikation, en rättelse, "
    "som hänvisar till den gamla.":
        "A booked verifikation cannot be changed. You correct it with a new verifikation, a "
        "rättelse, that refers to the old one.",
    "Rapporterna räknas fram ur dina egna verifikationer och ändras så fort du bokför.":
        "The reports are computed from your own verifikationer and change as soon as you book.",
    # Progress and reference pages (U5.1 to U5.4)
    "1 lyckad repetition":
        "1 successful repetition",
    "Affärshändelse":
        "Affärshändelse (business transaction)",
    "Allt du har gjort raderas och går inte att få tillbaka. Sparkoden slutar att fungera.":
        "Everything you have done is deleted and cannot be restored. The sparkod stops working.",
    "Bokstäver":
        "Letters",
    "Gå till":
        "Go to",
    "Högsta nivån":
        "The highest level",
    "Kontoklass":
        "Kontoklass (account class)",
    "Kvar till nästa nivå":
        "Left to the next level",
    "Mot nivån {0}":
        "Toward the level {0}",
    "Märkena räknas fram ur dina svar varje gång sidan laddas, så de har inget datum.":
        "The badges are worked out from your answers each time the page loads, so they have no "
        "date.",
    "Nivåer":
        "Levels",
    "Profilen fylls i när du svarar":
        "The profile fills in as you answer",
    "Radera din progression?":
        "Delete your progress?",
    "Regel och lektion":
        "Rule and lesson",
    "Senast kontrollerad":
        "Last checked",
    "Spara och fortsätt":
        "Save and continue",
    "Uppnådd":
        "Reached",
    "Välj en eller flera kontoklasser. Utan val visas alla.":
        "Choose one or more account classes. With none chosen, all are shown.",
    "{0} XP":
        "{0} XP",
    "{0} affärshändelser":
        "{0} transactions",
    "{0} av {1} XP":
        "{0} of {1} XP",
    "{0} av {1} rätt ({2} %), godkänt {3}.":
        "{0} of {1} right ({2} %), passed {3}.",
    "{0} konton":
        "{0} accounts",
    "{0} st":
        "{0}",
    "Återställ simulatorn?":
        "Reset the simulator?",
    "Nivån för en färdighet ändras bara genom rättade svar. Att läsa en lektion räknas inte.":
        "A skill's level changes only through graded answers. Reading a lesson does not count.",
    "Kompetent kräver minst 5 försök och minst 80 % rätt utan tips bland de 8 senaste, varav en "
    "kontering.":
        "Kompetent needs at least 5 attempts and at least 80 % right without tips among the "
        "latest 8, one of them a kontering.",
    "Befäst kräver två lyckade repetitioner på senare dagar. Repetitionen kommer tillbaka efter "
    "en, tre och sju dagar.":
        "Befäst needs two successful repetitions on later days. Repetitions come back after one, "
        "three and seven days.",
    "Rollmålen visar hur många av rollens färdigheter som är Kompetent eller Befäst.":
        "The role targets show how many of the role's skills are Kompetent or Befäst.",
    # Charts, account uses and the comparison with facit
    "Antal månader":
        "Number of months",
    "Används för":
        "Used for",
    "Avrundat nedåt till hela ören. Resten tas med i den sista månaden.":
        "Rounded down to whole öre. The remainder is taken in the last month.",
    "Bankavstämningen är inte bokförd ännu och ingår inte.":
        "The bank reconciliation is not booked yet and is not included.",
    "Bokför ett dokument först. Jämförelsen gäller bara det du har bokfört.":
        "Book a document first. The comparison covers only what you have booked.",
    "Din bokföring":
        "Your books",
    "Dina rapporter jämförda med vad rätt bokföring av samma {0} dokument ger. En skillnad visar "
    "var ett fel i bokföringen syns.":
        "Your reports compared with what booking the same {0} documents correctly gives. A "
        "difference shows where a mistake in the books appears.",
    "Du valde {0}. Här passar {1}.":
        "You chose {0}. The account that fits here is {1}.",
    "Ett konto som godtas i stället för facits konto syns också här, fast bokningen är rätt.":
        "An account accepted in place of the key's account also shows here, although the booking "
        "is right.",
    "Facit":
        "Key",
    "Från ingående till utgående balans":
        "From opening to closing balance",
    "Ingående":
        "Opening",
    "Konton som skiljer sig":
        "Accounts that differ",
    "Kontots utgående balans enligt facit och enligt din bokföring. Ett fel konto inom samma post"
    " syns bara här, inte i rapporterna.":
        "The account's closing balance in the key and in your books. A wrong account within the "
        "same report line shows only here, not in the reports.",
    "Lika många som veckan innan":
        "As many as the week before",
    "Momssats":
        "VAT rate",
    "Mot facit":
        "Against the key",
    "Nu":
        "Now",
    "Periodens resultat: facit {0}, din bokföring {1}.":
        "Result for the period: key {0}, your books {1}.",
    "Poster som skiljer sig":
        "Report lines that differ",
    "Rapporterna stämmer med facit trots att kontona skiljer sig: felen ligger inom samma post.":
        "The reports agree with the key although the accounts differ: the mistakes are within the"
        " same report line.",
    "Rätt svar, 7 dagar":
        "Right answers, 7 days",
    "Sats":
        "Rate",
    "Så räknas beloppet":
        "How the amount is calculated",
    "Typ, sidan där kontot ökar och vad kontot används för är appens egen beskrivning och ingår "
    "inte i BAS publikation.":
        "Type, the side where the account increases and what the account is used for are the "
        "app's own description and not part of the BAS publication.",
    "Varje post när månaden började och nu. Den ljusa stapeln är ingående balans och den mörka "
    "balansen nu.":
        "Each line when the month began and now. The light bar is the opening balance and the "
        "dark bar the balance now.",
    "{0} månader":
        "{0} months",
    "▲ {0} fler än veckan innan":
        "▲ {0} more than the week before",
    "▼ {0} färre än veckan innan":
        "▼ {0} fewer than the week before",
    "✓ Dina rapporter och alla konton stämmer med facit.":
        "✓ Your reports and every account agree with the key.",
    # Level names and the notice that levels are not a qualification
    "Nivåer, rollmål och Kompetent är appens egen bedömning av vad du har övat. De är ingen "
    "examen, certifiering eller behörighet.":
        "Levels, role targets and Kompetent are the app's own assessment of what you have "
        "practised. They are not a qualification, a certification or an authorisation.",
    "Appen är en utbildnings- och övningsplattform. Nivåer, rollmål och märken är appens egen "
    "bedömning och ingen examen, certifiering eller behörighet.":
        "The app is an education and practice platform. Levels, role targets and badges are the "
        "app's own assessment and not a qualification, a certification or an authorisation.",
    "Praktikant":
        "Praktikant (trainee)",
    "Bokföringsbiträde":
        "Bokföringsbiträde (bookkeeping clerk)",
    "Ekonomiassistent":
        "Ekonomiassistent (finance assistant)",
    "Redovisningsassistent":
        "Redovisningsassistent (accounting assistant)",
    "Avancerad nivå":
        "Advanced level",
    # Account kind for periodiseringsfonder
    "Obeskattad reserv":
        "Untaxed reserve (obeskattad reserv)",
    # Calculation chain: count and rounding steps
    "Antal":
        "Number",
    "Avrundning":
        "Rounding",
    "Nedåt till hela tiotal kronor":
        "Down to whole tens of kronor",
    # Level name gated by the role target for bokslut, årsredovisning and skatt
    "Redovisningsekonom":
        "Redovisningsekonom (accountant)",
    # Bokslut workspace: årsredovisning and INK2
    "Aktiekapital":
        "Share capital (aktiekapital)",
    "Avstämning":
        "Reconciliation",
    "Balanseras i ny räkning":
        "Carried forward",
    "Balanseras i ny räkning, i hela kronor":
        "Carried forward, in whole kronor",
    "Balanserat resultat":
        "Retained earnings (balanserat resultat)",
    "Balanskontonas utgående balanser blir ingående balanser för 2027. Resultatkontona börjar om "
    "från noll. Årets resultat står på 2099 tills årsstämman har beslutat om det.":
        "The closing balances of the balance sheet accounts become the opening balances for 2027."
        " The result accounts start again from zero. The year's result stays on 2099 until the "
        "annual general meeting has decided on it.",
    "Belopp i hela kronor":
        "Amounts in whole kronor",
    "Bokför det som behövs för att verifikationerna tillsammans ska bli rätt. Den första "
    "verifikationen står kvar.":
        "Book what is needed for the verifikationer together to be right. The first verifikation "
        "stays.",
    "Bokför posterna före den här först. Beloppen räknas fram ur din bokföring.":
        "Book the entries before this one first. The amounts are worked out from your books.",
    "Bokför rättelse":
        "Book the correction",
    "Bokslut och årsredovisning":
        "Year-end closing and annual report",
    "Bokslutspost":
        "Year-end entry",
    "Bokslutsposter":
        "Year-end entries",
    "Börja om bokslutet":
        "Start the year-end closing again",
    "Börja om bokslutet?":
        "Start the year-end closing again?",
    "Din verifikation":
        "Your verifikation",
    "Ditt belopp":
        "Your amount",
    "Enligt bokföringen":
        "According to the books",
    "Enligt underlaget":
        "According to the document",
    "Flerårsöversikt":
        "Multi-year overview (flerårsöversikt)",
    "Fyll i det som årsredovisningen behöver utöver bokföringen.":
        "Fill in what the annual report needs beyond the books.",
    "Fyll i själv":
        "Fill in yourself",
    "Fältnummer och fälttexter från Skatteverkets {0}. Beloppen i hela kronor.":
        "Field numbers and field texts from Skatteverket's {0}. Amounts in whole kronor.",
    "Förslag till resultatdisposition":
        "Proposed appropriation of profits",
    "Förvaltningsberättelse":
        "Directors' report (förvaltningsberättelse)",
    "Förändringar i eget kapital":
        "Changes in equity",
    "Gör bokslutet för Nordvik Kontorsmiljö AB 2026, från råbalansen till årsredovisningen och "
    "deklarationen.":
        "Do the year-end closing for Nordvik Kontorsmiljö AB 2026, from the trial balance to the "
        "annual report and the tax return.",
    "INK2R Räkenskapsschema":
        "INK2R Accounts schedule",
    "INK2S Skattemässiga justeringar":
        "INK2S Tax adjustments",
    "Ifyllt från din bokföring":
        "Filled in from your books",
    "Inga valda ännu":
        "None chosen yet",
    "Inte ifyllt":
        "Not filled in",
    "Kontroller":
        "Checks",
    "Kontrollera deklarationen":
        "Check the tax return",
    "Kronor":
        "Kronor",
    "Medelantalet anställda":
        "Average number of employees",
    "Nettoomsättning":
        "Net sales (nettoomsättning)",
    "Not 1 Redovisningsprinciper":
        "Note 1 Accounting principles",
    "Not 2 Medelantalet anställda":
        "Note 2 Average number of employees",
    "Not 3 Inventarier, verktyg och installationer":
        "Note 3 Equipment (inventarier)",
    "Noter":
        "Notes",
    "Nästa år":
        "Next year",
    "Nästa års ingående balanser visas när årets resultat är bokfört.":
        "Next year's opening balances are shown when the year's result is booked.",
    "Org.nr":
        "Org. no.",
    "Resultat före skatt":
        "Result before tax",
    "Räkenskapsåret":
        "Financial year",
    "Råbalans som den är bokförd nu":
        "Trial balance as booked now",
    "Skatt och INK2":
        "Tax and INK2",
    "Soliditet":
        "Equity ratio (soliditet)",
    "Spara uppgifterna":
        "Save the information",
    "Styrelsen föreslår en utdelning på {0} kronor.":
        "The board proposes a dividend of {0} kronor.",
    "Stäm av balanskontona mot underlagen utanför bokföringen. En skillnad visar en bokslutspost "
    "som saknas.":
        "Reconcile the balance sheet accounts against the documents outside the books. A "
        "difference shows a year-end entry that is missing.",
    "Stämmer":
        "Agrees",
    "Stämmer inte":
        "Does not agree",
    "Summa fritt eget kapital":
        "Total free equity",
    "Sundsvall":
        "Sundsvall",
    "Underskrifter":
        "Signatures",
    "Utdelning till aktieägarna":
        "Dividend to the shareholders",
    "Verifikationen balanserar inte: summa debet {0} och summa kredit {1} skiljer sig med {2}. "
    "Ingenting har bokförts.":
        "The verifikation does not balance: total debet {0} and total kredit {1} differ by {2}. "
        "Nothing has been booked.",
    "Vilka ska skriva under årsredovisningen?":
        "Who must sign the annual report?",
    "Välj bokslutspost":
        "Choose a year-end entry",
    "Väsentliga händelser under räkenskapsåret":
        "Events of material importance during the financial year",
    "{0} av {1} rätt bokförda":
        "{0} of {1} booked correctly",
    "{0} av {1} stämmer":
        "{0} of {1} agree",
    "Årets resultat":
        "The year's result (årets resultat)",
    "Årsredovisning":
        "Annual report",
    "Årsredovisning för":
        "Annual report for",
    "Överskottet i 4.15 flyttas till punkt 1.1 på huvudblanketten.":
        "The surplus in 4.15 moves to item 1.1 of the main form.",
    "Låst":
        "Locked",
    "Att bokföra":
        "To book",
    "Rätt":
        "Right",
    "Behöver rättas":
        "Needs a correction",
    "Alla bokslutsposter är bokförda.":
        "Every year-end entry is booked.",
    "Balansräkningen balanserar: summa tillgångar är lika med summa eget kapital och skulder.":
        "The balance sheet balances: total assets equal total equity and liabilities.",
    "Resultatkontona är avslutade mot 2099 Årets resultat.":
        "The result accounts are closed against 2099 Årets resultat.",
    "Årets resultat är samma belopp i resultaträkningen och balansräkningen.":
        "The year's result is the same amount in the income statement and the balance sheet.",
    "Jämförelsetalen är förra årets fastställda belopp och balanserar.":
        "The comparative figures are last year's adopted amounts and they balance.",
    "Noten om inventarier stämmer med balansräkningen.":
        "The note on equipment agrees with the balance sheet.",
    "Medelantalet anställda är rätt angivet i noterna.":
        "The average number of employees is given correctly in the notes.",
    "Alla styrelseledamöter och den verkställande direktören skriver under.":
        "Every board member and the managing director sign.",
    "Resultatdispositionen fördelar summan av fritt eget kapital.":
        "The appropriation of profits distributes the total of free equity.",
    "De skattemässiga justeringarna i INK2S stämmer med bokföringen.":
        "The tax adjustments in INK2S agree with the books.",
    # Simulator: kundreskontra and leverantörsreskontra
    "Reskontra":
        "Sales and purchase ledgers (reskontra)",
    "Kundreskontra":
        "Sales ledger (kundreskontra)",
    "Leverantörsreskontra":
        "Purchase ledger (leverantörsreskontra)",
    "Fakturorna enligt underlagen du har bokfört, med det som är betalt eller krediterat och det "
    "som återstår den {0}.":
        "The invoices according to the documents you have booked, with what is paid or credited "
        "and what remains on {0}.",
    "Faktura":
        "Invoice",
    "Förfallodag":
        "Due date",
    "Reglerat":
        "Settled",
    "Kvar":
        "Remaining",
    "Summa i reskontran":
        "Total in the ledger",
    "{0}, {1} dagar":
        "{0}, {1} days",
    "Reskontran stämmer med {0} {1}: {2}.":
        "The ledger agrees with {0} {1}: {2}.",
    "Reskontran och {0} {1} skiljer sig med {2}. Huvudboken visar {3}. Leta efter en bokning som "
    "inte följer underlaget.":
        "The ledger and {0} {1} differ by {2}. The general ledger shows {3}. Look for a booking "
        "that does not follow the document.",
    "Betald":
        "Paid",
    "Delvis betald eller krediterad":
        "Partly paid or credited",
    "Förfallen":
        "Overdue",
    "Inte förfallen":
        "Not yet due",
    # Bokslut from the learner's own books (version 2.0, phase 2)
    "Startpunkt: din egen bokföring från simulatorn":
        "Starting point: your own books from the simulator",
    "Startpunkt: scenariots råbalans":
        "Starting point: the scenario's trial balance",
    "Råbalans 31 december":
        "Trial balance 31 December",
    "Debet är positivt och kredit negativt.":
        "Debet is positive and kredit negative.",
    "Börja från scenariots råbalans":
        "Start from the scenario's trial balance",
    "Börja från scenariots råbalans?":
        "Start from the scenario's trial balance?",
    "Dina verifikationer i bokslutet lämnas och du börjar om från scenariots råbalans.":
        "Your verifikationer in the year-end closing are left behind and you start again from the"
        " scenario's trial balance.",
    "Börja från min egen bokföring":
        "Start from my own books",
    "Börja från din egen bokföring?":
        "Start from your own books?",
    "Dina verifikationer i bokslutet lämnas och du börjar om från din egen bokföring i "
    "simulatorn. Senare ändringar i simulatorn påverkar inte bokslutet.":
        "Your verifikationer in the year-end closing are left behind and you start again from "
        "your own books in the simulator. Later changes in the simulator do not affect the "
        "year-end closing.",
    "Bokför alla dokument och bankavstämningen i simulatorns månader först. Då kan bokslutet "
    "börja från din egen bokföring.":
        "Book every document and the bank reconciliation in the simulator's months first. Then "
        "the year-end closing can start from your own books.",
    "Dina verifikationer och uppgifter i bokslutet lämnas och du börjar om från samma startpunkt.":
        "Your verifikationer and entries in the year-end closing are left behind and you start "
        "again from the same starting point.",
    # Calculation step in days (version 2.0, phase 2)
    "Antal dagar":
        "Number of days",
    "{0} av 365 dagar":
        "{0} of 365 days",
    # Bokslut from the learner's own books with December (version 2.0, phase 2)
    "Bokslutet kan börja från scenariots råbalans eller från din egen bokföring. Med din egen "
    "bokföring är januari, februari och december det du har bokfört i simulatorn, och mars till "
    "november är ett givet underlag. Ett fel som står kvar i simulatorn följer med in i "
    "bokslutet.":
        "The year-end closing can start from the scenario's trial balance or from your own books."
        " With your own books, January, February and December are what you booked in the "
        "simulator, and March to November is a given document. A mistake left in the simulator "
        "carries into the year-end closing.",
    "Egen bokföring i simulatorn":
        "Own books in the simulator",
    "Givet underlag mars–november":
        "Given March–November",
    # Key ratios and cash flow (version 2.0, phase 3)
    "Nyckeltal och kassaflöde":
        "Key ratios and cash flow",
    "Nyckeltalen och kassaflödesanalysen visas när årets resultat är bokfört.":
        "The key ratios and the cash flow statement are shown once the year's result is booked.",
    "Nyckeltal":
        "Key ratios",
    "Värde":
        "Value",
    "Så räknas det":
        "How it is calculated",
    "Definitionerna följer SCB:s Nyckeltalshandbok. Justerat eget kapital är eget kapital plus "
    "periodiseringsfonder efter uppskjuten skatt.":
        "The definitions follow Statistics Sweden's key ratio handbook (Nyckeltalshandboken). "
        "Adjusted equity is equity plus tax allocation reserves after deferred tax.",
    "Kassaflödesanalys":
        "Cash flow statement",
    "Kassaflödet stämmer inte med förändringen av likvida medel.":
        "The cash flow does not agree with the change in cash and bank.",
    "Indirekt metod enligt K3 kapitel 7. Ett mindre företag som följer K2 behöver ingen "
    "kassaflödesanalys, men den visar var pengarna kom ifrån och tog vägen.":
        "Indirect method under K3 chapter 7. A smaller company that follows K2 needs no cash flow"
        " statement, but it shows where the money came from and went.",
    "Kassalikviditet":
        "Quick ratio (kassalikviditet)",
    "Omsättningstillgångar utom varulager i procent av kortfristiga skulder":
        "Current assets except inventory as a percentage of current liabilities",
    "Justerat eget kapital i procent av balansomslutningen":
        "Adjusted equity as a percentage of total assets",
    "Rörelsemarginal":
        "Operating margin (rörelsemarginal)",
    "Rörelseresultat i procent av nettoomsättningen":
        "Operating result as a percentage of net sales",
    "Avkastning på totalt kapital":
        "Return on total capital",
    "Rörelseresultat plus finansiella intäkter i procent av balansomslutningen":
        "Operating result plus financial income as a percentage of total assets",
    "Skuldsättningsgrad":
        "Debt-to-equity ratio (skuldsättningsgrad)",
    "Avsättningar och skulder med uppskjuten skatt i procent av justerat eget kapital":
        "Provisions and liabilities with deferred tax as a percentage of adjusted equity",
    "Avskrivningar":
        "Depreciation",
    "Förändring av periodiseringsfonder":
        "Change in tax allocation reserves",
    "Kassaflöde före förändring av rörelsekapital":
        "Cash flow before changes in working capital",
    "Förändring av varulager":
        "Change in inventory",
    "Förändring av kundfordringar":
        "Change in customer receivables",
    "Förändring av övriga rörelsefordringar":
        "Change in other operating receivables",
    "Förändring av leverantörsskulder":
        "Change in supplier liabilities",
    "Förändring av övriga rörelseskulder":
        "Change in other operating liabilities",
    "Kassaflöde från den löpande verksamheten":
        "Cash flow from operating activities",
    "Kassaflöde från investeringsverksamheten":
        "Cash flow from investing activities",
    "Kassaflöde från finansieringsverksamheten":
        "Cash flow from financing activities",
    "Årets kassaflöde":
        "Cash flow for the year",
    "Likvida medel vid årets början":
        "Cash and bank at the start of the year",
    "Likvida medel vid årets slut":
        "Cash and bank at the end of the year",
    # Employer declaration in the simulator (version 2.0, phase 2)
    "Arbetsgivardeklaration":
        "Employer declaration (arbetsgivardeklaration)",
    "Månaden har ingen löneutbetalning, så arbetsgivardeklarationen har inga individuppgifter.":
        "The month has no salary payment, so the employer declaration has no individual returns.",
    "Individuppgifter för {0}: ruta 011 kontant bruttolön, 012 förmåner och 001 avdragen skatt. "
    "Avgifterna räknas per person med {1} procent på 011 och 012. Deklarationen ska vara inlämnad"
    " och betald senast den 12 i månaden efter.":
        "Individual returns for {0}: box 011 cash gross pay, 012 benefits and 001 tax withheld. "
        "The contributions are calculated per person at {1} percent on 011 and 012. The "
        "declaration must be filed and paid by the 12th of the following month.",
    "Anställd":
        "Employee",
    "Ruta 011":
        "Box 011",
    "Ruta 012":
        "Box 012",
    "Ruta 001":
        "Box 001",
    "Arbetsgivaravgifter":
        "Employer's contributions",
    "Summa skatteavdrag, ruta 497":
        "Total tax withheld, box 497",
    "Summa arbetsgivaravgifter, ruta 487":
        "Total employer's contributions, box 487",
    "Skatteavdraget på 2710 stämmer med deklarationen: {0}.":
        "The tax withheld on 2710 agrees with the declaration: {0}.",
    "Löneverifikationen har {0} på 2710 men deklarationen {1}.":
        "The salary verifikation has {0} on 2710 but the declaration {1}.",
    "Bokför lönerna för att jämföra skatteavdraget med deklarationen.":
        "Book the salaries to compare the tax withheld with the declaration.",
    "Arbetsgivaravgifterna på 2731 stämmer med deklarationen: {0}.":
        "The employer's contributions on 2731 agree with the declaration: {0}.",
    "Verifikationen har {0} på 2731 men deklarationen {1}.":
        "The verifikation has {0} on 2731 but the declaration {1}.",
    "Bokför arbetsgivaravgifterna för att jämföra dem med deklarationen.":
        "Book the employer's contributions to compare them with the declaration.",
    # Key ratios over two years (version 2.0, phase 3)
    "I år":
        "This year",
    "Förra året":
        "Last year",
    "Räntetäckningsgrad":
        "Interest coverage ratio (räntetäckningsgrad)",
    "Rörelseresultat plus finansiella intäkter delat med finansiella kostnader":
        "Operating result plus financial income divided by financial costs",
    # SIE export (version 1.1 roadmap)
    "Ladda ner bokföringen som SIE-fil":
        "Download the books as an SIE file",
    "SIE typ 4 med verifikationer, saldon och kontoplan, som kan läsas in i de flesta "
    "bokföringsprogram.":
        "SIE type 4 with verifikationer, balances and chart of accounts, which most accounting "
        "programs can read.",
    "Ladda ner bokslutet som SIE-fil":
        "Download the year-end closing as an SIE file",
    # SIE export (version 1.1 roadmap)
    # Database errors at start (app.py)
    "Databasadressen i appens secrets är ogiltig. {0}":
        "The database address in the app's secrets is invalid. {0}",
    ("Appen kan inte nå sin databas just nu. Om Supabase-projektet är pausat "
     "återställs det under Supabase, Project, Restore. Prova sedan igen."):
        ("The app cannot reach its database right now. If the Supabase project is paused, "
         "restore it under Supabase, Project, Restore. Then try again."),
    # The desk in the simulator and the rättelselapp
    "1 ny · {0} kommer": "1 new · {0} to come",
    "{0} nya · {1} kommer": "{0} new · {1} to come",
    "Alla dokument i månaden": "Every document of the month",
    "Bokförd som {0}, men inte rätt ännu": "Booked as {0}, but not right yet",
    "Inkorgen": "Inbox",
    "Konteringsstämpel": "Posting stamp (konteringsstämpel)",
    "Konteringsstämpel · {0}": "Posting stamp (konteringsstämpel) · {0}",
    "Ny rättelse · {0}": "New correction (rättelse) · {0}",
    "Nya dokument kommer när du har bokfört allt fram till simulatorns datum, {0}.":
        "New documents arrive when you have booked everything up to the simulator date, {0}.",
    "Rätt efter rättelsen": "Right after the correction",
    "Rätta med en ny verifikation": "Correct with a new voucher",
    "Rättelselapp": "Correction slip",
    "Rättelselapp · försök {0}": "Correction slip · attempt {0}",
    "Serie A": "Series A",
    "Stämpeln hamnar här när verifikationen är bokförd och rätt":
        "The stamp lands here when the voucher is booked and right",
    "Verifikationerna står under dokumentet.": "The vouchers are shown below the document.",
    "kommer": "to come",
    "kontrollerad {0}": "checked {0}",
    "och {0} till senare i månaden": "and {0} more later in the month",
    "{0} av {1} bokförda · {2} av {3} uppdrag": "{0} of {1} booked · {2} of {3} missions",
    "Regeln i regelbiblioteket": "The rule in the rule library",
    "öppen": "open",
}
