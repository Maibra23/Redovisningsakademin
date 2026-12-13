# UX and UI modernization plan: Redovisningsakademin

Status: phases 0 (preparation), 1 (design foundation), 2 (navigation and Översikt) and 3 (learning experience) are done, as of 13 December 2026, with service additions 3 and 4 of section 7.2 made under the default of decision D1; phases 4 to 6 are not started.
Written 11 December 2026 against commit `b013cc7`. Revised 12 December 2026 against commit `7328c11`, after the history cleanup that replaced every commit hash and renamed the working rules to `DEVELOPMENT.md`. `b013cc7` no longer exists on GitHub; `7328c11` holds the same code with reworded comments and documentation.

This is a working document. When phase 6 is done, its outcome is summarised in `docs/METHODOLOGY.md` section 7 and this file is removed, in line with the consolidation of the documents into one methodology (task U6.3).

This plan covers the presentation layer only. The accounting engine, the grading, the recipes, the content, the language model guard and the storage of attempts stay exactly as they are. Where a visual requirement cannot be met with the data the services already return, the plan names the smallest read only addition to a service view and gives the reason (section 7.2). Every such addition is listed so the owner can approve or strike it before work starts.

Contents

1. Current state assessment
2. Existing components worth preserving
3. Pages requiring redesign
4. Proposed information architecture
5. Proposed component system
6. Charts and visualizations
7. Implementation phases
8. Testing and acceptance criteria
9. Decisions for the owner
10. Related work outside this plan

---

## 1. Current state assessment

### 1.1 How the audit was done

* Read every file under `src/ra/ui` (16 pages, 11 components, `theme.py`, `navigation.py`, `i18n.py`, `texts_en.py`), `app.py`, `.streamlit/config.toml`, the service views in `src/ra/services/views.py` and `reference.py`, the relevant service functions, `README.md`, `DEVELOPMENT.md`, `CHANGELOG.md` and `docs/METHODOLOGY.md` sections 1 to 3 and 6.
* Read the reference design system, Juridikverkstan's `design_system.md`. It lives outside this repository, in the sibling project folder `../juridik_oversiktskurs/design_system.md`; nothing from it is copied into this repository except the principles named in this plan.
* Ran the baseline checks on Streamlit 1.68 and Plotly 7.2: `pytest` 90 passed, `ruff check .` clean, `scripts/validate_content.py` reports 20 lessons, 151 exercises, 22 rules, 30 recipes and 0 problems, and `scripts/simulate_month.py` books January and February without a fault. After the history cleanup, `ruff check .` failed on two lines of the new `scripts/provenance_audit.py` and CI on `main` was red; task U0.1 fixed it. The checks were run again on 12 December 2026 on Streamlit 1.68.0 and Plotly 7.2.0 with the same results.
* Ran the app locally and captured full page screenshots of all 14 menu pages at 1440 by 900 (desktop) and 390 by 844 (phone), in the state a new learner sees. They are kept outside the repository as the "before" set for the final report.
* Computed WCAG contrast ratios for the current and the proposed colours (section 5.1).

### 1.2 What already works well

The application is more mature than its look suggests. The architecture is clean: pages import only `services`, every component escapes its text, amounts arrive preformatted from the engine, and every interface string passes through `t()` with an English text checked by the smoke test. The learning model (four lesson steps, five part feedback, mastery that must be earned, spaced repetition, two role targets) is pedagogically sound and is the real product. The simulator already has the right structure: missions, inbox, a document beside the voucher, corrections as new vouchers, a bank reconciliation and six reports computed from the learner's own entries. The redesign should therefore change how these things look and how they are ordered on the screen, not what they do.

### 1.3 Findings by theme

**Visual identity.** The current look is a generic blue SaaS dashboard (sidebar `#1E3A8A`, primary `#1E40AF`, white canvas, Inter everywhere). Nothing signals accounting, education or trust in particular, and nothing ties it to Juridikverkstan. Headings and body text share one sans family, so long lesson texts read like interface labels. The serif and editorial warmth the brief asks for are absent.

**Hierarchy.** Streamlit's default `st.subheader` is used for every second level heading, and inside cards it renders at a size that competes with the page title (for example "Jag är ny" on Översikt and each mission group on the simulator's Uppdrag view). KPI tiles are used for text states ("Ej påbörjad", "Inga försök ännu", "Inte planerad" on Övningar), where the 30 pixel value font makes a secondary status the loudest element on the page, above the exercise itself.

**Navigation.** The grouped sidebar matches section 2.8 of the methodology and should stay. Problems: the group labels ("Lär", "Praktik", "Min utveckling") are rendered in the same weight as the links, the active page is only a faint lighter bar, and the footer stacks "Om appen och integritet", one or two "Rapportera fel" buttons and the language radio below the menu with no separation in rhythm. Streamlit's "Deploy" button is visible in the toolbar because `toolbarMode` is not set.

**Defect found.** The default page is registered with `default=True`, so Streamlit serves it at `/`. A bookmarked or shared `/oversikt` address opens a "Page not found" dialog before falling back to the main page. Every internal link uses the `st.Page` object, so only typed or shared addresses are affected, but the bookmark notice tells learners to bookmark the address, which makes this visible. Confirmed again on Streamlit 1.68.0 on 12 December 2026: `/oversikt` shows "Page not found ... Running the app's main page", and the learner arrives at `/` with a new sparkod because the typed address carried none.

**Onboarding.** The new learner view on Översikt has the right content (two ways in, the placement test, the daily challenge) but presents all three ways in as equal cards with large headings, and the daily challenge as a full section with a primary button. The result is four competing primary actions on the first screen a visitor sees.

