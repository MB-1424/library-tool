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
built in a later step. For now the review screen SAVES the record locally and
the per-field copy buttons are the manual path into Midad. The UI is Arabic and
rendered right-to-left; all heavy logic lives in the `core` package so this
Streamlit layer stays a thin, replaceable shell.

STATUS: V2 Step 11 — the records page now runs on REAL data. Its Step 22 "Huna
Aseer" design, both themes and the Step 23 auth gate are unchanged; this step
only swapped the data source and added what the log was missing:
  - every row comes from database.get_all_records(), newest first;
  - CSV export, built server-side (core/records_export.py) so Arabic opens
    correctly in Excel;
  - a duplicate caution on the review screen when the same title+author is
    already logged (core/duplicates.py).
The extraction pipeline, config engine settings, auth and the `records` schema
are all untouched. Midad submission remains scaffolded-but-disabled since V1, so
the records page's retry/submit actions are shown DISABLED rather than allowed to
fabricate a status change over real records.

🔒 The login is a LOCK ON A DOOR, NOT A SAFE: the SQLite file is unencrypted on
disk, so anyone with file access to the machine can read every record regardless
of it. No screen may imply the catalogued data is encrypted or protected.
"""

from __future__ import annotations

import base64
import concurrent.futures
import functools
import html
import io
import json
import re
import time
from datetime import datetime, timedelta
from pathlib import Path
from string import Template

import pyperclip
import streamlit as st
from PIL import Image, ImageOps
from streamlit.components.v1 import html as components_html

import config
from core import auth, database, duplicates, extraction, image_processing, records_export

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
# NOTE: the Huna Aseer design mock ships fake per-field status strings ("جارٍ قراءة
# صورة الغلاف…", "استخراج اسم المؤلف والمشرف…"). We deliberately DO NOT adopt those —
# they would reintroduce exactly the dishonest progress theatre the project removed
# in V2 Step 6. We keep the honest vague messages + the real elapsed timer instead.
EXTRACT_MESSAGES = [
    "جارٍ تحليل الصور…",
    "تتم المعالجة محليًا على الجهاز…",
    "دقائق بسيطة للإنتهاء…",
    "يُرجى الانتظار…",
]

# ---------------------------------------------------------------------------
# Brand / footer text.
# TODO: move these to a presentation-config block in config.py once one exists.
# Kept here as UI constants for now so this pure-presentation step does not touch
# config.py (its engine settings are explicitly out of scope for V2 Step 22).
# ---------------------------------------------------------------------------
WORDMARK_AR = "مكتبة الجامعة"
WORDMARK_EN = "UNIVERSITY LIBRARY"
TOOL_NAME = "نظام فهرسة الكتب والرسائل العلمية"
OWNER_NAME = "اسمك هنا"          # the tool owner; university is shown as a partner
CONTACT_EMAIL = "MyEmail@gmail.com"
APP_VERSION = "١٫٢٫٠"

# The 7 bibliographic fields + the widget key and input kind used on the review
# screen. `kind`: "text" (half-width), "area" (full-width short), "area-tall".
FIELD_DEFS = [
    ("١", "العنوان الكامل", "f_title", "area"),
    ("٢", "اسم الطالب / المؤلف", "f_author", "text"),
    ("٣", "اسم المشرف", "f_supervisor", "text"),
    ("٤", "السنة (هجري)", "f_year", "text"),
    ("٥", "الكلية", "f_college", "text"),
    ("٦", "القسم", "f_department", "text"),
    ("٧", "الملخّص", "f_abstract", "area-tall"),
]


# ===========================================================================
# Self-hosted fonts (offline-first; NO Google Fonts CDN). The woff2 files live in
# static/fonts/ and are served locally by Streamlit at app/static/... . This block
# is unchanged from the previous version — it satisfies the offline-first / no-CDN
# principle (V2 Step 4). The Huna Aseer design mock @imports Google Fonts (incl.
# "Aref Ruqaa Ink"); we deliberately DROP that CDN import and render the wordmark
# in IBM Plex Sans Arabic 700 instead (Aref Ruqaa can be self-hosted later if the
# exact wordmark face is wanted).
# ===========================================================================
_FONT_FACE_CSS = """
@font-face {
  font-family: 'IBM Plex Mono'; font-style: normal; font-weight: 500; font-display: swap;
  src: url('app/static/fonts/ibmplexmono-500-latin.woff2') format('woff2');
  unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD;
}
@font-face {
  font-family: 'IBM Plex Mono'; font-style: normal; font-weight: 600; font-display: swap;
  src: url('app/static/fonts/ibmplexmono-600-latin.woff2') format('woff2');
  unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD;
}
@font-face {
  font-family: 'IBM Plex Sans Arabic'; font-style: normal; font-weight: 300; font-display: swap;
  src: url('app/static/fonts/ibmplexsansarabic-300-arabic.woff2') format('woff2');
  unicode-range: U+0600-06FF, U+0750-077F, U+0870-088E, U+0890-0891, U+0897-08E1, U+08E3-08FF, U+200C-200E, U+2010-2011, U+204F, U+2E41, U+FB50-FDFF, U+FE70-FE74, U+FE76-FEFC, U+102E0-102FB, U+10E60-10E7E, U+10EC2-10EC4, U+10EFC-10EFF, U+1EE00-1EE03, U+1EE05-1EE1F, U+1EE21-1EE22, U+1EE24, U+1EE27, U+1EE29-1EE32, U+1EE34-1EE37, U+1EE39, U+1EE3B, U+1EE42, U+1EE47, U+1EE49, U+1EE4B, U+1EE4D-1EE4F, U+1EE51-1EE52, U+1EE54, U+1EE57, U+1EE59, U+1EE5B, U+1EE5D, U+1EE5F, U+1EE61-1EE62, U+1EE64, U+1EE67-1EE6A, U+1EE6C-1EE72, U+1EE74-1EE77, U+1EE79-1EE7C, U+1EE7E, U+1EE80-1EE89, U+1EE8B-1EE9B, U+1EEA1-1EEA3, U+1EEA5-1EEA9, U+1EEAB-1EEBB, U+1EEF0-1EEF1;
}
@font-face {
  font-family: 'IBM Plex Sans Arabic'; font-style: normal; font-weight: 300; font-display: swap;
  src: url('app/static/fonts/ibmplexsansarabic-300-latin.woff2') format('woff2');
  unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD;
}
@font-face {
  font-family: 'IBM Plex Sans Arabic'; font-style: normal; font-weight: 400; font-display: swap;
  src: url('app/static/fonts/ibmplexsansarabic-400-arabic.woff2') format('woff2');
  unicode-range: U+0600-06FF, U+0750-077F, U+0870-088E, U+0890-0891, U+0897-08E1, U+08E3-08FF, U+200C-200E, U+2010-2011, U+204F, U+2E41, U+FB50-FDFF, U+FE70-FE74, U+FE76-FEFC, U+102E0-102FB, U+10E60-10E7E, U+10EC2-10EC4, U+10EFC-10EFF, U+1EE00-1EE03, U+1EE05-1EE1F, U+1EE21-1EE22, U+1EE24, U+1EE27, U+1EE29-1EE32, U+1EE34-1EE37, U+1EE39, U+1EE3B, U+1EE42, U+1EE47, U+1EE49, U+1EE4B, U+1EE4D-1EE4F, U+1EE51-1EE52, U+1EE54, U+1EE57, U+1EE59, U+1EE5B, U+1EE5D, U+1EE5F, U+1EE61-1EE62, U+1EE64, U+1EE67-1EE6A, U+1EE6C-1EE72, U+1EE74-1EE77, U+1EE79-1EE7C, U+1EE7E, U+1EE80-1EE89, U+1EE8B-1EE9B, U+1EEA1-1EEA3, U+1EEA5-1EEA9, U+1EEAB-1EEBB, U+1EEF0-1EEF1;
}
@font-face {
  font-family: 'IBM Plex Sans Arabic'; font-style: normal; font-weight: 400; font-display: swap;
  src: url('app/static/fonts/ibmplexsansarabic-400-latin.woff2') format('woff2');
  unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD;
}
@font-face {
  font-family: 'IBM Plex Sans Arabic'; font-style: normal; font-weight: 500; font-display: swap;
  src: url('app/static/fonts/ibmplexsansarabic-500-arabic.woff2') format('woff2');
  unicode-range: U+0600-06FF, U+0750-077F, U+0870-088E, U+0890-0891, U+0897-08E1, U+08E3-08FF, U+200C-200E, U+2010-2011, U+204F, U+2E41, U+FB50-FDFF, U+FE70-FE74, U+FE76-FEFC, U+102E0-102FB, U+10E60-10E7E, U+10EC2-10EC4, U+10EFC-10EFF, U+1EE00-1EE03, U+1EE05-1EE1F, U+1EE21-1EE22, U+1EE24, U+1EE27, U+1EE29-1EE32, U+1EE34-1EE37, U+1EE39, U+1EE3B, U+1EE42, U+1EE47, U+1EE49, U+1EE4B, U+1EE4D-1EE4F, U+1EE51-1EE52, U+1EE54, U+1EE57, U+1EE59, U+1EE5B, U+1EE5D, U+1EE5F, U+1EE61-1EE62, U+1EE64, U+1EE67-1EE6A, U+1EE6C-1EE72, U+1EE74-1EE77, U+1EE79-1EE7C, U+1EE7E, U+1EE80-1EE89, U+1EE8B-1EE9B, U+1EEA1-1EEA3, U+1EEA5-1EEA9, U+1EEAB-1EEBB, U+1EEF0-1EEF1;
}
@font-face {
  font-family: 'IBM Plex Sans Arabic'; font-style: normal; font-weight: 500; font-display: swap;
  src: url('app/static/fonts/ibmplexsansarabic-500-latin.woff2') format('woff2');
  unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD;
}
@font-face {
  font-family: 'IBM Plex Sans Arabic'; font-style: normal; font-weight: 600; font-display: swap;
  src: url('app/static/fonts/ibmplexsansarabic-600-arabic.woff2') format('woff2');
  unicode-range: U+0600-06FF, U+0750-077F, U+0870-088E, U+0890-0891, U+0897-08E1, U+08E3-08FF, U+200C-200E, U+2010-2011, U+204F, U+2E41, U+FB50-FDFF, U+FE70-FE74, U+FE76-FEFC, U+102E0-102FB, U+10E60-10E7E, U+10EC2-10EC4, U+10EFC-10EFF, U+1EE00-1EE03, U+1EE05-1EE1F, U+1EE21-1EE22, U+1EE24, U+1EE27, U+1EE29-1EE32, U+1EE34-1EE37, U+1EE39, U+1EE3B, U+1EE42, U+1EE47, U+1EE49, U+1EE4B, U+1EE4D-1EE4F, U+1EE51-1EE52, U+1EE54, U+1EE57, U+1EE59, U+1EE5B, U+1EE5D, U+1EE5F, U+1EE61-1EE62, U+1EE64, U+1EE67-1EE6A, U+1EE6C-1EE72, U+1EE74-1EE77, U+1EE79-1EE7C, U+1EE7E, U+1EE80-1EE89, U+1EE8B-1EE9B, U+1EEA1-1EEA3, U+1EEA5-1EEA9, U+1EEAB-1EEBB, U+1EEF0-1EEF1;
}
@font-face {
  font-family: 'IBM Plex Sans Arabic'; font-style: normal; font-weight: 600; font-display: swap;
  src: url('app/static/fonts/ibmplexsansarabic-600-latin.woff2') format('woff2');
  unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD;
}
@font-face {
  font-family: 'IBM Plex Sans Arabic'; font-style: normal; font-weight: 700; font-display: swap;
  src: url('app/static/fonts/ibmplexsansarabic-700-arabic.woff2') format('woff2');
  unicode-range: U+0600-06FF, U+0750-077F, U+0870-088E, U+0890-0891, U+0897-08E1, U+08E3-08FF, U+200C-200E, U+2010-2011, U+204F, U+2E41, U+FB50-FDFF, U+FE70-FE74, U+FE76-FEFC, U+102E0-102FB, U+10E60-10E7E, U+10EC2-10EC4, U+10EFC-10EFF, U+1EE00-1EE03, U+1EE05-1EE1F, U+1EE21-1EE22, U+1EE24, U+1EE27, U+1EE29-1EE32, U+1EE34-1EE37, U+1EE39, U+1EE3B, U+1EE42, U+1EE47, U+1EE49, U+1EE4B, U+1EE4D-1EE4F, U+1EE51-1EE52, U+1EE54, U+1EE57, U+1EE59, U+1EE5B, U+1EE5D, U+1EE5F, U+1EE61-1EE62, U+1EE64, U+1EE67-1EE6A, U+1EE6C-1EE72, U+1EE74-1EE77, U+1EE79-1EE7C, U+1EE7E, U+1EE80-1EE89, U+1EE8B-1EE9B, U+1EEA1-1EEA3, U+1EEA5-1EEA9, U+1EEAB-1EEBB, U+1EEF0-1EEF1;
}
@font-face {
  font-family: 'IBM Plex Sans Arabic'; font-style: normal; font-weight: 700; font-display: swap;
  src: url('app/static/fonts/ibmplexsansarabic-700-latin.woff2') format('woff2');
  unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD;
}
"""


# ===========================================================================
# Huna Aseer design tokens — Saudi heritage palette, warm paper, bronze/gold
# chrome, deep-green/gold/red sadu accents. Values are the EXACT tokens from the
# design bundle's brand-refined.css (light + dark). Streamlit renders server-side,
# so instead of a `html[data-theme]` attribute + localStorage (unreachable from
# Python without a fragile iframe→parent hack) we resolve the theme in Python and
# emit the correct CSS variables directly. Same visual result, no flash.
# ===========================================================================
_LIGHT = {
    "gold": "rgb(193,136,53)", "gold_light": "rgb(208,158,86)",
    "gold_dark": "rgb(166,113,38)", "gold_deep": "rgb(120,80,24)",
    "gold_tint": "#f4ead6", "gold_line": "rgba(166,113,38,.32)",
    "green": "rgb(34,67,41)", "green_bright": "rgb(27,131,84)",
    "green_soft": "#ecf4ee", "green_line": "rgba(27,131,84,.36)",
    # Legible green TEXT token: deep green on the light theme; the reference
    # brightens green text/labels in dark mode, so this switches to green-bright
    # there (the deep green is only readable on light surfaces). See Bug 2.
    "green_text": "rgb(34,67,41)",
    "red": "rgb(148,38,40)", "red_soft": "#f7ece9",
    "page": "#f7f3e8", "page2": "#fdfbf3", "card": "#fffefb", "field": "#fffdf8",
    "ink": "rgb(38,40,44)", "ink700": "rgb(64,66,70)",
    "ink600": "rgb(96,94,86)", "ink400": "rgb(150,144,130)",
    "line": "#e4ddca", "line_soft": "#ece6d6",
    "sh_card": "0 1px 2px rgba(60,44,16,.05), 0 18px 48px -22px rgba(70,52,20,.30)",
    "sh_field_focus": "0 0 0 3px rgba(27,131,84,.13)",
    "sh_btn": "0 8px 20px -10px rgba(166,113,38,.7), inset 0 1px 0 rgba(255,255,255,.25)",
    # theme-specific chrome
    "glow": "radial-gradient(130% 70% at 50% -15%, rgba(193,136,53,.10), transparent 58%), radial-gradient(80% 55% at 100% 105%, rgba(148,38,40,.045), transparent 55%)",
    "topbar_grad": "linear-gradient(180deg, rgb(201,153,82) 0%, rgb(178,128,58) 100%)",
    "topbar_border": "rgba(80,52,14,.35)",
    "topbar_shadow": "inset 0 1px 0 rgba(255,255,255,.22), 0 8px 26px -12px rgba(70,46,12,.55)",
    "subnav_bg": "#fdfbf3",
    "steps_bg": "#f6f0e2", "step_num_bg": "#e9e1cf", "step_muted": "rgb(170,154,124)",
    "sec_head": "rgb(148,38,40)", "err_color": "rgb(148,38,40)", "err_ic_bg": "#f7ece9",
    "done_grad": "linear-gradient(180deg, #f1f8f3, #ecf4ee)", "done_rid_bg": "#fff",
    "prog_track": "#ece4d2", "placeholder": "#cfc8b6", "focus_bg": "#ffffff",
    "thumb_grad": "linear-gradient(135deg, rgba(34,67,41,.09), rgba(193,136,53,.13)), repeating-linear-gradient(135deg, #ece7d8 0 8px, #e2dccb 8px 9px)",
    "thumb_border": "rgba(34,67,41,.18)",
    "dup_title": "rgb(120,80,24)", "dup_link_bg": "#fff",
}
_DARK = {
    "gold": "rgb(193,136,53)", "gold_light": "rgb(208,158,86)",
    "gold_dark": "rgb(233,191,126)", "gold_deep": "rgb(120,80,24)",
    "gold_tint": "rgba(216,168,98,.16)", "gold_line": "rgba(233,191,126,.32)",
    "green": "rgb(34,67,41)", "green_bright": "rgb(83,206,145)",
    "green_soft": "rgba(83,206,145,.14)", "green_line": "rgba(83,206,145,.42)",
    # Green TEXT uses the brightened value in dark mode so labels stay legible.
    "green_text": "rgb(83,206,145)",
    "red": "rgb(148,38,40)", "red_soft": "rgba(232,152,146,.16)",
    "page": "#1e1b18", "page2": "#262320", "card": "#2f2b26", "field": "#3a352e",
    "ink": "rgb(244,239,229)", "ink700": "rgb(224,217,204)",
    "ink600": "rgb(206,199,186)", "ink400": "rgb(170,162,148)",
    "line": "#4a443b", "line_soft": "#3d382f",
    "sh_card": "0 1px 2px rgba(0,0,0,.35), 0 24px 64px -26px rgba(0,0,0,.66)",
    "sh_field_focus": "0 0 0 3px rgba(83,206,145,.22)",
    "sh_btn": "0 8px 20px -10px rgba(166,113,38,.7), inset 0 1px 0 rgba(255,255,255,.25)",
    "glow": "radial-gradient(130% 70% at 50% -15%, rgba(193,136,53,.14), transparent 58%), radial-gradient(80% 55% at 100% 105%, rgba(148,38,40,.10), transparent 55%)",
    "topbar_grad": "linear-gradient(180deg, rgb(92,71,40) 0%, rgb(62,47,26) 100%)",
    "topbar_border": "rgba(0,0,0,.45)",
    "topbar_shadow": "inset 0 1px 0 rgba(255,255,255,.12), 0 8px 26px -12px rgba(0,0,0,.55)",
    "subnav_bg": "#211e1b",
    "steps_bg": "#211e1b", "step_num_bg": "#3a352e", "step_muted": "rgb(170,162,148)",
    "sec_head": "rgb(245,240,230)", "err_color": "rgb(233,153,147)", "err_ic_bg": "rgba(233,153,147,.14)",
    "done_grad": "linear-gradient(180deg, rgba(64,190,130,.1), rgba(64,190,130,.06))", "done_rid_bg": "#211e1b",
    "prog_track": "#3a352e", "placeholder": "#6f675a", "focus_bg": "#3a352e",
    "thumb_grad": "linear-gradient(135deg, rgba(64,190,130,.16), rgba(216,168,98,.2)), repeating-linear-gradient(135deg, #3c372f 0 8px, #332f29 8px 9px)",
    "thumb_border": "rgba(83,206,145,.32)",
    "dup_title": "rgb(233,191,126)", "dup_link_bg": "#332f29",
}


# The Streamlit-facing stylesheet. Uses string.Template ($name) so the many CSS
# braces stay literal. Every $token comes from the theme dict above.
_APP_CSS = Template(r"""
/* ---- base: paint the warm page + hide Streamlit chrome ---------------- */
html, body, [data-testid="stAppViewContainer"], .stApp { background: $page !important; }
[data-testid="stHeader"], [data-testid="stToolbar"], #MainMenu, footer,
[data-testid="stDecoration"], [data-testid="stStatusWidget"] { display: none !important; }
.stApp { overflow-x: hidden; }
* { font-family: 'IBM Plex Sans Arabic', sans-serif; }
.stApp, [data-testid="stAppViewContainer"] { direction: rtl; }
[data-testid="InputInstructions"] { display: none !important; }
[data-testid="stMainBlockContainer"], .block-container {
  max-width: 1180px !important; margin: 0 auto !important;
  padding: 0 24px 0 24px !important;
}
/* warm light from above (design's body::before) */
.stApp::before {
  content: ""; position: fixed; inset: 0; z-index: 0; pointer-events: none;
  background: $glow;
}
::selection { background: $green_soft; }

/* ---- entrance animation ---------------------------------------------- */
@keyframes lt-fadeup { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: none; } }
.lt-anim { animation: lt-fadeup .45s cubic-bezier(.2,.7,.3,1) both; }

/* ============================================================
   Sadu band — Najdi triangle weave (CSS gradients only)
   ============================================================ */
.sadu {
  height: 13px;
  background:
    conic-gradient(from -45deg at 50% 0, $green 0 90deg, transparent 90deg 360deg),
    repeating-linear-gradient(90deg, transparent 0 7px, $gold 7px 8px, transparent 8px 15px, $red 15px 16px, transparent 16px 22px);
  background-size: 22px 13px, 22px 13px;
  background-position: 0 0, 11px 0;
  background-repeat: repeat-x;
  position: relative;
}
.sadu::after {
  content: ""; position: absolute; inset: 0;
  background: conic-gradient(from 135deg at 50% 100%, $gold 0 90deg, transparent 90deg 360deg);
  background-size: 22px 13px; background-position: 11px 0; background-repeat: repeat-x; opacity: .9;
}
.sadu--thin { height: 8px; background-size: 16px 8px, 16px 8px; background-position: 0 0, 8px 0; }
.sadu--thin::after { background-size: 16px 8px; background-position: 8px 0; }

