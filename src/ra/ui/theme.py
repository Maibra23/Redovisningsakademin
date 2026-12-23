"""Design system: tokens, global CSS and the basic display components.

Call apply_theme() right after st.set_page_config(). Every colour, font, size and
space is a CSS variable in the :root block built from TOKENS; the rules below it
use only var(--...), so no colour value appears outside TOKENS. The same palette
is in .streamlit/config.toml for Streamlit's own widgets; change both together.
Every component escapes its text before building HTML, so no text is ever
rendered as markup. CSS classes use the "ra-" prefix.
"""

from collections.abc import Sequence
from html import escape

import streamlit as st
from streamlit.delta_generator import DeltaGenerator

from ra.ui.i18n import t

# Contrast against the background they are used on is in docs/METHODOLOGY.md
# section 2.8; tests/test_design_tokens.py checks that every text colour is 4.5 to 1 or
# more. docs/design/tokens.json holds the same colours for the mockups.
TOKENS: dict[str, str] = {
    # The desk: surfaces, ink and the three colours that mean something
    "skrivbord": "#D9DEE4",
    "inkorg": "#C9CED6",
    "papper": "#FFFFFF",
    "toppfalt": "#161D29",
    "toppfalt-ink": "#E5E8EC",
    "toppfalt-muted": "#AEB5C0",
    "flik": "#3A4352",
    "ink": "#161D29",
    "ink-2": "#444E5C",
    "ink-3": "#59626F",
    "ink-inkorg": "#2E3642",
    "stampel": "#2B3990",
    "stampel-ljus": "#E9EBF5",
    "rattelse": "#A3302A",
    "lapp": "#FFF8F6",
    "lapp-line": "#E3C3BE",
    "bokford": "#2C6A44",
    "bokford-ljus": "#EFF5F1",
    "varning": "#6F5410",
    "varning-ljus": "#FFF8E1",
    "streckad": "#9BA3AF",
    "tabell-line": "#D8DCE2",
    # What the rules below use, named after the use
    "bg": "var(--skrivbord)",
    "panel": "var(--papper)",
    "sunken": "var(--toppfalt-ink)",
    "muted": "var(--ink-3)",
    "blue": "var(--stampel)",
    "blue-bg": "var(--stampel-ljus)",
    "line": "var(--inkorg)",
    "control-line": "#6B7380",
    "success": "var(--bokford)",
    "success-bg": "var(--bokford-ljus)",
    "warning": "var(--varning)",
    "warning-bg": "var(--varning-ljus)",
    "error": "var(--rattelse)",
    "error-bg": "var(--lapp)",
    # Activity heatmap: more answers, darker blue; the text summary carries the figures
    "heat-0": "var(--papper)",
    "heat-1": "#B9BFDF",
    "heat-2": "#7480BC",
    "heat-3": "var(--stampel)",
    # Charts: blue lifts a result, grey lowers it, ink is a subtotal; every bar has
    # its amount in text beside it, so colour is never the only signal
    "chart-up": "var(--stampel)",
    "chart-down": "var(--control-line)",
    "chart-total": "var(--ink)",
    # Type
    "font-sans": '"Atkinson Hyperlegible Next", system-ui, sans-serif',
    "font-mono": '"Atkinson Hyperlegible Mono", ui-monospace, monospace',
    "fs-doc": "34px",
    "fs-title": "30px",
    "fs-section": "22px",
    "fs-card": "18px",
    "fs-read": "16.5px",
    "fs-ui": "16px",
    "fs-meta": "14px",
    "fs-label": "12px",
    "caps": "1.2px",
    "read-width": "46rem",
    # Space, radius (paper has almost none), the top bar's height, the room kept free for
    # Streamlit Cloud's own links, shadow
    "s1": "4px",
    "s2": "8px",
    "s3": "12px",
    "s4": "16px",
    "s5": "24px",
    "s6": "32px",
    "s7": "48px",
    "r1": "6px",
    "r2": "2px",
    "bar": "56px",
    "cloud": "130px",
    "shadow": "0 1px 2px rgba(22, 29, 41, 0.10)",
    "shadow-doc": "0 18px 40px rgba(22, 29, 41, 0.18)",
}

KPI_VARIANTS = ("default", "success", "danger", "warning")
NOTICE_KINDS = ("info", "success", "warning", "error")
STATUS_KINDS = ("done", "mastered", "active", "open", "due", "error")

_FONT_RANGE = (
    "U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, "
    "U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, "
    "U+2212, U+2215, U+FEFF, U+FFFD"
)
_FONTS = (("Atkinson Hyperlegible Next", 400), ("Atkinson Hyperlegible Next", 700),
          ("Atkinson Hyperlegible Next", 800), ("Atkinson Hyperlegible Mono", 400),
          ("Atkinson Hyperlegible Mono", 700))


def _font_face(family: str, weight: int) -> str:
    file_name = f"{family.replace(' ', '')}-{weight}.woff2"
    return (
        f"@font-face {{ font-family: '{family}'; font-style: normal; "
        f"font-weight: {weight}; font-display: swap; "
        f"src: url(/app/static/fonts/{file_name}) format('woff2'); "
        f"unicode-range: {_FONT_RANGE}; }}"
    )


# Self-hosted fonts in static/fonts, served by Streamlit static serving:
# no third-party font request, so no visitor address leaves the app.
FONT_CSS: str = "\n".join(_font_face(family, weight) for family, weight in _FONTS)

ROOT_CSS: str = ":root {\n" + "\n".join(
    f"    --{name}: {value};" for name, value in TOKENS.items()) + "\n}"