**Lessons.** The four steps are implemented as `st.tabs` labelled "1 Förklara" to "4 Kontroll". Tabs do not show which steps are done, give no next or previous action at the end of a step, and on a phone the tab strip scrolls horizontally. The lesson list on a phone renders each lesson as three stacked rows (title, "Inte klar", a full width "Öppna" button), so module M1 alone needs about 900 pixels of scrolling.

**Exercises.** The exercise workspace has no visible structure: instruction, document, answer widget, tip and buttons follow each other with the same spacing. The voucher grid, totals and balance indicator are correct and should be kept, but the totals appear only in a sentence below the grid instead of as a footer row aligned with the debet and kredit columns.

**Feedback.** The five part feedback panel is correct and well ordered. Its labels are small grey capitals with equal weight, so "Vad som blev fel" and "Tips" look equally important, and the rule reference is plain text instead of a recognisable reference element.

**Simulator.** On the Uppdrag view the page opens with a month radio, a collapsed company expander and a segmented control before any content. There is no overview of where the learner stands (documents left, vouchers posted, corrections). The inbox is a plain table without amounts or filters, followed by a selectbox to open a document, so the table and the selection are disconnected. The correction form appears under every booked document whether or not a correction is needed, and the relationship between the original and the correcting voucher is a single muted sentence.

**Reports.** The report tables are structurally right (right aligned amounts in the tabular font, total rows, a balance check) but have no section rows, no visual difference between a line, a subtotal and a grand total beyond weight, no explanation of what each report is for, and no print styles.

**Progress pages.** Kompetensprofil shows the 19 skills in a `st.dataframe`, which cannot carry bars, grouping or links, and the state icons (○ ◐ ● ★) are glyphs inside data cells. Prestationer shows badges as bordered cards with ★ and ☆. Neither page shows the next repetition date, although the service already knows it for each skill.

**Reference pages.** Ordlista is 8 229 pixels tall on desktop and 11 210 on a phone, with no letter index. Kontoplan is 5 255 pixels tall on a phone because every account class is a full table. Regelbibliotek and Konteringsguide work but use different heading and field styles from each other.

**Mobile.** Columns stack, which is good, but nothing is adapted for the narrow case: KPI rows become four full width tiles, the lesson list triples in height, and the simulator's document and voucher stack without a clear divider.

**Accessibility.** Measured contrast failures in the current theme: the eyebrow label `#3B82F6` on white is 3.68 to 1, the info box text `#6B7280` on `#F3F4F6` is 4.39 to 1, the success heading `#059669` on white is 3.77 to 1, and the balance indicator text `#DC2626` on `#FEF2F2` is 4.41 to 1. All are small text and need 4.5 to 1. Status is mostly given in words, which is good. There is no explicit focus style and no reduced motion rule.

**Code health in the presentation layer.** `pages/placeholder.py` and the `_render_for` fallback in `navigation.py` are no longer reached, since every page is implemented. `STATE_NAMES` is defined three times (Översikt, Övningar, Kompetensprofil). `PROBLEM_TEXTS` in `components/exercise.py` and in `pages/simulator.py` repeat the same four texts. Several pages build field blocks with the feedback panel's CSS classes (`ra-feedback-part`) because no neutral field component exists.

---

## 2. Existing components worth preserving

These carry correct behaviour that the redesign must not break. They are restyled, not rewritten.

| Component | Why it stays | Change planned |
|---|---|---|
| `i18n.t()`, `texts_en.EN`, language switch | Every string is translatable and the smoke test guards it | None; every new string gets an English text |
| `navigation.build_pages()` and the `st.Page` registry | Pages, url paths and cross links are already wired | Group order, labels and sidebar footer only |
| `components/voucher.py` (`voucher_grid`, `voucher_table_html`, `balance_html`, phone form) | The shared verifikation component required by DEVELOPMENT.md section 11 | Totals as a footer row, balance indicator restyled, account search kept |
| `components/feedback_panel.py` | Five parts in fixed order | Visual weight per part, rule reference element |
| `components/document_viewer.py` | Clean, escaped underlag rendering in Swedish | Paper like document frame, metadata grid |
| `components/t_account.py` | Correct T-konton from engine lines | Restyle only |
| `components/sim_reports.py` | Six reports from engine figures | Report table component, section rows, print styles |
| `components/statement.py` | Kontoutdrag marker with checkbox per line | Kept inside the new reconciliation workspace |
| `components/exercise.py` (`exercise_body`, `exercise_question`, `stored_result`) | One instance flow shared by Övningar, lessons, Repetition, Prov | Wrapped in the new exercise workspace layout |
| `components/hint.py`, `bookmark.py`, `tutor.py` | Tip counting, sparkod notice, guarded AI text | Restyle only; the AI label text is unchanged |
| `theme.page_title`, `kpi_tile`, `info_box`, `card` | Escaping helpers used everywhere | Reimplemented on the new tokens with the same signatures, so pages keep working during the migration |
| `st.fragment` around exercise interaction | Keeps reruns local | Unchanged |

---

## 3. Pages requiring redesign

Depth: **light** means tokens and component swaps; **medium** means a new layout from existing data; **heavy** means a new layout plus a small service view addition.

