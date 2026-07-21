"""
app.py — Streamlit UI and entry point for the library cataloging tool.

Run with:
    streamlit run app.py

Orchestrates the pipeline for one item at a time:
    Stage 1  Upload      — operator uploads 3 photos (cover, first page, abstract)
    Stage 2  Preprocess  — clean and base64-encode the images
    Stage 3  Extract     — vision model returns structured fields
    Stage 4  Review       — HUMAN GATE: operator verifies/edits the fields
    Stage 6  Log         — persist the reviewed record to SQLite

Stage 5 (automatic submission to Midad) is intentionally NOT wired here — it is
built in the next step. For now the review screen SAVES the record locally and
the per-field copy buttons are the manual path into Midad. The UI is Arabic and
rendered right-to-left; all heavy logic lives in the `core` package so this
Streamlit layer stays a thin, replaceable shell.

STATUS: Implemented (build Step 5 — full UI except Midad submission).
"""

from __future__ import annotations

import base64
import concurrent.futures
import html
import io
import json
import time

import pyperclip
import streamlit as st
from PIL import Image, ImageOps

import config
from core import database, extraction, image_processing

# How long each status line is shown before advancing to the next; the last line
# is held until the model finishes (the real duration is unknown, so we don't loop).
STATUS_MSG_SECONDS = 22

# Map the model's language codes to Arabic display labels (and back, for saving).
LANG_DISPLAY = {"arabic": "عربي", "english": "إنجليزي", "mixed": "مختلط"}
LANG_BACK = {v: k for k, v in LANG_DISPLAY.items()}

# The three upload slots, in reading order (cover first = visual start in RTL).
SLOTS = [
    ("cover", "صورة الغلاف", "الوجه الأمامي للكتاب"),
    ("title", "الصفحة الداخلية الأولى", "صفحة العنوان"),
    ("abstract", "صفحة الملخّص", "ملخّص الرسالة"),
]

# Status lines shown in sequence during extraction (the last one holds until done).
# These are deliberately VAGUE and honest: extraction is ONE opaque model call, not
# a sequence of per-field stages, so the messages must not claim specific steps
# ("reading the cover", "extracting the supervisor") that never actually happen.
# They only reassure the operator that local processing is ongoing. The honest
# elapsed timer and indeterminate bar (rendered elsewhere) carry the real progress.
EXTRACT_MESSAGES = [
    "جارٍ تحليل الصور…",
    "تتم المعالجة محليًا على الجهاز…",
    "دقائق بسيطة للإنتهاء…",
    "يُرجى الانتظار…",
]