GLOBAL_CSS: str = """
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
div[data-testid="stDecoration"] {display: none;}

/* --- Accessibility: visible focus, reduced motion --- */
:focus-visible { outline: 2px solid var(--blue); outline-offset: 2px; }
@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {
        animation-duration: 0.01ms !important;
        animation-iteration-count: 1 !important;
        transition-duration: 0.01ms !important;
        scroll-behavior: auto !important;
    }
}

/* --- Page header: eyebrow, title, lead --- */
.ra-header { margin: 0 0 var(--s5) 0; }
.ra-eyebrow {
    font-family: var(--font-sans);
    font-size: var(--fs-label);
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: var(--caps);
    color: var(--blue);
    margin-bottom: var(--s1);
}
.ra-header h1 {
    font-size: var(--fs-title);
    font-weight: 800;
    line-height: 1.25;
    color: var(--ink);
    margin: 0 0 var(--s2) 0;
    padding: 0;
}
.ra-lead { font-size: 16px; line-height: 1.55; color: var(--muted); max-width: var(--read-width); }
.ra-help { margin: 0; padding-left: 20px; font-size: var(--fs-ui); line-height: 1.6;
           color: var(--ink); }
.ra-help li { margin-bottom: var(--s1); }

/* --- Section heading --- */
.ra-section { display: flex; align-items: baseline; justify-content: space-between;
              gap: var(--s3); flex-wrap: wrap; margin: var(--s6) 0 var(--s3) 0; }
.ra-section h2 {
    font-size: var(--fs-section);
    font-weight: 800;
    line-height: 1.3;
    color: var(--ink);
    margin: 0;
    padding: 0;
}
.ra-section-meta { font-size: var(--fs-meta); color: var(--muted); }

/* --- Card --- */
.ra-card {
    background: var(--panel);
    border: 1px solid var(--line);
    border-radius: var(--r2);
    padding: var(--s5);
    margin-bottom: var(--s5);
}
.ra-card h3 {
    font-size: var(--fs-card);
    font-weight: 800;
    color: var(--ink);
    margin: 0 0 var(--s2) 0;
    padding: 0;
}
.ra-card p { font-size: var(--fs-ui); line-height: 1.6; color: var(--ink); margin: 0; }

/* --- KPI tile: the label carries the meaning, the value stays modest --- */
.ra-kpi {
    background: var(--panel);
    border: 1px solid var(--line);
    border-radius: var(--r2);
    padding: var(--s3) var(--s4);
    margin-bottom: var(--s4);
}
.ra-kpi.variant-success { border-left: 3px solid var(--success); }
.ra-kpi.variant-danger  { border-left: 3px solid var(--error); }
.ra-kpi.variant-warning { border-left: 3px solid var(--warning); }
.ra-kpi-label {
    font-size: var(--fs-label);
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: var(--caps);
    color: var(--muted);
    margin-bottom: var(--s1);
}
.ra-kpi-value {
    font-size: 20px;
    font-weight: 700;
    color: var(--ink);
    line-height: 1.25;
    overflow-wrap: anywhere;
}
.ra-kpi-note { font-size: var(--fs-meta); color: var(--muted); margin-top: var(--s1); }

.ra-kpi-row { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: var(--s3);
              margin-bottom: var(--s3); }
.ra-kpi-row .ra-kpi { margin-bottom: 0; }
.ra-kpi-row.cols-3 { grid-template-columns: repeat(3, minmax(0, 1fr)); }
@media (max-width: 767.98px) {
    .ra-kpi-row, .ra-kpi-row.cols-3 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .ra-kpi-value { font-size: 17px; hyphens: auto; }
    .ra-kpi-row .ra-kpi { padding: var(--s3); }
}

/* --- Hero: the one recommended next step --- */
.st-key-ra-hero { background: var(--panel); border-left: 3px solid var(--blue) !important;
                  box-shadow: var(--shadow); }
.st-key-ra-ways { margin-bottom: var(--s3); }
.ra-hero-label { font-size: var(--fs-label); font-weight: 700; text-transform: uppercase;
                 letter-spacing: var(--caps); color: var(--blue); margin-bottom: var(--s1); }
.ra-hero h2 { font-size: var(--fs-section); font-weight: 800;
              line-height: 1.3; color: var(--ink); margin: 0 0 var(--s2) 0; padding: 0; }
.ra-hero p { font-size: 16px; line-height: 1.55; color: var(--ink); margin: 0;
             max-width: var(--read-width); }

/* --- Activity heatmap: weeks as columns, Monday at the top --- */
.ra-heat { display: flex; flex-direction: column; gap: var(--s3); margin-bottom: var(--s4); }
.ra-heat-grid { display: grid; grid-template-rows: repeat(7, 20px); grid-auto-flow: column;
                grid-auto-columns: 20px; gap: 4px; }
.ra-heat-cell { border-radius: 4px; background: var(--heat-0); position: relative;
                width: 20px; height: 20px; }
.ra-heat-cell.l1 { background: var(--heat-1); }
.ra-heat-cell.l2 { background: var(--heat-2); }
.ra-heat-cell.l3 { background: var(--heat-3); }
.ra-heat-cell.pad { background: transparent; }
.ra-heat-cell.wrong::after { content: ""; position: absolute; left: 6px; top: 6px;
                             width: 8px; height: 8px; border-radius: 50%;
                             background: var(--error); box-shadow: 0 0 0 2px var(--panel); }
.ra-heat-summary { font-size: var(--fs-ui); color: var(--ink); margin: 0; }
.ra-heat-legend { display: flex; align-items: center; gap: var(--s2); flex-wrap: wrap;
                  font-size: var(--fs-meta); color: var(--muted); }
.ra-heat-legend .ra-heat-cell { display: inline-block; flex: none; }
.ra-heat-legend .ra-heat-gap { width: var(--s3); }

/* --- Stat strip: a quiet row of label and value pairs --- */
.ra-stats { display: flex; flex-wrap: wrap; gap: var(--s2) var(--s6);
            padding: var(--s3) 0; border-top: 1px solid var(--line); }
.ra-stat { display: flex; flex-direction: column; min-width: 8rem; }
.ra-stat-label { font-size: var(--fs-label); font-weight: 700; text-transform: uppercase;
                 letter-spacing: var(--caps); color: var(--muted); }
.ra-stat-value { font-size: var(--fs-ui); font-weight: 700; color: var(--ink); }

/* --- Amounts: tabular figures, right aligned --- */
.ra-amount {
    font-family: var(--font-mono);
    font-variant-numeric: tabular-nums;
    text-align: right;
}
.ra-kpi-value.ra-amount { text-align: left; }

/* --- Notice: info, success, warning, error; the text carries the meaning --- */
.ra-notice, .ra-info {
    font-size: var(--fs-ui);
    line-height: 1.6;
    color: var(--ink);
    background: var(--blue-bg);
    border-left: 3px solid var(--blue);
    border-radius: 0 var(--r1) var(--r1) 0;
    padding: var(--s3) var(--s4);
    margin-bottom: var(--s5);
}
.ra-notice.success { background: var(--success-bg); border-left-color: var(--success); }
.ra-notice.warning { background: var(--warning-bg); border-left-color: var(--warning); }
.ra-notice.error { background: var(--error-bg); border-left-color: var(--error); }
.ra-notice a, .ra-info a { color: var(--blue); }

/* --- Status mark: a CSS shape beside a word, never colour alone --- */
.ra-status { display: inline-flex; align-items: center; gap: 6px; font-size: var(--fs-meta);
             color: var(--ink); white-space: nowrap; }
.ra-status-shape { width: 10px; height: 10px; flex: none; border-radius: 50%;
                   box-sizing: border-box; }
.ra-status.done .ra-status-shape { background: var(--success); }
.ra-status.mastered .ra-status-shape {
    background: var(--success);
    box-shadow: 0 0 0 2px var(--panel), 0 0 0 3px var(--success);
}
.ra-status.active .ra-status-shape {
    border: 2px solid var(--blue);
    background: linear-gradient(90deg, var(--blue) 50%, transparent 50%);
}
.ra-status.open .ra-status-shape { border: 2px solid var(--control-line); }
.ra-status.due .ra-status-shape { background: var(--warning); border-radius: 2px;
                                  transform: rotate(45deg); width: 9px; height: 9px; }
.ra-status.error .ra-status-shape { background: var(--error); border-radius: 2px; }

/* --- Progress bar: text and role="progressbar" with values --- */
.ra-progress { margin: 0 0 var(--s3) 0; }
.ra-progress-head { display: flex; justify-content: space-between; gap: var(--s3);
                    font-size: var(--fs-meta); margin-bottom: var(--s1); }
.ra-progress-label { color: var(--ink); }
.ra-progress-count { color: var(--muted); white-space: nowrap;
                     font-variant-numeric: tabular-nums; }
.ra-progress-track { height: 8px; background: var(--line); border-radius: 4px;
                     overflow: hidden; }
.ra-progress-fill { height: 100%; background: var(--blue); border-radius: 4px; }

/* --- Empty state --- */
.ra-empty { border: 1px dashed var(--control-line); border-radius: var(--r2);
            padding: var(--s5); margin-bottom: var(--s4); background: var(--panel); }
.ra-empty h3 { font-size: var(--fs-card); font-weight: 800;
               color: var(--ink); margin: 0 0 var(--s1) 0; padding: 0; }
.ra-empty p { font-size: var(--fs-ui); color: var(--muted); margin: 0; }

/* --- Reading text and muted notes --- */
.ra-lesson-text {
    font-size: var(--fs-read);
    line-height: 1.65;
    color: var(--ink);
    max-width: var(--read-width);
    margin: 0 0 var(--s2) 0;
}
.ra-muted { font-size: var(--fs-meta); color: var(--muted); }

/* --- Document (underlag) --- */
.ra-doc {
    background: var(--panel);
    border: 1px solid var(--line);
    border-radius: var(--r1);
    padding: var(--s5);
    margin-bottom: var(--s4);
    box-shadow: var(--shadow);
}
.ra-doc-head { display: flex; justify-content: space-between; gap: var(--s4); flex-wrap: wrap; }
.ra-doc-kind {
    font-size: var(--fs-label);
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: var(--caps);
    color: var(--muted);
}
.ra-doc-title { font-size: var(--fs-card); font-weight: 800;
                color: var(--ink); }
.ra-doc-meta { font-size: var(--fs-meta); color: var(--muted); text-align: right; }
.ra-doc-text { font-size: var(--fs-meta); color: var(--muted); margin: var(--s3) 0 0 0; }

/* --- Tables: verifikation, document rows, kontoutdrag --- */
.ra-table { width: 100%; border-collapse: collapse; margin-top: var(--s3);
            font-size: 14px; background: var(--papper); }
.ra-table th {
    text-align: left;
    font-size: var(--fs-label);
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: var(--caps);
    color: var(--muted);
    border-bottom: 1px solid var(--control-line);
    padding: 6px 8px;
}
.ra-table td { padding: 6px 8px; border-bottom: 1px solid var(--tabell-line); color: var(--ink); }
.ra-table th.ra-amount, .ra-table td.ra-amount { text-align: right; white-space: nowrap; }
/* A wide table scrolls inside its own box instead of widening the page: the table is a
   scrolling block and the body the browser always inserts lays out the rows. */
.ra-table { display: block; overflow-x: auto; }
.ra-table > tbody, .ra-table > thead { display: table; width: 100%; border-collapse: collapse; }
@media (max-width: 767.98px) {
    .ra-doc { padding: var(--s3); }
    .ra-doc-meta { text-align: left; }
    .ra-table { font-size: 13px; }
    .ra-table th, .ra-table td { padding: 6px 4px; }
}
.ra-table tr.ra-total td { font-weight: 700; border-bottom: none; }
.ra-hidden-amount { color: var(--warning); font-weight: 700; }

/* --- Balance indicator: colour always with text and a sign --- */
.ra-balance {
    font-size: var(--fs-meta);
    font-weight: 700;
    padding: var(--s2) var(--s3);
    border-radius: 0 var(--r1) var(--r1) 0;
    margin: var(--s2) 0 var(--s4) 0;
    border-left: 3px solid var(--control-line);
    color: var(--muted);
    background: var(--bg);
}
.ra-balance.ok { color: var(--success); border-color: var(--success);
                 background: var(--success-bg); }
.ra-balance.off { color: var(--error); border-color: var(--error); background: var(--error-bg); }

/* --- Row reasons under a worked example --- */
.ra-reasons { margin: var(--s1) 0 var(--s3) 0; padding-left: 20px; font-size: var(--fs-ui);
              line-height: 1.6; color: var(--ink); }
.ra-reasons li { margin-bottom: 6px; }
.ra-form-row { font-size: var(--fs-ui); font-variant-numeric: tabular-nums; }

/* --- T-konton: debet left, kredit right --- */
.ra-t-grid { display: flex; flex-wrap: wrap; gap: var(--s4) var(--s5);
             margin: var(--s3) 0 var(--s4) 0; }
.ra-t { flex: 1 1 220px; max-width: 320px; font-size: 14px; }
.ra-t-title {
    text-align: center; font-weight: 700; padding-bottom: var(--s1);
    border-bottom: 2px solid var(--ink); color: var(--ink);
}
.ra-t-body { display: flex; min-height: 48px; }
.ra-t-side { flex: 1; padding: var(--s1) var(--s2); }
.ra-t-right { border-left: 2px solid var(--ink); }
.ra-t-label { font-size: var(--fs-label); text-transform: uppercase; letter-spacing: var(--caps);
              color: var(--muted); }
.ra-t-right .ra-t-label { text-align: right; }
.ra-t-amount { text-align: right; white-space: nowrap; font-family: var(--font-mono);
               color: var(--ink); }
.ra-t-sum { border-top: 1px solid var(--line); font-weight: 700; margin-top: 2px; }

/* --- Exercise workspace: task, source, answer, support, actions, feedback --- */
.ra-region {
    font-size: var(--fs-label);
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: var(--caps);
    color: var(--muted);
    border-top: 1px solid var(--line);
    padding-top: var(--s3);
    margin-top: var(--s3);
}
.ra-task { font-size: var(--fs-read); line-height: 1.6;
           color: var(--ink); max-width: var(--read-width); margin: 0; }

/* --- Lesson list: one row per lesson, the whole row opens it --- */
[class*="st-key-ra-lessonlist"] { gap: 0 !important; margin-top: var(--s2);
                                  border-top: 1px solid var(--line); }
[class*="st-key-ra-lessonlist"] [data-testid="stButton"] button {
    justify-content: flex-start;
    text-align: left;
    width: 100%;
    min-height: 44px;
    padding: var(--s2) var(--s2);
    border-bottom: 1px solid var(--line);
    border-radius: 0;
}
[class*="st-key-ra-lessonlist"] [data-testid="stButton"] button > div {
    justify-content: flex-start;
}
[class*="st-key-ra-lessonlist"] [data-testid="stButton"] button:hover { background: var(--panel); }

/* --- Exam: question navigator and item headings; the scroll margin keeps a heading
   clear of Streamlit's fixed header after a jump --- */
.ra-qnav { display: flex; flex-wrap: wrap; align-items: center; gap: var(--s2);
           margin: var(--s2) 0 var(--s3) 0; }
.ra-qnav-label { font-size: var(--fs-meta); color: var(--muted); margin-right: var(--s1); }
.ra-qnav a { display: inline-flex; align-items: center; justify-content: center;
             min-width: 36px; height: 36px; border: 1px solid var(--control-line);
             border-radius: var(--r1); background: var(--panel); color: var(--blue);
             font-weight: 700; text-decoration: none; font-variant-numeric: tabular-nums; }
.ra-qnav a:hover { background: var(--blue-bg); }
.ra-qitem { font-size: var(--fs-card); font-weight: 800;
            color: var(--ink); scroll-margin-top: calc(var(--bar) + var(--s4)); }

/* --- Repetition planner: today, then a timeline of the next six days --- */
.ra-plan { list-style: none; margin: 0; padding: 0; border-top: 1px solid var(--line); }
.ra-plan-day { display: grid; grid-template-columns: 11rem 1fr; gap: var(--s3);
               padding: var(--s3) 0; border-bottom: 1px solid var(--line); }
.ra-plan-date { font-weight: 700; color: var(--ink); }
.ra-plan-day .ra-muted { margin: 0; }
.ra-plan-list { list-style: none; margin: var(--s2) 0 0 0; padding: 0; }
.ra-plan-day .ra-plan-list { margin: 0; }
.ra-plan-list li { display: flex; justify-content: space-between; gap: var(--s3);
                   flex-wrap: wrap; padding: 2px 0; }
.ra-plan-skill { color: var(--ink); }
.ra-plan-reps { color: var(--muted); font-size: var(--fs-meta); }
.ra-plan, .ra-plan-list { padding-left: 0 !important; }
.ra-plan li, .ra-plan-list li { margin: 0 !important; }
@media (max-width: 767.98px) {
    .ra-plan-day { grid-template-columns: 1fr; gap: var(--s1); }
}

/* --- Accounting equation strip --- */
.ra-equation { display: flex; align-items: center; gap: var(--s4); flex-wrap: wrap;
               background: var(--panel); border: 1px solid var(--line);
               border-radius: var(--r2); padding: var(--s3) var(--s4); margin: var(--s2) 0; }
.ra-equation-side { display: flex; flex-direction: column; gap: 2px; }
.ra-equation-label { font-size: var(--fs-label); font-weight: 700; text-transform: uppercase;
                     letter-spacing: var(--caps); color: var(--muted); }
.ra-equation .ra-amount { font-size: 18px; font-weight: 700; color: var(--ink); text-align: left; }
.ra-equation-sign { font-size: 28px; color: var(--muted); }

/* --- Totals footer under the verifikation grid. The grid gives the row marker 34px,
   konto 400px and debet and kredit 200px each (less in the narrower grids), and shares the
   extra width equally, so the footer's columns follow the same rule; voucher.py sets the
   columns of a narrower grid inline. On a phone the grid scrolls sideways and the footer
   is hidden; the balance sentence below still states both totals. --- */
.ra-grid-totals { display: grid;
                  grid-template-columns: 34px calc(400px + (100% - 834px) / 3) 1fr 1fr;
                  border: 1px solid var(--line); border-top: 2px solid var(--ink);
                  background: var(--panel); font-size: 14px; margin-top: -8px; }
.ra-grid-totals > span { padding: 6px 8px; }
.ra-grid-totals .ra-grid-totals-label { font-weight: 700; color: var(--ink); }
.ra-grid-totals .ra-amount { font-weight: 700; color: var(--ink); white-space: nowrap; }
@media (max-width: 767.98px) { .ra-grid-totals { display: none; } }

/* --- Simulator: one bar with the name, the view switch and the help --- */
.st-key-ra-simbar { gap: var(--s3) var(--s5); }
.st-key-ra-simbar h1 { font-size: 20px; font-weight: 800; line-height: 1.3; margin: 0;
                       padding: 0; color: var(--ink); }

/* --- The desk: the tray, the document and the konteringsstämpel beside each other --- */
[data-testid="stMainBlockContainer"]:has(.st-key-ra-desk) { max-width: none; }
.st-key-ra-desk > [data-testid="stLayoutWrapper"] > [data-testid="stHorizontalBlock"],
.st-key-ra-work > [data-testid="stLayoutWrapper"] > [data-testid="stHorizontalBlock"] {
    display: grid;
    gap: 20px;
    align-items: start;
}
.st-key-ra-desk > [data-testid="stLayoutWrapper"] > [data-testid="stHorizontalBlock"] {
    grid-template-columns: 270px minmax(0, 1fr);
}
.st-key-ra-work > [data-testid="stLayoutWrapper"] > [data-testid="stHorizontalBlock"] {
    grid-template-columns: minmax(0, 1fr) 470px;
}
.st-key-ra-desk > [data-testid="stLayoutWrapper"] > [data-testid="stHorizontalBlock"]
    > [data-testid="stColumn"],
.st-key-ra-work > [data-testid="stLayoutWrapper"] > [data-testid="stHorizontalBlock"]
    > [data-testid="stColumn"] { width: auto; min-width: 0; }
/* The document stays in view while the reader works down a long slip beside it */
@media (min-width: 1360px) {
    .st-key-ra-work > [data-testid="stLayoutWrapper"] > [data-testid="stHorizontalBlock"]
        > [data-testid="stColumn"]:first-child { position: sticky;
                                                 top: calc(var(--bar) + 20px); }
}
@media (max-width: 1359.98px) {
    .st-key-ra-work > [data-testid="stLayoutWrapper"] > [data-testid="stHorizontalBlock"] {
        grid-template-columns: minmax(0, 1fr);
    }
}
@media (max-width: 899.98px) {
    .st-key-ra-desk > [data-testid="stLayoutWrapper"] > [data-testid="stHorizontalBlock"] {
        grid-template-columns: minmax(0, 1fr);
    }
}

/* The tray: a slip for each document that needs work, then those to come */
.st-key-ra-tray { background: var(--inkorg); border-radius: 6px; padding: 14px; gap: var(--s2);
                  box-shadow: inset 0 2px 6px rgba(0, 0, 0, 0.12); }
.ra-tray-head { display: flex; justify-content: space-between; align-items: baseline;
                gap: var(--s2); }
.ra-tray-head h2, .ra-tray-serie { font-size: var(--fs-label); font-weight: 700; margin: 0;
                                   padding: 0; text-transform: uppercase; line-height: 1.5;
                                   letter-spacing: var(--caps); color: var(--ink); }
.ra-tray-head span { font-family: var(--font-mono); font-size: 12px; color: var(--ink-inkorg); }
.st-key-ra-tray [data-testid="stButton"] button {
    justify-content: flex-start;
    text-align: left;
    padding: 10px 12px;
    background: var(--papper);
    border: 1px solid var(--inkorg);
    border-radius: 3px;
    color: var(--ink);
    box-shadow: var(--shadow);
    transform: rotate(-0.6deg);
}
.st-key-ra-tray [data-testid="stElementContainer"]:nth-child(even) button {
    transform: rotate(0.4deg);
}
.st-key-ra-tray [data-testid="stButton"] button > div { justify-content: flex-start; }
.st-key-ra-tray [data-testid="stButton"] button:hover { border-color: var(--stampel); }
.st-key-ra-tray [data-testid="stBaseButton-primary"] {
    border-color: var(--stampel) !important;
    box-shadow: 0 0 0 1px var(--stampel), var(--shadow) !important;
}
.st-key-ra-tray [data-testid="stButton"] code {
    background: none;
    color: var(--ink-2);
    padding: 0 6px 0 0;
    font-family: var(--font-mono);
    font-size: 12px;
}
.st-key-ra-tray [data-testid="stButton"] strong { display: block; font-size: 14.5px;
                                                  line-height: 1.35; }
.ra-coming { list-style: none; margin: 0 !important; padding: 0 !important; display: grid;
             gap: var(--s2); }
.ra-coming li { margin: 0 !important; padding: 10px 12px; border-radius: 3px; font-size: 14.5px;
                font-weight: 500; line-height: 1.35; color: var(--ink-inkorg);
                background: color-mix(in srgb, var(--papper) 45%, var(--inkorg)); }
.ra-coming li:nth-child(odd) { transform: rotate(-0.3deg); }
.ra-coming li:nth-child(even) { transform: rotate(0.5deg); }
.ra-slip-when { display: flex; justify-content: space-between; font-family: var(--font-mono);
                font-size: 12px; }
.ra-coming-more, .ra-tray-text, .ra-tray-count { font-size: 13px; line-height: 1.5; margin: 0;
                                                 color: var(--ink-inkorg); }
.ra-coming-more { margin-top: var(--s2); }
.ra-tray-text { margin-top: var(--s3); padding-top: var(--s3);
                border-top: 1px solid var(--streckad); }
.ra-tray-serie { margin: var(--s4) 0 var(--s2) 0; }
.ra-squares { display: flex; flex-wrap: wrap; gap: 4px; margin-bottom: var(--s2); }
.ra-squares i { width: 13px; height: 13px; border-radius: 2px; box-sizing: border-box;
                border: 1.5px solid var(--control-line); }
.ra-squares i.on { background: var(--stampel); border-color: var(--stampel); }
@media (max-width: 899.98px) { .ra-coming, .ra-coming-more { display: none; } }

/* The document: a sheet torn along its perforated top edge */
.ra-paper { background: radial-gradient(circle at 7px 0, var(--bg) 5px, transparent 5.5px)
                        0 0 / 14px 12px repeat-x, var(--papper);
            border-radius: 2px; box-shadow: var(--shadow-doc); padding: 30px 40px 36px 40px; }
.ra-paper-head { display: flex; justify-content: space-between; gap: var(--s4); }
.ra-paper-kind { font-size: var(--fs-label); font-weight: 700; text-transform: uppercase;
                 letter-spacing: var(--caps); color: var(--ink-2); }
.ra-paper-date { font-family: var(--font-mono); font-size: var(--fs-meta); color: var(--ink-2);
                 white-space: nowrap; }
.ra-paper h2 { font-size: var(--fs-doc); font-weight: 800; line-height: 1.15; color: var(--ink);
               margin: var(--s3) 0 var(--s4) 0; padding: 0; overflow-wrap: break-word; }
.ra-paper-rows { width: 100%; border-collapse: collapse; }
.ra-paper-rows td { padding: 14px 0; border: none; border-bottom: 1px dashed var(--inkorg);
                    font-size: 18px; color: var(--ink); vertical-align: baseline; }
.ra-paper-rows td.ra-amount { font-weight: 700; white-space: nowrap; padding-left: var(--s4); }
.ra-paper-rows tr.ra-total td { font-weight: 700; }
.ra-paper-text { font-size: var(--fs-read); line-height: 1.65; color: var(--ink-2);
                 max-width: var(--read-width); margin: var(--s4) 0 0 0; }
.ra-paper dl { display: grid; grid-template-columns: auto minmax(0, 1fr); gap: 6px var(--s4);
               font-size: 15px; margin: var(--s4) 0 0 0; padding: 0; }
.ra-paper dt { color: var(--ink-2); font-weight: 400; }
.ra-paper dd { margin: 0; color: var(--ink); font-weight: 600; }
.ra-stamp-area { display: flex; flex-direction: column; align-items: center; gap: var(--s3);
                 justify-content: center; min-height: 120px; margin-top: var(--s5);
                 padding: var(--s3); border: 1.5px dashed var(--streckad); border-radius: 6px;
                 text-align: center; }
.ra-stamp-area p { margin: 0; font-size: var(--fs-meta); color: var(--ink-2); }
.ra-stamp { display: inline-flex; flex-direction: column; padding: 6px 18px; border-radius: 6px;
            border: 3px solid var(--bokford); color: var(--bokford); transform: rotate(-7deg); }
.ra-stamp.corrected { border-color: var(--stampel); color: var(--stampel); }
.ra-stamp strong { font-size: 26px; font-weight: 800; letter-spacing: 3px; line-height: 1.2;
                   text-transform: uppercase; }
.ra-stamp span { font-family: var(--font-mono); font-size: 13px; font-weight: 700; }
.ra-stamp.fresh { animation: ra-stamp 180ms ease-in; }
@keyframes ra-stamp { from { transform: rotate(-7deg) scale(1.3); opacity: 0.2; }
                      to { transform: rotate(-7deg) scale(1); opacity: 1; } }
@media (max-width: 767.98px) {
    .ra-paper { padding: 26px var(--s4) var(--s5) var(--s4); }
    .ra-paper h2 { font-size: 26px; }
    .ra-paper-rows td { font-size: 16px; padding: 10px 0; }
}

/* The konteringsstämpel: the frame, the headings and the column lines in stamp ink */
[class*="st-key-ra-stampel"] { background: var(--papper); padding: 14px !important;
                               border: 2px solid var(--stampel) !important;
                               border-radius: 3px !important; gap: var(--s3); }
.ra-stampel-head { display: flex; justify-content: space-between; align-items: baseline;
                   gap: var(--s3); }
.ra-stampel-head h2 { font-size: var(--fs-label); font-weight: 700; text-transform: uppercase;
                      letter-spacing: var(--caps); color: var(--stampel); margin: 0; padding: 0;
                      line-height: 1.5; }
.ra-stampel-head span { font-family: var(--font-mono); font-size: 13px; color: var(--ink-2);
                        white-space: nowrap; }
.ra-stampel-text { font-size: var(--fs-ui); color: var(--ink); margin: 0; }
[class*="st-key-ra-stampel"] .ra-table { margin-top: var(--s2); }
[class*="st-key-ra-stampel"] .ra-table th { color: var(--stampel);
                                            border-bottom: 1.5px solid var(--stampel); }
[class*="st-key-ra-stampel"] .ra-table .ra-amount { border-left: 1.5px solid var(--stampel); }
[class*="st-key-ra-stampel"] .ra-grid-totals { border-top-color: var(--stampel); }
[class*="st-key-ra-stampel"] .ra-balance { margin-bottom: 0; }
/* An exercise with a verifikation: the underlag and the stamp beside each other */
[class*="st-key-ra-kontering"] > [data-testid="stLayoutWrapper"]
    > [data-testid="stHorizontalBlock"] {
    display: grid;
    grid-template-columns: minmax(0, 1fr) 500px;
    gap: 20px;
    align-items: start;
}
[class*="st-key-ra-kontering"] > [data-testid="stLayoutWrapper"]
    > [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] { width: auto; min-width: 0; }
@media (max-width: 1099.98px) {
    [class*="st-key-ra-kontering"] > [data-testid="stLayoutWrapper"]
        > [data-testid="stHorizontalBlock"] { grid-template-columns: minmax(0, 1fr); }
}
.st-key-ra-work [data-testid="stBaseButton-primary"] { min-height: 50px; border-radius: 6px; }

/* --- Simulator: missions, booked verifikationer --- */
.st-key-ra-simhead { background: var(--panel); }
.st-key-ra-simhead .ra-stats { border-top: none; padding-top: 0; }
.ra-mission { padding: var(--s2) 0; }
.ra-mission-head { display: flex; align-items: center; gap: var(--s3); flex-wrap: wrap; }
.ra-mission-no { display: inline-flex; align-items: center; justify-content: center;
                 width: 26px; height: 26px; border-radius: 50%; flex: none;
                 border: 1px solid var(--control-line); font-size: var(--fs-meta);
                 font-weight: 700; color: var(--ink); font-variant-numeric: tabular-nums; }
.ra-mission .ra-muted { margin: var(--s1) 0 0 38px; }
.ra-voucher-head { margin-top: var(--s3); }
.ra-voucher-head p { margin: var(--s1) 0 0 0; font-size: var(--fs-ui); color: var(--ink); }
.ra-voucher-head p.ra-voucher-link { font-size: var(--fs-meta); color: var(--blue);
                                     font-weight: 700; }

/* --- Reports: a sentence on what each is for, section, subtotal and total rows --- */
.ra-report-about { font-size: var(--fs-ui); color: var(--muted); margin: var(--s2) 0 0 0;
                   max-width: var(--read-width); }
.ra-table tr.ra-row-section td { font-size: var(--fs-label); font-weight: 700;
                                 text-transform: uppercase; letter-spacing: var(--caps);
                                 color: var(--muted); background: var(--sunken);
                                 border-bottom: 1px solid var(--line); }
.ra-table tr.ra-row-head td { font-weight: 700; background: var(--sunken); }
.ra-table tr.ra-row-head td:nth-child(-n+2) { white-space: nowrap; }
.ra-table tr.ra-row-subtotal td { font-weight: 700; border-top: 1px solid var(--control-line); }
.ra-table tr.ra-row-total td { font-weight: 700; border-top: 2px solid var(--ink);
                               border-bottom: 3px double var(--ink); }

/* --- Charts: one row per post, a bar on a common scale, the amount in text --- */
.ra-chart { margin: var(--s4) 0; padding: var(--s4); background: var(--panel);
            border: 1px solid var(--line); border-radius: var(--r2); }
.ra-chart figcaption { font-size: var(--fs-card);
                       font-weight: 800; color: var(--ink); margin-bottom: var(--s3); }
.ra-bar-row { display: grid; grid-template-columns: minmax(9rem, 15rem) 1fr minmax(8rem, auto);
              align-items: center; gap: var(--s3); padding: 3px 0; font-size: 14px; }
.ra-bar-label { color: var(--ink); }
.ra-bar-row.total .ra-bar-label, .ra-bar-row.total .ra-bar-amount { font-weight: 700; }
.ra-bar-track { position: relative; height: 18px; }
.ra-bar-zero { position: absolute; top: -3px; bottom: -3px; width: 1px;
               background: var(--control-line); }
.ra-bar { position: absolute; top: 2px; bottom: 2px; min-width: 2px; border-radius: 2px;
          background: var(--chart-up); -webkit-print-color-adjust: exact;
          print-color-adjust: exact; }
.ra-bar-row.down .ra-bar { background: var(--chart-down); }
.ra-bar-row.total .ra-bar { background: var(--chart-total); top: 0; bottom: 0; }
.ra-bar-amount { color: var(--ink); white-space: nowrap; }
.ra-bar-legend { display: flex; flex-wrap: wrap; gap: var(--s2) var(--s4);
                 margin-top: var(--s3); font-size: var(--fs-meta); color: var(--muted); }
.ra-bar-key { display: inline-flex; align-items: center; gap: 6px; }
.ra-bar-key span { width: 12px; height: 12px; border-radius: 2px; background: var(--chart-up);
                   -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.ra-bar-key.down span { background: var(--chart-down); }
.ra-bar-key.total span { background: var(--chart-total); }
@media (max-width: 767.98px) {
    .ra-chart { padding: var(--s3); }
    .ra-bar-row { grid-template-columns: 1fr auto; row-gap: 2px; }
    .ra-bar-track { grid-column: 1 / -1; grid-row: 2; }
}

/* --- Kompetensprofil: role targets and the skill matrix --- */
.ra-roles { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: var(--s4); }
.ra-role { background: var(--panel); border: 1px solid var(--line); border-radius: var(--r2);
           padding: var(--s4); }
.ra-role h3, .ra-subheading { font-size: var(--fs-card);
                              font-weight: 800; color: var(--ink); margin: 0 0 var(--s3) 0;
                              padding: 0; }
.ra-subheading { margin-top: var(--s5); }
.ra-role .ra-muted { margin: 0; }
@media (max-width: 767.98px) { .ra-roles { grid-template-columns: 1fr; } }
.ra-matrix td { vertical-align: middle; }
/* The same column widths in every module's table, so the tables line up */
.ra-matrix > tbody { table-layout: fixed; min-width: 720px; }
.ra-matrix th:nth-child(1) { width: 32%; }
.ra-matrix th:nth-child(2) { width: 13%; }
.ra-matrix th:nth-child(3) { width: 19%; }
.ra-matrix th:nth-child(4) { width: 9%; }
.ra-matrix th:nth-child(5) { width: 13%; }
.ra-matrix th:nth-child(6) { width: 14%; }
.ra-matrix-bar { white-space: nowrap; }
.ra-minibar { display: inline-block; width: 80px; height: 8px; border-radius: 4px;
              background: var(--line); vertical-align: middle; overflow: hidden;
              margin-right: var(--s2); }
.ra-minibar span { display: block; height: 100%; background: var(--blue);
                   -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.ra-minibar-value { font-variant-numeric: tabular-nums; }
.ra-list { list-style: none; margin: 0; padding: 0 !important; }
.ra-list li { margin: 0 0 var(--s2) 0 !important; }

/* --- Prestationer: the märken as a quiet list --- */
.ra-badges { list-style: none; margin: 0; padding: 0 !important;
             display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: var(--s3); }
.ra-badge { margin: 0 !important; padding: var(--s3) var(--s4); background: var(--panel);
            border: 1px solid var(--line); border-radius: var(--r2); }
.ra-badge.earned { border-left: 3px solid var(--success); }
.ra-badge-head { display: flex; justify-content: space-between; gap: var(--s3);
                 flex-wrap: wrap; align-items: baseline; color: var(--ink); }
.ra-badge .ra-muted { margin: var(--s1) 0 0 0; }
@media (max-width: 767.98px) { .ra-badges { grid-template-columns: 1fr; } }

/* --- Reference pages: facts, fields, letter index, account numbers --- */
.ra-meta { display: flex; flex-wrap: wrap; gap: var(--s1) var(--s5); margin: var(--s3) 0;
           font-size: var(--fs-meta); color: var(--ink); }
.ra-meta-label { color: var(--muted); font-weight: 700; text-transform: uppercase;
                 font-size: var(--fs-label); letter-spacing: var(--caps); }
.ra-fields { margin: 0 !important; padding: 0 !important; }
.ra-fields dt { font-size: var(--fs-label); font-weight: 700; text-transform: uppercase;
                letter-spacing: var(--caps); color: var(--muted); margin-top: var(--s3); }
.ra-fields dd { margin: var(--s1) 0 0 0; font-size: var(--fs-ui); line-height: 1.6;
                color: var(--ink); max-width: var(--read-width); }
.ra-glossary dt { font-size: var(--fs-ui); text-transform: none; letter-spacing: 0;
                  color: var(--ink); margin-top: var(--s4); }
.ra-term-en { font-weight: 400; color: var(--muted); font-size: var(--fs-meta); }
.ra-term-en::before { content: "("; }
.ra-term-en::after { content: ")"; }
.ra-letter { font-size: var(--fs-section); font-weight: 800;
             color: var(--ink); margin: var(--s6) 0 0 0; padding: 0 0 var(--s1) 0;
             border-bottom: 1px solid var(--line);
             scroll-margin-top: calc(var(--bar) + var(--s4)); }
.ra-index { position: sticky; top: var(--bar); z-index: 2; background: var(--bg);
            padding: var(--s2) 0; }
.ra-index a { min-width: 32px; height: 32px; }
.ra-account { font-family: var(--font-mono); font-variant-numeric: tabular-nums; }

/* --- Inställningar: the actions that cannot be undone, apart from the rest --- */
.st-key-ra-danger { border-left: 3px solid var(--error) !important; background: var(--panel); }

/* --- Calculation chain in beräkning feedback: boxes, operations, the result --- */
.ra-chain { margin: var(--s3) 0 0 0; }
.ra-chain figcaption { font-size: var(--fs-label); font-weight: 700; text-transform: uppercase;
                       letter-spacing: var(--caps); color: var(--muted); margin-bottom: var(--s2); }
.ra-chain-row { margin-bottom: var(--s3); }
.ra-chain-title { font-size: var(--fs-meta); font-weight: 700; color: var(--ink);
                  margin-bottom: var(--s1); }
.ra-chain-items { display: flex; flex-wrap: wrap; align-items: center; gap: var(--s2); }
.ra-chain-box { display: inline-flex; flex-direction: column; padding: 6px var(--s3);
                background: var(--panel); border: 1px solid var(--line);
                border-radius: var(--r1); min-width: 7rem; }
.ra-chain-box.total { border: 2px solid var(--blue); }
.ra-chain-label { font-size: var(--fs-label); color: var(--muted); }
.ra-chain-value { font-family: var(--font-mono); font-variant-numeric: tabular-nums;
                  font-weight: 700; color: var(--ink); white-space: nowrap; }
.ra-chain-op { font-size: 20px; color: var(--muted); }
.ra-chain-note { display: block; font-size: var(--fs-meta); color: var(--muted);
                 margin-top: var(--s1); }

/* --- A mixed up account in "Vad som blev fel": both accounts and what each is for --- */
.ra-mix { margin-top: var(--s2); }
.ra-mix ul { margin: var(--s1) 0 0 0; padding-left: 20px; }
.ra-feedback-part.lead .ra-mix ul li { font-size: var(--fs-ui); font-weight: 400;
                                       color: var(--ink); margin-bottom: 2px; }
.ra-table th.ra-nowrap { white-space: nowrap; }
.ra-account-use { color: var(--muted); font-size: var(--fs-meta); }

/* --- Change tables: two versions of a line with a bar cell --- */
.ra-change .ra-barcell { width: 22%; min-width: 120px; position: relative; }
.ra-pair-bar { display: block; height: 7px; border-radius: 2px; margin: 2px 0;
               -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.ra-pair-bar.first { background: var(--heat-1); }
.ra-pair-bar.second { background: var(--blue); }
.ra-diff-axis { position: absolute; left: 50%; top: 4px; bottom: 4px; width: 1px;
                background: var(--control-line); }
.ra-diff-bar { position: absolute; top: 50%; height: 10px; margin-top: -5px; border-radius: 2px;
               -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.ra-diff-bar.right { left: 50%; background: var(--chart-up); }
.ra-diff-bar.left { right: 50%; background: var(--chart-down); }

/* --- Rule reference: the section number in bold, then what the rule says --- */
.ra-rule { border-left: 3px solid var(--control-line); background: var(--panel);
           padding: var(--s2) var(--s3); border-radius: 0 var(--r1) var(--r1) 0; }
.ra-rule-ref { color: var(--ink); font-weight: 700; margin-right: 6px; }
.ra-rule-title { color: var(--ink); }
.ra-rule-date { color: var(--ink-2); font-size: var(--fs-meta); margin-left: 6px; }
.ra-rule a { color: var(--blue); font-size: var(--fs-meta); margin-left: 6px; }

/* --- Feedback: the rättelselapp, five labelled parts in fixed order. The sheet is drawn on
   Streamlit's container, so the link to the regelbibliotek lies on the slip too. --- */
[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .ra-feedback) {
    background: var(--lapp);
    border: 1px solid var(--lapp-line);
    border-left: 5px solid var(--rattelse);
    border-radius: 3px;
    padding: 14px var(--s4);
    gap: var(--s2);
}
[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .ra-feedback.correct) {
    background: var(--bokford-ljus);
    border-color: var(--bokford);
}
[data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .ra-feedback)
    [data-testid="stPageLink-NavLink"] { padding-left: 0; }
.ra-feedback { container-type: inline-size; }
.ra-feedback-slip { font-size: var(--fs-label); font-weight: 700; text-transform: uppercase;
                    letter-spacing: var(--caps); color: var(--rattelse); }
.ra-feedback-heading { font-size: var(--fs-card); font-weight: 800; line-height: 1.35;
                       margin: 2px 0 var(--s2) 0; }
.ra-feedback.correct .ra-feedback-heading { color: var(--bokford); }
.ra-feedback.wrong .ra-feedback-heading { color: var(--rattelse); }
.ra-feedback-part { display: grid; grid-template-columns: 118px minmax(0, 1fr); gap: 2px 12px;
                    margin-top: 7px; }
.ra-feedback-label { font-size: 14px; font-weight: 700; line-height: 1.55; color: var(--ink-2); }
.ra-feedback-body { min-width: 0; }
.ra-feedback p { font-size: 14.5px; line-height: 1.55; color: var(--ink); margin: 0;
                 max-width: var(--read-width); }
.ra-feedback-part.lead .ra-feedback-label { color: var(--ink); }
.ra-feedback-part.lead p { font-weight: 700; }
.ra-feedback-part.lead .ra-mix p { font-weight: 400; }
.ra-feedback-part.tip p { color: var(--ink-2); }
.ra-feedback a { color: var(--blue); }
.ra-feedback .ra-rule { background: none; border: none; padding: 0; font-size: 14.5px;
                        line-height: 1.55; }
/* On a narrow slip the right treatment, with its tables, takes the full width */
@container (max-width: 640px) {
    .ra-feedback-part.treatment { grid-template-columns: minmax(0, 1fr); }
}
@container (max-width: 380px) {
    .ra-feedback-part { grid-template-columns: minmax(0, 1fr); }
}

/* --- AI text: labelled, below the built in feedback --- */
.ra-ai {
    background: var(--panel);
    border: 1px solid var(--line);
    border-left: 3px solid var(--blue);
    border-radius: 0 var(--r1) var(--r1) 0;
    padding: var(--s3) var(--s4);
    margin: var(--s2) 0 var(--s4) 0;
}
.ra-ai p { font-size: var(--fs-ui); line-height: 1.6; color: var(--ink); margin: 0 0 var(--s2) 0; }
.ra-ai p.ra-ai-label { font-size: var(--fs-label); color: var(--muted); margin: var(--s2) 0 0 0; }
.ra-ai-question { font-size: 14px; color: var(--muted); margin: var(--s2) 0 var(--s1) 0; }

/* ==== Streamlit internals ================================================
   These rules target Streamlit's own markup (data-testid attributes) and can
   break when Streamlit changes. Streamlit is pinned to 1.68 for this reason;
   check every page after an upgrade.
   ========================================================================= */
/* The desk behind every page. The top padding clears Streamlit's fixed header, the top
   bar, which is --bar high. */
[data-testid="stApp"] { background: var(--bg); }
[data-testid="stMainBlockContainer"] {
    padding: calc(var(--bar) + var(--s5)) var(--s5) var(--s5) var(--s5);
    max-width: 1200px;
}
@media (max-width: 767.98px) {
    [data-testid="stMainBlockContainer"] {
        padding: calc(var(--bar) + var(--s4)) var(--s4) var(--s5) var(--s4);
    }
}

/* Paper: bordered regions, expanders, forms and grids stand on the desk as sheets */
[class*="st-key-ra-panel"], [data-testid="stForm"], [data-testid="stExpander"] details,
[data-testid="stDataFrame"] { background: var(--papper); }
[class*="st-key-ra-panel"] { border-radius: var(--r2) !important; }
.st-key-ra-panel-bookmark { margin-bottom: var(--s4); }

/* Inputs need a 3 to 1 edge (WCAG 1.4.11); config.toml's borderColor is the light line
   that cards and containers use. */
[data-testid="stTextInputRootElement"], [data-testid="stNumberInputContainer"],
.react-aria-ComboBox > div:has(input), [data-testid="stDateInputField"] {
    border-color: var(--control-line) !important;
    background-color: var(--papper) !important;
}
[data-testid="stNumberInputContainer"] button { background-color: var(--papper) !important; }
[data-testid="stCheckbox"] label:not([data-selected]) > span + div,
[data-testid="stRadioOption"]:not([data-selected]) > span + div > div:first-child {
    border: 1px solid var(--control-line) !important;
    box-sizing: border-box;
}
[data-testid="stBaseButton-secondary"], [data-testid="stBaseButton-segmented_control"],
[data-testid="stBaseLinkButton-secondary"] {
    background: var(--papper);
    border-color: var(--control-line);
}
[data-testid="stBaseButton-primary"] { font-weight: 700; }

/* The top bar: wordmark, links and menus. Streamlit Cloud adds its own links at the right
   end, so nothing of ours is placed in the last --cloud pixels. */
[data-testid="stHeader"] { background: var(--toppfalt); height: var(--bar);
                           min-height: var(--bar); color: var(--papper); }
[data-testid="stHeader"] :focus-visible { outline-color: var(--papper); }
[data-testid="stToolbar"] > div > div:first-child { display: flex; align-items: center;
                                                    flex: none; }
[data-testid="stToolbar"] > div > div:first-child::after {
    content: "Redovisningsakademin";
    font-size: 17px;
    font-weight: 800;
    color: var(--papper);
    margin: 0 var(--s4) 0 var(--s2);
}
[data-testid="stTopNavLink"], [data-testid="stTopNavSection"] {
    background: transparent;
    border-radius: 0;
    height: var(--bar);
    border-bottom: 3px solid transparent;
}
[data-testid="stTopNavLink"] p, [data-testid="stTopNavSection"] p,
[data-testid="stTopNavSection"] svg { color: var(--toppfalt-ink); }
[data-testid="stTopNavLink"]:hover, [data-testid="stTopNavSection"]:hover,
[data-testid="stTopNavSection"][aria-expanded="true"] { background: var(--flik); }
[data-testid="stTopNavLink"][aria-current="page"] { border-bottom-color: var(--papper); }
[data-testid="stTopNavLink"][aria-current="page"] p { color: var(--papper); font-weight: 700; }
[data-testid="stHeader"] [data-testid="stExpandSidebarButton"] * { color: var(--papper); }

/* The drawer on a phone */
[data-testid="stSidebar"] :focus-visible { outline-color: var(--papper); }
[data-testid="stSidebarHeader"]::before {
    content: "Redovisningsakademin";
    font-size: 19px;
    font-weight: 800;
    color: var(--papper);
    align-self: center;
    margin-right: auto;
}
[data-testid="stSidebarNavSeparator"] { display: none; }
[data-testid="stNavSectionHeader"] { margin-top: var(--s4); }
[data-testid="stNavSectionHeader"] p {
    font-size: var(--fs-label);
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: var(--caps);
    color: var(--toppfalt-muted);
}
[data-testid="stSidebarNavLink"] {
    border-left: 3px solid transparent;
    border-radius: 0 var(--r1) var(--r1) 0;
}
[data-testid="stSidebarNavLink"]:hover { background: var(--flik); }
[data-testid="stSidebarNavLink"][aria-current="page"] {
    background: var(--flik);
    border-left-color: var(--papper);
}
[data-testid="stSidebarNavLink"][aria-current="page"] p { font-weight: 700; }

/* The simulator's months: the page's own radio, drawn as tabs that rise from the desk into
   the top bar. Where the bar has no room for them it stands in the page. */
.st-key-sim_manad_val [data-testid="stRadioOption"] > span + div > div:first-child {
    display: none;
}
.st-key-sim_manad_val [data-testid="stWidgetLabel"] { display: none; }
.st-key-sim_manad_val [data-testid="stRadioGroup"] { gap: 2px; align-items: flex-end; }
.st-key-sim_manad_val [data-testid="stRadioOption"] {
    display: flex;
    align-items: center;
    height: 36px;
    margin: 0;
    padding: 0 14px;
    border-radius: 5px 5px 0 0;
    background: var(--flik);
}
.st-key-sim_manad_val [data-testid="stRadioOption"] p { color: var(--toppfalt-ink);
                                                        white-space: nowrap; }
.st-key-sim_manad_val [data-testid="stRadioOption"] p::first-letter { text-transform: uppercase; }
.st-key-sim_manad_val [data-testid="stRadioOption"][data-selected] {
    height: 40px;
    padding: 0 16px;
    background: var(--bg);
}
.st-key-sim_manad_val [data-testid="stRadioOption"][data-selected] p { color: var(--ink);
                                                                      font-weight: 700; }
.st-key-sim_manad_val [data-testid="stRadioOption"]:has(:focus-visible) {
    outline: 2px solid var(--papper);
    outline-offset: -4px;
}
.st-key-sim_manad_val [data-testid="stRadioOption"][data-selected]:has(:focus-visible) {
    outline-color: var(--blue);
}
@media (min-width: 1340px) {
    .st-key-sim_manad_val { position: fixed; top: calc(var(--bar) - 40px); z-index: 999991;
                            right: var(--cloud); height: 40px; }
}
@media (max-width: 1339.98px) {
    .st-key-sim_manad_val [data-testid="stRadioGroup"] { border-bottom: 1px solid var(--flik); }
    .st-key-sim_manad_val [data-testid="stRadioOption"][data-selected] {
        background: var(--papper);
    }
}
@media (max-width: 767.98px) {
    .st-key-sim_manad_val [data-testid="stRadioOption"],
    .st-key-sim_manad_val [data-testid="stRadioOption"][data-selected] {
        padding: 0 var(--s2);
    }
    .st-key-sim_manad_val [data-testid="stRadioOption"] p { font-size: 14px; }
}

/* The page footer; the room at the right end is for Streamlit Cloud's badge */
.st-key-ra-footer { border-top: 1px solid var(--control-line); margin-top: var(--s6);
                    padding: var(--s3) var(--cloud) 0 0; row-gap: var(--s2);
                    column-gap: var(--s5); }
.st-key-ra-footer .stRadio { display: flex; align-items: center; gap: var(--s3); }
.st-key-ra-footer [data-testid="stWidgetLabel"] { margin: 0; min-height: 0; }
.st-key-ra-footer [data-testid="stPageLink-NavLink"] { padding: 0; }
.st-key-ra-footer p, .st-key-ra-footer a { font-size: var(--fs-meta); color: var(--ink-2); }
.st-key-ra-footer a { text-decoration: underline; text-underline-offset: 2px; }
.ra-footer-links { margin: 0; }

/* --- Print: content only, black on white --- */
@media print {
    [data-testid="stSidebar"], [data-testid="stHeader"], [data-testid="stToolbar"],
    .st-key-ra-footer, .st-key-sim_manad_val, .st-key-ra-tray,
    [data-testid="stPopover"], [data-testid="stButtonGroup"],
    [data-testid="stButton"], [data-testid="stPageLink"], [data-testid="stLinkButton"],
    [data-testid="stExpander"] { display: none !important; }
    [data-testid="stApp"], [data-testid="stMain"] { background: white !important; }
    [data-testid="stMainBlockContainer"] { padding: 0 !important; max-width: none !important; }
    .ra-doc, .ra-paper, .ra-table, .ra-table td, .ra-table th, .ra-t, .ra-t-title, .ra-t-amount {
        color: black !important;
        background: white !important;
        box-shadow: none !important;
    }
    .ra-table, .ra-doc, .ra-paper, .ra-t, .ra-chart { break-inside: avoid; }
    [data-testid="stTabs"] [role="tablist"], [data-testid="stSegmentedControl"],
    [data-testid="stDataFrame"] { display: none !important; }
    .ra-table tr.ra-row-section td { background: white !important; color: black !important; }
}
"""