| Page | Depth | Main changes |
|---|---|---|
| Sidebar and shell | medium | New palette, group labels, active indicator, compact footer, fix `/oversikt`, hide Deploy |
| Översikt | heavy | One "Fortsätt" hero, quiet KPI row, module progress, weakest skills with an action, activity heatmap, daily challenge as one optional row |
| Lektioner (list) | medium | Module sections with a compact lesson list and status marks; one row per lesson on a phone |
| Lektioner (lesson) | medium | Stepper with done states, one step at a time, Föregående and Nästa steg, serif reading column |
| Övningar | medium | Exercise workspace with fixed regions, compact skill status strip instead of three KPI tiles |
| Prov | medium | Start screen with the exam facts, progress and question navigator during the exam, result breakdown |
| Repetition | heavy | Planner: due today, the next seven days, successful repetitions per skill |
| Placeringstest | light | Same start, progress and result pattern as Prov |
| Bokföringssimulatorn | heavy | Overview strip, workflow missions, inbox with amounts and filters, booking workspace, correction panel, reconciliation workspace, report tables |
| Kompetensprofil | heavy | Competency matrix grouped by module with bars and next repetition, prominent role targets |
| Prestationer | light | Restrained badge list with criteria, level progress |
| Regelbibliotek | light | Reference entry layout, gold rule reference, source and check date prominent |
| Konteringsguide | light | Worked example structure for every entry |
| Kontoplan | medium | Class filter, one compact table, account number in mono |
| Ordlista | medium | Letter index, definition list, compact rows |
| Inställningar | medium | Sections for language, saving and restoring, privacy, and a separate danger zone with confirmation dialogs |
| Om appen och integritet | light | Reading layout |

---

## 4. Proposed information architecture

### 4.1 Sidebar

The page structure stays as in methodology section 2.8. The brief's grouping is identical to the current one, so no page moves.

```
Redovisningsakademin            wordmark, serif
Översikt

LÄR
  Lektioner
  Övningar
  Repetition                    count of skills due today, in text
  Prov
  Placeringstest

PRAKTIK
  Bokföringssimulatorn
  Regelbibliotek
  Konteringsguide
  Kontoplan
  Ordlista

MIN UTVECKLING
  Kompetensprofil
  Prestationer
  Inställningar

────────────────
Svenska | English
Om appen och integritet · Rapportera fel
```

* **Group labels** in small capitals with letter spacing, the `--sidebar-muted` colour (section 5.1; the page `--muted` is only 2.8 to 1 on the dark sidebar) and more space above than below, so proximity carries the grouping (the Juridikverkstan rule that space inside a group is always smaller than space between groups). No icons in the menu.
* **"Hem" group removed as a visible label.** Översikt sits on its own at the top. Technically it stays in an unnamed section of `st.navigation`; whether an empty section label renders cleanly in Streamlit 1.68 is checked in phase 2, with the current "Hem" label as the fallback.
* **Active page**: a 3 pixel left bar in white, the `--sidebar-active` row and semibold text, styled on `aria-current="page"`, which Streamlit 1.68 already sets on the active link (checked in the running app on 11 December and again on 12 December 2026 on 1.68.0: exactly one of the 14 sidebar links carries `aria-current="page"`), so the indicator also exists for screen readers.
* **Footer**: language switch first (it changes the whole interface), then one text row with "Om appen och integritet" and "Rapportera fel". The email report link stays conditional on `REPORT_EMAIL`, inside the same row.
* **Repetition badge**: the menu title cannot carry dynamic text without rebuilding the page list each run, which `build_pages()` already does. If adding the count to the title proves unstable it is dropped; the count is already on Översikt.
* **Address fix**: give Översikt an explicit `url_path` that also resolves, or keep `default=True` and make the bookmark notice and Inställningar always produce the root address. The second is safer and is the default choice.

### 4.2 Page anatomy

Every page follows one order, so the learner never has to search for the main action:

1. **Eyebrow** with the section ("LÄR", "PRAKTIK", "MIN UTVECKLING"), small capitals.
2. **Title** in serif, one per page.
3. **Lead sentence** in muted text, at most two lines.
4. **Optional page help**: a collapsed expander "Så använder du sidan" with three to five points, as in Juridikverkstan section 4.3, on pages whose controls are not self evident (Övningar, simulator, Repetition, Kompetensprofil).
5. **The main action or content**, with exactly one primary button per view.
6. Secondary content below.

### 4.3 Navigation inside pages

* **Modes** (simulator Uppdrag, Inkorg, Bankavstämning, Rapporter) stay a segmented control, restyled as a toolbar with counts in the labels ("Inkorg (5 nya)").
* **Steps** (lesson stages, exam questions) use a stepper or a question navigator, never plain tabs.
* **Parallel views of the same data** (the six reports) stay tabs.
* **Cross links** follow the existing `st.page_link` pattern: lesson to rule, guide entry to lesson and rule, exercise feedback to rule source. New links only where the data already names the target (section 3 of each page plan); no new mapping data is invented.

---

## 5. Proposed component system

### 5.1 Design tokens

Colour tokens, with measured contrast:

| Token | Value | Use | Contrast |
|---|---|---|---|
| `--bg` | `#FAF7F2` | App background (parchment) | |
| `--panel` | `#FFFFFF` | Cards, documents, tables | |
| `--ink` | `#1A2332` | Primary text and headings | 14.8 on bg, 15.8 on panel |
| `--muted` | `#6B6459` | Metadata, captions, labels | 5.5 on bg, 5.9 on panel |
| `--blue` | `#2C5F8A` | Primary actions, links, focus | 6.3 on bg, 6.8 on panel |
| `--blue-bg` | `#EAF1F7` | Information background | blue text 5.9 |
| `--gold` | `#B8860B` | Lines and borders only, never text | 3.25 on panel |
| `--gold-text` | `#8A6608` | Gold as text (rule references) | 4.9 on bg, 5.3 on panel |
| `--line` | `#E5E0D8` | Card borders and table rules (decorative) | |
| `--control-line` | `#8F877A` | Borders of inputs and checkboxes | 3.3 on bg, 3.55 on panel (WCAG 1.4.11 needs 3) |
| `--success` | `#2E7D4F` on `--success-bg` `#F1F7F3` | Right answers, balanced vouchers | 5.05 on panel, 4.65 on its bg |
| `--warning` | `#8A6914` on `--warning-bg` `#FFF8E1` | Incomplete tasks, missing input | 4.8 |
| `--error` | `#B3402A` on `--error-bg` `#FBEDEA` | Real errors only | 5.7 on panel, 5.0 on its bg |
| `--sidebar` | `#0B1F3F` | Sidebar | white text 16.4 |
| `--sidebar-muted` | `#94A3BB` | Sidebar group labels and footer text | 6.4 on sidebar, 5.1 on sidebar-active |
| `--sidebar-active` | `#16305A` | Background of the active sidebar row | white text 13.1 |

Note on the brief's palette: Juridikverkstan's success background `#EAF4EE` gives 4.49 to 1 with the success green, just under AA, so this plan uses `#F1F7F3` (4.65). The `--control-line` token is new: the brief's border colour `#E5E0D8` is right for decorative lines but is 1.2 to 1 against the background, too faint for the edge of an input. The `--sidebar-muted` and `--sidebar-active` tokens were added in the 12 December revision: the first version of the plan used `--muted` for the sidebar group labels, which gives 2.8 to 1 on `--sidebar` and fails AA. All figures in the table were recomputed on 12 December 2026 with the WCAG 2.1 relative luminance formula.

**Colour meaning** (as the brief states): green only for a right answer or a balanced voucher, red only for an actual error, amber for incomplete or missing, blue for actions and information. **Gold has one meaning in this app: a rule or legal reference** ("BFL 5 kap. 7 §" in feedback, lessons and the Regelbibliotek), mirroring Juridikverkstan's rule that gold always means lagrum. It is never used in navigation, for XP or for decoration. Every status keeps a word or a sign beside its colour, which DEVELOPMENT.md already requires.

Typography:

| Role | Family | Size and line height |
|---|---|---|
| Page title | System serif: `"Iowan Old Style", "Palatino Linotype", Georgia, "Times New Roman", serif` | 28 px |
| Section heading | Serif | 22 px |
| Card heading | Serif | 18 px |
| Reading text (lessons, explanations, feedback paragraphs) | Serif | 17 px, 1.65, max 46 rem |
| Interface (buttons, labels, tables, navigation, form controls) | Inter (already self hosted) | 15 px |
| Labels and metadata | Inter, small capitals or 13 px | 13 px |
| Amounts, account numbers, voucher numbers, dates in tables | IBM Plex Mono (already self hosted), tabular figures | inherits size |

No new font files and no external font requests: the serif is a system stack, Inter and IBM Plex Mono are the files already in `static/fonts`. The type scale and families are declared once as CSS variables in `:root`.

Spacing: a 4 pixel base (`--s1` 4, `--s2` 8, `--s3` 12, `--s4` 16, `--s5` 24, `--s6` 32, `--s7` 48), with the rule that space inside a group is smaller than space between groups. Radii `--r1` 6, `--r2` 10. One shadow token for raised panels, used sparingly.

`.streamlit/config.toml` carries the same palette, so Streamlit's own widgets (`st.success`, `st.error`, `st.warning`, `st.info`, borders, links, the primary button) follow the theme without CSS overrides: `primaryColor`, `backgroundColor`, `secondaryBackgroundColor`, `textColor`, `linkColor`, `borderColor`, `baseRadius`, `headingFont`, the semantic `greenColor`, `redColor`, `yellowColor`, `blueColor` with their background variants, and `[client] toolbarMode = "minimal"`. All of these keys exist in the installed Streamlit 1.68 (checked with `streamlit config show`, again on 1.68.0 on 12 December 2026 for all 17 keys). Streamlit is pinned to 1.68 (task U0.2), so these keys and the internal selectors in section 5.2 cannot change under the app without a commit.

### 5.2 CSS architecture

* `theme.py` keeps one global stylesheet, now built from a `TOKENS` mapping that renders the `:root` block, followed by component rules that use only `var(--...)`. No hex value outside the token block.
* Classes keep the `ra-` prefix. The existing `%` interpolation is replaced by the variables, which removes the `UP031` lint exception for `theme.py`.
* Rules that target Streamlit internals (sidebar links, `data-testid` selectors) are collected in one marked block, because they can break on a Streamlit upgrade. The smoke test still loads every page, which catches exceptions but not visual breakage, so the phase 6 screenshot pass covers them.
* Print rules (`@media print`) hide the sidebar, toolbar and buttons and keep report tables, documents and vouchers in black on white.
* `@media (prefers-reduced-motion: reduce)` turns off transitions. Focus: a 2 pixel `--blue` outline with offset on every interactive element, never removed.

### 5.3 Component inventory

New components live in `src/ra/ui/components/`; layout primitives that every page uses stay in `theme.py`. Every component escapes all text, accepts only data from services, and renders no learner text as HTML.

