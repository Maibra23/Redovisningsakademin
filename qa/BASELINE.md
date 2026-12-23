# Baseline before the redesign

Captured 23 December 2026 on commit 8fb056e, before any change to the app.

| Run | Label | Pages | Window sizes | Result |
| --- | --- | --- | --- | --- |
| Local app, learner from `qa/seed_learner.py` | `before` | 16 | 1440 x 900, 390 x 844 | 32 of 32 runs completed every step |
| Live app, one new learner without answers | `before_live` | 16 | 1440 x 900, 390 x 844 | 32 of 32 runs completed every step |

The evidence is in `qa/out/`, which git ignores. To make it again:

```
python qa/seed_learner.py qa/out/learner.db
DATABASE_URL=sqlite:///<full path>/qa/out/learner.db streamlit run app.py
python qa/capture.py --label <label>
python qa/report.py --label <label>
```

On the live app, use `--url "https://redovisningsakademin.streamlit.app/~/+"` and one shared `--kod`. The public address shows the app in a frame, which the scenarios cannot reach into. The sparkod is never written to a tracked file.

## All pages

* **Page errors:** none, locally or live.
* **Console errors, local:** every page except Översikt asks for `/<page>/_stcore/health` and `/<page>/_stcore/host-config` and gets 404. These are Streamlit's own requests when a page is opened by its address. The page works.
* **Console errors, live:** the same two, and the font files in `/app/static/fonts/` are refused. The second is caused by the capture, which opens the inner address without the cookie of the outer page. Opened at the public address, every requested font file answered 200.
* **Controls without a name:** none in the accessibility tree.
* **English names in Swedish mode:** Streamlit names some controls itself: "Open" on select boxes, "Expand sidebar" on a phone, "Help for ...", "Clear selection", "Choose date", "Add row", and the grid's "Search", "Fullscreen", "Download as CSV" and "Show/hide columns".
* **Visible breakage:** nothing is broken on any page. The weaknesses below are what the redesign can improve.
  * The ring of an unselected radio button has contrast 1.23 to 1 against the page (`#E5E0D8` on `#FAF7F2`). Controls need 3 to 1.
  * The notice Spara din progression stands first on every page until it is dismissed. It takes about 170 px at 1440 px and about 220 px at 390 px.
* **Only at the public address:** Streamlit Cloud adds "Fork" and a GitHub link at the top right, about 100 px wide, and a badge at the bottom right that lies over the content. The new top bar and footer must leave room for both. Check this at the public address, since the captures do not show it.

## Page by page

Height is the full height of the page at 1440 x 900 for the seeded learner.

| Page | Height | Console errors, local | Visible weaknesses |
| --- | --- | --- | --- |
| Översikt | 2183 | 0 | 390: "Bokföringsbiträde" breaks inside the word |
| Lektioner | 5744 | 2 | every module is open, so the page is long |
| Övningar | 1312 | 2 | 390: the grid shows only the account column, Debet and Kredit need scrolling |
| Repetition | 1247 | 2 | |
| Prov | 2335 | 2 | |
| Placeringstest | 900 | 2 | |
| Bokföringssimulatorn | 2047 | 2 | 1440 and 390: the document list and the reports start at or below the fold, and an opened document and its form land below the window; 390: the months and the view switch wrap to two lines |
| Bokslut och årsredovisning | 1117 | 2 | the label over the heading is Öva, on the other pages in the group it is Praktik; 390: the table on Avstämning needs scrolling sideways |
| Regelbibliotek | 4117 | 2 | |
| Konteringsguide | 2242 | 2 | |
| Kontoplan | 5674 | 2 | 390: the hint in the search field is cut off |
| Ordlista | 8821 | 2 | |
| Kompetensprofil | 4674 | 2 | every skill is listed at once, so the page is long |
| Prestationer | 1576 | 2 | 390: "Bokföringsbiträde" breaks inside the word |
| Inställningar | 1180 | 2 | 1440 in English: the menu cuts off "Year-end closing and annual report" |
| Om appen | 1575 | 2 | |

Targets for the goal "a third shorter": Lektioner at most 3829 px, Kompetensprofil at most 3116 px.

## What the captures do not show

* A screenshot shows the window, not the whole page. The accessibility tree covers the rest of the page.
* Nothing is answered, booked, reset or deleted, so the feedback panel after a wrong booking is not in the baseline. The row counts in the seeded database were the same before and after a simulator run.
* Animations are off, because the scenarios ask for reduced motion.