def apply_theme() -> None:
    """Inject fonts, tokens and global CSS. Call right after st.set_page_config()."""
    st.html(f"<style>{FONT_CSS}{ROOT_CSS}{GLOBAL_CSS}</style>")


def page_header(eyebrow: str, title: str, lead: str = "",
                help_points: Sequence[str] = ()) -> None:
    """Page header: eyebrow, title, a lead of at most two lines and, on pages
    whose controls need it, a collapsed "Så använder du sidan" with a few points."""
    lead_html = f'<div class="ra-lead">{escape(lead)}</div>' if lead else ""
    st.html(
        f'<div class="ra-header">'
        f'<div class="ra-eyebrow">{escape(eyebrow)}</div>'
        f"<h1>{escape(title)}</h1>{lead_html}</div>"
    )
    if help_points:
        with st.expander(t("Så använder du sidan")):
            items = "".join(f"<li>{escape(point)}</li>" for point in help_points)
            st.html(f'<ul class="ra-help">{items}</ul>')


def page_title(eyebrow: str, title: str, subtitle: str = "") -> None:
    """The earlier name of page_header, kept while the pages move over."""
    page_header(eyebrow, title, subtitle)


def section_heading(title: str, meta: str = "") -> None:
    """Second level heading, with an optional muted note on the right."""
    meta_html = f'<span class="ra-section-meta">{escape(meta)}</span>' if meta else ""
    st.html(f'<div class="ra-section"><h2>{escape(title)}</h2>{meta_html}</div>')