| Component | Module | Status | Used by |
|---|---|---|---|
| `page_header(eyebrow, title, lead, help_points=())` | theme | replaces `page_title` (kept as alias) | all pages |
| `section_heading(title, meta="")` | theme | new | all pages |
| `panel(...)` context helper for bordered regions | theme | new | exercise, simulator |
| `kpi_tile(label, value, note="")` | theme | restyled, smaller value | Översikt, simulator, Prov |
| `stat_strip(items)` (compact row of label and value pairs) | theme | new | Övningar, simulator overview |
| `notice(kind, text)` info, warning, success, error | theme | replaces `info_box` (kept as alias) | all |
| `empty_state(title, text, action)` | components/states.py | new | lists without data |
| `error_state(text)` | components/states.py | new | service errors shown to the learner |
| Loading | `st.spinner` with a translated text | standard | long service calls |
| `confirm_dialog(title, text, confirm_label, on_confirm)` with `st.dialog` | components/states.py | new | reset, delete, abort exam |
| `stepper(steps, current)` (accessible ordered list with states) | components/stepper.py | new | lessons, exams, placement test, simulator month |
| `progress_bar(value, total, label)` (HTML, with `role="progressbar"` and text) | components/progress.py | new | modules, roles, levels, simulator |
| `exercise_workspace` regions: task, source, answer, support, actions, feedback | components/exercise.py | restructured | Övningar, lessons, Repetition, challenge |
| `document_viewer` | components/document_viewer.py | restyled | all underlag |
| `voucher_grid` and `voucher_table` with totals footer and balance indicator | components/voucher.py | restyled | all verifikationer |
| `t_accounts` | components/t_account.py | restyled | lessons, feedback |
| `feedback_panel` | components/feedback_panel.py | restyled | all graded answers |
| `rule_reference(reference, title, url)` gold reference element | components/rule_ref.py | new | feedback, lessons, rules, guide |
| `report_table(sections)` with line, subtotal and total rows | components/report_table.py | new | simulator reports, lesson effect tables |
| `competency_row(skill)` and `competency_matrix(skills)` | components/competency.py | new | Kompetensprofil, Översikt |
| `activity_heatmap(days)` | components/activity.py | new | Översikt |
| `status_mark(kind, text)` (CSS shape plus word, no glyph icons) | theme | new | lists, inbox, missions |

### 5.4 Glyphs and icons

The current pages use ✓, ✗, ★, ☆, ○, ◐ and ● as status marks inside text. Juridikverkstan forbids decorative glyphs and draws states with CSS shapes. Proposal: replace ★ ☆ ○ ◐ ● with `status_mark`, a small CSS shape beside a word, and keep ✓ and ✗ only where they sit beside the words "Rätt" and "Fel", since they reinforce a meaning rather than decorate. Streamlit's Material icons on buttons stay where they label an action. This changes some strings in `t()` and `texts_en.py`, but no content files. Decision D3 in section 9.

---

## 6. Charts and visualizations

Principle: a chart only where it explains learning or accounting better than a table or a sentence. Charts are drawn in HTML and CSS where the shape is simple (bars, a calendar grid), because that inherits the theme, prints, works with screen readers and costs nothing on a phone. Plotly stays available for the one case where interaction adds value. Every chart has a text equivalent.

| Page | Visualization | Data source | Service change |
|---|---|---|---|
| Översikt | 30 day activity heatmap: a calendar grid of weeks, cell shade by number of graded answers, a mark for days with mostly wrong answers, a legend and a text summary ("12 aktiva dagar av 30") | `OverviewView.activity` (right and wrong per day) | None for right and wrong. Shading by activity type (övning, prov, simulator) needs the attempt context per day, see 7.2 item 6, optional |
| Översikt | Module completion bars, six rows | `lessons.modules()` done and total | None |
| Översikt | Weakest skills with a bar for recent accuracy and one action each | `OverviewView.weakest` | None |
| Kompetensprofil | Horizontal bar per skill for recent accuracy, grouped by module, state as a word and shape | `ProfileView.skills` | `due_on` and successful repetitions per skill, 7.2 item 2 |
| Kompetensprofil | Role readiness: done of total with the missing skills listed | `ProfileView.roles` | None |
| Prestationer | Level progress bar and earned of total badges | `AchievementsView` | None |
| Prov | Result breakdown: right and wrong per skill after submission | `ExamResultView.items` | Skill id and name per item, 7.2 item 3 |
| Repetition | Seven day timeline: today and the next six days, the skills due each day | Due dates per skill | `practice.repetition_plan()`, 7.2 item 4 |
| Simulator | Financial statement tables (no chart replaces them) | `SimReportsView` | None |
| Simulator | Debit and credit balance indicator on every voucher, with totals and difference | `practice.totals()` already | None |
| Simulator | Account balance waterfall | Ledger balances | **Deferred.** Optional in the brief; the figures exist, but a waterfall adds a second representation of the resultaträkning that the learner must reconcile with the table. Recommended only after everything else is done |
| Lessons | Accounting equation strip "Tillgångar = Eget kapital + Skulder" above the effect tables in the Visa step | Existing `total_assets` and `total_equity_liabilities` | None |

No pie charts, no 3D, no KPI tiles beyond the four on Översikt and the counts in the simulator overview. Interactive T-account illustrations beyond the current static T-konton are not proposed: the static version is correct and readable, and an interactive one would need state the services do not model.

---

## 7. Implementation phases

Each task follows the DEVELOPMENT.md workflow (plan, smallest change, three checks, summary) with commit messages in the form `ui: summary (U2.3)`. Task ids continue the project's style with the prefix U. Every task updates `CHANGELOG.md`; phase 6 updates methodology sections 2.8, 3.4 and 6.6.

### 7.1 Phases

**Phase 0: preparation (done 12 December 2026)**