# ===========================================================================
# Design system — all custom styling injected once per run.
# Original palette: scholarly emerald + warm gold on warm alabaster.
# ===========================================================================
_CSS = """
/* ---- self-hosted fonts (offline-first; NO Google Fonts CDN) ----------- */
/* The IBM Plex Sans Arabic + IBM Plex Mono woff2 files live in static/fonts/ and
   are served locally by Streamlit at app/static/... (enableStaticServing=true in
   .streamlit/config.toml). Family names are unchanged, so no other CSS changes.
   Only the arabic + latin subsets are shipped (the only scripts this UI renders);
   the unicode-range per block is preserved from Google so the browser still picks
   the right file per character. The woff2 files are committed, so a fresh checkout
   renders offline with no download (V2 Step 4). */
@font-face {
  font-family: 'IBM Plex Mono';
  font-style: normal;
  font-weight: 500;
  font-display: swap;
  src: url('app/static/fonts/ibmplexmono-500-latin.woff2') format('woff2');
  unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD;
}
@font-face {
  font-family: 'IBM Plex Mono';
  font-style: normal;
  font-weight: 600;
  font-display: swap;
  src: url('app/static/fonts/ibmplexmono-600-latin.woff2') format('woff2');
  unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD;
}
@font-face {
  font-family: 'IBM Plex Sans Arabic';
  font-style: normal;
  font-weight: 300;
  font-display: swap;
  src: url('app/static/fonts/ibmplexsansarabic-300-arabic.woff2') format('woff2');
  unicode-range: U+0600-06FF, U+0750-077F, U+0870-088E, U+0890-0891, U+0897-08E1, U+08E3-08FF, U+200C-200E, U+2010-2011, U+204F, U+2E41, U+FB50-FDFF, U+FE70-FE74, U+FE76-FEFC, U+102E0-102FB, U+10E60-10E7E, U+10EC2-10EC4, U+10EFC-10EFF, U+1EE00-1EE03, U+1EE05-1EE1F, U+1EE21-1EE22, U+1EE24, U+1EE27, U+1EE29-1EE32, U+1EE34-1EE37, U+1EE39, U+1EE3B, U+1EE42, U+1EE47, U+1EE49, U+1EE4B, U+1EE4D-1EE4F, U+1EE51-1EE52, U+1EE54, U+1EE57, U+1EE59, U+1EE5B, U+1EE5D, U+1EE5F, U+1EE61-1EE62, U+1EE64, U+1EE67-1EE6A, U+1EE6C-1EE72, U+1EE74-1EE77, U+1EE79-1EE7C, U+1EE7E, U+1EE80-1EE89, U+1EE8B-1EE9B, U+1EEA1-1EEA3, U+1EEA5-1EEA9, U+1EEAB-1EEBB, U+1EEF0-1EEF1;
}
@font-face {
  font-family: 'IBM Plex Sans Arabic';
  font-style: normal;
  font-weight: 300;
  font-display: swap;
  src: url('app/static/fonts/ibmplexsansarabic-300-latin.woff2') format('woff2');
  unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD;
}
@font-face {
  font-family: 'IBM Plex Sans Arabic';
  font-style: normal;
  font-weight: 400;
  font-display: swap;
  src: url('app/static/fonts/ibmplexsansarabic-400-arabic.woff2') format('woff2');
  unicode-range: U+0600-06FF, U+0750-077F, U+0870-088E, U+0890-0891, U+0897-08E1, U+08E3-08FF, U+200C-200E, U+2010-2011, U+204F, U+2E41, U+FB50-FDFF, U+FE70-FE74, U+FE76-FEFC, U+102E0-102FB, U+10E60-10E7E, U+10EC2-10EC4, U+10EFC-10EFF, U+1EE00-1EE03, U+1EE05-1EE1F, U+1EE21-1EE22, U+1EE24, U+1EE27, U+1EE29-1EE32, U+1EE34-1EE37, U+1EE39, U+1EE3B, U+1EE42, U+1EE47, U+1EE49, U+1EE4B, U+1EE4D-1EE4F, U+1EE51-1EE52, U+1EE54, U+1EE57, U+1EE59, U+1EE5B, U+1EE5D, U+1EE5F, U+1EE61-1EE62, U+1EE64, U+1EE67-1EE6A, U+1EE6C-1EE72, U+1EE74-1EE77, U+1EE79-1EE7C, U+1EE7E, U+1EE80-1EE89, U+1EE8B-1EE9B, U+1EEA1-1EEA3, U+1EEA5-1EEA9, U+1EEAB-1EEBB, U+1EEF0-1EEF1;
}
@font-face {
  font-family: 'IBM Plex Sans Arabic';
  font-style: normal;
  font-weight: 400;
  font-display: swap;
  src: url('app/static/fonts/ibmplexsansarabic-400-latin.woff2') format('woff2');
  unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD;
}
@font-face {
  font-family: 'IBM Plex Sans Arabic';
  font-style: normal;
  font-weight: 500;
  font-display: swap;
  src: url('app/static/fonts/ibmplexsansarabic-500-arabic.woff2') format('woff2');
  unicode-range: U+0600-06FF, U+0750-077F, U+0870-088E, U+0890-0891, U+0897-08E1, U+08E3-08FF, U+200C-200E, U+2010-2011, U+204F, U+2E41, U+FB50-FDFF, U+FE70-FE74, U+FE76-FEFC, U+102E0-102FB, U+10E60-10E7E, U+10EC2-10EC4, U+10EFC-10EFF, U+1EE00-1EE03, U+1EE05-1EE1F, U+1EE21-1EE22, U+1EE24, U+1EE27, U+1EE29-1EE32, U+1EE34-1EE37, U+1EE39, U+1EE3B, U+1EE42, U+1EE47, U+1EE49, U+1EE4B, U+1EE4D-1EE4F, U+1EE51-1EE52, U+1EE54, U+1EE57, U+1EE59, U+1EE5B, U+1EE5D, U+1EE5F, U+1EE61-1EE62, U+1EE64, U+1EE67-1EE6A, U+1EE6C-1EE72, U+1EE74-1EE77, U+1EE79-1EE7C, U+1EE7E, U+1EE80-1EE89, U+1EE8B-1EE9B, U+1EEA1-1EEA3, U+1EEA5-1EEA9, U+1EEAB-1EEBB, U+1EEF0-1EEF1;
}
@font-face {
  font-family: 'IBM Plex Sans Arabic';
  font-style: normal;
  font-weight: 500;
  font-display: swap;
  src: url('app/static/fonts/ibmplexsansarabic-500-latin.woff2') format('woff2');
  unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD;
}
@font-face {
  font-family: 'IBM Plex Sans Arabic';
  font-style: normal;
  font-weight: 600;
  font-display: swap;
  src: url('app/static/fonts/ibmplexsansarabic-600-arabic.woff2') format('woff2');
  unicode-range: U+0600-06FF, U+0750-077F, U+0870-088E, U+0890-0891, U+0897-08E1, U+08E3-08FF, U+200C-200E, U+2010-2011, U+204F, U+2E41, U+FB50-FDFF, U+FE70-FE74, U+FE76-FEFC, U+102E0-102FB, U+10E60-10E7E, U+10EC2-10EC4, U+10EFC-10EFF, U+1EE00-1EE03, U+1EE05-1EE1F, U+1EE21-1EE22, U+1EE24, U+1EE27, U+1EE29-1EE32, U+1EE34-1EE37, U+1EE39, U+1EE3B, U+1EE42, U+1EE47, U+1EE49, U+1EE4B, U+1EE4D-1EE4F, U+1EE51-1EE52, U+1EE54, U+1EE57, U+1EE59, U+1EE5B, U+1EE5D, U+1EE5F, U+1EE61-1EE62, U+1EE64, U+1EE67-1EE6A, U+1EE6C-1EE72, U+1EE74-1EE77, U+1EE79-1EE7C, U+1EE7E, U+1EE80-1EE89, U+1EE8B-1EE9B, U+1EEA1-1EEA3, U+1EEA5-1EEA9, U+1EEAB-1EEBB, U+1EEF0-1EEF1;
}
@font-face {
  font-family: 'IBM Plex Sans Arabic';
  font-style: normal;
  font-weight: 600;
  font-display: swap;
  src: url('app/static/fonts/ibmplexsansarabic-600-latin.woff2') format('woff2');
  unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD;
}
@font-face {
  font-family: 'IBM Plex Sans Arabic';
  font-style: normal;
  font-weight: 700;
  font-display: swap;
  src: url('app/static/fonts/ibmplexsansarabic-700-arabic.woff2') format('woff2');
  unicode-range: U+0600-06FF, U+0750-077F, U+0870-088E, U+0890-0891, U+0897-08E1, U+08E3-08FF, U+200C-200E, U+2010-2011, U+204F, U+2E41, U+FB50-FDFF, U+FE70-FE74, U+FE76-FEFC, U+102E0-102FB, U+10E60-10E7E, U+10EC2-10EC4, U+10EFC-10EFF, U+1EE00-1EE03, U+1EE05-1EE1F, U+1EE21-1EE22, U+1EE24, U+1EE27, U+1EE29-1EE32, U+1EE34-1EE37, U+1EE39, U+1EE3B, U+1EE42, U+1EE47, U+1EE49, U+1EE4B, U+1EE4D-1EE4F, U+1EE51-1EE52, U+1EE54, U+1EE57, U+1EE59, U+1EE5B, U+1EE5D, U+1EE5F, U+1EE61-1EE62, U+1EE64, U+1EE67-1EE6A, U+1EE6C-1EE72, U+1EE74-1EE77, U+1EE79-1EE7C, U+1EE7E, U+1EE80-1EE89, U+1EE8B-1EE9B, U+1EEA1-1EEA3, U+1EEA5-1EEA9, U+1EEAB-1EEBB, U+1EEF0-1EEF1;
}
@font-face {
  font-family: 'IBM Plex Sans Arabic';
  font-style: normal;
  font-weight: 700;
  font-display: swap;
  src: url('app/static/fonts/ibmplexsansarabic-700-latin.woff2') format('woff2');
  unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD;
}

:root{
  --bg:#F6F4EE; --bg-2:#ECE8DD; --card:#FFFEFB;
  --ink:#1E2A25; --ink-soft:#5E665F; --ink-faint:#9AA098;
  --line:#E7E1D4; --line-2:#D8D1C0;
  --accent:#0E7C66; --accent-strong:#0A5A4A; --accent-soft:#E7F2EE; --accent-line:#A6CDC1;
  --gold:#C0973C; --gold-soft:#F4EAD0; --gold-line:#E3CE97;
  --danger:#A8442E; --danger-soft:#F7E8E2;
  --radius:14px;
  --shadow:0 1px 2px rgba(30,42,37,.04), 0 18px 38px -22px rgba(30,42,37,.28);
}

/* ---- base + hide Streamlit chrome ------------------------------------- */
html, body, [data-testid="stAppViewContainer"], .stApp{ background:var(--bg) !important; }
[data-testid="stHeader"], [data-testid="stToolbar"], #MainMenu, footer,
[data-testid="stDecoration"], [data-testid="stStatusWidget"]{ display:none !important; }
*{ font-family:'IBM Plex Sans Arabic', sans-serif; }
.stApp, [data-testid="stAppViewContainer"]{ direction:rtl; }
[data-testid="stMainBlockContainer"], .block-container{
  max-width:1180px !important; margin:0 auto !important;
  padding:1.4rem 2rem 4rem 2rem !important;
}
[data-testid="InputInstructions"]{ display:none !important; }
::selection{ background:var(--accent-soft); }

/* ---- entrance animation for body states ------------------------------ */
@keyframes lt-fadeup{ from{opacity:0; transform:translateY(8px);} to{opacity:1; transform:none;} }
.lt-anim{ animation:lt-fadeup .45s cubic-bezier(.2,.7,.3,1) both; }

/* ---- app header ------------------------------------------------------- */
.lt-head{
  display:flex; align-items:center; gap:16px;
  padding:6px 4px 20px 4px; margin-bottom:30px;
  border-bottom:1.5px solid var(--line-2);
  box-shadow:0 12px 18px -18px rgba(30,42,37,.6);
}
.lt-logo{
  width:46px; height:46px; border-radius:50%; flex:0 0 auto;
  background:radial-gradient(120% 120% at 30% 20%, #E9D49A, var(--gold) 70%);
  display:flex; align-items:center; justify-content:center;
  box-shadow:0 6px 14px -6px rgba(192,151,60,.7); color:#fff;
}
.lt-brand{ display:flex; flex-direction:column; gap:2px; }
.lt-brand h1{ font-size:19px; font-weight:700; color:var(--ink); margin:0; letter-spacing:-.2px; }
.lt-brand p{ font-size:12.5px; font-weight:300; color:var(--ink-soft); margin:0; }
.lt-user{
  margin-inline-start:auto; display:flex; align-items:center; gap:9px;
  background:var(--card); border:1px solid var(--line); border-radius:999px;
  padding:7px 14px; font-size:12.5px; color:var(--ink-soft); box-shadow:var(--shadow);
}
.lt-user .dot{ width:24px; height:24px; border-radius:50%;
  background:linear-gradient(180deg,var(--accent),var(--accent-strong)); color:#fff;
  display:flex; align-items:center; justify-content:center; font-size:11px; font-weight:600; }

/* ---- step indicator --------------------------------------------------- */
.lt-steps{ display:flex; align-items:center; justify-content:center; gap:14px; margin:4px 0 30px 0; }
.lt-step{ display:flex; align-items:center; gap:10px; }
.lt-step .num{
  width:30px; height:30px; border-radius:50%; display:flex; align-items:center; justify-content:center;
  font-size:13px; font-weight:600; background:var(--card); color:var(--ink-faint);
  border:1px solid var(--line-2); transition:all .25s ease;
}
.lt-step .lbl{ font-size:13.5px; color:var(--ink-faint); font-weight:500; transition:color .25s; }
.lt-step.active .num{ background:linear-gradient(180deg,var(--accent),var(--accent-strong)); color:#fff; border-color:var(--accent-strong); box-shadow:0 6px 14px -7px rgba(14,124,102,.7); }
.lt-step.active .lbl{ color:var(--ink); font-weight:600; }
.lt-step.done .num{ background:var(--accent-soft); color:var(--accent-strong); border-color:var(--accent-line); }
.lt-step.done .lbl{ color:var(--accent-strong); }
.lt-steps .bar{ width:64px; height:0; border-top:2px dotted var(--line-2); }

/* ---- generic card / section ------------------------------------------ */
.lt-card{ background:var(--card); border:1px solid var(--line); border-radius:var(--radius);
  box-shadow:var(--shadow); padding:30px 34px; }
.lt-section-h{ font-size:13px; font-weight:600; color:var(--ink-soft); letter-spacing:.3px;
  margin:26px 2px 12px 2px; display:flex; align-items:center; gap:8px; }
.lt-section-h::before{ content:""; width:14px; height:2px; background:var(--gold); border-radius:2px; }
.lt-lede{ text-align:center; color:var(--ink-soft); font-size:14px; font-weight:300; margin:2px 0 26px; }
.lt-divider{ height:1px; background:var(--line); margin:26px 0 22px; }

/* ---- upload slot labels + thumbnails --------------------------------- */
.lt-slot-lbl{ text-align:center; margin-bottom:10px; }
.lt-slot-lbl .ic{ display:inline-flex; width:40px; height:40px; border-radius:11px; margin-bottom:8px;
  align-items:center; justify-content:center; background:var(--accent-soft); color:var(--accent-strong);
  border:1px solid var(--accent-line); }
.lt-slot-lbl b{ display:block; font-size:14.5px; color:var(--ink); font-weight:600; }
.lt-slot-lbl span{ display:block; font-size:12px; color:var(--ink-faint); font-weight:300; margin-top:2px; }
.lt-thumb{ margin-top:12px; border-radius:12px; overflow:hidden; border:1px solid var(--line-2); background:var(--card); position:relative; }
.lt-thumb img{ width:100%; height:150px; object-fit:cover; display:block; }
.lt-thumb-filled{ border:1.5px solid var(--accent-line); box-shadow:0 0 0 4px var(--accent-soft); }
.lt-thumb .check{ position:absolute; inset-block-start:8px; inset-inline-end:8px; width:26px; height:26px;
  border-radius:50%; background:linear-gradient(180deg,var(--accent),var(--accent-strong)); color:#fff;
  display:flex; align-items:center; justify-content:center; font-size:14px; box-shadow:0 4px 10px -4px rgba(14,124,102,.8);
  animation:lt-pop .35s cubic-bezier(.2,1.4,.4,1) both; }
@keyframes lt-pop{ from{transform:scale(0); opacity:0;} to{transform:scale(1); opacity:1;} }
.lt-thumb .cap{ font-size:11.5px; color:var(--ink-soft); text-align:center; padding:7px 4px; background:var(--bg); }

/* ---- field heads + copy buttons -------------------------------------- */
.lt-fhead{ display:flex; align-items:center; gap:8px; margin:2px 2px 7px; height:22px; }
.lt-fnum{ width:21px; height:21px; border-radius:6px; background:var(--accent-soft); color:var(--accent-strong);
  border:1px solid var(--accent-line); font-size:11.5px; font-weight:600; display:flex; align-items:center; justify-content:center; flex:0 0 auto; }
.lt-fnum.aux{ background:var(--gold-soft); color:#8a6a1e; border-color:var(--gold-line); }
.lt-flabel{ font-size:13px; font-weight:600; color:var(--ink); }
.lt-aux{ font-size:11px; font-weight:300; color:var(--ink-faint); }
/* Inline honesty hint under a field (e.g. the year was converted from Gregorian). */
.lt-fhint{ font-size:11.5px; font-weight:400; color:#8a6a1e; margin:5px 2px 0;
  display:flex; align-items:center; gap:5px; direction:rtl; }

/* ---- inputs ----------------------------------------------------------- */
.stTextInput input, .stTextArea textarea{
  background:var(--card) !important; border:1px solid var(--line-2) !important; border-radius:10px !important;
  color:var(--ink) !important; font-size:14.5px !important; direction:rtl; text-align:right;
  line-height:1.9 !important; transition:border-color .15s, box-shadow .15s;
}
.stTextArea textarea{ resize:vertical !important; }
.stTextInput input:focus, .stTextArea textarea:focus{
  border-color:var(--accent) !important; box-shadow:0 0 0 3px var(--accent-soft) !important;
}
.stSelectbox div[data-baseweb="select"] > div{ background:var(--card) !important; border-radius:10px !important;
  border-color:var(--line-2) !important; direction:rtl; }
/* Keep the selected value text visible regardless of the OS light/dark theme
   (in dark mode the default value color is light and vanishes on our light card). */
.stSelectbox div[data-baseweb="select"], .stSelectbox div[data-baseweb="select"] *{ color:var(--ink) !important; }

/* ---- buttons ---------------------------------------------------------- */
.stButton > button{
  border-radius:999px !important; font-weight:600 !important; font-family:'IBM Plex Sans Arabic' !important;
  font-size:14px !important; transition:transform .16s ease, box-shadow .16s ease, background .16s !important;
  border:1px solid var(--line-2) !important; background:var(--card) !important; color:var(--ink) !important;
}
.stButton > button:hover{ transform:translateY(-1px); border-color:var(--accent-line) !important; color:var(--accent-strong) !important; }
.stButton > button[kind="primary"]{
  background:linear-gradient(180deg,var(--accent),var(--accent-strong)) !important; color:#fff !important;
  border:1px solid var(--accent-strong) !important; box-shadow:0 8px 18px -9px rgba(14,124,102,.75) !important;
}
.stButton > button[kind="primary"]:hover{ color:#fff !important; transform:translateY(-1px); box-shadow:0 12px 22px -10px rgba(14,124,102,.9) !important; }
.stButton > button:disabled{ opacity:.5 !important; transform:none !important; cursor:not-allowed; }
.lt-help{ text-align:center; font-size:12.5px; color:var(--ink-faint); font-weight:300; margin-top:10px; }

/* ---- file uploader ---------------------------------------------------- */
[data-testid="stFileUploaderDropzone"]{
  background:repeating-linear-gradient(45deg, var(--bg) 0 10px, var(--card) 10px 20px) !important;
  border:1.5px dashed var(--line-2) !important; border-radius:13px !important; padding:18px !important;
  transition:border-color .15s, background .15s;
}
[data-testid="stFileUploaderDropzone"]:hover{ border-color:var(--accent-line) !important; }
[data-testid="stFileUploaderDropzoneInstructions"] small{ display:none !important; }
[data-testid="stFileUploaderDropzoneInstructions"] span{ font-size:12.5px; color:var(--ink-faint); }

/* ---- extracting state ------------------------------------------------- */
/* Split into static top/bottom (rendered once → smooth animations) and a
   dynamic middle (status line + elapsed time, refreshed each second). */
.lt-extract-top{ display:flex; flex-direction:column; align-items:center; text-align:center; padding:46px 20px 0; }
.lt-extract-mid{ text-align:center; min-height:56px; }
.lt-extract-bot{ display:flex; flex-direction:column; align-items:center; text-align:center; padding:0 20px 46px; }
.lt-spinner{ width:92px; height:92px; border-radius:50%; margin-bottom:26px;
  background:conic-gradient(var(--accent) 0deg, var(--accent) 110deg, var(--accent-soft) 110deg, var(--accent-soft) 360deg);
  -webkit-mask:radial-gradient(farthest-side, transparent calc(100% - 11px), #000 calc(100% - 10px));
  mask:radial-gradient(farthest-side, transparent calc(100% - 11px), #000 calc(100% - 10px));
  animation:lt-spin .85s linear infinite; }
@keyframes lt-spin{ to{ transform:rotate(360deg); } }
.lt-extract-title{ font-size:18px; font-weight:700; color:var(--ink); }
.lt-status{ font-size:14px; color:var(--accent-strong); font-weight:500; margin:18px 0 6px; }
.lt-elapsed{ font-family:'IBM Plex Mono', monospace; direction:ltr; font-size:13px; color:var(--ink-soft); }
/* Indeterminate bar: a chunk that sweeps across continuously (never freezes). */
.lt-pbar-indet{ position:relative; width:340px; max-width:80vw; height:8px; border-radius:99px;
  background:var(--bg-2); overflow:hidden; margin-top:20px; }
.lt-pbar-indet::after{ content:""; position:absolute; inset-block:0; inline-size:38%; border-radius:99px;
  background:linear-gradient(90deg, var(--accent), var(--gold)); animation:lt-indet 1.4s ease-in-out infinite; }
@keyframes lt-indet{ 0%{ inset-inline-start:-42%; } 100%{ inset-inline-start:100%; } }
.lt-extract-note{ font-size:12px; color:var(--ink-faint); font-weight:300; margin-top:22px; max-width:440px; line-height:1.8; }

/* ---- success bar ------------------------------------------------------ */
.lt-success{ display:flex; align-items:center; gap:14px; background:var(--accent-soft);
  border:1px solid var(--accent-line); border-radius:13px; padding:16px 20px; margin-bottom:8px; }
.lt-success .ic{ width:32px; height:32px; border-radius:50%; flex:0 0 auto;
  background:linear-gradient(180deg,var(--accent),var(--accent-strong)); color:#fff;
  display:flex; align-items:center; justify-content:center; font-size:17px; }
.lt-success .t{ font-size:14.5px; font-weight:600; color:var(--accent-strong); }
.lt-success .s{ font-size:12px; font-weight:300; color:var(--ink-soft); margin-top:2px; }
.lt-chip{ margin-inline-start:auto; font-family:'IBM Plex Mono', monospace; direction:ltr;
  background:var(--card); border:1px solid var(--accent-line); color:var(--accent-strong);
  padding:6px 12px; border-radius:8px; font-size:13px; font-weight:600; white-space:nowrap; }

/* ---- alert ------------------------------------------------------------ */
.lt-alert{ border-radius:12px; padding:14px 18px; font-size:13.5px; margin-bottom:18px; line-height:1.7; }
.lt-alert-err{ background:var(--danger-soft); border:1px solid #E3B6A8; color:var(--danger); }
"""