def panel(key: str, height: str = "content") -> DeltaGenerator:
    """A sheet of paper for one part of a page; use it as a context manager. A key that
    starts with ra-panel gets the plain sheet, any other its own rule in the CSS. Sheets
    side by side in columns are equally tall with height "stretch"."""
    return st.container(border=True, key=key, height=height)


def region_label(text: str) -> None:
    """The small label over one region of a workspace, with a thin rule above it."""
    st.html(f'<div class="ra-region">{escape(text)}</div>')


def card(title: str, body: str) -> None:
    """White card with a heading and one paragraph of text."""
    st.html(f'<div class="ra-card"><h3>{escape(title)}</h3><p>{escape(body)}</p></div>')


def _kpi_html(label: str, value: str, variant: str = "default", amount: bool = False,
              note: str = "") -> str:
    if variant not in KPI_VARIANTS:
        raise ValueError(f"Unknown KPI variant: {variant}")
    variant_class = f" variant-{variant}" if variant != "default" else ""
    value_class = "ra-kpi-value ra-amount" if amount else "ra-kpi-value"
    note_html = f'<div class="ra-kpi-note">{escape(note)}</div>' if note else ""
    return (f'<div class="ra-kpi{variant_class}">'
            f'<div class="ra-kpi-label">{escape(label)}</div>'
            f'<div class="{value_class}">{escape(value)}</div>{note_html}</div>')