* U0.1 CI green again: the two lint errors in `scripts/provenance_audit.py` (a long line and the variable name `l`) are fixed; behaviour unchanged.
* U0.2 Streamlit pinned to `~=1.68.0` in `pyproject.toml` (decision D8), so a new Streamlit release cannot change the live app or break the selectors in section 5.2 without a commit. `DEVELOPMENT.md` section 3 and methodology section 3.3 name the pinned version. All checks pass on Streamlit 1.68.0 and Plotly 7.2.0, the versions a fresh deploy installs.
* U0.3 Facts this plan relies on, checked in the running app on 1.68.0: `aria-current="page"` on the active link, the visible Deploy button, the `/oversikt` defect, and the 17 theme keys of section 5.1.
* U0.4 This plan revised: new baseline commit, `DEVELOPMENT.md` references, sidebar tokens, reference path, decisions D8 and D9, the recommended order in 7.4 and the related work outside the plan in section 10.

**Phase 1: design foundation**

* U1.1 Tokens and global stylesheet in `theme.py`; `.streamlit/config.toml` theme keys and `toolbarMode`; focus, reduced motion and print rules. Existing helper signatures kept as aliases so every page still renders.
* U1.2 Typography: serif stack for headings and reading text, Inter for interface, Plex Mono for amounts.
* U1.3 Shared primitives: `page_header`, `section_heading`, `notice`, `stat_strip`, `status_mark`, `progress_bar`, `empty_state`, `error_state`, `confirm_dialog`.
* U1.4 Clean up: remove the unreachable placeholder path, one `STATE_NAMES` and one `PROBLEM_TEXTS` in a shared module.
* Done when: every page renders in both languages with the new palette and type; contrast of every text token is 4.5 or more; the three checks pass.

**Phase 2: navigation and Översikt**

* U2.1 Sidebar: group labels, active indicator, footer order, address fix for the home page.
* U2.2 Översikt for a new learner: one recommended path, the second path and the placement test as quieter options, the challenge as an optional row.
* U2.3 Översikt for a returning learner: "Fortsätt där du slutade" hero with the single primary button, four restrained KPI tiles, module progress, weakest skills with actions, heatmap, challenge.
* Done when: the recommended next step is the only primary button above the fold at 1440 and at 390 pixels.

**Phase 3: learning experience**

* U3.1 Lesson list: compact rows, status marks, module progress bars.
* U3.2 Lesson stepper: one step at a time with Föregående and Nästa steg; step states from data the page already has (Gör done when an exercise of the lesson is right, Kontroll done when the lesson is done, Förklara and Visa marked as visited for the session). Typed but unsubmitted input in a step is lost when the learner leaves the step; results already graded are kept, as today. This is a regression compared with today's tabs, which keep every step drawn; it needs the owner's choice in decision D9 before U3.2 starts.
* U3.3 Visa step: document, voucher, reasons, T-konton, equation strip, effect tables in one reading order.
* U3.4 Exercise workspace and the voucher totals footer; skill status strip on Övningar.
* U3.5 Feedback panel: emphasis order, success state, gold rule reference.
* U3.6 Prov and Placeringstest: start screen, progress and question navigator, result breakdown. Exam items stay rendered on one run (inside tabs or a stacked list with anchors), because Streamlit drops widget state for widgets that are not drawn, which would lose answers. Grading and the 80 procent threshold are untouched.
* U3.7 Repetition planner.
* Done when: all seven exercise types render in the workspace in both languages, and an exam can be completed on a phone without horizontal scrolling.

**Phase 4: accounting simulator**

* U4.1 Simulator overview strip: company, period, month, missions done, documents left, vouchers posted, corrections, month progress, and the next required action as the single primary button.
* U4.2 Uppdrag as a workflow list with status, date and action per mission.
* U4.3 Inkorg: table with date, type, counterparty, amount, status and verifikation; filters Nya, Bokförda, Rättade; selecting a row opens the document.
* U4.4 Booking workspace: document and metadata on the left; series, date, text, rows, totals and balance indicator on the right; input problems shown beside the field they concern where Streamlit allows it (date and text fields), and as a list directly above the grid for row problems, before submission where the service can judge it (balance is already computed live).
* U4.5 Corrections: an explanation that a posted verifikation cannot be edited; original and correcting vouchers side by side with the link between them and the combined result; the correction form opened on demand.
* U4.6 Bank reconciliation workspace: kontoutdrag and huvudbok panels, three figures (statement balance, ledger balance, difference), marked lines and the voucher form.
* U4.7 Report tables for all six reports with a one sentence explanation each, section and subtotal rows, negative amounts marked, print styles.
* Done when: `scripts/simulate_month.py` passes for both months, and a full month can be booked in the browser with the new interface at 1440 and 768 pixels.

**Phase 5: progress and reference pages**

* U5.1 Kompetensprofil matrix and role targets.
* U5.2 Prestationer.
* U5.3 Regelbibliotek, Konteringsguide, Kontoplan, Ordlista on one reference layout: search, filter, consistent entries, letter index for the glossary, class filter for the kontoplan.
* U5.4 Inställningar sections with confirmation dialogs; Om appen reading layout.

**Phase 6: verification**

* U6.1 Screenshot pass at 1440, 1024, 768 and 390 pixels in Swedish and English, with a seeded learner (history, a half booked month, a passed and a failed exam) as well as a new learner.
* U6.2 Accounting invariance check (section 8.2).
* U6.3 Documentation: methodology 2.8, 3.4 and 6.6, changelog, README screenshots if the owner wants them.
* U6.4 Final report with the eight items the brief asks for.

### 7.2 Changes outside `src/ra/ui`

All are read only additions in `src/ra/services`. None touches `core`, `learning`, `simulator`, `llm` or the grading, and none changes an existing field. Each is listed for the owner's approval (decision D1).