/* ============================================================
   Top bar (bronze chrome) — a full-bleed Streamlit container
   ============================================================ */
.st-key-lt_topbar, .st-key-lt_subnav, .st-key-lt_footer {
  width: 100vw; max-width: 100vw; position: relative;
  left: 50%; right: 50%; margin-left: -50vw; margin-right: -50vw;
}
.st-key-lt_topbar {
  height: 74px !important; min-height: 74px !important; background: $topbar_grad;
  border-bottom: 1px solid $topbar_border; box-shadow: $topbar_shadow;
  color: #fff; z-index: 5; display: flex !important; align-items: center !important;
}
/* Force the whole topbar row onto one vertically-centred 74px line (Bug 1).
   Every wrapper Streamlit nests (horizontal block → column → vertical block →
   element container) is made a full-height flex box that centres its child, so
   the outer align-items actually reaches the glyph / wordmark / tool-name /
   toggle / user chip and they share a single center line. Measured y-centres
   converge to ~37px after this (verified in-browser). */
.st-key-lt_topbar [data-testid="stHorizontalBlock"] {
  max-width: 1180px; margin: 0 auto; width: 100%; padding: 0 24px;
  height: 74px !important; align-items: center !important; flex-wrap: nowrap; gap: 0;
}
.st-key-lt_topbar [data-testid="stColumn"] {
  display: flex !important; align-items: center !important; align-self: center !important; height: 74px !important;
}
.st-key-lt_topbar [data-testid="stColumn"] > [data-testid="stVerticalBlock"] {
  gap: 0; width: 100%; height: 100%; display: flex !important; flex-direction: column; justify-content: center;
}
/* Kill Streamlit's default element-container/markdown margins — they were pushing
   the markdown columns (brand, user) ~8px below the button column's centre. */