def kpi_tile(label: str, value: str, variant: str = "default", amount: bool = False,
             note: str = "") -> None:
    """Key figure tile. The label always carries the meaning, so colour is never the only
    signal; a variant adds a coloured left border. Set ``amount`` for money so the value
    uses the tabular font."""
    st.html(_kpi_html(label, value, variant, amount, note))


def kpi_row(tiles: Sequence[tuple[str, ...]], amounts: bool = False,
            columns: int = 4) -> None:
    """Key figure tiles (label, value, variant and an optional note) in one grid: four (or
    three) across on a laptop and two across on a phone, where separate columns would stack
    into a tall list. Set ``amounts`` when every value is money, so the values use the
    tabular font."""
    cells = "".join(_kpi_html(tile[0], tile[1], tile[2], amounts, tile[3] if len(tile) > 3
                              else "") for tile in tiles)
    css = "ra-kpi-row cols-3" if columns == 3 else "ra-kpi-row"
    st.html(f'<div class="{css}">{cells}</div>')


def hero_text(label: str, title: str, text: str) -> None:
    """The text of the one recommended next step; the page adds its primary button."""
    st.html(f'<div class="ra-hero"><div class="ra-hero-label">{escape(label)}</div>'
            f"<h2>{escape(title)}</h2><p>{escape(text)}</p></div>")