def _inject_css() -> None:
    """Inject the design system once at the top of the script run."""
    st.markdown(f"<style>{_CSS}</style>", unsafe_allow_html=True)


# ===========================================================================
# Small rendering helpers
# ===========================================================================
def _thumb_data_url(img_bytes: bytes, max_px: int = 360) -> str:
    """Build a small base64 JPEG data URL for showing a photo thumbnail."""
    img = Image.open(io.BytesIO(img_bytes))
    img = ImageOps.exif_transpose(img).convert("RGB")
    img.thumbnail((max_px, max_px))
    buffer = io.BytesIO()
    img.save(buffer, format="JPEG", quality=80)
    return "data:image/jpeg;base64," + base64.b64encode(buffer.getvalue()).decode("ascii")


def _render_header() -> None:
    """Top app header: logo, title block, and the user chip."""
    book_svg = (
        '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M12 6.5C10.5 5 8 4.5 5 5v13c3-.5 5.5 0 7 1.5"/>'
        '<path d="M12 6.5C13.5 5 16 4.5 19 5v13c-3-.5-5.5 0-7 1.5"/></svg>'
    )
    # User chip is a PLACEHOLDER. The tool is single-user and local with no login or
    # user accounts yet (CLAUDE.md §2), so there is no real identity to show. The
    # earlier hardcoded "أمل · قسم الفهرسة" was wireframe fiction; we show a neutral
    # "unregistered user" instead. When a real login/username feature is added later,
    # this label (and the dot glyph) become the signed-in user. The chip element,
    # position, and styling are unchanged — only its content differs.
    user_svg = (
        '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
        '<circle cx="12" cy="8" r="3.4"/><path d="M5 19a7 7 0 0 1 14 0"/></svg>'
    )
    st.markdown(
        f"""
        <div class="lt-head">
          <div class="lt-logo">{book_svg}</div>
          <div class="lt-brand">
            <h1>نظام فهرسة المكتبة</h1>
            <p>إدخال الكتب والرسائل العلمية بالذكاء الاصطناعي</p>
          </div>
          <div class="lt-user"><span class="dot">{user_svg}</span> مستخدم غير مسجّل</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_steps(active: int) -> None:
    """Two-step indicator: 1 upload, 2 review. `active` is 1 or 2."""
    s1 = "active" if active == 1 else "done"
    s2 = "active" if active == 2 else ""
    check = "✓" if active == 2 else "١"
    st.markdown(
        f"""
        <div class="lt-steps">
          <div class="lt-step {s1}"><span class="num">{check}</span><span class="lbl">رفع الصور</span></div>
          <div class="bar"></div>
          <div class="lt-step {s2}"><span class="num">٢</span><span class="lbl">مراجعة البيانات</span></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ===========================================================================
# Stage 1 — Upload screen
# ===========================================================================
def _render_upload() -> None:
    """Three upload slots + the extract button."""
    st.markdown('<div class="lt-anim">', unsafe_allow_html=True)

    # Show a friendly error banner if a previous extraction failed.
    if st.session_state.get("error"):
        st.markdown(
            f'<div class="lt-alert lt-alert-err">⚠️ تعذّر استخراج البيانات: '
            f'{html.escape(st.session_state["error"])}<br>يمكنك المحاولة مرة أخرى — الصور محفوظة.</div>',
            unsafe_allow_html=True,
        )

    st.markdown(
        '<p class="lt-lede">صوّر العنصر بثلاث صور، ثم دع الأداة تستخرج بياناته الببليوغرافية.</p>',
        unsafe_allow_html=True,
    )

    nonce = st.session_state.uploader_nonce
    cols = st.columns(3, gap="medium")
    uploaded: dict[str, object] = {}

    # One styled slot per column: label block, the uploader, then a thumbnail.
    for col, (skey, label, hint) in zip(cols, SLOTS):
        with col:
            cam = (
                '<span class="ic"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" '
                'stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">'
                '<path d="M3 8.5A2.5 2.5 0 0 1 5.5 6h1L8 4h8l1.5 2h1A2.5 2.5 0 0 1 21 8.5v9A2.5 2.5 0 0 1 18.5 20h-13A2.5 2.5 0 0 1 3 17.5z"/>'
                '<circle cx="12" cy="13" r="3.2"/></svg></span>'
            )
            st.markdown(
                f'<div class="lt-slot-lbl">{cam}<b>{label}</b><span>{hint}</span></div>',
                unsafe_allow_html=True,
            )
            file = st.file_uploader(
                label,
                type=["png", "jpg", "jpeg", "webp", "heic", "heif"],
                key=f"up_{skey}_{nonce}",
                label_visibility="collapsed",
            )
            uploaded[skey] = file
            # Filled (success) state: thumbnail + checkmark badge.
            if file is not None:
                url = _thumb_data_url(file.getvalue())
                st.markdown(
                    f'<div class="lt-thumb lt-thumb-filled"><img src="{url}"/>'
                    f'<span class="check">✓</span></div>',
                    unsafe_allow_html=True,
                )

    # Extract is enabled only when all three slots are filled.
    all_filled = all(v is not None for v in uploaded.values())

    st.markdown('<div style="height:26px"></div>', unsafe_allow_html=True)
    cta = st.columns([1, 1.3, 1])
    with cta[1]:
        clicked = st.button(
            "استخراج البيانات",
            type="primary",
            use_container_width=True,
            disabled=not all_filled,
        )
        note = (
            "تستغرق المعالجة على الجهاز نحو دقيقتين إلى ثلاث دقائق"
            if all_filled
            else "الرجاء إرفاق الصور الثلاث لتفعيل الاستخراج"
        )
        st.markdown(f'<p class="lt-help">{note}</p>', unsafe_allow_html=True)

    # On click: snapshot the photo bytes and switch to the extracting flow.
    if clicked and all_filled:
        st.session_state.photo_bytes = {k: uploaded[k].getvalue() for k in uploaded}
        st.session_state.pending_extract = True
        st.session_state.error = None
        st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)