.st-key-lt_topbar [data-testid="stElementContainer"],
.st-key-lt_topbar .stMarkdown,
.st-key-lt_topbar [data-testid="stMarkdownContainer"] { margin: 0 !important; padding: 0 !important; width: 100%; }
.st-key-lt_topbar [data-testid="stElementContainer"] { display: flex; align-items: center; justify-content: inherit; }
.lt-brand { display: flex; align-items: center; gap: 14px; color: #fff; }
/* the two-line wordmark centres as a block so the "ar" line no longer floats
   above the glyph/tool-name (Bug 1). */
.lt-wordmark { justify-content: center; }
.lt-glyph {
  width: 46px; height: 46px; flex: 0 0 auto; border-radius: 13px; background: #fffdf6;
  display: grid; place-items: center;
  box-shadow: 0 3px 8px -2px rgba(60,38,8,.4), inset 0 0 0 1px rgba(255,255,255,.7);
}
.lt-glyph svg { width: 24px; height: 24px; }
.lt-wordmark { display: flex; flex-direction: column; line-height: 1; }
.lt-wordmark .ar { font-weight: 700; font-size: 25px; letter-spacing: .3px; text-shadow: 0 1px 1px rgba(80,50,12,.25); }
.lt-wordmark .en { font-weight: 500; font-size: 9px; letter-spacing: 3px; opacity: .82; margin-top: 5px; direction: ltr; text-align: start; }
.lt-toolname {
  font-size: 13.5px; font-weight: 400; opacity: .95; color: #fff;
  padding-inline-start: 20px; margin-inline-start: 4px;
  border-inline-start: 1px solid rgba(255,255,255,.3); line-height: 1.4;
}
/* NOTE: the old static `.lt-user` chip markup was replaced in V2 Step 23 by a
   real Streamlit button (see .st-key-user_chip in the auth section below), so
   its rules were removed rather than left as dead CSS. */
/* theme toggle = a Streamlit button restyled into the round bronze-bar icon,
   pushed to the inline-end of its column so it sits just before the user chip. */
.st-key-theme_toggle { display: flex; align-items: center; justify-content: flex-end; }
.st-key-theme_toggle .stButton { margin: 0; width: auto; }
.st-key-theme_toggle button {
  width: 38px; height: 38px; min-height: 38px; border-radius: 50% !important;
  padding: 0 !important; background: transparent !important;
  border: 1px solid rgba(255,255,255,.4) !important; color: #fff !important;
  font-size: 17px !important; line-height: 1 !important; box-shadow: none !important;
  margin-inline-start: auto;
}
.st-key-theme_toggle button:hover { background: rgba(255,255,255,.16) !important; border-color: rgba(255,255,255,.7) !important; transform: none !important; }
.st-key-theme_toggle button p { font-size: 17px !important; }

/* ============================================================
   Secondary navigation (below the bronze bar)
   ============================================================ */
.st-key-lt_subnav { background: $subnav_bg; border-bottom: 1px solid $line; z-index: 4; }
.st-key-lt_subnav [data-testid="stHorizontalBlock"] { max-width: 1180px; margin: 0 auto; padding: 0 10px; gap: 4px; }
.st-key-lt_subnav .stButton > button {
  background: transparent !important; border: none !important; box-shadow: none !important;
  color: $ink400 !important; font-weight: 600 !important; font-size: 14.5px !important;
  border-radius: 0 !important; padding: 15px 14px 13px !important; position: relative;
  display: inline-flex !important; align-items: center !important;
}
.st-key-lt_subnav .stButton > button:hover { color: $gold_dark !important; transform: none !important; }
.st-key-nav_active .stButton > button { color: $gold_dark !important; }
/* Active-tab underline uses ::before (absolute, out of flow) so the count pill
   can own ::after without the two colliding on the active records tab (Bug 3). */
.st-key-nav_active .stButton > button::before {
  content: ""; position: absolute; inset-inline: 8px; bottom: 0; height: 3px;
  background: $gold; border-radius: 3px 3px 0 0;
}

/* ============================================================
   The main card (Streamlit container) + stage spacing
   ============================================================ */
.st-key-lt_card {
  max-width: 1080px; margin: 46px auto 0; background: $card;
  border: 1px solid $line_soft; border-radius: 18px; box-shadow: $sh_card; overflow: hidden;
}
.st-key-lt_card > div > [data-testid="stVerticalBlockBorderWrapper"] { padding: 0; }
/* Padded content area (real container) — insets the panels from the card edge so
   the dashed upload slots have clear breathing room (Bug 3). Sadu + stepper are
   siblings outside this, staying full-width. */
.st-key-lt_body { padding: 40px 48px 44px; }

/* stepper */
.lt-steps { display: grid; grid-template-columns: 1fr 1fr; background: $steps_bg; }
.lt-step-tab {
  display: flex; align-items: center; justify-content: center; gap: 12px;
  padding: 16px 20px; font-size: 15.5px; font-weight: 600; color: $step_muted; position: relative;
}
.lt-step-tab + .lt-step-tab { border-inline-start: 1px solid $line; }
.lt-step-tab .n {
  width: 26px; height: 26px; border-radius: 50%; display: grid; place-items: center;
  font-size: 13px; font-weight: 700; background: $step_num_bg; color: $step_muted;
}
.lt-step-tab.active { background: $card; color: $gold_dark; }
.lt-step-tab.active::after { content: ""; position: absolute; inset-inline: 22px; bottom: 0; height: 3px; background: $gold; border-radius: 3px 3px 0 0; }
.lt-step-tab.active .n { background: $gold; color: #fff; }
.lt-step-tab.done { color: $green_bright; background: $green_soft; }
.lt-step-tab.done .n { background: $green_bright; color: #fff; }

/* section heads */
/* !important because Streamlit styles markdown h2 with the config textColor
   (#1E2A25), which otherwise wins over this class — leaving the heading near-black
   and, on the dark card, illegible (Bug 2). */
.lt-sec-head { text-align: center; margin: 0 0 8px; font-size: 26px; font-weight: 700; color: $sec_head !important; letter-spacing: -.2px; }
.lt-sec-head::before, .lt-sec-head::after { content: "◆"; display: inline-block; vertical-align: 3px; font-size: 9px; color: $gold; opacity: .85; }
.lt-sec-head::before { margin-inline-end: 14px; }
.lt-sec-head::after { margin-inline-start: 14px; }
.lt-sec-sub { text-align: center; margin: 0 auto 30px; max-width: 640px; font-size: 14px; color: $ink600 !important; line-height: 1.7; }

/* ============================================================
   Upload — slots (the file uploader dressed as a heritage slot)
   ============================================================ */
.lt-drop-hint { display: flex; align-items: center; justify-content: center; gap: 9px; margin: 0 auto 24px; max-width: 620px; font-size: 12.5px; color: $ink400; font-weight: 300; line-height: 1.6; }
.lt-drop-hint svg { width: 17px; height: 17px; flex: 0 0 auto; color: $gold; }
.lt-slot-lbl { text-align: center; margin-bottom: 10px; }
.lt-slot-lbl .ic { display: inline-flex; width: 56px; height: 56px; border-radius: 16px; margin-bottom: 9px; align-items: center; justify-content: center; background: $gold_tint; }
.lt-slot-lbl .ic svg { width: 28px; height: 28px; fill: $gold_dark; }
.lt-slot-lbl b { display: block; font-size: 15px; color: $green_text; font-weight: 600; }
.lt-slot-lbl span { display: block; font-size: 12px; color: $ink400; font-weight: 300; margin-top: 2px; }
/* The whole uploader column is centred (camera label above, picker below) so its
   contents line up as one card (Bug 4/5). */
[data-testid="stFileUploader"] { width: 100%; }
[data-testid="stFileUploaderDropzone"] {
  background: $page2 !important; border: 1.5px dashed $line !important; border-radius: 16px !important;
  padding: 16px !important; min-height: 120px; transition: border-color .2s, background .2s;
  display: flex !important; flex-direction: column; align-items: center !important; justify-content: center !important;
  text-align: center;
}
/* Any inner section/wrapper Streamlit nests inside the dropzone also centres, so
   the picker button never drifts to one side (Bug 4). */
[data-testid="stFileUploaderDropzone"] > section,
[data-testid="stFileUploaderDropzone"] > div { width: 100%; display: flex; flex-direction: column; align-items: center; }
[data-testid="stFileUploaderDropzone"]:hover { border-color: $gold !important; background: $focus_bg !important; }
/* Hide Streamlit's English drag-drop instructions (the Arabic drop-hint above the
   slots carries the guidance). Testid varies by version, so cover both. */
[data-testid="stFileUploaderDropzoneInstructions"] { display: none !important; }
/* Filled state (Streamlit 1.58): the uploaded-file chip list lives INSIDE the
   dropzone as stFileChips. Hide it so the slot reads as one clean card — our green
   thumbnail (below) is the coherent filled visual, identical across all 3 slots;
   re-picking via the dropzone replaces the image (Bug 5). Hiding the chip also
   removes its delete button, so the picker label can't leak onto it. */
[data-testid="stFileChips"] { display: none !important; }
/* The picker button (stBaseButton-minimal): replace the leaking native label
   ("Upload"/"Browse files") with the Arabic "اختيار صورة". font-size:0 on the
   button AND its children kills the native text regardless of inner markup;
   ::after supplies ours, kept on one line. Scoped to the browse button so nothing
   else in the dropzone is relabelled (the ALSO fix). */
[data-testid="stFileUploaderDropzone"] [data-testid="stBaseButton-secondary"] {
  margin: 0 auto !important; white-space: nowrap !important;
  border-radius: 999px !important; border: 1.5px solid $gold_line !important;
  background: $card !important; color: $gold_dark !important; font-weight: 600 !important;
  font-size: 0 !important;
}
[data-testid="stFileUploaderDropzone"] [data-testid="stBaseButton-secondary"] * { font-size: 0 !important; }
[data-testid="stFileUploaderDropzone"] [data-testid="stBaseButton-secondary"]::after {
  content: "اختيار صورة"; font-size: 13.5px !important; white-space: nowrap;
}
[data-testid="stFileUploaderDropzone"] [data-testid="stBaseButton-secondary"]:hover { border-color: $gold !important; background: $focus_bg !important; }
.lt-thumb { margin-top: 12px; border-radius: 12px; overflow: hidden; border: 1.5px solid $green_line; box-shadow: 0 0 0 4px $green_soft; position: relative; }
.lt-thumb img { width: 100%; height: 150px; object-fit: cover; display: block; }
.lt-thumb .check { position: absolute; inset-block-start: 8px; inset-inline-end: 8px; width: 26px; height: 26px; border-radius: 50%; background: #fff; display: grid; place-items: center; box-shadow: 0 2px 6px -2px rgba(27,131,84,.6); }
.lt-thumb .check svg { width: 22px; height: 22px; fill: $green_bright; }
.lt-thumb .cap { font-size: 11.5px; color: $ink600; text-align: center; padding: 7px 10px; background: $page; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.lt-cta-note { text-align: center; font-size: 13px; color: $ink400; font-weight: 300; margin-top: 12px; }
.lt-cta-note b { color: $gold_dark; font-weight: 600; }

/* ============================================================
   Buttons (Streamlit) — gold primary / ghost secondary
   ============================================================ */
.stButton > button {
  border-radius: 999px !important; font-weight: 600 !important;
  font-family: 'IBM Plex Sans Arabic' !important; font-size: 15px !important;
  transition: transform .16s ease, box-shadow .16s ease, background .16s !important;
  border: 1.5px solid $line !important; background: transparent !important; color: $ink600 !important;
}
.stButton > button:hover { transform: translateY(-1px); border-color: $gold !important; color: $gold_dark !important; background: $focus_bg !important; }
.stButton > button[kind="primary"] {
  background: linear-gradient(180deg, $gold_light, $gold) !important; color: #fff !important;
  border: none !important; box-shadow: $sh_btn !important;
}
.stButton > button[kind="primary"]:hover { background: linear-gradient(180deg, $gold, $gold_dark) !important; color: #fff !important; box-shadow: 0 12px 26px -10px rgba(166,113,38,.8), inset 0 1px 0 rgba(255,255,255,.25) !important; }
.stButton > button:disabled { opacity: .45 !important; transform: none !important; cursor: not-allowed; box-shadow: none !important; }
.lt-help { text-align: center; font-size: 12.5px; color: $ink400; font-weight: 300; margin-top: 10px; }

/* ============================================================
   Extracting state
   ============================================================ */
.lt-extract-top { display: flex; flex-direction: column; align-items: center; text-align: center; padding: 46px 20px 0; }
.lt-extract-mid { text-align: center; min-height: 54px; }
.lt-extract-bot { display: flex; flex-direction: column; align-items: center; text-align: center; padding: 0 20px 44px; }
.lt-ring { width: 100px; height: 100px; }
.lt-ring svg { width: 100px; height: 100px; animation: lt-spin 1.1s linear infinite; }
@keyframes lt-spin { to { transform: rotate(360deg); } }
.lt-extract-title { font-size: 21px; font-weight: 700; color: $green_text; margin-top: 20px; }
.lt-status { font-size: 15px; color: $gold_dark; font-weight: 600; margin: 16px 0 6px; }
.lt-elapsed { font-family: 'IBM Plex Mono', monospace; direction: ltr; font-size: 13px; color: $ink600; }
.lt-pbar { position: relative; width: 360px; max-width: 80vw; height: 8px; border-radius: 99px; background: $prog_track; overflow: hidden; margin-top: 18px; }
.lt-pbar::after { content: ""; position: absolute; inset-block: 0; inline-size: 38%; border-radius: 99px; background: linear-gradient(90deg, $gold, $gold_light); animation: lt-indet 1.4s ease-in-out infinite; }
@keyframes lt-indet { 0% { inset-inline-start: -42%; } 100% { inset-inline-start: 100%; } }
.lt-extract-note { font-size: 12.5px; color: $ink400; font-weight: 300; margin-top: 20px; max-width: 440px; line-height: 1.8; }

/* ============================================================
   Error banner (restyled — behaviour unchanged: shown on upload)
   ============================================================ */
.lt-alert-err { background: $red_soft; border: 1px solid $err_color; color: $err_color; border-radius: 12px; padding: 14px 18px; font-size: 13.5px; margin-bottom: 20px; line-height: 1.7; }

/* ============================================================
   Review — done banner, dup banner, thumb strip, fields
   ============================================================ */
.lt-done-bar { display: flex; align-items: center; gap: 14px; background: $done_grad; border: 1px solid $green_line; border-radius: 14px; padding: 16px 22px; margin-bottom: 26px; }
.lt-done-bar .ic svg { width: 30px; height: 30px; fill: $green_bright; }
.lt-done-bar .txt { font-size: 14.5px; color: $green_bright; }
.lt-done-bar .txt b { font-weight: 600; }
.lt-done-bar .rid { margin-inline-start: auto; font-family: 'IBM Plex Mono', monospace; font-weight: 600; font-size: 13px; background: $done_rid_bg; border: 1px solid $green_line; border-radius: 8px; padding: 6px 14px; color: $green_bright; direction: ltr; letter-spacing: .5px; white-space: nowrap; }

.lt-dup-banner { display: flex; align-items: flex-start; gap: 14px; background: $gold_tint; border: 1px solid $gold_line; border-inline-start: 4px solid $gold; border-radius: 12px; padding: 15px 18px; margin: 0 0 8px; }
.lt-dup-banner .ic { flex: 0 0 auto; margin-top: 1px; }
.lt-dup-banner .ic svg { width: 26px; height: 26px; fill: $gold_dark; }
.lt-dup-txt { display: flex; flex-direction: column; gap: 3px; line-height: 1.55; }
.lt-dup-txt b { font-size: 14.5px; font-weight: 700; color: $dup_title; }
.lt-dup-txt span { font-size: 12.5px; color: $ink600; font-weight: 300; }

.lt-rail-title { font-size: 12px; font-weight: 600; color: $ink400; margin: 4px 0 12px; letter-spacing: .3px; }

.lt-fhead { display: flex; align-items: center; gap: 8px; margin: 2px 2px 7px; min-height: 22px; }
.lt-fnum { width: 20px; height: 20px; border-radius: 50%; background: $green_soft; color: $green_bright; border: 1px solid $green_line; font-family: 'IBM Plex Mono', monospace; font-size: 11px; font-weight: 700; display: grid; place-items: center; flex: 0 0 auto; }
.lt-fnum.aux { background: $gold_tint; color: $gold_dark; border-color: $gold_line; }
.lt-fnum.empty { background: $gold_tint; color: $gold_dark; border-color: $gold; }
.lt-flabel { font-size: 13px; font-weight: 600; color: $ink700; }
.lt-aux { font-size: 11px; font-weight: 300; color: $ink400; }
.lt-empty-tag { font-size: 11px; font-weight: 600; color: $gold_dark; background: $gold_tint; border: 1px solid $gold_line; border-radius: 999px; padding: 1px 9px; margin-inline-start: auto; }
.lt-fhint { font-size: 11.5px; font-weight: 400; color: $gold_dark; margin: 5px 2px 0; display: flex; align-items: center; gap: 5px; direction: rtl; }
.lt-bilingual-hint { font-size: 11.5px; font-weight: 500; color: $gold_dark; background: $gold_tint; border: 1px solid $gold_line; border-radius: 8px; padding: 6px 12px; margin: 0 2px 8px; display: inline-flex; align-items: center; gap: 6px; }

/* inputs */
.stTextInput input, .stTextArea textarea {
  background: $field !important; border: 1.5px solid $line !important; border-radius: 11px !important;
  color: $ink !important; font-size: 15px !important; direction: rtl; text-align: right;
  line-height: 1.8 !important; transition: border-color .15s, box-shadow .15s, background .15s;
}
.stTextInput input::placeholder, .stTextArea textarea::placeholder { color: $placeholder !important; }
.stTextInput input:hover, .stTextArea textarea:hover { border-color: $gold_line !important; }
.stTextArea textarea { resize: vertical !important; }
.stTextInput input:focus, .stTextArea textarea:focus { border-color: $green_bright !important; background: $focus_bg !important; box-shadow: $sh_field_focus !important; }
/* amber empty-field emphasis (V2 Step 14) is injected per-field where null+empty */

/* read-only display box (done state — V2 Step 17 lock) */
.lt-rovalue { background: $page2; border: 1.5px solid $line; border-radius: 11px; padding: 12px 16px; font-size: 15px; color: $ink; line-height: 1.8; min-height: 46px; white-space: pre-wrap; word-break: break-word; }
.lt-rovalue.muted { color: $ink400; font-style: italic; }
.lt-ro-split { border-top: 1px dashed $line; margin: 12px 0; }
.lt-ro-lang { font-size: 11px; font-weight: 600; color: $gold_dark; letter-spacing: .3px; margin-bottom: 6px; }

.stSelectbox div[data-baseweb="select"] > div { background: $field !important; border-radius: 11px !important; border-color: $line !important; direction: rtl; }
.stSelectbox div[data-baseweb="select"], .stSelectbox div[data-baseweb="select"] * { color: $ink !important; }

.lt-divider { height: 1px; background: $line_soft; margin: 24px 0 20px; }

/* small copy button (subtle) */
[class*="st-key-copywrap_"] .stButton > button { font-size: 12.5px !important; padding: 6px 4px !important; border-color: $line !important; }

/* ============================================================
   Footer
   ============================================================ */
.st-key-lt_footer { margin-top: 46px; background: $page; }
.lt-foot-main { max-width: 1080px; margin: 0 auto; padding: 30px 38px 24px; display: flex; flex-wrap: wrap; align-items: center; gap: 24px 42px; }
.lt-foot-brand { display: flex; align-items: center; gap: 15px; }
.lt-logo-slot { border-radius: 12px; border: 1.5px dashed $line; background: $page2; display: grid; place-items: center; font-size: 10.5px; color: $ink400; text-align: center; padding: 4px; }
.lt-logo-owner { width: 54px; height: 54px; flex: 0 0 auto; }
.lt-logo-univ { width: 124px; height: 54px; flex: 0 0 auto; }
.lt-foot-brand-txt { display: flex; flex-direction: column; line-height: 1.45; gap: 4px; }
.lt-foot-brand-txt b { font-size: 15px; color: $green_text; font-weight: 700; }
.lt-foot-brand-txt span { font-size: 12px; color: $ink600; font-weight: 300; }
.lt-owner { color: $gold_dark; font-weight: 600; }
.lt-foot-partner { display: flex; align-items: center; gap: 12px; }
.lt-partner-label { font-size: 11px; color: $ink400; font-weight: 500; letter-spacing: .4px; white-space: nowrap; }
.lt-foot-links { margin-inline-start: auto; display: flex; gap: 22px; }
.lt-foot-links a { font-size: 13px; color: $ink600; text-decoration: none; }
.lt-foot-links a:hover { color: $gold_dark; }
.lt-foot-contact { display: flex; flex-direction: column; align-items: flex-start; gap: 6px; }
.lt-contact-label { font-size: 11px; color: $ink400; font-weight: 500; }
.lt-contact-mail { display: inline-flex; align-items: center; gap: 8px; font-size: 13.5px; color: $gold_dark; text-decoration: none; font-weight: 600; direction: ltr; }
.lt-contact-mail svg { width: 18px; height: 18px; fill: currentColor; }
/* ink-600 + !important: this line sits on the page surface and must stay
   readable in dark mode regardless of Streamlit's own markdown text color. */
.lt-foot-bar { display: flex; align-items: center; justify-content: center; gap: 12px; flex-wrap: wrap; padding: 15px 24px; border-top: 1px solid $line_soft; font-size: 12.5px; color: $ink600 !important; font-weight: 300; }
.lt-foot-bar .ver { font-family: 'IBM Plex Mono', monospace; font-weight: 500; }
.lt-foot-bar .dot { opacity: .6; }

/* ============================================================
   AUTH LAYER (V2 Step 23) — account creation / login gate + settings.
   Additive: every value below comes from the existing theme tokens; no new
   colors are introduced. Before a session exists the top bar, sub-nav and
   footer are simply NOT rendered (see _render_auth_gate), so there is no dead
   chrome to grey out — the gate is the whole page.
   ============================================================ */
/* The gate card. The reference centres it with `place-items:center` inside a
   full-viewport fixed overlay; Streamlit renders in normal flow, so the
   equivalent (a full-height, vertically-centred column) is applied to the block
   container by _render_auth_gate's scoped stylesheet — see _GATE_LAYOUT_CSS.
   Card metrics below are the reference's .auth-card / .auth-body values. */
.st-key-lt_auth_card {
  max-width: 436px; margin: 0 auto; background: $card;
  border: 1px solid $line_soft; border-radius: 18px; box-shadow: $sh_card; overflow: hidden;
}
.st-key-lt_auth_body { padding: 38px 44px 34px; }

/* centered brand lockup (glyph + wordmark) — reference gap 15 / margin 26 */
.lt-auth-brand { display: flex; flex-direction: column; align-items: center; gap: 15px; margin-bottom: 26px; }
.lt-auth-brand .glyph {
  width: 58px; height: 58px; border-radius: 16px; background: $gold_tint;
  display: grid; place-items: center; box-shadow: inset 0 0 0 1px $gold_line;
}
.lt-auth-brand .glyph svg { width: 28px; height: 28px; }
.lt-auth-word { display: flex; flex-direction: column; align-items: center; line-height: 1; gap: 6px; }
/* Wordmark in the brand's bronze tone. NOTE: the reference bundle actually
   specifies `color: var(--green)` here, and --green is NOT redefined for dark
   mode — so the reference itself renders this deep green on a dark card, i.e.
   near-invisible. Bronze is the deliberate call (approved in review): it matches
   the glyph and the "UNIVERSITY LIBRARY" line beneath it, and gold-dark IS
   theme-aware (light rgb(166,113,38) / dark rgb(233,191,126)), so it stays
   legible in both. */
.lt-auth-word .ar { font-weight: 700; font-size: 25px; color: $gold_dark; letter-spacing: .4px; }
.lt-auth-word .en { font-weight: 500; font-size: 9.5px; letter-spacing: 3.5px; color: $gold_dark; opacity: .9; direction: ltr; }

/* panel heading */
.lt-auth-head { text-align: center; margin-bottom: 26px; }
.lt-auth-head h1 { margin: 0 0 8px; font-size: 22px; font-weight: 700; color: $sec_head !important; letter-spacing: -.2px; }
.lt-auth-head p { margin: 0 auto; max-width: 320px; font-size: 13.5px; color: $ink600 !important; font-weight: 400; line-height: 1.7; }

/* calm error banner for wrong credentials (never says WHICH field was wrong) */
.lt-auth-alert {
  display: flex; align-items: flex-start; gap: 11px; background: $red_soft;
  border: 1px solid $err_color; border-inline-start: 4px solid $err_color;
  border-radius: 12px; padding: 13px 15px; margin-bottom: 18px;
  animation: lt-authshake .3s ease;
}
@keyframes lt-authshake { 0%,100%{transform:translateX(0)} 25%{transform:translateX(-4px)} 75%{transform:translateX(4px)} }
.lt-auth-alert .ai svg { width: 20px; height: 20px; fill: $err_color; flex: 0 0 auto; }
.lt-auth-alert .at { font-size: 13px; color: $ink700; font-weight: 400; line-height: 1.6; }
.lt-auth-alert .at b { color: $err_color; font-weight: 700; }

/* field-level helper / error text under an input */
.lt-af-msg { font-size: 11.5px; line-height: 1.5; color: $ink400; font-weight: 400; margin: 5px 2px 0; }
.lt-af-msg.err { color: $err_color; }
.lt-auth-label { font-size: 13px; font-weight: 600; color: $ink700; margin: 0 2px 6px; }

/* honest framing note — plain text, no shield/lock iconography, no claim that
   the catalogued data is encrypted (it is not: the SQLite file is plaintext) */
.lt-auth-note {
  margin-top: 20px; padding-top: 18px; border-top: 1px solid $line_soft;
  display: flex; align-items: flex-start; gap: 9px;
  font-size: 11.5px; color: $ink600; font-weight: 400; line-height: 1.65;
}
.lt-auth-note svg { width: 15px; height: 15px; flex: 0 0 auto; margin-top: 1px; stroke: $ink400; fill: none; stroke-width: 1.7; stroke-linecap: round; stroke-linejoin: round; }
/* ink-600 (not ink-400) so the version line stays legible on the dark page. */
.lt-auth-foot { max-width: 436px; margin: 22px auto 0; text-align: center; font-size: 12px; color: $ink600 !important; font-weight: 300; }
.lt-auth-foot .ver { font-family: 'IBM Plex Mono', monospace; letter-spacing: .3px; }
.lt-auth-foot .dot { opacity: .55; margin: 0 8px; }

/* Device-level theme toggle.
   The reference floats it in the viewport corner with `inset-inline-end: 24px`.
   Ported literally that lands it at the TOP-LEFT here, because this app is RTL
   and in RTL the inline-END edge IS the left one — it read as a stray control
   unrelated to the card. Instead it sits in flow, in the card's own 436px
   column, aligned to the card's inline-START (the right edge in RTL) so it
   reads as belonging to the card — matching where the signed-in top bar keeps
   its own toggle. No fixed positioning, so nothing can overlap the card. */
.st-key-auth_theme {
  max-width: 436px; margin: 0 auto 10px; display: flex;
  justify-content: flex-start; width: 100%;
}
.st-key-auth_theme button {
  width: 42px; height: 42px; min-height: 42px; border-radius: 50% !important; padding: 0 !important;
  background: $card !important; border: 1.5px solid $line !important; color: $gold_dark !important;
  font-size: 17px !important; line-height: 1 !important;
}
.st-key-auth_theme button p { font-size: 17px !important; }

/* username reads left-to-right even inside the RTL layout */
.st-key-cell_a_c_user input, .st-key-cell_a_l_user input {
  direction: ltr; text-align: start; font-family: 'IBM Plex Mono', monospace;
  letter-spacing: .3px; font-size: 14.5px !important;
}

/* ============================================================
   Dark-legibility audit (V2 Step 23 polish).
   .streamlit/config.toml pins base="light" with a fixed dark textColor, so any
   text STREAMLIT renders itself (rather than our own markup) stays near-black in
   dark mode and disappears against the dark surfaces. Our own classes are safe
   because their tokens flip per theme; these are the remaining leaks, routed to
   the theme ink tokens. In light mode the tokens are effectively the same
   near-black, so light is visually unchanged.
   ============================================================ */
/* model warm-up line: "جارٍ تجهيز النموذج على الخادم…" */
[data-testid="stSpinner"], [data-testid="stSpinner"] * { color: $ink !important; }
/* widget labels Streamlit draws itself (e.g. the duplicate-preview toggle) */
[data-testid="stWidgetLabel"], [data-testid="stWidgetLabel"] * { color: $ink700 !important; }
/* The settings dialog's own title. Streamlit renders it as a <p> inside a
   markdown container in the dialog header — NOT as an h1/h2/h3 — so a heading
   selector misses it and it kept the config's light textColor (#1E2A25),
   i.e. near-black on the dark dialog. Verified in-browser. */
div[data-testid="stDialog"] h1, div[data-testid="stDialog"] h2,
div[data-testid="stDialog"] h3 { color: $ink !important; }
div[data-testid="stDialog"] div[role="dialog"] > div > div > [data-testid="stMarkdownContainer"] p {
  color: $ink !important;
}

/* Password fields: Streamlit ships its own reveal button INSIDE the field
   wrapper, so with the border on the <input> that button sat stranded OUTSIDE
   the bordered box (measured in-browser: wrapper 548-878, input 584-878, button
   at 548). Fixed the way the reference does it — `.pw-reveal { position:absolute;
   inset-inline-end:8px }` + `input.has-trail { padding-inline-end:44px }`: the
   input keeps its border and the button floats INSIDE it. (Re-hosting the border
   on the wrapper was tried first and left the field 14px narrower than its
   neighbours, because the wrapper does not span the full column.)
   :has() scopes this to password fields, so every other input in the app stays
   exactly as Step 22 left it. */
/* Streamlit reserves 14px of padding on the OUTER wrapper to make room for its
   reveal button; with the button positioned absolutely that reservation just
   makes the password field 14px narrower than its neighbours. */
.stTextInput div[data-baseweb="input"]:has(input[type="password"]) { padding: 0 !important; }
.stTextInput div[data-baseweb="base-input"]:has(input[type="password"]) {
  position: relative; background: transparent !important; border: none !important;
}
.stTextInput div[data-baseweb="base-input"]:has(input[type="password"]) input {
  width: 100% !important; padding-inline-end: 44px !important;
}
.stTextInput div[data-baseweb="base-input"]:has(input[type="password"]) button {
  position: absolute; inset-inline-end: 8px; top: 50%; transform: translateY(-50%);
  z-index: 2; background: transparent !important; border: none !important;
  color: $ink400 !important;
}
.stTextInput div[data-baseweb="base-input"]:has(input[type="password"]) button:hover {
  color: $gold_dark !important;
}

/* ---- settings dialog (st.dialog, styled to match the .rec-modal shell) ---- */
/* Reference .rec-modal__dialog is `width: min(560px, calc(100% - 48px))`. */
div[data-testid="stDialog"] div[role="dialog"] {
  background: $card; border: 1px solid $line_soft; border-radius: 18px;
  box-shadow: 0 30px 80px -30px rgba(20,12,2,.7); overflow: hidden;
  width: min(560px, calc(100% - 48px)) !important; max-width: 560px !important;
}
/* Focus state inside the dialog. .streamlit/config.toml still carries the V1
   primaryColor #0E7C66 (a DEEP green) and that is what BaseWeb paints the focus
   ring with — on the dark field surface it reads as almost black. Force the
   theme's own green, which is the brightened rgb(83,206,145) in dark mode and
   the standard rgb(27,131,84) in light, so the focus state is visible in both.
   :focus-within covers the BaseWeb wrapper that actually draws the ring. */
div[data-testid="stDialog"] .stTextInput input { border-color: $line !important; }
div[data-testid="stDialog"] .stTextInput input:focus,
div[data-testid="stDialog"] .stTextInput div[data-baseweb="input"]:focus-within,
div[data-testid="stDialog"] .stTextInput div[data-baseweb="base-input"]:focus-within {
  border-color: $green_bright !important; box-shadow: $sh_field_focus !important; outline: none !important;
}
/* Same correction for the gate's own inputs (login / account creation). */
.st-key-lt_auth_body .stTextInput input:focus,
.st-key-lt_auth_body .stTextInput div[data-baseweb="input"]:focus-within {
  border-color: $green_bright !important; box-shadow: $sh_field_focus !important; outline: none !important;
}
.lt-set-sec { padding: 4px 0 2px; }
/* Section heading: ink-700 so it reads as a heading, not a faint caption.
   (The reference uses ink-400 here, which is too light on both surfaces.) */
.lt-set-sec h4 { margin: 0 0 5px; font-size: 12.5px; font-weight: 700; letter-spacing: .3px; color: $ink700 !important; }
/* Helper text: ink-600 rather than ink-400 — ink-400 on the card is ~2.9:1 in
   light, below any readable threshold for 12.5px text. Weight 400 (not 300)
   also stops the thin Arabic strokes washing out on the dark surface. */
.lt-set-sec .desc { margin: 0 0 12px; font-size: 12.5px; color: $ink600 !important; font-weight: 400; line-height: 1.6; }
/* Divider: `line` instead of `line-soft` — visible in both themes without
   becoming a heavy rule. */
.lt-set-divider { height: 1px; background: $line; margin: 18px 0 16px; }
/* read-only username row: the padlock here means "cannot be changed", NOT
   "encrypted" — the copy beside it says exactly that. */
.lt-set-readonly {
  display: flex; align-items: center; justify-content: space-between; gap: 14px;
  background: $page2; border: 1px solid $line_soft; border-radius: 11px; padding: 12px 15px;
}
.lt-set-readonly .ro-val { font-family: 'IBM Plex Mono', monospace; font-size: 14.5px; font-weight: 500; color: $ink700; direction: ltr; }
.lt-set-readonly .ro-lock { display: inline-flex; align-items: center; gap: 6px; font-size: 11.5px; color: $ink400; font-weight: 400; white-space: nowrap; }
.lt-set-readonly .ro-lock svg { width: 14px; height: 14px; stroke: $ink400; fill: none; stroke-width: 1.7; stroke-linecap: round; stroke-linejoin: round; }
.lt-set-ok {
  display: flex; align-items: center; gap: 9px; background: $green_soft; border: 1px solid $green_line;
  border-radius: 11px; padding: 11px 14px; margin-top: 10px; font-size: 13px; color: $green_bright; font-weight: 600;
}

/* Sign-out — the dialog's only footer action, in the project's red.
   Uses the THEME-AWARE red (`err_color`: light rgb(148,38,40), dark
   rgb(233,153,147)) rather than the flat `red` token, because `red` is not
   redefined for dark mode and would sit almost black on the dark dialog — the
   same trap the wordmark hit. Ghost-styled, not filled: it ends the session but
   is not destructive, so it should read as available, not alarming. */
.st-key-a_s_signout button {
  color: $err_color !important; border: 1.5px solid $err_color !important;
  background: transparent !important;
}
.st-key-a_s_signout button:hover {
  color: $err_color !important; border-color: $err_color !important;
  background: $red_soft !important; transform: translateY(-1px);
}

/* ---- top-bar user chip: now a real button that opens settings ----
   Grid areas rebuild the design's two-line chip from a Streamlit button: the
   label <p> is the display name, ::before is the avatar initial and ::after is
   the username (both injected per-session as CSS content — the same technique
   the records count badge already uses). */
.st-key-user_chip { display: flex; align-items: center; justify-content: flex-end; }
.st-key-user_chip .stButton { margin: 0; width: auto; }
.st-key-user_chip button {
  display: grid !important; grid-template-columns: auto auto; grid-template-rows: auto auto;
  grid-template-areas: "name av" "user av"; align-items: center; gap: 0 11px;
  background: transparent !important; border: none !important; box-shadow: none !important;
  color: #fff !important; border-radius: 999px !important; padding: 5px 12px 5px 6px !important;
  transition: background .15s ease;
}
.st-key-user_chip button:hover { background: rgba(255,255,255,.14) !important; color: #fff !important; transform: none !important; }
.st-key-user_chip button p { grid-area: name; font-weight: 600 !important; font-size: 13px !important; text-align: start; margin: 0 !important; }
.st-key-user_chip button::before {
  grid-area: av; width: 37px; height: 37px; border-radius: 50%;
  background: rgba(255,255,255,.2); border: 1.5px solid rgba(255,255,255,.75);
  display: grid; place-items: center; font-size: 14px; font-weight: 600;
}
.st-key-user_chip button::after { grid-area: user; font-size: 11px; opacity: .82; font-weight: 300; text-align: start; direction: ltr; }

@media (max-width: 720px) {
  .st-key-lt_body { padding: 28px 20px 32px; }
  .lt-toolname { display: none; }
  .st-key-user_chip button::after { display: none; }
  .lt-foot-links { margin-inline-start: 0; }
  .st-key-lt_auth_body { padding: 28px 24px 24px; }
}
""")


def _theme_tokens(theme: str) -> dict:
    """Return the resolved token dict for the active theme."""
    return _DARK if theme == "dark" else _LIGHT


def _inject_css(theme: str) -> None:
    """Inject the self-hosted fonts + the theme-resolved design system once per run."""
    css = _FONT_FACE_CSS + _APP_CSS.substitute(_theme_tokens(theme))
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


# ===========================================================================
# Theme + view state.
# localStorage-pre-paint (the design bundle's mechanism) is not reachable from
# server-rendered Python, so we use the Streamlit-native equivalent: session_state
# is the source of truth during a session; the value is mirrored to the URL query
# params so a hard browser reload re-seeds it with no flash (the correct CSS is
# emitted from the first paint). Toggling is a soft rerun, so in-progress workflow
# state (uploads, edits) survives switching theme or view.
# ===========================================================================
def _get_theme() -> str:
    if "theme" not in st.session_state:
        st.session_state.theme = "dark" if st.query_params.get("theme") == "dark" else "light"
    return st.session_state.theme


def _get_view() -> str:
    if "view" not in st.session_state:
        st.session_state.view = "records" if st.query_params.get("view") == "records" else "catalog"
    return st.session_state.view


def _set_theme(value: str) -> None:
    st.session_state.theme = value
    st.query_params["theme"] = value
    st.rerun()


def _set_view(value: str) -> None:
    st.session_state.view = value
    st.query_params["view"] = value
    st.rerun()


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


def _to_ar(n: int) -> str:
    """Western digits → Arabic-Indic digits (for count badges, etc.)."""
    return str(n).translate(str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩"))


_ARABIC_RE = re.compile(r"[؀-ۿ]")
_LATIN_RE = re.compile(r"[A-Za-z]{3,}")


def _is_bilingual(text: str) -> bool:
    """True if the text contains BOTH an Arabic run and a Latin (English) run."""
    return bool(text) and bool(_ARABIC_RE.search(text)) and bool(_LATIN_RE.search(text))


# ===========================================================================
# Chrome: top bar (brand + theme toggle), sub-nav, footer, stepper
# ===========================================================================
def _render_topbar(theme: str) -> None:
    """Bronze brand chrome with the round theme toggle and the user chip."""
    book_svg = (
        '<svg viewBox="0 0 24 24" fill="none" stroke="' + _theme_tokens(theme)["gold_dark"] + '" '
        'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M12 6.5C10.5 5 8 4.5 5 5v13c3-.5 5.5 0 7 1.5"/>'
        '<path d="M12 6.5C13.5 5 16 4.5 19 5v13c-3-.5-5.5 0-7 1.5"/></svg>'
    )
    with st.container(key="lt_topbar"):
        # brand (wide, inline-start) | toggle | user — the wide brand column eats
        # the middle whitespace (the reference's flex spacer) so the toggle + user
        # sit together at the inline-end, matching the reference .topbar order.
        cols = st.columns([9.3, 0.7, 2.0], vertical_alignment="center")
        with cols[0]:
            st.markdown(
                f"""
                <div class="lt-brand">
                  <div class="lt-glyph">{book_svg}</div>
                  <div class="lt-wordmark"><span class="ar">{WORDMARK_AR}</span><span class="en">{WORDMARK_EN}</span></div>
                  <div class="lt-toolname">{TOOL_NAME}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with cols[1]:
            # Round moon/sun toggle. Emoji stands in for the design's SVG icon
            # because a Streamlit button label can't carry inline SVG.
            icon = "☀️" if theme == "dark" else "🌙"
            label = "تفعيل الوضع النهاري" if theme == "dark" else "تفعيل الوضع الليلي"
            if st.button(icon, key="theme_toggle", help=label):
                _set_theme("light" if theme == "dark" else "dark")
        with cols[2]:
            # V2 Step 23: the chip now carries the REAL signed-in display name and
            # opens the account settings modal. It was an honest "مستخدم غير مسجّل"
            # placeholder only because no login existed (V2 Step 6); one exists now,
            # so showing the real name is the honest choice — this reaches the
            # topbar only after the gate has authenticated (see main()).
            account = st.session_state.get("auth_user") or {}
            display_name = account.get("display_name", "")
            username = account.get("username", "")
            with st.container(key="user_chip"):
                if st.button(display_name, key="user_chip_btn", help="حساب المستخدم والإعدادات"):
                    st.session_state.settings_open = True
                    st.session_state.set_name_ok = False
                    st.session_state.set_pw_ok = False
                    st.session_state["a_s_name"] = display_name
                    st.rerun()
            # The avatar initial and the username line are injected as CSS content
            # (a Streamlit button label is plain text and cannot carry markup) —
            # the same technique the records count badge uses.
            initial = _css_content(display_name.strip()[:1] or "؟")
            st.markdown(
                f"<style>"
                f'.st-key-user_chip button::before {{ content: "{initial}"; }}'
                f'.st-key-user_chip button::after {{ content: "{_css_content(username)}"; }}'
                f"</style>",
                unsafe_allow_html=True,
            )


def _render_subnav(view: str, count: int) -> None:
    """Slim two-view nav under the bronze bar: catalog vs. records."""
    doc_svg = (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
        'stroke-linecap="round" stroke-linejoin="round" style="width:18px;height:18px;vertical-align:-3px;margin-inline-end:6px">'
        '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5"/></svg>'
    )
    with st.container(key="lt_subnav"):
        cols = st.columns([1.5, 1.7, 6], vertical_alignment="center")
        # Each tab is a real Streamlit button (soft rerun → state preserved); the
        # active one gets the gold underline via the .st-key-nav_active wrapper.
        with cols[0]:
            with st.container(key="nav_active" if view == "catalog" else "nav_idle_c"):
                if st.button("فهرسة جديدة", key="nav_catalog"):
                    if view != "catalog":
                        _set_view("catalog")
        with cols[1]:
            records_key = "nav_active" if view == "records" else "nav_idle_r"
            with st.container(key=records_key):
                if st.button("السجلّات", key="nav_records"):
                    if view != "records":
                        _set_view("records")
        # The mono count pill after the "السجلّات" tab (design's .nav-count). Rendered
        # as a small inline-flex ::after badge beside the label — the underline lives
        # on ::before so the two never collide (Bug 3). `count` is the real number of
        # logged records (V2 Step 11).
        t = _theme_tokens(st.session_state.get("theme", "light"))
        active = view == "records"
        badge_bg = t["gold"] if active else t["gold_tint"]
        badge_fg = "#fff" if active else t["gold_dark"]
        st.markdown(
            f"<style>.st-key-{records_key} .stButton > button::after {{"
            f'content: "{_to_ar(count)}"; display: inline-flex; align-items: center; justify-content: center;'
            "box-sizing: border-box; min-width: 20px; height: 20px; padding: 0 6px; margin-inline-start: 8px;"
            "border-radius: 999px; font-family: 'IBM Plex Mono', monospace; font-size: 11px; font-weight: 600; line-height: 1;"
            f"background: {badge_bg}; color: {badge_fg}; }}</style>",
            unsafe_allow_html=True,
        )


def _render_stepper(active: int) -> None:
    """Two-tab stepper at the top of the card. `active` is 1 (upload) or 2 (review)."""
    s1 = "active" if active == 1 else "done"
    s2 = "active" if active == 2 else ""
    n1 = "✓" if active == 2 else "١"
    st.markdown(
        f"""
        <div class="lt-steps">
          <div class="lt-step-tab {s1}"><span class="n">{n1}</span> رفع صور المرجع</div>
          <div class="lt-step-tab {s2}"><span class="n">٢</span> مراجعة البيانات</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_footer(theme: str) -> None:
    """Site footer: owner brand, university partner, links, contact, version."""
    mail_svg = (
        '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 4h16a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2zm0 2v.5l8 5 8-5V6H4zm16 2.8-7.46 4.66a1 1 0 0 1-1.08 0L4 8.8V18h16V8.8z"/></svg>'
    )
    with st.container(key="lt_footer"):
        st.markdown('<div class="sadu sadu--thin"></div>', unsafe_allow_html=True)
        st.markdown(
            f"""
            <div class="lt-foot-main">
              <div class="lt-foot-brand">
                <div class="lt-logo-slot lt-logo-owner">شعارك</div>
                <div class="lt-foot-brand-txt">
                  <b>أداة فهرسة المكتبة</b>
                  <span>تصميم وتطوير — <span class="lt-owner">{OWNER_NAME}</span></span>
                </div>
              </div>
              <div class="lt-foot-partner">
                <span class="lt-partner-label">بالشراكة مع</span>
                <div class="lt-logo-slot lt-logo-univ">شعار الجامعة</div>
              </div>
              <nav class="lt-foot-links">
                <a href="#">دليل الاستخدام</a><a href="#">الدعم الفني</a><a href="#">سياسة الخصوصية</a>
              </nav>
              <div class="lt-foot-contact">
                <span class="lt-contact-label">للتواصل والاستفسارات</span>
                <a class="lt-contact-mail" href="mailto:{CONTACT_EMAIL}">{mail_svg}{CONTACT_EMAIL}</a>
              </div>
            </div>
            <div class="lt-foot-bar">
              <span>© ٢٠٢٦ جميع الحقوق محفوظة — <span class="lt-owner">{OWNER_NAME}</span></span>
              <span class="dot">·</span>
              <span class="ver">الإصدار {APP_VERSION}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )


# ===========================================================================
# Stage 1 — Upload screen
# ===========================================================================
def _render_upload() -> None:
    """Three upload slots + the extract button (restyled to the Huna Aseer slots)."""
    st.markdown('<div class="lt-anim">', unsafe_allow_html=True)

    # Restyled error banner if a previous extraction failed (behaviour unchanged:
    # the images are kept and the operator can retry from here).
    if st.session_state.get("error"):
        st.markdown(
            f'<div class="lt-alert-err">⚠️ تعذّر استخراج البيانات: '
            f'{html.escape(st.session_state["error"])}<br>يمكنك المحاولة مرة أخرى — الصور محفوظة.</div>',
            unsafe_allow_html=True,
        )

    st.markdown('<h2 class="lt-sec-head">صوّر المرجع لاستخراج بياناته</h2>', unsafe_allow_html=True)
    st.markdown(
        '<p class="lt-sec-sub">أضِف الصور الثلاث المطلوبة، ثم ابدأ الاستخراج الآلي للبيانات الببليوغرافية.</p>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<p class="lt-drop-hint">'
        '<svg viewBox="0 0 24 24"><path d="M19 13v5a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1v-5M12 3v12m0 0 4-4m-4 4-4-4" '
        'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
        'اسحب الصور وأفلِتها هنا، أو انقر لاختيارها — صيغ JPG وPNG حتى ١٠ ميغابايت.</p>',
        unsafe_allow_html=True,
    )

    nonce = st.session_state.uploader_nonce
    cols = st.columns(3, gap="medium")
    uploaded: dict[str, object] = {}

    cam = (
        '<span class="ic"><svg viewBox="0 0 24 24">'
        '<path d="M9 3L7.17 5H4c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h16c1.1 0 2-.9 2-2V7c0-1.1-.9-2-2-2h-3.17L15 3H9zm3 15c-2.76 0-5-2.24-5-5s2.24-5 5-5 5 2.24 5 5-2.24 5-5 5zm0-8a3 3 0 100 6 3 3 0 000-6z"/></svg></span>'
    )
    check = '<svg viewBox="0 0 24 24"><path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z"/></svg>'

    ink400 = _theme_tokens(st.session_state.get("theme", "light"))["ink400"]
    for col, (skey, label, hint) in zip(cols, SLOTS):
        with col:
            # Stable per-slot container so a filled slot's style can be scoped to it.
            with st.container(key=f"upslot_{skey}"):
                st.markdown(f'<div class="lt-slot-lbl">{cam}<b>{label}</b><span>{hint}</span></div>', unsafe_allow_html=True)
                file = st.file_uploader(
                    label,
                    type=["png", "jpg", "jpeg", "webp", "heic", "heif"],
                    key=f"up_{skey}_{nonce}",
                    label_visibility="collapsed",
                )
                uploaded[skey] = file
                if file is not None:
                    # Filled state (Bug 5): the default file chip is hidden in CSS, so
                    # the now-chipless dropzone becomes a slim "replace" strip and our
                    # green thumbnail card is the single coherent filled visual —
                    # identical across all 3 slots. The filename shows as the caption
                    # (ellipsised) so the operator still knows which file is where.
                    st.markdown(
                        f"<style>"
                        f".st-key-upslot_{skey} [data-testid='stFileUploaderDropzone'] {{ min-height: 58px !important; padding: 8px !important; }}"
                        f".st-key-upslot_{skey} [data-testid='stFileUploaderDropzone']::after {{ content: 'انقر لاستبدال الصورة'; font-size: 12px; color: {ink400}; }}"
                        f"</style>",
                        unsafe_allow_html=True,
                    )
                    url = _thumb_data_url(file.getvalue())
                    st.markdown(
                        f'<div class="lt-thumb"><img src="{url}"/><span class="check">{check}</span>'
                        f'<div class="cap" title="{html.escape(file.name)}">{html.escape(file.name)}</div></div>',
                        unsafe_allow_html=True,
                    )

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
            'تتم المعالجة محليًا على الجهاز وتستغرق <b>نحو دقيقتين إلى ثلاث دقائق</b>'
            if all_filled
            else "الرجاء إرفاق الصور الثلاث لتفعيل الاستخراج"
        )
        st.markdown(f'<p class="lt-cta-note">{note}</p>', unsafe_allow_html=True)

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
    the metadata images and the rest are the abstract page(s). (Unchanged from
    before; V2 Step 22 is presentation-only.)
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


def _run_extraction_flow(slot) -> None:
    """Render the extracting panel INTO the shared body slot, run the model, advance.

    V2 Step 13 (kill the "ghost button"): the fix is not just "wrap the wait in an
    st.empty()" — it is that ALL three catalog screens (upload, extracting, review)
    render into the SAME single st.empty() slot in lt_body (`slot`, created in
    main()). That shared slot is the key: while the model runs, this function blocks
    in a polling loop, and Streamlit only trims a previous run's leftover elements
    when the current run ENDS — which never happens during a multi-minute block. If
    the upload screen rendered as many direct children of lt_body (as it did before)
    and extraction only replaced one of them, the disabled extract button + helper
    text (the other siblings) would linger under the spinner for the whole wait.
    Because upload now renders INSIDE this one slot, writing the spinner into the
    same slot here replaces that entire subtree atomically BEFORE we block — so no
    stale element can bleed through underneath.

    The real duration is unknown/variable and Ollama reports no progress, so we
    show an INDETERMINATE bar (always moving, never lying) + an honest elapsed
    counter. The spinner ring + bar are rendered ONCE (smooth CSS animation); only
    the status line + timer refresh each second while the model runs in a thread.
    """
    photos = st.session_state.photo_bytes
    ordered = [photos["cover"], photos["title"], photos["abstract"]]

    ring_svg = (
        '<svg viewBox="0 0 50 50">'
        '<circle cx="25" cy="25" r="21" fill="none" stroke="rgba(150,144,130,.28)" stroke-width="4"/>'
        '<circle cx="25" cy="25" r="21" fill="none" stroke="rgb(193,136,53)" stroke-width="4" '
        'stroke-linecap="round" stroke-dasharray="132" stroke-dashoffset="92"/></svg>'
    )

    try:
        with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
            future = pool.submit(_do_extraction, ordered)
            start = time.time()
            while not future.done():
                elapsed = time.time() - start
                idx = min(len(EXTRACT_MESSAGES) - 1, int(elapsed / STATUS_MSG_SECONDS))
                # Re-render the whole waiting block INTO the shared slot so it both
                # replaces the prior upload subtree and leaves no stale sibling.
                slot.markdown(
                    '<div class="lt-anim">'
                    f'<div class="lt-extract-top"><div class="lt-ring">{ring_svg}</div>'
                    '<div class="lt-extract-title">جارٍ استخراج البيانات الببليوغرافية</div></div>'
                    + _status_html(EXTRACT_MESSAGES[idx], _fmt_elapsed(elapsed))
                    + '<div class="lt-extract-bot"><div class="lt-pbar"></div>'
                    '<div class="lt-extract-note">تتم المعالجة محليًا على هذا الجهاز للحفاظ على '
                    'خصوصية البيانات — يُرجى عدم إغلاق النافذة. تستغرق العملية عادةً دقيقتين إلى ثلاث دقائق.</div></div>'
                    "</div>",
                    unsafe_allow_html=True,
                )
                time.sleep(1.0)
            result = future.result()  # re-raises any error from the worker
    except (extraction.ExtractionError, image_processing.ImageProcessingError) as exc:
        slot.empty()
        st.session_state.pending_extract = False
        st.session_state.error = str(exc)
        st.rerun()
    except Exception as exc:  # noqa: BLE001 — last-resort guard so the UI never crashes
        slot.empty()
        st.session_state.pending_extract = False
        st.session_state.error = f"خطأ غير متوقع: {exc}"
        st.rerun()
    else:
        # Clear the waiting UI, then switch to review (Step 13 cleanup).
        slot.empty()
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
    st.session_state["f_title"] = result.get("title") or ""
    st.session_state["f_author"] = result.get("author") or ""
    st.session_state["f_supervisor"] = result.get("supervisor") or ""
    year = result.get("year")
    st.session_state["f_year"] = "" if year is None else str(year)
    # Honest-UI signal: did extraction convert this year from Gregorian to Hijri?
    st.session_state["year_converted"] = bool(result.get("year_converted"))
    st.session_state["f_college"] = result.get("college") or ""
    st.session_state["f_department"] = result.get("department") or ""
    st.session_state["f_abstract"] = result.get("abstract") or ""
    lang = result.get("language")
    st.session_state["f_language"] = LANG_DISPLAY.get(lang, "عربي")

    # V2 Step 14: record which of the 7 fields came back null/blank from the model,
    # so the review screen can flag them with a distinct "لم يُستخرج" empty state.
    # Derived HERE in the UI layer (not added to core/extraction.py, which is out of
    # scope for this presentation step) directly from the raw extraction result.
    null_fields = set()
    for key in ("title", "author", "supervisor", "year", "college", "department", "abstract"):
        value = result.get(key)
        if value is None or (isinstance(value, str) and value.strip() == ""):
            null_fields.add("f_" + key)
    st.session_state.null_fields = null_fields
    # Seed the duplicate check's shadow copies of title/author (see _sync_dup_key).
    st.session_state["dup_title"] = st.session_state["f_title"]
    st.session_state["dup_author"] = st.session_state["f_author"]
    # A fresh extraction resets the per-field "نُسِخ ✓" memory.
    st.session_state.copied_snapshot = {}


def _copy_button(key: str) -> None:
    """A subtle per-field copy button with persistent 'نُسِخ ✓' memory (V2 Step 15).

    The copied state persists for the session until the field's value changes or
    the form is reset, so an operator working through 7 fields can see at a glance
    which ones they have already copied into Midad.
    """
    snapshot = st.session_state.get("copied_snapshot", {})
    current = st.session_state.get(key, "") or ""
    is_copied = bool(current) and snapshot.get(key) == current
    label = "نُسِخ ✓" if is_copied else "نسخ"
    with st.container(key=f"copywrap_{key}"):
        # on_click — NOT `if st.button(...)` — is the whole fix. Streamlit runs the
        # callback after syncing the browser's widget values into session_state and
        # BEFORE the script re-executes, so the field's live value is readable there.
        st.button(
            label,
            key=f"copy_{key}",
            use_container_width=True,
            help="نسخ القيمة",
            on_click=_do_copy,
            args=(key,),
        )


def _field_head(num: str, label: str, key: str, *, aux: bool = False, is_empty: bool = False) -> None:
    """Field number+label row, with a copy button and (Step 14) an empty tag."""
    head = st.columns([6, 1], vertical_alignment="bottom")
    with head[0]:
        num_cls = "lt-fnum aux" if aux else ("lt-fnum empty" if is_empty else "lt-fnum")
        empty_tag = '<span class="lt-empty-tag">لم يُستخرج</span>' if is_empty else ""
        st.markdown(
            f'<div class="lt-fhead"><span class="{num_cls}">{num}</span>'
            f'<span class="lt-flabel">{label}</span>{empty_tag}</div>',
            unsafe_allow_html=True,
        )
    with head[1]:
        _copy_button(key)


def _editable_field(num: str, label: str, key: str, kind: str) -> None:
    """Render one editable field with Step 14 empty-state emphasis when null+blank."""
    null_fields = st.session_state.get("null_fields", set())
    current = st.session_state.get(key, "") or ""
    # Empty state only while the field is BOTH un-extracted AND still blank; the
    # moment the operator types a value it reverts to a normal field.
    is_empty = key in null_fields and current.strip() == ""
    _field_head(num, label, key, is_empty=is_empty)

    placeholder = "لم يُستخرج — يُرجى الإدخال يدويًا" if is_empty else ""
    # Title and author feed the duplicate check, so an edit to either is mirrored
    # into a plain session key as it happens (see _sync_dup_key).
    on_change = _sync_dup_key if key in DUP_SHADOW else None
    args = (key,) if on_change else None
    with st.container(key=f"cell_{key}"):
        if kind == "text":
            st.text_input(label, key=key, label_visibility="collapsed", placeholder=placeholder,
                          on_change=on_change, args=args)
        else:
            height = 300 if kind == "area-tall" else 84
            st.text_area(label, key=key, label_visibility="collapsed", height=height,
                         placeholder=placeholder, on_change=on_change, args=args)

    if is_empty:
        # Amber emphasis on this specific field's input (scoped to its container key).
        t = _theme_tokens(st.session_state.get("theme", "light"))
        st.markdown(
            f"<style>.st-key-cell_{key} input, .st-key-cell_{key} textarea "
            f"{{ border-color: {t['gold']} !important; background: {t['gold_tint']} !important; }}</style>",
            unsafe_allow_html=True,
        )
    # Year honesty hint (V2 Step 6) — the Hijri number was converted from a printed
    # Gregorian year and is a ±1-year approximation.
    if key == "f_year" and st.session_state.get("year_converted"):
        st.markdown('<div class="lt-fhint">≈ محوّل من ميلادي تقريبًا</div>', unsafe_allow_html=True)
    # Bilingual abstract cue (V2 Step 16) — presentation only; stored value unchanged.
    if key == "f_abstract" and _is_bilingual(current):
        st.markdown(
            '<div class="lt-bilingual-hint">⚑ يحتوي الملخّص نصًّا عربيًا وآخر إنجليزيًا — مرّر داخل الحقل لمراجعة اللغتين.</div>',
            unsafe_allow_html=True,
        )


def _readonly_field(num: str, label: str, key: str) -> None:
    """Render one field as a read-only display box + copy button (V2 Step 17 lock).

    On the 'done' state the 7 fields are display-only so a post-save edit can't be
    silently lost. Copy still works (read-only ≠ can't copy).
    """
    value = st.session_state.get(key, "") or ""
    is_empty = value.strip() == ""
    _field_head(num, label, key, is_empty=(key in st.session_state.get("null_fields", set()) and is_empty))
    if is_empty:
        st.markdown('<div class="lt-rovalue muted">— لم يُدخَل —</div>', unsafe_allow_html=True)
        return
    # For a bilingual abstract, split the display into AR/EN blocks with a divider
    # (V2 Step 16 — display only, the stored value is untouched).
    if key == "f_abstract" and _is_bilingual(value):
        st.markdown(
            f'<div class="lt-rovalue"><div class="lt-ro-lang">عربي / English</div>{html.escape(value)}</div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(f'<div class="lt-rovalue">{html.escape(value)}</div>', unsafe_allow_html=True)


def _language_field(readonly: bool) -> None:
    """Auxiliary language selector (drives the Midad template later)."""
    st.markdown(
        '<div class="lt-fhead"><span class="lt-fnum aux">⚑</span>'
        '<span class="lt-flabel">لغة السجل <span class="lt-aux">(لاختيار قالب Midad)</span></span></div>',
        unsafe_allow_html=True,
    )
    if readonly:
        st.markdown(
            f'<div class="lt-rovalue">{html.escape(st.session_state.get("f_language", "عربي"))}</div>',
            unsafe_allow_html=True,
        )
    else:
        st.selectbox("لغة السجل", options=list(LANG_DISPLAY.values()), key="f_language", label_visibility="collapsed")


# The two fields the duplicate check compares, mirrored into PLAIN session keys.
# See _sync_dup_key() for why the widget values themselves cannot be read here.
DUP_SHADOW = {"f_title": "dup_title", "f_author": "dup_author"}


def _sync_dup_key(key: str) -> None:
    """Mirror an edited title/author into the plain key the duplicate check reads.

    WHY A SHADOW COPY EXISTS AT ALL
    -------------------------------
    Streamlit keeps a widget's value in session_state only for as long as that
    widget keeps being declared. The top bar's theme toggle and the sub-nav both
    call st.rerun() from inside their click branch, which ENDS the run before any
    f_* widget has been declared — so Streamlit drops all seven of them, and on the
    very next run every f_* key reads as empty for the whole render, even after the
    text_input calls have re-created them. (The browser still shows the text, and
    the values come back with the operator's next interaction, so nothing is
    actually lost — saving after a theme switch was verified to store the right
    values. Only a mid-render READ sees the gap.)

    This was found in a real browser, not reasoned about: the duplicate banner
    rendered correctly on arrival and then VANISHED the instant the operator
    switched theme, because the check saw two empty strings and concluded "no
    duplicates". A warning that quietly disappears is worse than no warning, since
    its absence reads as "checked, all clear".

    Plain (non-widget) session keys are NOT subject to that cleanup, so the check
    reads these instead. They are seeded by _enter_review() and kept current by
    this callback, which — like the Step 23 copy fix — runs after Streamlit has
    synced the browser's value into session_state and so always sees real text.
    """
    st.session_state[DUP_SHADOW[key]] = st.session_state.get(key, "") or ""


def _find_duplicates(records: list[dict]) -> list[dict]:
    """Records that already hold the item currently in the review form.

    Compares the CURRENT title/author, not the raw extraction result, so the check
    re-runs as the operator corrects a garbled title — which is exactly when a
    duplicate becomes recognisable. Matching is normalized + fuzzy on BOTH fields;
    see core/duplicates.py for the measurement behind that rule.
    """
    return duplicates.find_duplicates(
        st.session_state.get("dup_title", ""),
        st.session_state.get("dup_author", ""),
        records,
    )


def _render_dup_banner(matches: list[dict]) -> None:
    """Amber caution that this item looks already-catalogued (V2 Step 11).

    A CAUTION, not a block: role="status" (not "alert"), saving stays enabled, and
    the operator decides. Naming the matching record's number and date is what
    makes it actionable — it is what they need to go and look the other item up.
    """
    first = matches[0]
    where = f"السجل رقم {_to_ar(first['id'])}"
    when = first.get("dm") or ""
    if when:
        where += f" ({when})"
    # Arabic counted nouns do not have one plural form: 1 is singular, 2 takes the
    # DUAL ("سجلّين"), 3-10 the plural, and 11+ the singular accusative. Writing
    # "٢ سجلات" would read as broken Arabic to the staff using this every day.
    count = len(matches)
    if count == 1:
        detail = f"يطابق {where} في العنوان واسم المؤلف."
    elif count == 2:
        detail = f"يطابق سجلَّين سابقَين، أحدثهما {where}."
    elif count <= 10:
        detail = f"يطابق {_to_ar(count)} سجلات سابقة، أحدثها {where}."
    else:
        detail = f"يطابق {_to_ar(count)} سجلًا سابقًا، أحدثها {where}."
    st.markdown(
        f"""
        <div class="lt-dup-banner" role="status">
          <span class="ic"><svg viewBox="0 0 24 24"><path d="M12 2 1 21h22L12 2zm0 6a1 1 0 0 1 1 1v5a1 1 0 0 1-2 0V9a1 1 0 0 1 1-1zm0 9.5a1.25 1.25 0 1 1 0 2.5 1.25 1.25 0 0 1 0-2.5z"/></svg></span>
          <div class="lt-dup-txt">
            <b>عنصر مشابه موجود مسبقًا في السجل</b>
            <span>{html.escape(detail)} تحقّق من السجل قبل الحفظ لتفادي التكرار.</span>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    dup_cols = st.columns([1, 3])
    with dup_cols[0]:
        if st.button("عرض في السجل", key="dup_view"):
            # Hand the records view a search term so the matching row is already
            # on screen when it opens (the component reads INITIAL_QUERY).
            # First line only: a bilingual title spans several lines, and the
            # records search box is a single-line input that would strip them.
            title = st.session_state.get("dup_title", "") or ""
            st.session_state["records_query"] = next(
                (line.strip() for line in title.splitlines() if line.strip()), ""
            )
            _set_view("records")


def _render_review(done: bool, records: list[dict], records_error: str | None) -> None:
    """Photo strip + the 7-field form + actions. `done` locks fields + swaps actions."""
    # Resolve any pending copy FIRST so the clicked field shows 'نُسِخ ✓' this run.
    _handle_copy()

    st.markdown('<div class="lt-anim">', unsafe_allow_html=True)

    # Success banner (done state).
    if done:
        rid = st.session_state.get("record_id")
        st.markdown(
            f"""
            <div class="lt-done-bar">
              <span class="ic"><svg viewBox="0 0 24 24"><path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z"/></svg></span>
              <div class="txt"><b>تم حفظ السجل محليًا بنجاح.</b> انسخ الحقول وأدخلها في Midad يدويًا — وسيُفعّل الإرسال التلقائي لاحقًا.</div>
              <span class="rid">سجل&nbsp;#{rid}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown('<h2 class="lt-sec-head">مراجعة البيانات المستخرجة</h2>', unsafe_allow_html=True)
    st.markdown(
        '<p class="lt-sec-sub">راجِع الحقول وعدّلها عند الحاجة. كل حقل يحتوي زر نسخ سريع للّصق اليدوي في Midad.</p>',
        unsafe_allow_html=True,
    )

    # Duplicate caution banner (V2 Step 11) — only on the review (not done) screen.
    # Not on 'done': the record has just been written, so it would match itself.
    if not done:
        if records_error:
            # Honest about a check that could not run, rather than silently showing
            # nothing (which would read as "checked, no duplicates found").
            st.markdown(
                '<p class="lt-help">تعذّر فحص التكرار — لم يمكن قراءة السجل.</p>',
                unsafe_allow_html=True,
            )
        else:
            matches = _find_duplicates(records)
            if matches:
                _render_dup_banner(matches)

    # a) Photo thumbnails — the real uploaded images stay visible during review.
    st.markdown('<div class="lt-rail-title">صور المرجع</div>', unsafe_allow_html=True)
    photos = st.session_state.get("photo_bytes", {})
    captions = {"cover": "الغلاف", "title": "صفحة العنوان", "abstract": "صفحة الملخّص"}
    tcols = st.columns(3, gap="small")
    for col, skey in zip(tcols, ["cover", "title", "abstract"]):
        with col:
            if photos.get(skey):
                url = _thumb_data_url(photos[skey])
                st.markdown(
                    f'<div class="lt-thumb" style="box-shadow:none"><img src="{url}"/>'
                    f'<div class="cap">{captions[skey]}</div></div>',
                    unsafe_allow_html=True,
                )

    st.markdown('<div class="lt-divider"></div>', unsafe_allow_html=True)

    # b) The form. On 'done' the fields are read-only (Step 17); otherwise editable.
    _form_field(done, "١", "العنوان الكامل", "f_title", "area")  # title (full width)

    row = st.columns(2, gap="medium")
    with row[0]:
        _form_field(done, "٢", "اسم الطالب / المؤلف", "f_author", "text")
    with row[1]:
        _form_field(done, "٣", "اسم المشرف", "f_supervisor", "text")

    row = st.columns(2, gap="medium")
    with row[0]:
        _form_field(done, "٤", "السنة (هجري)", "f_year", "text")
    with row[1]:
        _form_field(done, "٥", "الكلية", "f_college", "text")

    row = st.columns(2, gap="medium")
    with row[0]:
        _form_field(done, "٦", "القسم", "f_department", "text")
    with row[1]:
        _language_field(readonly=done)

    _form_field(done, "٧", "الملخّص", "f_abstract", "area-tall")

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
            'حتى تتوفّر صلاحية الوصول إلى الموقع وفحص محدِّداته — استخدم أزرار «نسخ» لإدخال الحقول يدويًا.</p>',
            unsafe_allow_html=True,
        )
    else:
        # V2 Step 17: 'process next' is the PRIMARY action after a save (a stack of
        # items, not a one-off); the read-only lock above closed the silent-edit
        # trap. (The optional "edit this record → update the existing row" from the
        # fuller Step 17 spec needs a core/database.py update function, which is out
        # of this presentation step's scope — deferred to the Step 11 branch.)
        actions = st.columns([1.4, 1.4])
        with actions[0]:
            if st.button("عالج التالي", type="primary", use_container_width=True):
                _reset()
                st.rerun()
        with actions[1]:
            st.button(
                "إرسال إلى Midad",
                use_container_width=True,
                disabled=True,
                help="الإرسال التلقائي معطّل مؤقتًا — بانتظار صلاحية الوصول إلى Midad وفحص محدِّداته",
            )
        st.markdown(
            '<p class="lt-help">الحقول أعلاه للعرض فقط بعد الحفظ. اضغط «عالج التالي» لبدء العنصر التالي، '
            'أو انسخ أي حقل لإدخاله في Midad يدويًا.</p>',
            unsafe_allow_html=True,
        )

    st.markdown("</div>", unsafe_allow_html=True)


def _form_field(done: bool, num: str, label: str, key: str, kind: str) -> None:
    """Dispatch one field to the editable or read-only renderer (signatures differ)."""
    if done:
        _readonly_field(num, label, key)
    else:
        _editable_field(num, label, key, kind)


# ===========================================================================
# Records / history view — SELF-CONTAINED HTML/JS COMPONENT (V2 Step 11: REAL DATA)
# ---------------------------------------------------------------------------
# The design bundle's records page is a rich, entirely client-side page (live
# search, filter chips, row-click modal, CSV download). Rather than rebuild that
# interactivity in Streamlit widgets (heavy, one server rerun per keystroke,
# imperfect fidelity), Step 22 ported it faithfully into ONE
# st.components.v1.html iframe: it owns its own document, so theme pre-paint, the
# modal, the CSV download and search all behave exactly as designed.
#
# Step 11 swaps the data source only: the mock arrays are gone and every row now
# comes from database.get_all_records(). The Step 22 markup, stylesheet, layout
# and both themes are untouched — this is a wiring step, not a redesign.
#
# Two behaviours DID have to change, because they were honest over mock rows and
# would not be over real ones:
#   - The row "إعادة المحاولة" button and the modal's retry/submit buttons used to
#     mutate the JS array: clicking submit flipped a row to "مُرسَل" and invented a
#     MIDAD-2026-04xxx id. Over real records that is fabricated state in a log the
#     library relies on. Both are now rendered DISABLED with the same explanation
#     the review screen already gives (Midad automation is scaffolded-but-disabled
#     until Step 12; retry is not implementable at all, because the photos are not
#     stored). Honest UI, V2 Step 6.
#   - The CSV is now built in PYTHON (core/records_export.py) and handed to the
#     component as finished text, so the encoding rules Excel needs are enforced
#     and unit-tested rather than hand-rolled in JS.
# ===========================================================================
# Gregorian month names as the design mock writes them ("١٩ يوليو"), for rows
# older than yesterday.
_AR_MONTHS = [
    "يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو",
    "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر",
]

# The 7 bibliographic fields as stored inside final_json, mapped to the keys the
# component's detail modal reads.
_CONTENT_KEYS = (
    ("supervisor", "sup"),
    ("year", "year"),
    ("college", "college"),
    ("department", "dept"),
    ("abstract", "abstract"),
)


def _parse_created_at(value: str | None) -> datetime | None:
    """Parse a stored created_at timestamp, tolerating either separator.

    database.py writes sqlite's "YYYY-MM-DD HH:MM:SS" (localtime). ISO form with a
    "T" is accepted too so a row written by any other tool still renders. Anything
    unparseable returns None and the caller falls back to showing the raw string —
    a record must never disappear from the log because its date looks odd.
    """
    if not value:
        return None
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            return datetime.strptime(str(value), fmt)
        except ValueError:
            continue
    return None


def _ar_time(moment: datetime) -> str:
    """12-hour clock in Arabic-Indic digits with ص/م, e.g. "٠٢:١٩ م"."""
    hour = moment.hour % 12 or 12
    meridiem = "ص" if moment.hour < 12 else "م"
    return f"{_to_ar(hour).rjust(2, '٠')}:{_to_ar(moment.minute).rjust(2, '٠')} {meridiem}"


def _ar_date_parts(value: str | None, now: datetime) -> tuple[str, str, bool]:
    """Split a timestamp into the table's two date lines + the "today" flag.

    Returns (main, sub, is_today), matching the design's two-line date cell:
    today and yesterday are named and show a clock time, older rows show the day
    and month with the year underneath.
    """
    moment = _parse_created_at(value)
    if moment is None:
        return (str(value or "—"), "", False)
    today = now.date()
    day = moment.date()
    if day == today:
        return ("اليوم", _ar_time(moment), True)
    if day == today - timedelta(days=1):
        return ("أمس", _ar_time(moment), False)
    return (f"{_to_ar(moment.day)} {_AR_MONTHS[moment.month - 1]}", _to_ar(moment.year), False)


def _load_records() -> tuple[list[dict], str | None]:
    """Read every logged record, newest first, flattened for the UI.

    Merges each row's stored columns with the 7 approved fields out of final_json
    into one flat dict per record, which is the shape the table, the detail modal
    and the CSV export all read from.

    Returns:
        (records, error). On a database failure the list is empty and the error
        message is returned for display — the page shows an honest problem rather
        than an empty log that looks like "you have never catalogued anything".

    A single row with unreadable final_json degrades to blank bibliographic fields
    instead of taking the whole page down (CLAUDE.md section 9: never let an
    exception break the UI).
    """
    try:
        rows = database.get_all_records()
    except database.DatabaseError as exc:
        return [], str(exc)

    now = datetime.now()
    records = []
    for row in rows:
        try:
            final = json.loads(row["final_json"])
            if not isinstance(final, dict):
                final = {}
        except (json.JSONDecodeError, TypeError, ValueError):
            final = {}
        date_main, date_sub, is_today = _ar_date_parts(row["created_at"], now)
        records.append({
            "id": row["id"],
            "created_at": row["created_at"],
            "dm": date_main,
            "ds": date_sub,
            "today": is_today,
            "title": final.get("title") or "",
            "author": final.get("author") or "",
            "supervisor": final.get("supervisor"),
            "year": final.get("year"),
            "college": final.get("college"),
            "department": final.get("department"),
            "abstract": final.get("abstract"),
            "language": final.get("language"),
            "midad": row["midad_record_id"],
            "midad_record_id": row["midad_record_id"],
            "status": row["status"],
            "error": row["error"],
        })
    return records, None


def _component_content(records: list[dict]) -> dict:
    """Per-record field map for the detail modal, keyed by record id.

    Kept separate from the table rows because the modal loads the long fields (a
    full transcribed abstract) that the table never shows.
    """
    return {
        record["id"]: {
            short: record.get(key) or "—"
            for key, short in _CONTENT_KEYS
        }
        for record in records
    }


def _js_json(value) -> str:
    """Serialize a value for embedding inside an inline <script> block.

    json.dumps alone is NOT safe here: the payload is real operator-edited text
    (an abstract is a whole transcribed page), and a literal "</script>" anywhere
    in it would end the script element early and break the page. Escaping the
    slash keeps the JSON semantically identical while making that impossible. The
    two line separators are escaped for the same defensive reason.
    """
    return (
        json.dumps(value, ensure_ascii=False)
        .replace("</", "<\\/")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )


@functools.lru_cache(maxsize=1)
def _records_font_css() -> str:
    """Inline the woff2 subsets the records view needs as base64 @font-face rules.

    Keeps the component offline-first: the component iframe is served from a
    different path than the main app, so it can't reach app/static/fonts/ — we
    embed the bytes directly instead of adding a Google Fonts CDN import.
    """
    fonts = [
        ("IBM Plex Sans Arabic", 400, "ibmplexsansarabic-400-arabic.woff2"),
        ("IBM Plex Sans Arabic", 400, "ibmplexsansarabic-400-latin.woff2"),
        ("IBM Plex Sans Arabic", 500, "ibmplexsansarabic-500-arabic.woff2"),
        ("IBM Plex Sans Arabic", 500, "ibmplexsansarabic-500-latin.woff2"),
        ("IBM Plex Sans Arabic", 600, "ibmplexsansarabic-600-arabic.woff2"),
        ("IBM Plex Sans Arabic", 600, "ibmplexsansarabic-600-latin.woff2"),
        ("IBM Plex Sans Arabic", 700, "ibmplexsansarabic-700-arabic.woff2"),
        ("IBM Plex Mono", 500, "ibmplexmono-500-latin.woff2"),
        ("IBM Plex Mono", 600, "ibmplexmono-600-latin.woff2"),
    ]
    base = Path(__file__).parent / "static" / "fonts"
    rules = []
    for family, weight, fname in fonts:
        fpath = base / fname
        if not fpath.exists():
            continue  # graceful fallback to system sans if a subset is missing
        b64 = base64.b64encode(fpath.read_bytes()).decode("ascii")
        rules.append(
            f"@font-face{{font-family:'{family}';font-style:normal;font-weight:{weight};"
            f"font-display:swap;src:url(data:font/woff2;base64,{b64}) format('woff2');}}"
        )
    return "".join(rules)


# The records stylesheet — a curated, self-contained copy of the design bundle's
# records/modal styles (light + dark). No Google Fonts @import (offline-first).
_RECORDS_CSS = r"""
:root{
  --gold:rgb(193,136,53); --gold-light:rgb(208,158,86); --gold-dark:rgb(166,113,38);
  --gold-deep:rgb(120,80,24); --gold-tint:#f4ead6; --gold-line:rgba(166,113,38,.32);
  --green:rgb(34,67,41); --green-bright:rgb(27,131,84); --green-soft:#ecf4ee; --green-line:rgba(27,131,84,.36);
  --red:rgb(148,38,40); --red-soft:#f7ece9;
  --page:#f7f3e8; --page-2:#fdfbf3; --card:#fffefb; --field:#fffdf8;
  --ink:rgb(38,40,44); --ink-700:rgb(64,66,70); --ink-600:rgb(96,94,86); --ink-400:rgb(150,144,130);
  --line:#e4ddca; --line-soft:#ece6d6;
  --sh-card:0 1px 2px rgba(60,44,16,.05),0 18px 48px -22px rgba(70,52,20,.30);
  --sh-field-focus:0 0 0 3px rgba(27,131,84,.13);
  --sh-btn:0 8px 20px -10px rgba(166,113,38,.7),0 1px 0 rgba(255,255,255,.25) inset;
  --r-card:18px; --r-field:11px; --r-pill:999px;
}
*{box-sizing:border-box;}
html,body{margin:0;padding:0;background:var(--page);color:var(--ink);font-family:'IBM Plex Sans Arabic',sans-serif;-webkit-font-smoothing:antialiased;}
/* position:relative anchors the absolutely-positioned modal to the document;
   overflow-x hidden guards against a stray horizontal scrollbar in the frame. */
body{padding:24px 8px;position:relative;overflow-x:hidden;}
.sadu{height:13px;background:conic-gradient(from -45deg at 50% 0,var(--green) 0 90deg,transparent 90deg 360deg),repeating-linear-gradient(90deg,transparent 0 7px,var(--gold) 7px 8px,transparent 8px 15px,var(--red) 15px 16px,transparent 16px 22px);background-size:22px 13px,22px 13px;background-position:0 0,11px 0;background-repeat:repeat-x;position:relative;}
.sadu::after{content:"";position:absolute;inset:0;background:conic-gradient(from 135deg at 50% 100%,var(--gold) 0 90deg,transparent 90deg 360deg);background-size:22px 13px;background-position:11px 0;background-repeat:repeat-x;opacity:.9;}
.sadu--thin{height:8px;background-size:16px 8px,16px 8px;background-position:0 0,8px 0;}
.sadu--thin::after{background-size:16px 8px;background-position:8px 0;}
.card{max-width:1080px;margin:0 auto;background:var(--card);border-radius:var(--r-card);box-shadow:var(--sh-card);border:1px solid var(--line-soft);overflow:hidden;}
.card-body{padding:40px 44px 46px;}
.sec-head{text-align:center;margin:0 0 8px;font-size:26px;font-weight:700;color:var(--red);letter-spacing:-.2px;}
.sec-head::before,.sec-head::after{content:"◆";display:inline-block;vertical-align:3px;font-size:9px;color:var(--gold);opacity:.85;}
.sec-head::before{margin-inline-end:14px;}.sec-head::after{margin-inline-start:14px;}
.sec-sub{text-align:center;margin:0 auto 30px;max-width:640px;font-size:14px;color:var(--ink-600);line-height:1.7;}
.btn{font-family:inherit;font-size:16px;font-weight:600;border:none;cursor:pointer;border-radius:var(--r-pill);padding:13px 30px;display:inline-flex;align-items:center;gap:10px;transition:all .16s ease;}
.btn svg{width:20px;height:20px;}
.btn--primary{background:linear-gradient(180deg,var(--gold-light),var(--gold));color:#fff;box-shadow:var(--sh-btn);}
.btn--primary:hover{background:linear-gradient(180deg,var(--gold),var(--gold-dark));transform:translateY(-1px);}
.btn--primary svg{fill:#fff;}
.btn--ghost{background:transparent;color:var(--ink-600);border:1.5px solid var(--line);}
.btn--ghost:hover{border-color:var(--gold);color:var(--gold-dark);background:#fffdf6;}
.btn--sm{font-size:14px;padding:10px 20px;}.btn--sm svg{width:17px;height:17px;}
/* Disabled actions must LOOK disabled. The iframe is its own document and does not
   inherit the main app's :disabled rule, so it is restated here. Applies to the
   retry/submit buttons that V2 Step 11 turned off rather than let them fabricate. */
.btn:disabled,.btn:disabled:hover{opacity:.45;cursor:not-allowed;transform:none;box-shadow:none;background:linear-gradient(180deg,var(--gold-light),var(--gold));}
.rec-summary{display:flex;flex-wrap:wrap;gap:12px;justify-content:center;margin-bottom:28px;}
.stat{display:inline-flex;align-items:baseline;gap:8px;padding:9px 17px;border-radius:var(--r-pill);background:var(--page-2);border:1px solid var(--line-soft);font-size:13px;color:var(--ink-600);font-weight:500;}
.stat b{font-family:'IBM Plex Mono',monospace;font-size:16px;font-weight:600;color:var(--ink);}
.stat--gold{border-color:var(--gold-line);}.stat--gold b{color:var(--gold-dark);}
.stat--green{border-color:var(--green-line);}.stat--green b{color:var(--green-bright);}
.stat--red{border-color:rgba(148,38,40,.3);}.stat--red b{color:var(--red);}
.rec-toolbar{display:flex;flex-wrap:wrap;align-items:center;gap:14px;margin-bottom:20px;}
.rec-search{position:relative;flex:1 1 280px;min-width:220px;}
.rec-search svg{position:absolute;inset-inline-start:14px;top:50%;transform:translateY(-50%);width:18px;height:18px;stroke:var(--ink-400);pointer-events:none;}
.rec-search input{width:100%;font-family:inherit;font-size:14.5px;color:var(--ink);background:var(--field);border:1.5px solid var(--line);border-radius:var(--r-field);padding:11px 16px;padding-inline-start:42px;}
.rec-search input::placeholder{color:#cfc8b6;}
.rec-search input:hover{border-color:var(--gold-line);}
.rec-search input:focus{outline:none;background:#fff;border-color:var(--green-bright);box-shadow:var(--sh-field-focus);}
.rec-filters{display:flex;flex-wrap:wrap;gap:8px;}
.chip{font-family:inherit;font-size:13px;font-weight:600;cursor:pointer;padding:8px 15px;border-radius:var(--r-pill);border:1.5px solid var(--line);background:transparent;color:var(--ink-600);transition:all .15s ease;}
.chip:hover{border-color:var(--gold-line);color:var(--gold-dark);}
.chip.active{background:var(--gold-tint);border-color:var(--gold-line);color:var(--gold-dark);}
.chip--green.active{background:var(--green-soft);border-color:var(--green-line);color:var(--green-bright);}
.chip--red.active{background:var(--red-soft);border-color:rgba(148,38,40,.35);color:var(--red);}
.rec-spacer{flex:1 1 auto;}
.rec-table-wrap{border:1px solid var(--line);border-radius:14px;overflow-x:auto;}
.rec-table{width:100%;min-width:680px;border-collapse:collapse;font-size:14px;}
.rec-table thead th{background:var(--page-2);text-align:start;font-size:12px;font-weight:600;color:var(--ink-400);letter-spacing:.3px;padding:13px 16px;border-bottom:1px solid var(--line);white-space:nowrap;}
.rec-table tbody td{padding:14px 16px;border-bottom:1px solid var(--line-soft);vertical-align:middle;color:var(--ink-700);}
.rec-table tbody tr:last-child td{border-bottom:none;}
.rec-table tbody tr{transition:background .13s ease;cursor:pointer;}
.rec-table tbody tr:hover{background:var(--page-2);}
.rec-table tbody tr.is-failed:hover{background:var(--red-soft);}
.c-date{width:118px;white-space:nowrap;}
.date-main{display:block;font-weight:600;color:var(--ink);font-size:13.5px;}
.date-sub{display:block;font-size:11.5px;color:var(--ink-400);font-family:'IBM Plex Mono',monospace;margin-top:2px;}
.c-title{width:42%;}
.ttl{display:block;max-width:420px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-weight:500;color:var(--ink);}
.c-title .err-line{display:block;max-width:420px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:11.5px;color:var(--red);font-weight:400;margin-top:3px;}
.c-author{white-space:nowrap;color:var(--ink-600);}
.c-mid{white-space:nowrap;}
.mid{font-family:'IBM Plex Mono',monospace;font-size:12.5px;font-weight:500;color:var(--green-bright);direction:ltr;display:inline-block;}
.mid--none{color:var(--ink-400);}
.c-status{white-space:nowrap;}
.c-act{width:1%;white-space:nowrap;text-align:end;}
.badge{display:inline-flex;align-items:center;gap:7px;font-size:12.5px;font-weight:600;padding:5px 12px;border-radius:var(--r-pill);border:1px solid transparent;white-space:nowrap;}
.badge::before{content:"";width:7px;height:7px;border-radius:50%;background:currentColor;}
.badge--extracted{background:var(--gold-tint);color:var(--gold-dark);border-color:var(--gold-line);}
.badge--submitted{background:var(--green-soft);color:var(--green-bright);border-color:var(--green-line);}
.badge--failed{background:var(--red-soft);color:var(--red);border-color:rgba(148,38,40,.28);}
.retry-btn{display:inline-flex;align-items:center;gap:6px;font-family:inherit;font-size:12.5px;font-weight:600;cursor:pointer;padding:7px 13px;border-radius:var(--r-pill);border:1.5px solid var(--line);background:transparent;color:var(--ink-600);transition:all .14s ease;white-space:nowrap;}
.retry-btn svg{width:15px;height:15px;}
.retry-btn:hover{border-color:var(--red);color:var(--red);background:var(--red-soft);}
.retry-btn:disabled,.retry-btn:disabled:hover{opacity:.45;cursor:not-allowed;border-color:var(--line);color:var(--ink-600);background:transparent;}
.rec-empty{display:none;flex-direction:column;align-items:center;gap:12px;text-align:center;padding:64px 20px 60px;}
.card.is-empty .rec-table-wrap{display:none;}
.card.is-empty .rec-empty{display:flex;}
.card.is-empty-filter [data-goto-catalog]{display:none;}
.empty-ic{width:88px;height:88px;border-radius:50%;background:var(--page-2);border:1px solid var(--line);display:grid;place-items:center;}
.empty-ic svg{width:44px;height:44px;stroke:var(--ink-400);}
.empty-title{font-size:18px;font-weight:700;color:var(--ink-700);}
.empty-sub{font-size:13.5px;color:var(--ink-400);font-weight:300;max-width:380px;line-height:1.8;}
.rec-empty .btn{margin-top:8px;}
/* The frame is tall and does not scroll, so the modal is positioned ABSOLUTELY
   within the component (JS anchors the dialog to the clicked row) rather than
   fixed-centred in a multi-thousand-px "viewport". The overlay still covers the
   whole component (JS sets .rec-modal height to the full document height). */
.rec-modal{position:absolute;inset-inline:0;top:0;z-index:50;display:block;}
.rec-modal[hidden]{display:none;}
.rec-modal__overlay{position:absolute;inset:0;background:rgba(30,20,6,.5);backdrop-filter:blur(2px);animation:rmFade .18s ease;}
/* max-height is a fixed px value, NOT vh — vh would resolve against the tall frame. */
.rec-modal__dialog{position:absolute;inset-inline:0;margin-inline:auto;width:min(560px,calc(100% - 48px));max-height:560px;display:flex;flex-direction:column;overflow:hidden;background:var(--card);border:1px solid var(--line-soft);border-radius:var(--r-card);box-shadow:0 30px 80px -30px rgba(20,12,2,.7);animation:rmPop .2s ease;}
@keyframes rmFade{from{opacity:0;}to{opacity:1;}}
@keyframes rmPop{from{opacity:0;transform:translateY(10px) scale(.98);}to{opacity:1;transform:none;}}
.rec-modal__head{display:flex;align-items:flex-start;justify-content:space-between;gap:16px;padding:22px 26px 14px;}
.rm-head-txt{display:flex;flex-direction:column;gap:12px;align-items:flex-start;}
.rm-head-txt h3{margin:0;font-size:20px;font-weight:700;color:var(--red);}
.rm-close{width:34px;height:34px;flex:0 0 auto;border-radius:50%;border:1px solid var(--line);background:transparent;cursor:pointer;display:grid;place-items:center;color:var(--ink-400);transition:all .14s ease;}
.rm-close svg{width:18px;height:18px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;}
.rm-close:hover{border-color:var(--gold);color:var(--gold-dark);background:var(--gold-tint);}
.rec-modal__body{padding:6px 26px 18px;overflow-y:auto;flex:1 1 auto;min-height:0;}
.rm-row{display:flex;flex-direction:column;gap:5px;padding:13px 0;border-bottom:1px solid var(--line-soft);}
.rm-row:last-child{border-bottom:none;}
.rm-row .k{font-size:12px;font-weight:600;color:var(--ink-400);letter-spacing:.3px;}
.rm-row .v{font-size:15px;color:var(--ink);font-weight:500;line-height:1.7;}
.rm-row .v.mid{font-family:'IBM Plex Mono',monospace;color:var(--green-bright);direction:ltr;align-self:flex-start;}
.rm-row .v.err{color:var(--red);font-weight:400;}
.rm-row .v--muted{color:var(--ink-400);font-weight:400;}
.rec-modal__foot{display:flex;flex-wrap:wrap;gap:12px;align-items:center;padding:16px 26px;border-top:1px solid var(--line-soft);background:var(--page-2);}
.rm-more{margin-top:10px;display:inline-flex;align-items:center;gap:8px;font-family:inherit;font-size:13.5px;font-weight:600;color:var(--gold-dark);background:transparent;border:none;cursor:pointer;padding:6px 0;}
.rm-more svg{width:16px;height:16px;transition:transform .2s ease;}
.rm-more.open svg{transform:rotate(180deg);}
.rm-content{margin-top:4px;border-top:1px dashed var(--line);}
.rm-content[hidden]{display:none;}
.rm-field{position:relative;padding:13px 0;border-bottom:1px solid var(--line-soft);}
.rm-field:last-child{border-bottom:none;}
.rm-field .k{display:block;font-size:12px;font-weight:600;color:var(--ink-400);margin-bottom:5px;}
.rm-field .v{display:block;font-size:14.5px;color:var(--ink);font-weight:500;line-height:1.85;padding-inline-end:36px;}
.rm-copy{position:absolute;top:8px;inset-inline-end:0;width:30px;height:30px;border:none;background:transparent;border-radius:8px;cursor:pointer;display:grid;place-items:center;color:var(--ink-400);transition:all .14s ease;}
.rm-copy svg{width:15px;height:15px;fill:currentColor;}
.rm-copy:hover{background:var(--gold-tint);color:var(--gold-dark);}
.rm-copy.copied{color:var(--green-bright);background:var(--green-soft);}
/* dark theme */
html[data-theme="dark"]{
  --gold-dark:rgb(233,191,126);--gold-tint:rgba(216,168,98,.16);--gold-line:rgba(233,191,126,.32);
  --green-bright:rgb(83,206,145);--green-soft:rgba(83,206,145,.14);--green-line:rgba(83,206,145,.42);
  --red-soft:rgba(232,152,146,.16);
  --page:#1e1b18;--page-2:#262320;--card:#2f2b26;--field:#3a352e;
  --ink:rgb(244,239,229);--ink-700:rgb(224,217,204);--ink-600:rgb(206,199,186);--ink-400:rgb(170,162,148);
  --line:#4a443b;--line-soft:#3d382f;
  --sh-card:0 1px 2px rgba(0,0,0,.35),0 24px 64px -26px rgba(0,0,0,.66);
  --sh-field-focus:0 0 0 3px rgba(83,206,145,.22);
}
html[data-theme="dark"] .sec-head{color:rgb(245,240,230);}
html[data-theme="dark"] .stat{background:#211e1b;}
html[data-theme="dark"] .stat--red{border-color:rgba(232,152,146,.4);}html[data-theme="dark"] .stat--red b{color:rgb(233,153,147);}
html[data-theme="dark"] .rec-search input:focus{background:var(--field);}
html[data-theme="dark"] .rec-search input::placeholder{color:#6f675a;}
html[data-theme="dark"] .rec-table thead th{background:#211e1b;}
html[data-theme="dark"] .rec-table tbody tr:hover{background:#332f29;}
html[data-theme="dark"] .rec-table tbody tr.is-failed:hover{background:rgba(232,152,146,.1);}
html[data-theme="dark"] .badge--failed{color:rgb(233,153,147);border-color:rgba(232,152,146,.4);}
html[data-theme="dark"] .chip--red.active{color:rgb(233,153,147);border-color:rgba(232,152,146,.4);background:rgba(232,152,146,.14);}
html[data-theme="dark"] .c-title .err-line{color:rgb(233,153,147);}
html[data-theme="dark"] .retry-btn:hover{border-color:rgb(233,153,147);color:rgb(233,153,147);background:rgba(232,152,146,.12);}
html[data-theme="dark"] .empty-ic{background:#211e1b;}
html[data-theme="dark"] .rec-modal__overlay{background:rgba(0,0,0,.62);}
html[data-theme="dark"] .rm-head-txt h3{color:rgb(245,240,230);}
html[data-theme="dark"] .rec-modal__foot{background:#211e1b;}
html[data-theme="dark"] .rm-row .v.err{color:rgb(233,153,147);}
html[data-theme="dark"] .rm-copy:hover{color:var(--gold-dark);}
"""

# The records markup (card + modal), lifted from the design bundle.
_RECORDS_MARKUP = r"""
<div class="card" data-records>
  <div class="sadu"></div>
  <div class="card-body">
    <h2 class="sec-head">سجلّ العناصر المُفهرَسة</h2>
    <p class="sec-sub">جميع الكتب والرسائل التي فُهرِست عبر الأداة. تابِع حالة كل عنصر، وأعِد محاولة ما فشل، وصدّر السجل عند الحاجة.</p>
    <div class="rec-summary" data-summary></div>
    <div class="rec-toolbar">
      <div class="rec-search">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>
        <input type="text" data-search placeholder="ابحث بعنوان الرسالة أو اسم المؤلف…" aria-label="بحث">
      </div>
      <div class="rec-filters" data-filters>
        <button class="chip active" data-filter="all" type="button">الكل</button>
        <button class="chip" data-filter="today" type="button">اليوم</button>
        <button class="chip chip--gold" data-filter="extracted" type="button">بانتظار الإرسال</button>
        <button class="chip chip--green" data-filter="submitted" type="button">مُرسَل</button>
        <button class="chip chip--red" data-filter="failed" type="button">فشل</button>
      </div>
      <span class="rec-spacer"></span>
      <button class="btn btn--ghost btn--sm" data-export type="button" title="يُصدّر جميع السجلات كاملةً — لا يتأثر بالبحث أو المرشِّحات">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M12 4v10"/><path d="m8 11 4 4 4-4"/><path d="M5 19h14"/></svg>
        تصدير CSV
      </button>
    </div>
    <div class="rec-table-wrap" data-table></div>
    <div class="rec-empty" data-empty>
      <div class="empty-ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M4 13h4l2 3h4l2-3h4"/><path d="M5 5h14l2 8v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4z"/></svg></div>
      <div class="empty-title" data-empty-title>لا توجد عناصر مُفهرَسة بعد</div>
      <div class="empty-sub" data-empty-sub>ابدأ بفهرسة أول مرجع من صفحة «فهرسة جديدة»، وستظهر جميع العناصر هنا.</div>
    </div>
  </div>
  <div class="sadu sadu--thin"></div>
</div>
<div class="rec-modal" data-modal hidden>
  <div class="rec-modal__overlay" data-modal-close></div>
  <div class="rec-modal__dialog" role="dialog" aria-modal="true" aria-labelledby="recModalTitle">
    <div class="sadu"></div>
    <div class="rec-modal__head">
      <div class="rm-head-txt"><span class="rm-status badge" data-rm-status></span><h3 id="recModalTitle">تفاصيل العملية</h3></div>
      <button class="rm-close" data-modal-close type="button" aria-label="إغلاق"><svg viewBox="0 0 24 24"><path d="M6 6l12 12M18 6 6 18"/></svg></button>
    </div>
    <div class="rec-modal__body" data-rm-body></div>
    <div class="rec-modal__foot" data-rm-foot></div>
  </div>
</div>
"""

# The records behaviour — adapted from the bundle's IIFE #2 (nav/theme/dup removed;
# only the records table, filters, search, modal and CSV export remain). All four
# __PLACEHOLDER__ tokens are filled from Python in _render_records().
_RECORDS_JS = r"""
(function(){
  "use strict";
  function toAr(n){return String(n).replace(/[0-9]/g,function(d){return "٠١٢٣٤٥٦٧٨٩"[d];});}
  var records=document.querySelector("[data-records]");
  var tableHost=records.querySelector("[data-table]");
  var summaryHost=records.querySelector("[data-summary]");
  var searchInput=records.querySelector("[data-search]");
  var emptyTitle=records.querySelector("[data-empty-title]");
  var emptySub=records.querySelector("[data-empty-sub]");
  var LABEL={extracted:"مُستخرَج",submitted:"مُرسَل",failed:"فشل"};
  /* Both actions below are DISABLED on purpose (V2 Step 11). They used to mutate
     the mock array; over real records that would write a status and a Midad id
     into the UI that exist nowhere in the database. */
  var MIDAD_OFF="الإرسال التلقائي معطّل مؤقتًا — بانتظار صلاحية الوصول إلى Midad وفحص محدِّداته. انسخ الحقول وأدخلها يدويًا.";
  var RETRY_OFF="إعادة المحاولة غير متاحة — صور العنصر لا تُحفظ، لذا تُعاد فهرسته من صفحة «فهرسة جديدة».";
  var TITLE={extracted:"استُخرج، لم يُرسل بعد",submitted:"أُرسل إلى مداد بنجاح",failed:"فشل الإرسال"};
  /* Everything below is injected from Python (V2 Step 11): real rows from
     database.get_all_records(), and a CSV file whose text was built and encoded
     server-side so this component never has to hand-roll escaping. */
  var DATA=__RECORDS_DATA__;
  var CONTENT=__RECORDS_CONTENT__;
  var CSV_TEXT=__RECORDS_CSV__;
  var CSV_NAME=__RECORDS_CSV_NAME__;
  /* Pre-filled when the operator arrives via the review screen's duplicate
     banner ("عرض في السجل"), so the matching item is already on screen. */
  var INITIAL_QUERY=__RECORDS_QUERY__;
  var COPY_SVG='<svg viewBox="0 0 24 24"><path d="M16 1H4c-1.1 0-2 .9-2 2v14h2V3h12V1zm3 4H8c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h11c1.1 0 2-.9 2-2V7c0-1.1-.9-2-2-2zm0 16H8V7h11v14z"/></svg>';
  var CHEV_SVG='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m6 9 6 6 6-6"/></svg>';
  var contentMap={};
  var filter="all",query=INITIAL_QUERY||"";
  if(query) searchInput.value=query;
  /* ---- self-sizing: one scroll context (the page), never an inner scrollbar ----
     Streamlit's component iframe is same-origin (sandbox allows allow-same-origin),
     so the component can measure its own content and resize its own frame. This
     beats a fixed Python height because client-side filtering/search changes the
     row count AFTER render — a static height would leave a gap or clip. The Python
     height stays as the initial value / fallback if frameElement is unreachable. */
  var _syncRAF=null;
  /* Measure the BODY's own box, not documentElement.scrollHeight: scrollHeight is
     never less than the frame's clientHeight, so it can only ever grow the frame —
     filtering down to fewer rows would leave a tall empty gap. body height is
     content-driven (no height:100% anywhere), so it shrinks as well as grows. */
  function contentHeight(){
    return Math.max(200, Math.ceil(document.body.getBoundingClientRect().height));
  }
  function syncHeight(){
    try{
      var fe=window.frameElement; if(!fe) return;
      var h=contentHeight();
      if(Math.abs(parseFloat(fe.style.height||0)-h)>1){
        fe.style.height=h+"px"; fe.style.minHeight=h+"px";
        if(fe.parentElement) fe.parentElement.style.height=h+"px";
      }
    }catch(e){}
  }
  function scheduleSync(){
    if(_syncRAF) cancelAnimationFrame(_syncRAF);
    _syncRAF=requestAnimationFrame(syncHeight);
  }
  if(window.ResizeObserver){ new ResizeObserver(scheduleSync).observe(document.body); }
  window.addEventListener("load", scheduleSync);
  window.addEventListener("resize", scheduleSync);
  function esc(s){return String(s==null?"":s).replace(/[&<>"]/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c];});}
  function matches(r){
    if(filter==="today"&&!r.today)return false;
    if(filter!=="all"&&filter!=="today"&&r.status!==filter)return false;
    if(query){var q=query.trim();if(r.title.indexOf(q)===-1&&r.author.indexOf(q)===-1)return false;}
    return true;
  }
  function stat(label,n,cls){return '<span class="stat '+cls+'">'+label+' <b>'+toAr(n)+'</b></span>';}
  function render(){
    var count=function(f){return DATA.filter(f).length;};
    summaryHost.innerHTML=
      stat("اليوم",count(function(r){return r.today;}),"")+
      stat("بانتظار الإرسال",count(function(r){return r.status==="extracted";}),"stat--gold")+
      stat("فشل",count(function(r){return r.status==="failed";}),"stat--red")+
      stat("مُرسَل",count(function(r){return r.status==="submitted";}),"stat--green");
    var rows=DATA.filter(matches);
    if(!rows.length){
      records.classList.add("is-empty");
      if(!DATA.length){records.classList.remove("is-empty-filter");emptyTitle.textContent="لا توجد عناصر مُفهرَسة بعد";emptySub.textContent="ابدأ بفهرسة أول مرجع من صفحة «فهرسة جديدة»، وستظهر جميع العناصر هنا.";}
      else{records.classList.add("is-empty-filter");emptyTitle.textContent="لا توجد عناصر مطابقة";emptySub.textContent="جرّب تعديل كلمة البحث أو اختيار مرشّح آخر.";}
      tableHost.innerHTML="";scheduleSync();return;
    }
    records.classList.remove("is-empty");
    var html='<table class="rec-table"><thead><tr><th class="c-date">التاريخ</th><th class="c-title">العنوان</th><th class="c-author">المؤلف</th><th class="c-mid">رقم مداد</th><th class="c-status">الحالة</th><th class="c-act"></th></tr></thead><tbody>';
    rows.forEach(function(r){
      var mid=r.midad?'<span class="mid">'+esc(r.midad)+'</span>':'<span class="mid mid--none" title="لم يُرسل بعد">—</span>';
      var err=(r.status==="failed"&&r.error)?'<span class="err-line" title="'+esc(r.error)+'">'+esc(r.error)+'</span>':'';
      /* Disabled, never fabricating: a retry would have to re-run extraction, and
         the item's photos are not stored, so there is nothing to retry FROM. */
      var act=(r.status==="failed")?'<button class="retry-btn" type="button" disabled title="'+RETRY_OFF+'"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12a9 9 0 1 1-2.64-6.36"/><path d="M21 3v5h-5"/></svg>إعادة المحاولة</button>':'';
      /* Real titles are often MULTI-LINE (a bilingual thesis stores the Arabic
         title, its subtitle, and the English title separated by newlines). Collapsed
         into one cell they overflow, and the RTL ellipsis then lands in the middle of
         the English half — the row reads "...tudy". Show the first line here; the
         tooltip, the detail modal and the CSV all still carry the whole title. */
      var ttl=String(r.title||"").split("\n").map(function(x){return x.trim();}).filter(Boolean)[0]||r.title;
      html+='<tr data-id="'+r.id+'" class="'+(r.status==="failed"?"is-failed":"")+'"><td class="c-date"><span class="date-main">'+esc(r.dm)+'</span><span class="date-sub">'+esc(r.ds)+'</span></td><td class="c-title"><span class="ttl" title="'+esc(r.title)+'">'+esc(ttl)+'</span>'+err+'</td><td class="c-author">'+esc(r.author)+'</td><td class="c-mid">'+mid+'</td><td class="c-status"><span class="badge badge--'+r.status+'" title="'+TITLE[r.status]+'">'+LABEL[r.status]+'</span></td><td class="c-act">'+act+'</td></tr>';
    });
    tableHost.innerHTML=html+'</tbody></table>';
    scheduleSync();   /* row count changed (filter/search) → resize the frame */
  }
  records.querySelectorAll("[data-filter]").forEach(function(b){
    b.addEventListener("click",function(){filter=b.getAttribute("data-filter");records.querySelectorAll("[data-filter]").forEach(function(x){x.classList.toggle("active",x===b);});render();});
  });
  searchInput.addEventListener("input",function(){query=searchInput.value;render();});
  function get(id){return DATA.filter(function(r){return r.id===id;})[0];}
  tableHost.addEventListener("click",function(e){
    /* The retry button is disabled, so it swallows its own clicks; a click landing
       on the surrounding cell should still open the row's detail dialog. */
    var tr=e.target.closest("tbody tr[data-id]");
    if(tr)openDetail(+tr.getAttribute("data-id"), tr);
  });
  var modal=document.querySelector("[data-modal]");
  var rmStatus=modal.querySelector("[data-rm-status]");
  var rmBody=modal.querySelector("[data-rm-body]");
  var rmFoot=modal.querySelector("[data-rm-foot]");
  var openId=null;
  function rowKV(k,v,raw){return '<div class="rm-row"><span class="k">'+k+'</span>'+(raw?v:'<span class="v">'+v+'</span>')+'</div>';}
  function closeModal(){modal.hidden=true;openId=null;scheduleSync();}
  /* Anchor the dialog to the clicked row. With a tall, non-scrolling frame the old
     position:fixed centring would place the dialog in the middle of the WHOLE frame
     (possibly thousands of px away from the row, or off-screen). We position it
     absolutely at the row's offset instead, clamped inside the document. */
  var lastAnchorTop=0;
  function placeDialog(anchorEl){
    var docH=contentHeight();
    modal.style.height=docH+"px";
    if(anchorEl){
      var rect=anchorEl.getBoundingClientRect();
      lastAnchorTop=rect.top+(window.scrollY||window.pageYOffset||0);
    }
    var dlg=modal.querySelector(".rec-modal__dialog");
    dlg.style.top="0px";
    var dh=dlg.offsetHeight;
    var top=lastAnchorTop-24;
    top=Math.max(12,Math.min(top,Math.max(12,docH-dh-12)));
    dlg.style.top=top+"px";
  }
  function openDetail(id, anchorEl){
    var r=get(id);if(!r)return;openId=id;
    rmStatus.className="rm-status badge badge--"+r.status;rmStatus.textContent=LABEL[r.status];rmStatus.title=TITLE[r.status];
    var b="";
    b+=rowKV("العنوان",esc(r.title));
    b+=rowKV("التاريخ",esc(r.dm+(r.ds?" · "+r.ds:"")));
    b+=rowKV("رقم مداد",r.midad?'<span class="v mid">'+esc(r.midad)+'</span>':'<span class="v v--muted">لم يُرسل بعد</span>',true);
    if(r.status==="failed"&&r.error)b+=rowKV("سبب الفشل",'<span class="v err">'+esc(r.error)+'</span>',true);
    var c=CONTENT[id]||{};
    var fields=[["title","العنوان الكامل",r.title],["author","اسم المؤلف",r.author],["supervisor","اسم المشرف",c.sup||"—"],["year","السنة",c.year||"—"],["college","الكلية",c.college||"—"],["dept","القسم",c.dept||"—"],["abstract","الملخّص",c.abstract||"—"]];
    contentMap={};var cont="";
    fields.forEach(function(fd){contentMap[fd[0]]=fd[2];cont+='<div class="rm-field"><span class="k">'+fd[1]+'</span><span class="v">'+esc(fd[2])+'</span><button class="rm-copy" data-fkey="'+fd[0]+'" title="نسخ" type="button">'+COPY_SVG+'</button></div>';});
    b+='<button class="rm-more" data-rm-more type="button">'+CHEV_SVG+' عرض المحتوى الكامل للحقول (٧)</button>';
    b+='<div class="rm-content" data-rm-content hidden>'+cont+'</div>';
    rmBody.innerHTML=b;
    var f="";
    if(r.status==="failed")f+='<button class="btn btn--primary btn--sm" type="button" disabled title="'+esc(RETRY_OFF)+'">إعادة المحاولة</button>';
    if(r.status==="extracted")f+='<button class="btn btn--primary btn--sm" type="button" disabled title="'+esc(MIDAD_OFF)+'">إرسال إلى Midad</button>';
    if(r.status==="submitted"&&r.midad)f+='<button class="btn btn--ghost btn--sm" data-rm-copy type="button">نسخ رقم مداد</button>';
    f+='<span class="rec-spacer"></span><button class="btn btn--ghost btn--sm" data-modal-close type="button">إغلاق</button>';
    rmFoot.innerHTML=f;modal.hidden=false;
    placeDialog(anchorEl);   /* position near the clicked row, then resize the frame */
    scheduleSync();
  }
  modal.addEventListener("click",function(e){
    if(e.target.closest("[data-modal-close]")||e.target.classList.contains("rec-modal__overlay")){closeModal();return;}
    var more=e.target.closest("[data-rm-more]");
    if(more){var cont=modal.querySelector("[data-rm-content]");cont.hidden=!cont.hidden;more.classList.toggle("open",!cont.hidden);return;}
    var fcp=e.target.closest("[data-fkey]");
    if(fcp){var val=contentMap[fcp.getAttribute("data-fkey")];if(val&&navigator.clipboard)navigator.clipboard.writeText(val).catch(function(){});fcp.classList.add("copied");setTimeout(function(){fcp.classList.remove("copied");},1200);return;}
    var r=get(openId);if(!r)return;
    /* The retry/submit branches that used to live here fabricated a status change
       and a Midad id. Both buttons are disabled now; only the real copy remains. */
    if(e.target.closest("[data-rm-copy]")){var cb=e.target.closest("[data-rm-copy]");if(r.midad&&navigator.clipboard)navigator.clipboard.writeText(r.midad).catch(function(){});cb.textContent="تم النسخ ✓";setTimeout(function(){cb.textContent="نسخ رقم مداد";},1300);}
  });
  document.addEventListener("keydown",function(e){if(e.key==="Escape"&&!modal.hidden)closeModal();});
  /* CSV export. The file's TEXT is built in Python (core/records_export.py) —
     header row, Arabic labels, RFC-4180 quoting, CRLF, and the leading U+FEFF
     that makes Excel decode it as UTF-8 instead of the machine's ANSI code page.
     This handler only wraps that finished string in a Blob, so there is exactly
     one implementation of the encoding rules and it is the unit-tested one.
     Deliberately exports ALL records, never the filtered view: the button always
     produces the full record set whatever is on screen. */
  records.querySelector("[data-export]").addEventListener("click",function(){
    var blob=new Blob([CSV_TEXT],{type:"text/csv;charset=utf-8"});
    var url=URL.createObjectURL(blob);var a=document.createElement("a");a.href=url;a.download=CSV_NAME;document.body.appendChild(a);a.click();document.body.removeChild(a);
    setTimeout(function(){URL.revokeObjectURL(url);},1000);
  });
  render();
})();
"""


# Initial-height model for the records component, derived from the row count so it
# keeps working when Step 11 swaps in real rows. Calibrated against the measured
# rendered content; deliberately a slight OVER-estimate, because with scrolling
# disabled an under-estimate would clip (the in-frame ResizeObserver corrects it to
# the exact height on load either way — this is just the pre-JS/fallback value).
_REC_CHROME_PX = 400     # heading + summary strip + toolbar + table header
_REC_ROW_PX = 68         # one table row
_REC_ERRLINE_PX = 18     # failed rows carry an extra error line
_REC_PAD_PX = 40         # body padding + card bottom sadu
_REC_MIN_PX = 640        # floor, so the empty state is never clipped


def _records_height(records: list[dict]) -> int:
    """Derive the component's initial height from the actual row count."""
    failed = sum(1 for r in records if r.get("status") == "failed")
    total = (
        _REC_CHROME_PX
        + len(records) * _REC_ROW_PX
        + failed * _REC_ERRLINE_PX
        + _REC_PAD_PX
    )
    return max(_REC_MIN_PX, total)


# One regex pass fills every placeholder in _RECORDS_JS. Chained .replace() calls
# would be order-dependent: the first payload is real operator-edited text, so a
# record whose abstract happened to contain a later placeholder's name would have
# it substituted too. A single pass cannot re-scan its own output.
_JS_PLACEHOLDER_RE = re.compile(r"__RECORDS_(DATA|CONTENT|CSV_NAME|CSV|QUERY)__")


def _render_records(theme: str, records: list[dict], load_error: str | None) -> None:
    """Embed the self-contained records page, driven by real rows (V2 Step 11).

    Rendered at FULL height with scrolling disabled so the page is the only scroll
    context — no nested iframe scrollbar. The component resizes its own frame to its
    content (see syncHeight in the JS); the Python height below is the initial value
    and the fallback.

    A read failure is reported above the panel and the component still renders (as
    its designed empty state) — an unreadable log must not look like an empty one.
    """
    if load_error:
        st.markdown(
            '<div class="lt-alert-err" style="margin-top:24px">⚠️ تعذّر قراءة السجل: '
            f"{html.escape(load_error)}</div>",
            unsafe_allow_html=True,
        )

    theme_attr = ' data-theme="dark"' if theme == "dark" else ""
    # The CSV is built here, from the same rows the table shows, so the file can
    # never disagree with the screen. Dated filename so repeated exports during a
    # work session do not overwrite each other in the Downloads folder.
    csv_text = records_export.records_to_csv(records)
    csv_name = f"library-records-{datetime.now():%Y-%m-%d}.csv"
    payload = {
        "DATA": _js_json(records),
        "CONTENT": _js_json(_component_content(records)),
        "CSV": _js_json(csv_text),
        "CSV_NAME": _js_json(csv_name),
        # Set by the review screen's duplicate banner; consumed once, so returning
        # to the records tab later shows the unfiltered log.
        "QUERY": _js_json(st.session_state.pop("records_query", "")),
    }
    script = _JS_PLACEHOLDER_RE.sub(lambda m: payload[m.group(1)], _RECORDS_JS)
    doc = (
        "<!doctype html><html lang='ar' dir='rtl'" + theme_attr + ">"
        "<head><meta charset='utf-8'><meta name='viewport' content='width=device-width, initial-scale=1'>"
        "<style>" + _records_font_css() + _RECORDS_CSS + "</style></head>"
        "<body>" + _RECORDS_MARKUP + "<script>" + script + "</script></body></html>"
    )
    components_html(doc, height=_records_height(records), scrolling=False)


# ===========================================================================
# Actions: save (Stage 6), reset, copy-to-clipboard
# ===========================================================================
def _save_and_continue() -> None:
    """Persist the reviewed record to SQLite and move to the done state."""
    final = {
        "title": st.session_state.get("f_title") or None,
        "author": st.session_state.get("f_author") or None,
        "supervisor": st.session_state.get("f_supervisor") or None,
        "year": st.session_state.get("f_year") or None,
        "college": st.session_state.get("f_college") or None,
        "department": st.session_state.get("f_department") or None,
        "abstract": st.session_state.get("f_abstract") or None,
        "language": LANG_BACK.get(st.session_state.get("f_language", "عربي"), "arabic"),
    }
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
            "_copy_toast",
            "year_converted",
            "null_fields",
            "copied_snapshot",
            "records_query",
            "dup_title",
            "dup_author",
        ):
            del st.session_state[key]
    st.session_state.screen = "upload"
    # Bump the nonce so the file_uploader widgets reset to empty.
    st.session_state.uploader_nonce += 1


def _do_copy(key: str) -> None:
    """Copy one field's live value. Runs as the copy button's on_click callback.

    WHY A CALLBACK: Streamlit invokes on_click handlers after the browser's widget
    values have been synced into session_state and before the script re-executes,
    so `st.session_state[key]` here is the value the operator can currently see —
    including an edit made immediately before clicking, with no other interaction.

    WHAT THIS REPLACED: the previous shape set a `_copy_key` flag inside the button
    branch and called st.rerun(). Because every field renders its copy button
    BEFORE its own text_input, that rerun aborted the run before ANY `f_*` widget
    had been declared; Streamlit then discarded those widgets' state, so the
    deferred copy read an empty string — writing "" to the clipboard while still
    showing a success toast. Resolving in-run removes the abort entirely.

    Uses pyperclip, which writes to the OS clipboard of the machine running the app
    — correct for this LOCAL desktop tool, and the reason a central-server
    deployment would need a browser-side copy instead (tracked separately).

    The toast is not emitted here: callbacks run outside the render pass, so the
    message is queued and shown by _handle_copy() during the run.
    """
    value = st.session_state.get(key, "") or ""
    try:
        pyperclip.copy(value)
        # Step 15's persistent "نُسِخ ✓" memory: remember exactly what was copied,
        # so the label reverts to "نسخ" if the operator edits the field afterwards.
        st.session_state.setdefault("copied_snapshot", {})[key] = value
        st.session_state._copy_toast = ("تم النسخ ✓", "✅")
    except Exception as exc:  # noqa: BLE001 — clipboard backend unavailable
        st.session_state._copy_toast = (f"تعذّر النسخ: {exc}", "⚠️")


def _handle_copy() -> None:
    """Show the toast queued by _do_copy(), if any.

    Kept as a render-pass step because st.toast cannot be called from an on_click
    callback; the copy itself now happens in _do_copy, in the same run as the click.
    """
    toast = st.session_state.pop("_copy_toast", None)
    if toast:
        st.toast(toast[0], icon=toast[1])


# ===========================================================================
# AUTH (V2 Step 23) — local single-account gate, three screens.
# ---------------------------------------------------------------------------
# 🔒 HONEST FRAMING: this is a lock on a door, not a safe. The SQLite file is
# unencrypted on disk, so anyone with file access reads every record regardless
# of this login. No copy or icon below may suggest the data is encrypted or
# "protected" — the only padlock used is on the USERNAME, meaning "cannot be
# changed", with copy that says exactly that.
#
# Rules enforced structurally, not just by convention:
#   - The password is NEVER displayed. core/database.py never returns a hash to
#     this layer, so there is nothing here that could be rendered.
#   - Single account per device: no switcher, no account list, no sign-up link
#     on the login screen. Sign-out ends the session; it does not switch users.
#   - No "forgot password" flow: the note is plain text pointing at the local
#     admin script (scripts/reset_password.py), never a link.
#   - No "remember me": the session lives in session_state only, so a browser
#     refresh returns to the login screen. Documented, not a bug.
# Widget keys use the `a_` prefix — NEVER `f_`, because _reset() deletes every
# `f_`-prefixed key and would silently wipe auth fields.
# ===========================================================================
AUTH_MIN_PW_TEXT = "٦ أحرف على الأقل"

# Layout applied ONLY while the gate is on screen (injected by _render_auth_gate,
# so it can never affect the signed-in app). The reference centres the auth card
# in a full-viewport overlay via `.auth-gate { display:grid; place-items:center;
# padding:40px 20px }`. Streamlit has no overlay to hang that on, so the same
# result is produced by making the main block container a full-height, centred
# column. This is the layout adaptation — the card's own metrics are the
# reference's exact values (see .st-key-lt_auth_card / .st-key-lt_auth_body).
_GATE_LAYOUT_CSS = """
[data-testid="stMainBlockContainer"], .block-container {
  min-height: 100vh; display: flex; flex-direction: column; justify-content: center;
  padding: 40px 20px !important; max-width: 100% !important;
}
"""

# Field-level validation messages (Arabic — operator-facing).
_MSG_NAME_REQUIRED = "أدخل الاسم الظاهر."
_MSG_USER_REQUIRED = "اختر اسم مستخدم."
_MSG_USER_FORMAT = "٣ أحرف فأكثر — إنجليزية وأرقام و . _ - فقط."
_MSG_PW_SHORT = "كلمة المرور ٦ أحرف على الأقل."
_MSG_PW_MISMATCH = "كلمتا المرور غير متطابقتين."


def _css_content(value: str) -> str:
    """Escape a string for safe use inside a CSS `content: "..."` declaration."""
    return (value or "").replace("\\", "\\\\").replace('"', '\\"')


def _auth_field(
    label: str,
    key: str,
    *,
    password: bool = False,
    placeholder: str = "",
    hint: str = "",
) -> None:
    """One labelled auth input, with an inline hint or (when set) an error.

    The error for a field lives in session_state['auth_errors'][key], so a failed
    submit can mark individual fields without the widgets losing their values.
    """
    st.markdown(f'<div class="lt-auth-label">{label}</div>', unsafe_allow_html=True)
    with st.container(key=f"cell_{key}"):
        st.text_input(
            label,
            key=key,
            label_visibility="collapsed",
            placeholder=placeholder,
            type="password" if password else "default",
        )
    # Show the field's error if it has one, otherwise its static hint.
    error = st.session_state.get("auth_errors", {}).get(key)
    if error:
        st.markdown(f'<div class="lt-af-msg err">{html.escape(error)}</div>', unsafe_allow_html=True)
    elif hint:
        st.markdown(f'<div class="lt-af-msg">{html.escape(hint)}</div>', unsafe_allow_html=True)


def _auth_brand() -> None:
    """The centered glyph + wordmark lockup shown on both gate panels."""
    book_svg = (
        '<svg viewBox="0 0 24 24" fill="none" stroke="' + _theme_tokens(_get_theme())["gold_dark"] + '" '
        'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M12 6.5C10.5 5 8 4.5 5 5v13c3-.5 5.5 0 7 1.5"/>'
        '<path d="M12 6.5C13.5 5 16 4.5 19 5v13c-3-.5-5.5 0-7 1.5"/></svg>'
    )
    st.markdown(
        f'<div class="lt-auth-brand"><div class="glyph">{book_svg}</div>'
        f'<div class="lt-auth-word"><span class="ar">{WORDMARK_AR}</span>'
        f'<span class="en">{WORDMARK_EN}</span></div></div>',
        unsafe_allow_html=True,
    )


def _auth_note(text: str) -> None:
    """The plain informational note under a gate panel (never a link)."""
    info_svg = (
        '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/>'
        '<path d="M12 16v-4M12 8h.01"/></svg>'
    )
    st.markdown(
        f'<p class="lt-auth-note">{info_svg}<span>{text}</span></p>', unsafe_allow_html=True
    )


def _render_create_panel() -> None:
    """First run: create the device's single account, then go straight into the app."""
    st.markdown(
        '<div class="lt-auth-head"><h1>لنُجهّز حسابك</h1>'
        '<p>هذه أول مرة تُفتح فيها الأداة على هذا الجهاز. أنشئ حسابك للبدء مباشرة.</p></div>',
        unsafe_allow_html=True,
    )

    _auth_field("الاسم الظاهر", "a_c_name", placeholder="مثال: أمل القحطاني",
                hint="هذا الاسم يظهر في أعلى الأداة.")
    _auth_field("اسم المستخدم", "a_c_user", placeholder="amal.q",
                hint="تستخدمه لتسجيل الدخول لاحقًا. لا يمكن تغييره بعد الإنشاء.")
    _auth_field("كلمة المرور", "a_c_pass", password=True, placeholder=AUTH_MIN_PW_TEXT)
    _auth_field("تأكيد كلمة المرور", "a_c_pass2", password=True,
                placeholder="أعِد كتابة كلمة المرور")

    st.markdown('<div style="height:8px"></div>', unsafe_allow_html=True)
    if st.button("إنشاء الحساب والدخول", type="primary", use_container_width=True):
        _submit_create()

    # Honest scope statement: local only, no server, no internet account.
    _auth_note(
        "هذا حساب محلي واحد على هذا الجهاز، يُستخدم لفتح الأداة فقط. "
        "لا يُرسَل إلى أي خادم، ولا يُنشئ حسابًا على الإنترنت."
    )


def _submit_create() -> None:
    """Validate the creation form, create the account, and sign straight in."""
    name = (st.session_state.get("a_c_name") or "").strip()
    user = (st.session_state.get("a_c_user") or "").strip()
    pw = st.session_state.get("a_c_pass") or ""
    pw2 = st.session_state.get("a_c_pass2") or ""

    # Collect every problem in one pass so the operator fixes them together.
    errors: dict[str, str] = {}
    if not name:
        errors["a_c_name"] = _MSG_NAME_REQUIRED
    if not user:
        errors["a_c_user"] = _MSG_USER_REQUIRED
    elif not auth.is_valid_username(user):
        errors["a_c_user"] = _MSG_USER_FORMAT
    if not auth.is_valid_password(pw):
        errors["a_c_pass"] = _MSG_PW_SHORT
    if not pw2 or pw2 != pw:
        errors["a_c_pass2"] = _MSG_PW_MISMATCH

    if errors:
        st.session_state.auth_errors = errors
        st.rerun()

    try:
        account = database.create_account(user, pw, name)
    except database.DatabaseError as exc:
        st.session_state.auth_errors = {"a_c_user": f"تعذّر إنشاء الحساب: {exc}"}
        st.rerun()
        return

    # First run goes STRAIGHT into the app — no separate login step this time.
    _sign_in(account)


def _render_login_panel() -> None:
    """Every later run: username + password, with one calm combined error."""
    st.markdown(
        '<div class="lt-auth-head"><h1>أهلًا بعودتك</h1>'
        '<p>سجّل الدخول لمتابعة فهرسة المراجع.</p></div>',
        unsafe_allow_html=True,
    )

    # One message for both causes: we never reveal WHICH half was wrong.
    if st.session_state.get("auth_login_failed"):
        st.markdown(
            '<div class="lt-auth-alert" role="alert">'
            '<span class="ai"><svg viewBox="0 0 24 24"><path d="M12 2 1 21h22L12 2zm0 6a1 1 0 0 1 1 1v5a1 1 0 0 1-2 0V9a1 1 0 0 1 1-1zm0 9.5a1.25 1.25 0 1 1 0 2.5 1.25 1.25 0 0 1 0-2.5z"/></svg></span>'
            '<span class="at"><b>تعذّر تسجيل الدخول.</b> اسم المستخدم أو كلمة المرور غير صحيحة. '
            'تحقّق منها وحاوِل مرة أخرى.</span></div>',
            unsafe_allow_html=True,
        )

    nonce = st.session_state.get("auth_nonce", 0)
    _auth_field("اسم المستخدم", "a_l_user", placeholder="amal.q")
    # The password widget is re-keyed with a nonce so a failed attempt can clear
    # it (a fresh widget starts empty) without touching an instantiated widget's
    # value — the same technique the uploader already uses to reset its slots.
    _auth_field("كلمة المرور", f"a_l_pass_{nonce}", password=True, placeholder="كلمة المرور")

    st.markdown('<div style="height:8px"></div>', unsafe_allow_html=True)
    if st.button("تسجيل الدخول", type="primary", use_container_width=True):
        _submit_login()

    # Plain text, deliberately NOT a link: recovery is a local admin script.
    _auth_note(
        "نسيت كلمة المرور؟ يمكن لمسؤول الجهاز إعادة تعيينها محليًا "
        "عبر scripts/reset_password.py — لا توجد استعادة عبر البريد."
    )


def _submit_login() -> None:
    """Verify the credentials; on failure clear only the password field."""
    nonce = st.session_state.get("auth_nonce", 0)
    user = (st.session_state.get("a_l_user") or "").strip()
    pw = st.session_state.get(f"a_l_pass_{nonce}") or ""

    account = None
    if user and pw:
        try:
            account = database.verify_credentials(user, pw)
        except database.DatabaseError as exc:
            st.session_state.auth_errors = {"a_l_user": f"تعذّر التحقق: {exc}"}
            st.rerun()
            return

    if account is None:
        # Bumping the nonce gives the password input a fresh (empty) widget while
        # the username the operator typed stays put.
        st.session_state.auth_login_failed = True
        st.session_state.auth_nonce = nonce + 1
        st.rerun()
        return

    _sign_in(account)


def _sign_in(account: dict) -> None:
    """Put the account into the session and drop the transient gate state."""
    st.session_state.auth_user = account
    st.session_state.auth_errors = {}
    st.session_state.auth_login_failed = False
    # Clear the gate's input widgets so nothing typed lingers in the session.
    for key in list(st.session_state.keys()):
        if key.startswith("a_c_") or key.startswith("a_l_"):
            del st.session_state[key]
    st.rerun()


def _sign_out() -> None:
    """End the session and return to the login gate.

    This does NOT switch users — there is only ever one account on the device.
    The in-progress catalog item is cleared too, so the next sign-in starts on a
    clean upload screen rather than inheriting someone else's photos and edits.
    """
    _reset()
    st.session_state.auth_user = None
    st.session_state.settings_open = False
    st.session_state.auth_login_failed = False
    st.session_state.auth_errors = {}
    st.rerun()


def _render_auth_gate() -> bool:
    """Render the pre-session gate. Returns True if it took over the page.

    When True, main() returns immediately — which is what keeps the top bar,
    sub-nav, footer and the GPU warm-up from rendering before a session exists.
    Showing dead chrome (an empty user chip, a count with no data) would be
    dishonest UI, so none of it is drawn at all.
    """
    if st.session_state.get("auth_user"):
        return False

    theme = _get_theme()

    # Centre the card in the viewport, exactly like the reference's overlay.
    # Scoped to this render, so the signed-in app's layout is untouched.
    st.markdown(f"<style>{_GATE_LAYOUT_CSS}</style>", unsafe_allow_html=True)

    # Device-level theme toggle: the preference is mirrored to the query string,
    # so it survives a reload even though the SESSION deliberately does not.
    icon = "☀️" if theme == "dark" else "🌙"
    label = "تفعيل الوضع النهاري" if theme == "dark" else "تفعيل الوضع الليلي"
    with st.container(key="auth_theme"):
        if st.button(icon, key="auth_theme_toggle", help=label):
            _set_theme("light" if theme == "dark" else "dark")

    # Which panel: no account on this device yet → create it; otherwise log in.
    try:
        has_account = database.account_exists()
    except database.DatabaseError as exc:
        st.error(f"تعذّر قراءة بيانات الحساب: {exc}")
        return True

    # Reference structure: ONE sadu band at the top of the card, nothing at the
    # bottom (unlike the main app card, which is banded top and bottom).
    with st.container(key="lt_auth_card"):
        st.markdown('<div class="sadu"></div>', unsafe_allow_html=True)
        with st.container(key="lt_auth_body"):
            _auth_brand()
            if has_account:
                _render_login_panel()
            else:
                _render_create_panel()

    st.markdown(
        f'<div class="lt-auth-foot">أداة فهرسة المكتبة<span class="dot">·</span>'
        f'<span class="ver">الإصدار {APP_VERSION}</span></div>',
        unsafe_allow_html=True,
    )
    return True


# ---------------------------------------------------------------------------
# Settings — a modal opened from the top-bar user chip (NOT a third nav tab).
# st.dialog is the Streamlit-native equivalent of the design's .rec-modal shell:
# same overlay, same close button, same Escape-to-close behaviour, and unlike an
# HTML modal its inputs can actually be wired to the account functions.
# ---------------------------------------------------------------------------
def _on_settings_dismiss() -> None:
    """Clear the open-flag when the dialog is dismissed NATIVELY.

    THE BUG THIS FIXES: st.dialog's `on_dismiss` defaults to "ignore", so closing
    the modal with the ✕, the Escape key, or a click outside is handled purely in
    the browser — the server is never told. `settings_open` therefore stayed True
    forever, and the NEXT rerun from any unrelated cause (the theme toggle, a nav
    click, saving a field) re-entered `if settings_open: _settings_dialog()` and
    the modal reappeared "by itself".

    GENERAL RULE: any st.dialog whose visibility is driven by a session_state flag
    MUST handle on_dismiss, or the flag desynchronises from what the user sees.
    Only our own «إغلاق» button used to reset the flag, which is why closing that
    one way behaved correctly and every other way did not.
    """
    st.session_state.settings_open = False
    _close_pw_form()


def _settings_dialog() -> None:
    """Open the account-settings modal.

    IMPORTANT — why `st.dialog` is applied HERE instead of as a module-level
    `@st.dialog` decorator: decorating at import time makes Streamlit's AppTest
    harness hang (the script run never completes and times out), which would
    leave the entire auth flow untestable. Wrapping at call time is functionally
    identical in the running app — the dialog is only ever constructed when the
    operator actually opens settings — and keeps the app testable.

    `width="small"` + the max-width rule in the stylesheet reproduce the
    reference's `min(560px, ...)` dialog; "large" rendered it ~1280px wide.
    """
    st.dialog(
        "إعدادات الحساب", width="small", on_dismiss=_on_settings_dismiss
    )(_settings_dialog_body)()


def _settings_dialog_body() -> None:
    """Display name (editable), username (display only), change password, sign out."""
    account = st.session_state.get("auth_user") or {}

    # --- display name -----------------------------------------------------
    st.markdown(
        '<div class="lt-set-sec"><h4>الاسم الظاهر</h4>'
        '<p class="desc">الاسم الذي يظهر في أعلى الأداة. يمكنك تغييره في أي وقت.</p></div>',
        unsafe_allow_html=True,
    )
    name_cols = st.columns([3, 1], vertical_alignment="bottom")
    with name_cols[0]:
        with st.container(key="cell_a_s_name"):
            st.text_input("الاسم الظاهر", key="a_s_name", label_visibility="collapsed")
    with name_cols[1]:
        if st.button("حفظ", key="a_s_name_save", type="primary", use_container_width=True):
            _save_display_name()
    if st.session_state.get("auth_errors", {}).get("a_s_name"):
        st.markdown(
            f'<div class="lt-af-msg err">{html.escape(st.session_state["auth_errors"]["a_s_name"])}</div>',
            unsafe_allow_html=True,
        )
    if st.session_state.get("set_name_ok"):
        st.markdown('<div class="lt-set-ok">✓ تم تحديث الاسم.</div>', unsafe_allow_html=True)

    # --- username (display only) -----------------------------------------
    lock_svg = (
        '<svg viewBox="0 0 24 24"><rect x="5" y="11" width="14" height="9" rx="2"/>'
        '<path d="M8 11V8a4 4 0 0 1 8 0v3"/></svg>'
    )
    st.markdown('<div class="lt-set-divider"></div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="lt-set-sec"><h4>اسم المستخدم</h4>'
        '<p class="desc">يُحدَّد عند إنشاء الحساب ولا يمكن تغييره.</p>'
        f'<div class="lt-set-readonly"><span class="ro-val">{html.escape(account.get("username", ""))}</span>'
        f'<span class="ro-lock">{lock_svg}غير قابل للتغيير</span></div></div>',
        unsafe_allow_html=True,
    )

    # --- password ---------------------------------------------------------
    st.markdown('<div class="lt-set-divider"></div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="lt-set-sec"><h4>كلمة المرور</h4>'
        '<p class="desc">لا تُعرَض كلمة المرور في أي مكان — يمكنك فقط تغييرها.</p></div>',
        unsafe_allow_html=True,
    )
    if not st.session_state.get("set_pw_open"):
        if st.button("تغيير كلمة المرور", key="a_s_pw_toggle"):
            st.session_state.set_pw_open = True
            st.session_state.set_pw_ok = False
            st.rerun()
    else:
        pw_nonce = st.session_state.get("set_pw_nonce", 0)
        _auth_field("كلمة المرور الحالية", f"a_s_pcur_{pw_nonce}", password=True,
                    placeholder="كلمة المرور الحالية")
        _auth_field("كلمة المرور الجديدة", f"a_s_pnew_{pw_nonce}", password=True,
                    placeholder=AUTH_MIN_PW_TEXT)
        _auth_field("تأكيد كلمة المرور الجديدة", f"a_s_pnew2_{pw_nonce}", password=True,
                    placeholder="أعِد كتابة كلمة المرور الجديدة")
        pw_cols = st.columns(2)
        with pw_cols[0]:
            if st.button("حفظ كلمة المرور", key="a_s_pw_save", type="primary", use_container_width=True):
                _save_new_password()
        with pw_cols[1]:
            if st.button("إلغاء", key="a_s_pw_cancel", use_container_width=True):
                _close_pw_form()
                st.rerun()
    if st.session_state.get("set_pw_ok"):
        st.markdown('<div class="lt-set-ok">✓ تم تغيير كلمة المرور.</div>', unsafe_allow_html=True)

    # --- footer: sign out ------------------------------------------------
    # Sign-out is the only action here. The bottom "إغلاق" button was removed as
    # redundant: the dialog's own ✕ (and Escape, and clicking outside) already
    # closes it, and all of those routes now run _on_settings_dismiss, so the
    # open-flag is cleared whichever way the operator dismisses it.
    st.markdown('<div class="lt-set-divider"></div>', unsafe_allow_html=True)
    foot = st.columns([1, 1])
    with foot[0]:
        if st.button("تسجيل الخروج", key="a_s_signout", use_container_width=True):
            _sign_out()


def _close_pw_form() -> None:
    """Collapse the change-password form and drop whatever was typed into it."""
    st.session_state.set_pw_open = False
    # A new nonce means brand-new (empty) password widgets next time it opens.
    st.session_state.set_pw_nonce = st.session_state.get("set_pw_nonce", 0) + 1
    errors = st.session_state.get("auth_errors", {})
    st.session_state.auth_errors = {
        k: v for k, v in errors.items() if not k.startswith("a_s_p")
    }


def _save_display_name() -> None:
    """Persist an edited display name and refresh the chip."""
    new_name = (st.session_state.get("a_s_name") or "").strip()
    if not new_name:
        st.session_state.auth_errors = {"a_s_name": "لا يمكن ترك الاسم فارغًا."}
        st.rerun()
        return

    account = st.session_state.get("auth_user") or {}
    try:
        updated = database.update_display_name(account.get("id"), new_name)
    except database.DatabaseError as exc:
        st.session_state.auth_errors = {"a_s_name": f"تعذّر الحفظ: {exc}"}
        st.rerun()
        return

    st.session_state.auth_user = updated
    st.session_state.auth_errors = {}
    st.session_state.set_name_ok = True
    st.rerun()


def _save_new_password() -> None:
    """Validate and apply a password change (requires the current password)."""
    nonce = st.session_state.get("set_pw_nonce", 0)
    current = st.session_state.get(f"a_s_pcur_{nonce}") or ""
    new = st.session_state.get(f"a_s_pnew_{nonce}") or ""
    confirm = st.session_state.get(f"a_s_pnew2_{nonce}") or ""

    errors: dict[str, str] = {}
    if not current:
        errors[f"a_s_pcur_{nonce}"] = "أدخل كلمة المرور الحالية."
    if not auth.is_valid_password(new):
        errors[f"a_s_pnew_{nonce}"] = "كلمة المرور الجديدة ٦ أحرف على الأقل."
    if not confirm or confirm != new:
        errors[f"a_s_pnew2_{nonce}"] = "التأكيد غير مطابق."
    if not errors and current == new:
        errors[f"a_s_pnew_{nonce}"] = "اختر كلمة مرور مختلفة عن الحالية."

    if errors:
        st.session_state.auth_errors = errors
        st.rerun()

    account = st.session_state.get("auth_user") or {}
    try:
        changed = database.change_password(account.get("id"), current, new)
    except database.DatabaseError as exc:
        st.session_state.auth_errors = {f"a_s_pnew_{nonce}": f"تعذّر التغيير: {exc}"}
        st.rerun()
        return

    if not changed:
        # Wrong current password is an ordinary user error, not a failure state.
        st.session_state.auth_errors = {f"a_s_pcur_{nonce}": "كلمة المرور الحالية غير صحيحة."}
        st.rerun()
        return

    _close_pw_form()
    st.session_state.set_pw_ok = True
    st.rerun()


# ===========================================================================
# State + entry point
# ===========================================================================
def _ensure_state() -> None:
    """Initialize session defaults once."""
    st.session_state.setdefault("screen", "upload")  # upload | review | done
    st.session_state.setdefault("pending_extract", False)
    st.session_state.setdefault("uploader_nonce", 0)
    st.session_state.setdefault("error", None)
    st.session_state.setdefault("copied_snapshot", {})
    st.session_state.setdefault("null_fields", set())
    # Auth (V2 Step 23). `auth_user` is the whole session: present = signed in,
    # None = the gate takes over. It is deliberately NOT persisted anywhere, so a
    # browser refresh returns to the login screen (no "remember me", by design).
    st.session_state.setdefault("auth_user", None)
    st.session_state.setdefault("auth_errors", {})
    st.session_state.setdefault("auth_login_failed", False)
    st.session_state.setdefault("auth_nonce", 0)
    st.session_state.setdefault("settings_open", False)
    st.session_state.setdefault("set_pw_open", False)
    st.session_state.setdefault("set_pw_nonce", 0)
    st.session_state.setdefault("set_name_ok", False)
    st.session_state.setdefault("set_pw_ok", False)


def _ensure_warm() -> None:
    """Warm the GPU model once per session so the first extraction isn't a cold start.

    (Unchanged from before — presentation-only step.) On the GPU server it is the
    COLD START (loading the 32B model), not generation, that risks the proxy's 120s
    timeout. We pay it ONCE here with a cheap text-only ping, guarded by warm_done.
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

    # Resolve theme + view first (drive the CSS and the routing below).
    theme = _get_theme()
    view = _get_view()
    _inject_css(theme)
    _ensure_state()

    # Stage 6 storage must exist before anything else.
    try:
        database.init_db()
    except database.DatabaseError as exc:
        st.error(f"تعذّر تهيئة قاعدة البيانات: {exc}")

    # AUTH GATE (V2 Step 23) — resolved BEFORE any chrome is drawn. No account →
    # account creation; account but no session → login; signed in → fall through
    # to the app below. While the gate is up the top bar, sub-nav, footer and the
    # GPU warm-up never execute, so nothing dead or dishonest is rendered (and we
    # do not ping the model server for someone who cannot get in).
    if _render_auth_gate():
        return

    # Chrome: bronze top bar + slim two-view nav.
    # V2 Step 11: the log is read ONCE per run and shared by everything that needs
    # it — the nav count badge, the records table/CSV, and the review screen's
    # duplicate check — so a rerun never issues three separate queries and the
    # three can never disagree with each other.
    all_records, records_error = _load_records()

    _render_topbar(theme)
    _render_subnav(view, len(all_records))

    # Account settings live in a modal opened from the user chip (not a nav tab).
    if st.session_state.get("settings_open"):
        _settings_dialog()

    # Warm the GPU model once per session (only matters for the catalog workflow).
    # Runs AFTER the gate so an unauthenticated visitor never triggers it.
    _ensure_warm()

    if view == "records":
        # Records view — self-contained component driven by real rows.
        _render_records(theme, all_records, records_error)
    else:
        # Catalog view — the real upload → extract → review → done workflow.
        if st.session_state.get("warm_error"):
            st.markdown(
                '<div class="lt-alert-err" style="margin-top:24px">⚠️ السيرفر غير متاح — يرجى تشغيل الـ pod أولاً.</div>',
                unsafe_allow_html=True,
            )
        with st.container(key="lt_card"):
            st.markdown('<div class="sadu"></div>', unsafe_allow_html=True)
            active_step = 2 if st.session_state.screen in ("review", "done") else 1
            _render_stepper(active_step)
            # Panels live in a REAL padded container (not a markdown-wrapped div,
            # which does not nest Streamlit widgets) so the upload slots / review
            # form get horizontal breathing room from the card edge (Bug 3). The
            # sadu bands and the stepper stay full-width, outside this container.
            with st.container(key="lt_body"):
                # V2 Step 13: a SINGLE shared st.empty() slot holds whichever catalog
                # screen is active. Because upload/extracting/review all render into
                # this one slot (never as separate lt_body siblings), the extraction
                # run replaces the whole upload subtree atomically before it blocks —
                # so the disabled extract button + helper text can't linger as a
                # "ghost" under the spinner during the multi-minute wait.
                body_slot = st.empty()
                if st.session_state.pending_extract:
                    _run_extraction_flow(body_slot)
                elif st.session_state.screen == "upload":
                    with body_slot.container():
                        _render_upload()
                else:
                    with body_slot.container():
                        _render_review(
                            done=st.session_state.screen == "done",
                            records=all_records,
                            records_error=records_error,
                        )
            st.markdown('<div class="sadu sadu--thin"></div>', unsafe_allow_html=True)

    _render_footer(theme)


# Streamlit runs this module top-to-bottom with __name__ == "__main__".
if __name__ == "__main__":
    main()