| # | Addition | Needed for | Why the UI cannot do it alone |
|---|---|---|---|
| 1 | `InboxItemView.amount`: the document's formatted total, from the same document the viewer already renders | Inkorg amount column | The total lives on the document, which the inbox view does not carry; computing or picking it in the page would put document logic in the UI |
| 2 | `ProfileSkillView.due_on` and `repetitions_ok`, from the stored `SkillProgress` | Kompetensprofil next repetition and repetitions | The profile service already reads the progress but drops these fields |
| 3 | `ExamItemResultView.skill_id` and `skill_name` | Prov result breakdown | The exercise is known to the service when grading but not passed on |
| 4 | `practice.repetition_plan(learner_id, lang)`: skills by due date for today and the next six days, with successful repetitions, from one query of skill states | Repetition planner | Today the page can ask only for skills due today; asking skill by skill would be 19 queries and would put date grouping in the UI |
| 5 | `simulator.overview(learner_id, lang)`: counts of missions done, documents booked and left, vouchers posted and corrections, and the next action | Simulator overview strip | The counts come from three services; one call in one transaction follows the service rule "one call, one transaction" |
| 6 | Optional: activity per day split by context (övning, kontroll, repetition, utmaning, prov, simulator), which needs `queries.attempts_since` to also return the stored context | Heatmap by activity type | The context is stored with each attempt but the query returns only time and result. This is the only change that reaches `storage`; it is optional and can be dropped without losing the heatmap |
| 7 | `simulator.correction_view(learner_id, event_id, lang)`: the original voucher, its corrections and the combined effect as a `VoucherView` built by the existing `voucher_view` from the engine's lines | Correction panel "current accounting result" | Adding up voucher lines is a calculation and must happen in services through the engine, not in the page |

### 7.3 Risks

* **Streamlit internals.** Sidebar and widget styling relies on `data-testid` selectors that can change on upgrade. Mitigation: Streamlit is pinned to 1.68 (U0.2), one marked CSS block, and the phase 6 screenshot pass. A later Streamlit upgrade is its own task: change the pin, run the three checks and the screenshot pass at 1440 and 390 pixels, and fix the marked block if needed.
* **Widget state.** Streamlit forgets the state of widgets that are not drawn. This shapes the lesson stepper (accepted, 3.2) and the exam navigator (avoided, 3.6).
* **Scope.** The brief is large. The phases are ordered so each one leaves the app releasable; phase 4 is the largest and can be split into U4.1 to U4.4 and U4.5 to U4.7.

### 7.4 Recommended order

The plan has about 35 tasks. Not all of them carry the same value, so they are done in two releases.

1. **First release:** phase 1 (U1.1 to U1.4), phase 2 (U2.1 to U2.3), the exercise workspace and feedback panel (U3.4, U3.5), and the core of the simulator (U4.1 to U4.4). This changes what every learner sees on every visit: the look, the navigation, the first screen, the exercise and the booking workspace. Then U6.1 and U6.2 for these pages only.
2. **Second release:** the lesson stepper and exams (U3.1 to U3.3, U3.6, U3.7), corrections, reconciliation and reports (U4.5 to U4.7), phase 5, and the rest of phase 6.

The service additions in 7.2 follow the tasks that need them: items 1 (for U4.3) and 5 (for U4.1) belong to the first release; items 2 to 4 (U5.1, U3.6, U3.7) and 7 (U4.5) to the second; item 6 stays optional.

---

## 8. Testing and acceptance criteria

### 8.1 Checks on every task

As DEVELOPMENT.md section 10 requires: `pytest`, `ruff check .` and `python scripts/validate_content.py`, with the real results reported. Baseline after phase 0: 90 passed, clean, 0 problems. Since the history cleanup, `python scripts/provenance_audit.py` also runs before every push (or through the optional `.githooks/pre-push`). The smoke test already loads every page in both languages and fails on any `t()` string without English, so it covers every new string automatically. Pages and components get no new tests unless the owner decides otherwise (decision D2).

### 8.2 Accounting invariance

The redesign must leave every figure unchanged. Verified at the end of each phase and in U6.2 by:

1. `git diff --stat 7328c11 -- src/ra/core src/ra/learning src/ra/simulator src/ra/llm content tests/test_core.py tests/test_recipes.py tests/hand_calculated_month.md` prints nothing. (The first version of the plan named `b013cc7`, which the history cleanup removed; phase 0 touches none of these paths, so `7328c11` is the baseline.)
2. `pytest` still passes all 90 existing tests, and no existing test was changed.
3. `scripts/validate_content.py` reports the same counts and 0 problems.
4. `python scripts/simulate_month.py` and `python scripts/simulate_month.py --manad 2026-02` pass, which books both months through the service layer and checks every booking, the råbalans, the balansräkning and the bank differences.
5. Each service addition in 7.2 is shown to return only fields copied from existing data or built by existing engine functions; the diff of `src/ra/services` is listed in the final report line by line.

### 8.3 Visual and accessibility checks

* Screenshots at 1440, 1024, 768 and 390 pixels, both languages, new and seeded learner, compared with the before set.
* No horizontal page scroll at 390 pixels; wide tables scroll inside their own container with the first column visible.
* Contrast of every text token 4.5 or more, control borders 3 or more (table in 5.1, recomputed if a token changes).
* Keyboard: every action reachable with Tab, visible focus, the voucher grid usable with Enter as today.
* Every status readable without colour; every progress bar has text and `role="progressbar"` with values.

### 8.4 Acceptance criteria (from the brief, section 11)