# ===========================================================================
# Extracting state (Stages 2–3) — runs the model with a live status display
# ===========================================================================
def _do_extraction(photo_bytes_list: list[bytes]) -> dict:
    """Background work: preprocess each image, then one extraction call.

    Runs in a worker thread — must NOT call Streamlit. Image order matches the
    prompt's expectation: cover, inner title page, abstract — so the first two are
    the metadata images and the rest are the abstract page(s).

    preprocess_for_extraction gives the abstract a higher resolution ONLY in
    ABSTRACT_MODE="ocr" (PP-OCRv5 is starved at 1600px — V2 Step 21), while keeping the
    metadata images at MAX_IMAGE_EDGE_PX so the VLM's Call 1 is byte-identical. Under
    the current default (vlm_split) this is byte-for-byte the previous behavior.
    """
    metadata_images = photo_bytes_list[:2]   # [cover, inner title page]
    abstract_images = photo_bytes_list[2:]   # abstract page(s)
    images_b64 = image_processing.preprocess_for_extraction(metadata_images, abstract_images)
    return extraction.extract_fields(images_b64)


def _fmt_elapsed(seconds: float) -> str:
    """Format elapsed seconds as mm:ss for the live counter."""
    minutes, secs = divmod(int(seconds), 60)
    return f"{minutes:02d}:{secs:02d}"