def stat_strip(items: Sequence[tuple[str, str]]) -> None:
    """A compact row of label and value pairs, for counts that should not shout."""
    cells = "".join(
        f'<div class="ra-stat"><span class="ra-stat-label">{escape(label)}</span>'
        f'<span class="ra-stat-value">{escape(value)}</span></div>'
        for label, value in items)
    st.html(f'<div class="ra-stats">{cells}</div>')


def notice(kind: str, text: str) -> None:
    """A tinted box for context (info), a done step (success), something missing
    (warning) or a real error (error). The text says which; colour only supports it."""
    if kind not in NOTICE_KINDS:
        raise ValueError(f"Unknown notice kind: {kind}")
    st.html(f'<div class="ra-notice {kind}">{escape(text)}</div>')


def info_box(text: str) -> None:
    """The earlier name of notice("info", ...), kept while the pages move over."""
    notice("info", text)


def status_mark_html(kind: str, text: str) -> str:
    """A small CSS shape beside a word, as HTML to place inside other markup."""
    if kind not in STATUS_KINDS:
        raise ValueError(f"Unknown status kind: {kind}")
    return (f'<span class="ra-status {kind}"><span class="ra-status-shape" '
            f'aria-hidden="true"></span>{escape(text)}</span>')


def status_mark(kind: str, text: str) -> None:
    """A status mark on its own line."""
    st.html(status_mark_html(kind, text))