| Criterion | How it is shown |
|---|---|
| Consistent visual language on every page | Screenshot set; no hex colour outside the token block |
| Juridikverkstan's editorial philosophy | Parchment background, serif headings and reading text, restrained colour, one primary action per view |
| Learning process easy to understand | Lesson stepper with states; exercise workspace with fixed regions |
| Exercise workspace feels professional | Voucher with account, name, debet, kredit, totals footer and live balance |
| Simulator feels like accounting software | Overview strip, inbox with filters and amounts, booking workspace, correction panel, report tables |
| Reports easy to read | Section and subtotal rows, right aligned mono amounts, explanations, print layout |
| Competency development visible | Matrix with bars, next repetition, role targets |
| Navigation accessible | Active state with `aria-current`, focus styles, keyboard path |
| Swedish and English work | Smoke test plus screenshots in both languages |
| Mobile practical | 390 pixel screenshots, stacked workspace, no page level horizontal scroll |
| Accounting unchanged | Section 8.2 |
| Existing tests pass | Section 8.1 |
| UI tests | Per decision D2 |

---

## 9. Decisions for the owner

These are points where the brief and the project rules differ, or where the brief leaves a real choice. The plan's default is given for each, so work can start on phase 1 while they are open.

* **D1. Service additions.** Approve, strike or postpone items 1 to 7 in section 7.2. Default: approve 1 to 5 and 7, postpone 6 (the heatmap ships with right and wrong only).
* **D2. UI tests.** The brief asks for new UI tests covering important components and interactions. DEVELOPMENT.md section 10 says no tests for pages or components and asks not to expand testing unasked. Options: (a) keep the policy and rely on the smoke test plus screenshots; (b) add one small test file that checks token contrast and that every new component escapes its input, as Juridikverkstan's `test_ui.py` does. Default: (a) until the owner chooses.
* **D3. Glyphs.** Replace ★ ☆ ○ ◐ ● with CSS status marks and keep ✓ and ✗ beside words, as in 5.4. Default: yes.
* **D4. Fonts.** Use a system serif for headings and reading text, as the brief suggests, rather than adding a serif font file. Default: system serif, which means the serif differs slightly between Windows, macOS and phones.
* **D5. Effective dates in the Regelbibliotek.** The brief asks to show effective dates. The rule entries have a source and a check date but no effective date field, and adding one means checking each of the 22 entries against its official source (DEVELOPMENT.md rule 2). Default: show the check date prominently now and treat effective dates as a separate content task.
* **D6. Account balance waterfall.** Default: deferred, as in section 6.
* **D7. Screenshots in the README.** The changelog notes that an earlier screenshot table was removed because the images were never added. Default: add a small set from phase 6 if the owner wants them.
* **D8. Streamlit version.** The plan styles Streamlit internals, and `pyproject.toml` allowed any Streamlit from 1.60, so a deploy could install a release the plan was never checked on. Decided in phase 0: pinned to `~=1.68.0` (1.68 patch releases only), the version the plan was audited on. The owner can widen it later as its own task (section 7.3).
* **D9. Lesson stepper and typed input.** Showing one step at a time loses typed but unsubmitted input when the learner leaves a step (U3.2). Options: (a) accept it, with a short note under the step navigation; (b) keep `st.tabs` and restyle them, adding the done marks to the tab labels and the Föregående and Nästa steg buttons at the end of each tab, which keeps the input but keeps horizontal tab scrolling on a phone and departs from section 4.3. Default: (a), as section 7.3 already assumes; the stepper is in the second release (7.4), so the owner can choose before it starts.

---

## 10. Related work outside this plan

The redesign makes the app look finished, but these items decide whether it is finished. They are not part of this plan, and none blocks phase 1. They are listed so they are not lost; each becomes its own task with its own id.

**Before launch**

* **Deployment.** The README still says "adressen läggs in vid lanseringen". The app is not deployed, the end to end check against Supabase PostgreSQL has not been done (methodology 6.8), and the repository secret `APP_URL` is not set, so every `keep_warm.yml` run so far has done nothing.
* **Keep warm.** GitHub delays scheduled workflows: the job fired one to three times a day instead of every 15 minutes. Supabase's free tier also pauses a project after a week without activity. An external uptime check, or accepting cold starts, is more reliable than the workflow.
* **`REPORT_EMAIL`.** Not set, so learners without a GitHub account have no way to report an error.
* **Content review by a qualified accountant.** Methodology 6.2 states that the review was done by an AI assistant acting as the owner. For an app that teaches accounting, this is the largest credibility gap.
* **BAS.** The question about educational use of the kontoplan is still open (methodology 6.8).

**Operations**

* **Rule and rate check in January 2027.** Methodology 2.10 promises a check every January and July. `content/parametrar.yaml` needs the 2027 figures where they change, and the 2026 figures written in lesson text are updated by hand (methodology 6.2). A scheduled workflow that opens an issue on 1 January and 1 July would make the routine visible.
* **Database.** The cleanup of learners inactive for 18 months was not built; there is no migration tool (methodology 3.3 says to add one when the schema first changes after launch); there is no backup routine for the free Supabase tier.
* **CI.** Running `scripts/simulate_month.py` for both months in CI would guard the whole booking path at almost no cost. It is a script, not a new test, but it is listed here because the testing policy asks not to expand checks unasked.

**Features (roadmap, methodology 2.10), in order of value**

1. Bokslut with bokslutsverifikationer, which removes the largest simplification in the reports (methodology 6.3).
2. SIE export of the learner's own month.
3. Kundreskontra and leverantörsreskontra.
4. Kassaflödesanalys and nyckeltal, or omvänd betalningsskyldighet for byggtjänster.