def _status_html(message: str, elapsed: str) -> str:
    """The dynamic middle of the extracting panel: status line + elapsed time."""
    return (
        '<div class="lt-extract-mid">'
        f'<div class="lt-status">{message}</div>'
        f'<div class="lt-elapsed">⏱ {elapsed}</div>'
        "</div>"
    )


def _run_extraction_flow() -> None:
    """Render the extracting panel, run the model, then advance to review.

    The real duration is unknown and highly variable (~90s for one image, a few
    minutes for three, plus occasional multi-minute cold starts) and Ollama
    reports no progress, so a determinate bar paced to a fixed time inevitably
    stalls. Instead we show an INDETERMINATE bar (always moving, never lying)
    plus an honest elapsed-time counter. The spinner and bar are rendered ONCE so
    their CSS animations stay smooth; only the status line + timer refresh each
    second while the model runs in a background thread.
    """
    photos = st.session_state.photo_bytes
    ordered = [photos["cover"], photos["title"], photos["abstract"]]

    # Static top (spinner + title) — rendered once for a smooth, reset-free spin.
    st.markdown(
        '<div class="lt-extract-top lt-anim">'
        '<div class="lt-spinner"></div>'
        '<div class="lt-extract-title">جارٍ استخراج البيانات الببليوغرافية</div>'
        "</div>",
        unsafe_allow_html=True,
    )
    # Dynamic middle (status line + elapsed time) — the only part we refresh.
    status_ph = st.empty()
    # Static bottom (indeterminate bar + note) — rendered once so the bar sweeps
    # continuously instead of resetting on every refresh.
    st.markdown(
        '<div class="lt-extract-bot">'
        '<div class="lt-pbar-indet"></div>'
        '<div class="lt-extract-note">تتم المعالجة محليًا على هذا الجهاز للحفاظ على '
        "خصوصية البيانات — يُرجى عدم إغلاق النافذة. تستغرق العملية عادةً دقيقتين إلى ثلاث دقائق.</div>"
        "</div>",
        unsafe_allow_html=True,
    )

    try:
        with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
            future = pool.submit(_do_extraction, ordered)
            start = time.time()
            # Refresh the status text + elapsed counter once a second until done.
            while not future.done():
                elapsed = time.time() - start
                idx = min(len(EXTRACT_MESSAGES) - 1, int(elapsed / STATUS_MSG_SECONDS))
                status_ph.markdown(
                    _status_html(EXTRACT_MESSAGES[idx], _fmt_elapsed(elapsed)),
                    unsafe_allow_html=True,
                )
                time.sleep(1.0)
            result = future.result()  # re-raises any error from the worker
    except (extraction.ExtractionError, image_processing.ImageProcessingError) as exc:
        # Expected, user-facing failures: show the message on the upload screen.
        st.session_state.pending_extract = False
        st.session_state.error = str(exc)
        st.rerun()
    except Exception as exc:  # noqa: BLE001 — last-resort guard so the UI never crashes
        st.session_state.pending_extract = False
        st.session_state.error = f"خطأ غير متوقع: {exc}"
        st.rerun()
    else:
        # Success: seed the review fields and switch to the review screen.
        st.session_state.pending_extract = False
        _enter_review(result)
        st.rerun()


