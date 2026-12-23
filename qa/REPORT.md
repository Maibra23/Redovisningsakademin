# Before and after the redesign

Captured 23 December 2026 on the local app with the learner from `qa/seed_learner.py`: 16 pages at 1440 x 900 and 390 x 844, label `before` on commit 8fb056e and label `after` on the finished branch `release/v1`. All 64 runs completed every step. Each pair was compared with REA's capture comparison: 30 pairs have the same steps, and the simulator's two pairs have one step more, because the month's document table is now opened with a click. Every screenshot and accessibility tree differs, as a redesign of every page must; the differences are sorted below.

The live app was captured before the release (label `before_live`) and after it (label `after_live`), both times as a learner without answers. All 32 pairs have the same steps, there are no page errors and no controls without a name, and nothing is missing beyond what is described below. The console also shows failed font requests, 111 before and 132 after: `src/ra/ui/theme.py` asks for the typefaces a second time at an address the hosting does not serve inside the app's frame. The typefaces load all the same, from `.streamlit/config.toml`. The second request was removed after these captures.

## Page by page

Before and after, summed over both window sizes. Height is the full height of the page at 1440 px.

| Page | Console errors | Page errors | Controls without a name | Height |
| --- | --- | --- | --- | --- |
| Översikt | 0, 4 | 0, 0 | 0, 0 | 2183, 2447 |
| Lektioner | 4, 4 | 0, 0 | 0, 0 | 5744, 1712 |
| Övningar | 4, 4 | 0, 0 | 0, 0 | 1312, 1484 |
| Repetition | 4, 4 | 0, 0 | 0, 0 | 1247, 1404 |
| Prov | 4, 4 | 0, 0 | 0, 0 | 2335, 2586 |
| Placeringstest | 4, 4 | 0, 0 | 0, 0 | 900, 900 |
| Bokföringssimulatorn | 4, 4 | 0, 0 | 0, 0 | 2047, 1237 |
| Bokslut och årsredovisning | 4, 4 | 0, 0 | 0, 0 | 1117, 1212 |
| Regelbibliotek | 4, 4 | 0, 0 | 0, 0 | 4117, 4443 |
| Konteringsguide | 4, 4 | 0, 0 | 0, 0 | 2242, 2454 |
| Kontoplan | 4, 4 | 0, 0 | 0, 0 | 5674, 5642 |
| Ordlista | 4, 4 | 0, 0 | 0, 0 | 8821, 9047 |
| Kompetensprofil | 4, 4 | 0, 0 | 0, 0 | 4674, 2622 |
| Prestationer | 4, 4 | 0, 0 | 0, 0 | 1576, 1735 |
| Inställningar | 4, 4 | 0, 0 | 0, 0 | 1180, 1315 |
| Om appen | 4, 4 | 0, 0 | 0, 0 | 1575, 1682 |

Every console error is one of Streamlit's own two requests for `/<page>/_stcore/health` and `/<page>/_stcore/host-config`, made when a page is opened by its address. Översikt went from none to four because it is now captured at `/oversikt`: the root address takes a returning learner to the desk. No error comes from the app.

Targets: Lektioner at most 3829 px, now 1712; Kompetensprofil at most 3116 px, now 2622.

## Visual differences

| Where | Difference | Intended |
| --- | --- | --- |
| Every page | Grey desk, white paper, stamp blue, Atkinson Hyperlegible instead of the cream page, the navy sidebar and the serif headings | Yes |
| Every page | Top bar with three links and three menus instead of the sidebar; on a phone the same links are in the menu | Yes |
| Every page | Språk, Om appen and Rapportera fel in the footer instead of the sidebar | Yes |
| Översikt | "Till skrivbordet" is the page's primary button; the next step stands beside it with an outlined button; the ways in are a row of links | Yes |
| Lektioner | One expander per module, open for the first module with a lesson left | Yes |
| Övningar, Repetition, Prov, Placeringstest, lessons | A kontering has the underlag to the left and the konteringsstämpel to the right | Yes |
| Bokföringssimulatorn | Inkorg, document and stamp side by side; the months are tabs in the top bar; the key figures of the month are under Uppdrag; all documents in an expander; Inkorg is the first view | Yes |
| Bokföringssimulatorn | The help and the introduction are behind "Så använder du sidan" in the bar | Yes |
| Bokslut och årsredovisning | The label over the heading is Praktik, as for the rest of the group | Yes |
| Bokslut, Regelbibliotek, Konteringsguide, Kontoplan, Ordlista, Prestationer, Inställningar, Om appen | New colours, typefaces and white panels only; the content is the same | Yes |
| Kompetensprofil | One expander per module with its count of Kompetent and Befäst in the label | Yes |
| Most pages without expanders | 3 to 13 percent taller, from the larger typeface, the space in the white panels and the footer | A consequence, accepted |

## For review

* **Found by the comparison and fixed.** The notice that February's and December's opening balances are the app's facit was gone from Bankavstämning and Rapporter. It is shown there again.
* **Changed behaviour, an improvement.** A report tab stays selected when the month is changed; before, the view went back to Verifikationslista.
* **Fixed on the way.** "Nästa dokument" left the old document open, also in the live app.
* **Fixed after the release.** In English mode the grid headings were cut off in the stamp. The amount columns are wider there, the account column is narrower, and its heading is "Account (konto)" instead of "Account and account name". The booked verifikation that takes the grid's place wraps its headings, so its amounts are no longer cut off.

## Not a design difference

Some differences come from the capture, not from the design: exercises get new numbers each time, and the first step on Bokslut was read before the last button had been drawn.