# ===========================================================================
# Stage 4 — Review screen (the human gate)
# ===========================================================================
def _enter_review(result: dict) -> None:
    """Store the raw extraction and pre-seed the editable field widgets."""
    st.session_state.extracted = result
    st.session_state.screen = "review"
    # Seed widget state BEFORE the widgets are instantiated (safe here, because
    # the review widgets were not rendered during the extracting run).
    st.session_state["f_title"] = result.get("title") or ""
    st.session_state["f_author"] = result.get("author") or ""
    st.session_state["f_supervisor"] = result.get("supervisor") or ""
    year = result.get("year")
    st.session_state["f_year"] = "" if year is None else str(year)
    # Honest-UI signal: did extraction convert this year from Gregorian to Hijri?
    # Drives a small "approximate / converted" hint beside the year field below.
    st.session_state["year_converted"] = bool(result.get("year_converted"))
    st.session_state["f_college"] = result.get("college") or ""
    st.session_state["f_department"] = result.get("department") or ""
    st.session_state["f_abstract"] = result.get("abstract") or ""
    lang = result.get("language")
    st.session_state["f_language"] = LANG_DISPLAY.get(lang, "عربي")


def _field_head(num: str, label: str, key: str, aux: bool = False) -> None:
    """Render a field's number+label row with a copy button beside it."""
    head = st.columns([6, 1])
    with head[0]:
        num_cls = "lt-fnum aux" if aux else "lt-fnum"
        st.markdown(
            f'<div class="lt-fhead"><span class="{num_cls}">{num}</span>'
            f'<span class="lt-flabel">{label}</span></div>',
            unsafe_allow_html=True,
        )
    with head[1]:
        # Mark which field to copy; the value is read at end of render (latest edit).
        if st.button("نسخ", key=f"copy_{key}", use_container_width=True, help="نسخ القيمة"):
            st.session_state._copy_key = key


def _text_field(num: str, label: str, key: str) -> None:
    """A short single-line field (half width)."""
    _field_head(num, label, key)
    st.text_input(label, key=key, label_visibility="collapsed")


def _text_area_field(num: str, label: str, key: str, height: int) -> None:
    """A full-width multi-line field (title / abstract)."""
    _field_head(num, label, key)
    st.text_area(label, key=key, label_visibility="collapsed", height=height)


def _language_field() -> None:
    """Auxiliary language selector (drives the Midad template in Step 6)."""
    st.markdown(
        '<div class="lt-fhead"><span class="lt-fnum aux">⚑</span>'
        '<span class="lt-flabel">لغة السجل <span class="lt-aux">(لاختيار قالب Midad)</span></span></div>',
        unsafe_allow_html=True,
    )
    st.selectbox(
        "لغة السجل",
        options=list(LANG_DISPLAY.values()),
        key="f_language",
        label_visibility="collapsed",
    )


def _render_review(done: bool) -> None:
    """Photo strip + the 7-field form + actions. `done` adds the success bar."""
    st.markdown('<div class="lt-anim">', unsafe_allow_html=True)

    # Success bar (done state): local record id, copy hint.
    if done:
        rid = st.session_state.get("record_id")
        st.markdown(
            f"""
            <div class="lt-success">
              <span class="ic">✓</span>
              <div>
                <div class="t">تم حفظ السجل محليًا بنجاح.</div>
                <div class="s">انسخ الحقول وأدخلها في Midad يدويًا الآن — وسيُفعّل الإرسال التلقائي في الخطوة التالية.</div>
              </div>
              <span class="lt-chip">سجل&nbsp;#{rid}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # a) Photo thumbnails — stay visible during review.
    st.markdown('<div class="lt-section-h">الصور المرفقة</div>', unsafe_allow_html=True)
    photos = st.session_state.get("photo_bytes", {})
    captions = {"cover": "الغلاف", "title": "صفحة العنوان", "abstract": "الملخّص"}
    tcols = st.columns(3, gap="small")
    for col, skey in zip(tcols, ["cover", "title", "abstract"]):
        with col:
            if photos.get(skey):
                url = _thumb_data_url(photos[skey])
                st.markdown(
                    f'<div class="lt-thumb"><img src="{url}"/>'
                    f'<div class="cap">{captions[skey]}</div></div>',
                    unsafe_allow_html=True,
                )

    # b) The editable form (the Stage-4 gate).
    st.markdown('<div class="lt-section-h">البيانات المُستخرَجة</div>', unsafe_allow_html=True)
    _text_area_field("١", "العنوان الكامل", "f_title", height=84)

    row = st.columns(2, gap="medium")
    with row[0]:
        _text_field("٢", "اسم الطالب / المؤلف", "f_author")
    with row[1]:
        _text_field("٣", "اسم المشرف", "f_supervisor")

    row = st.columns(2, gap="medium")
    with row[0]:
        _text_field("٤", "السنة (هجري)", "f_year")
        # Honesty hint: when extraction converted a printed Gregorian year, the shown
        # Hijri number is a ±1-year approximation that never appeared on the document.
        # Flag it so the reviewer does not trust it as if it were printed.
        if st.session_state.get("year_converted"):
            st.markdown(
                '<div class="lt-fhint">≈ محوّل من ميلادي تقريبًا</div>',
                unsafe_allow_html=True,
            )
    with row[1]:
        _text_field("٥", "الكلية", "f_college")

    row = st.columns(2, gap="medium")
    with row[0]:
        _text_field("٦", "القسم", "f_department")
    with row[1]:
        _language_field()

    _text_area_field("٧", "الملخّص", "f_abstract", height=180)

    # c) Actions.
    st.markdown('<div class="lt-divider"></div>', unsafe_allow_html=True)
    if not done:
        actions = st.columns([1.3, 1.3, 1])
        with actions[0]:
            if st.button("حفظ السجل", type="primary", use_container_width=True):
                _save_and_continue()
        with actions[1]:
            st.button(
                "إرسال إلى Midad",
                use_container_width=True,
                disabled=True,
                help="الإرسال التلقائي معطّل مؤقتًا — بانتظار صلاحية الوصول إلى Midad وفحص محدِّداته",
            )
        with actions[2]:
            if st.button("تفريغ والبدء من جديد", use_container_width=True):
                _reset()
                st.rerun()
        st.markdown(
            '<p class="lt-help">«حفظ السجل» يخزّن البيانات محليًا. الإرسال التلقائي إلى Midad معطّل '
            "حتى تتوفّر صلاحية الوصول إلى الموقع وفحص محدِّداته — استخدم أزرار «نسخ» لإدخال الحقول يدويًا.</p>",
            unsafe_allow_html=True,
        )
    else:
        actions = st.columns([1.3, 1])
        with actions[0]:
            st.button(
                "إرسال إلى Midad",
                use_container_width=True,
                disabled=True,
                help="الإرسال التلقائي معطّل مؤقتًا — بانتظار صلاحية الوصول إلى Midad وفحص محدِّداته",
            )
        with actions[1]:
            if st.button("تفريغ والبدء من جديد", use_container_width=True):
                _reset()
                st.rerun()

    # Resolve any pending copy request now that all inputs hold their latest values.
    _handle_copy()

    st.markdown("</div>", unsafe_allow_html=True)


# ===========================================================================
# Actions: save (Stage 6), reset, copy-to-clipboard
# ===========================================================================
def _save_and_continue() -> None:
    """Persist the reviewed record to SQLite and move to the done state."""
    # Build the operator-approved dict from the LIVE field values.
    final = {
        "title": st.session_state.get("f_title") or None,
        "author": st.session_state.get("f_author") or None,
        "supervisor": st.session_state.get("f_supervisor") or None,
        # Year is free-text here (may include "هـ"); stored as the operator left it.
        "year": st.session_state.get("f_year") or None,
        "college": st.session_state.get("f_college") or None,
        "department": st.session_state.get("f_department") or None,
        "abstract": st.session_state.get("f_abstract") or None,
        "language": LANG_BACK.get(st.session_state.get("f_language", "عربي"), "arabic"),
    }
    # The raw extraction is persisted as extracted_json. It intentionally includes
    # the `year_converted` metadata flag (set in extraction.py) — kept as provenance
    # so the future records/history page (V2 Step 11) can show that a year was an
    # approximate Gregorian→Hijri conversion, not a value printed on the document.
    extracted = st.session_state.get("extracted", {})

    try:
        record_id = database.save_record(
            json.dumps(extracted, ensure_ascii=False),
            json.dumps(final, ensure_ascii=False),
            status=database.STATUS_EXTRACTED,
        )
    except database.DatabaseError as exc:
        st.error(f"تعذّر حفظ السجل: {exc}")
        return

    st.session_state.record_id = record_id
    st.session_state.screen = "done"
    st.rerun()


def _reset() -> None:
    """Clear photos, fields, and status; return to a fresh upload screen."""
    for key in list(st.session_state.keys()):
        if key.startswith("f_") or key in (
            "extracted",
            "photo_bytes",
            "record_id",
            "error",
            "_copy_key",
            "year_converted",
        ):
            del st.session_state[key]
    st.session_state.screen = "upload"
    # Bump the nonce so the file_uploader widgets reset to empty.
    st.session_state.uploader_nonce += 1


def _handle_copy() -> None:
    """If a copy button was clicked, copy that field's live value to the clipboard.

    Uses pyperclip, which writes to the OS clipboard of the machine running the
    app. That is correct for this LOCAL desktop tool — the Streamlit server and
    the operator's browser are the same machine. (An earlier in-browser JS
    approach failed silently because clipboard writes from Streamlit's sandboxed
    component iframe are blocked without a user gesture.) The value is read from
    session_state on the rerun the click triggered, so it reflects the latest
    edits the operator made before copying.
    """
    key = st.session_state.pop("_copy_key", None)
    if not key:
        return
    value = st.session_state.get(key, "") or ""
    try:
        pyperclip.copy(value)
        st.toast("تم النسخ ✓", icon="✅")
    except Exception as exc:  # noqa: BLE001 — clipboard backend unavailable
        st.toast(f"تعذّر النسخ: {exc}", icon="⚠️")


# ===========================================================================
# State + entry point
# ===========================================================================
def _ensure_state() -> None:
    """Initialize session defaults once."""
    st.session_state.setdefault("screen", "upload")  # upload | review | done
    st.session_state.setdefault("pending_extract", False)
    st.session_state.setdefault("uploader_nonce", 0)
    st.session_state.setdefault("error", None)


def _ensure_warm() -> None:
    """Warm the GPU model once per session so the first extraction isn't a cold start.

    Step 20: on the GPU server it is the COLD START (loading the 32B model), not
    generation, that risks the proxy's 120s timeout. We pay it ONCE here, at startup,
    with a cheap text-only ping. Guarded by `warm_done` so it does not re-fire on
    every Streamlit rerun. On failure (e.g. the pod is stopped) it records a flag so
    main() can show a clear Arabic message instead of failing mid-extraction.
    """
    if st.session_state.get("warm_done"):
        return
    with st.spinner("جارٍ تجهيز النموذج على الخادم… قد يستغرق هذا دقيقة عند أول تشغيل"):
        try:
            extraction.warm_up_model()
            st.session_state.warm_error = None
        except extraction.ExtractionError as exc:
            st.session_state.warm_error = str(exc)
        except Exception as exc:  # noqa: BLE001 — never let warm-up crash the UI
            st.session_state.warm_error = f"خطأ غير متوقع: {exc}"
    st.session_state.warm_done = True


def main() -> None:
    """Render the app for the current state."""
    st.set_page_config(
        page_title="نظام فهرسة المكتبة",
        page_icon="📖",
        layout="wide",
    )
    _inject_css()
    _ensure_state()

    # Stage 6 storage must exist before anything else.
    try:
        database.init_db()
    except database.DatabaseError as exc:
        st.error(f"تعذّر تهيئة قاعدة البيانات: {exc}")

    _render_header()

    # Step 20: warm the GPU model once at startup so the operator's first real
    # extraction is not a multi-minute cold start. If the server is unreachable
    # (e.g. the pod is stopped), tell the operator plainly in Arabic.
    _ensure_warm()
    if st.session_state.get("warm_error"):
        st.markdown(
            '<div class="lt-alert lt-alert-err">⚠️ السيرفر غير متاح — يرجى تشغيل الـ pod أولاً.</div>',
            unsafe_allow_html=True,
        )

    active_step = 2 if st.session_state.screen in ("review", "done") else 1
    _render_steps(active_step)

    # Route to the right body for the current state.
    if st.session_state.pending_extract:
        _run_extraction_flow()
    elif st.session_state.screen == "upload":
        _render_upload()
    else:
        _render_review(done=st.session_state.screen == "done")


# Streamlit runs this module top-to-bottom with __name__ == "__main__".
if __name__ == "__main__":
    main()
