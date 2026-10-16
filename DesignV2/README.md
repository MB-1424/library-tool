# Handoff: أداة فهرسة المكتبة (Library Cataloging Tool) — "هنا عسير"

## Overview
A two-screen, RTL Arabic web tool for cataloging library books and theses. Screen 1 (**«فهرسة جديدة»**): a staff member photographs a reference (cover, title page, abstract page), the tool extracts bibliographic data on-device, the user reviews/edits the fields, then submits to the "Midad" system. Screen 2 (**«السجلّات»**): a records/history page to track every operation, retry failures, inspect content, and export CSV. A slim secondary navigation bar under the top bar switches between them. Saudi heritage visual identity ("Huna Aseer"): warm paper surfaces, bronze/gold brand chrome, deep-green/gold/red Najdi *sadu* weave accents. Ships with a **light and a dark theme**.

## About the Design Files
The files in this bundle are **design references created in HTML/CSS/vanilla-JS** — a prototype showing the intended look and behavior, **not** production code to ship as-is. The task is to **recreate this design in the target codebase's existing environment** (React, Vue, etc.) using its established components, tokens, and patterns. If no front-end environment exists yet, pick the most appropriate framework and implement there. Reproduce the visuals pixel-faithfully; re-architect the markup/JS to fit the host app.

## Fidelity
**High-fidelity (hifi).** Final colors, typography, spacing, states, and interactions are all specified below and in the CSS. Recreate pixel-faithfully.

## Tech notes
- **Direction:** `dir="rtl"`, `lang="ar"`. All spacing uses logical properties (`padding-inline-*`, `margin-inline-*`, `border-inline-*`, `inset-inline-*`). Keep logical props so an LTR locale would mirror correctly.
- **Fonts (Google Fonts):** `IBM Plex Sans Arabic` (300–700) — UI; `IBM Plex Mono` (400–600) — record IDs, version, field numbers; `Aref Ruqaa Ink` (700) — the Arabic wordmark "مكتبة الجامعة" only.
- **No build step / no framework** in the prototype. Logic is two IIFEs in `brand-refined.js`: one for the catalog workflow, one for navigation + the records page. The catalog card's state is driven by a single attribute `data-state` on `.card`.
- **Theme** is driven by `data-theme="dark"` on `<html>`, persisted in `localStorage["libtool-theme"]`; **view** is driven by `data-view="catalog"|"records"` on `<html>`, persisted in `localStorage["libtool-view"]`. Both are applied pre-paint by a tiny inline script in `<head>` to avoid flash.

## Screen: single-card workflow
One centered card (`max-width: 1080px`) on a full-page warm background, with a fixed top bar (brand chrome) and a footer. The card swaps between four **states** via `data-state`; a two-tab stepper sits at the top of the card.

### State machine (`data-state` on `.card`)
| State | Stepper | What shows |
|---|---|---|
| `upload` | step 1 active | drop-hint + 3 upload slots + "استخراج البيانات" CTA |
| `extracting` | step 1 active | spinner ring + rotating status text + indeterminate progress bar |
| `error` | step 1 active | red alert icon + message + "إعادة المحاولة" / "إدخال البيانات يدويًا" |
| `review` | step 1 done, step 2 active | thumbnail strip + editable form + submit/reset |
| `done` | step 1 done, step 2 active | green success banner (record ID) + same form |

Transitions (`brand-refined.js`): `upload → extracting` on extract click; after ~3.4s → `review` **if all 3 slots filled**, else → `error` (demonstrates the error path). `error`: retry → `upload`, manual → `review`. submit → `done`. reset → `upload`.

### Top bar (`.topbar`) — height 74px
- Bronze gradient `linear-gradient(180deg, rgb(201,153,82), rgb(178,128,58))`; bottom border `rgba(80,52,14,.35)`; inset top highlight + soft drop shadow. White text.
- **Brand:** 46×46 white rounded chip (radius 13px) holding a CSS-drawn book glyph (gold spine gradient); wordmark stacks Arabic (`Aref Ruqaa Ink`, 28px) over English "UNIVERSITY LIBRARY" (9.5px, letter-spacing 3.5px, ltr).
- **Tool name:** "نظام فهرسة الكتب والرسائل العلمية", 14.5px, with an inline-start divider. Hidden < 720px.
- **Theme toggle** (`.tb-icon.theme-toggle`): 38px round, 1px white-alpha border, hover fills `rgba(255,255,255,.16)`. Shows moon in light mode, sun in dark mode (icons swapped via CSS on `[data-theme="dark"]`). `aria-label` updates on toggle.
- **User:** name "أمل القحطاني" / "قسم الفهرسة" + 37px round avatar initial. Meta hidden < 720px.

### Stepper (`.steps` / `.step-tab`)
Two equal columns. Active tab: card-colored bg, gold-dark text, 3px gold underline, gold number chip. Done tab: green-soft bg, green text/number. Inactive: muted. Tabs are clickable to jump states.

### Sadu band (`.sadu`)
Pure-CSS Najdi triangle weave (conic + repeating-linear gradients) in green/gold/red. 13px default; `.sadu--thin` 8px. Used at the card's bottom edge and the footer's top edge. **Recreate with CSS gradients, not an image/SVG.**

### Step 1 — upload
- **Drop hint** (`.drop-hint`): download-arrow icon + "اسحب الصور وأفلِتها هنا، أو انقر لاختيارها — صيغ JPG وPNG حتى ١٠ ميغابايت." 12.5px, muted, gold icon.
- **3 slots** (`.slots`, `grid-template-columns: repeat(3,1fr)`, gap 20px; 1 column < 720px). Each slot: 1.5px dashed border, radius 16px, min-height 234px, centered camera icon in a 62px gold-tint rounded square + label + hint. Hover: gold border, white bg, lift `translateY(-2px)`, shadow. **Filled** (`.filled`): solid green border, green-soft bg, shows a striped placeholder "page" thumbnail (90×116) + a green check badge top-inline-end. (Prototype toggles `.filled` on click; real app fills on file drop/select.)
- **CTA** (`.btn--primary.btn--lg`): pill, gold gradient, white text; below it a note "تتم المعالجة محليًا… نحو ٩٠ ثانية".

### Extracting
Centered: 100px spinning ring (`@keyframes spin`, gold arc on track), title "جارٍ استخراج البيانات الببليوغرافية", rotating status line (6 strings, swapped every 900ms), 360px indeterminate progress bar (`@keyframes crawl`), privacy sub-note.

### Error
Centered: 86px round red-soft circle with a warning-triangle icon, title "تعذّر استخراج البيانات", message about image clarity, two buttons (retry primary / manual ghost).

### Review / Done
- **Done banner** (`.done-bar`, only in `done`): green gradient, check icon, "تم الإرسال إلى Midad بنجاح…", mono record ID chip (e.g. `MIDAD-2026-04417`) pinned to inline-end.
- **Section head** "مراجعة البيانات المستخرجة" (center, red in light theme) flanked by small gold ◆ glyphs; sub-line about copy buttons.
- **Thumbnail strip** (`.thumb-strip`): 3 labeled 80×102 striped thumbnails (الغلاف / صفحة العنوان / صفحة الملخّص).
- **Form** (`.form-grid`, 2 cols; 1 col < 720px). 7 fields built in JS from a `FIELDS` array: title (textarea, full), author, supervisor, year (hijri), college, dept, abstract (tall textarea, full). Each field: numbered label chip (mono), input/textarea, and a **copy button** inset top-inline-end that copies the value and flashes a "تم النسخ ✓" toast (for manual paste into Midad). Inputs: field bg, 1.5px border, radius 11px; hover gold border; focus green border + green focus ring + white bg.
- **Footer actions** (`.form-foot`): primary "إرسال إلى Midad" + ghost "تفريغ والبدء من جديد".

### Footer (`.sitefoot`)
Thin sadu band on top, then `.foot-main` (flex, wrap):
- **Brand block:** owner logo slot (54×54) + "أداة فهرسة المكتبة" / "تصميم وتطوير — [editable owner name]".
- **Partnership:** label "بالشراكة مع" + university logo slot (124×54).
- **Links** (pushed to inline-end via `margin-inline-start:auto`): دليل الاستخدام / الدعم الفني / سياسة الخصوصية.
- **Contact:** label + `mailto:` link "MyEmail@gmail.com" with envelope icon (ltr).
- **Bottom bar** (`.foot-bar`, centered): "© ٢٠٢٦ جميع الحقوق محفوظة — [owner name]" · "الإصدار ١٫٢٫٠" (version in mono).

**Logo slots** use the `<image-slot>` web component (`image-slot.js`) — drag/drop placeholders that persist a dropped image. In a real app, replace with your own logo `<img>`s or an upload field; the **copyright belongs to the tool owner (the user), with the university shown as a partner**. The owner name is `contenteditable` in the prototype — make it a real config value in production.

## Navigation (structural)
The app has two screens joined by a **slim secondary nav bar** (`.subnav`) directly under the bronze top bar — NOT inside it (would fight the bronze identity) and NOT a sidebar (overkill for two items). It sits on the warm `--page-2` surface and uses the established gold active-underline treatment (same language as the stepper).
- Two tabs (`.navtab`): **«فهرسة جديدة»** (doc-plus icon) and **«السجلّات»** (list icon) with a mono count badge (`.nav-count`) of total records.
- Active tab: `--gold-dark` text + 3px gold underline; count badge fills gold when active.
- Views: each screen is a `<section class="view">`; visibility via `html[data-view="catalog"] .view--catalog` / `html[data-view="records"] .view--records`. JS `setView(v)` sets the attribute, syncs tabs, persists to localStorage, scrolls to top.

## Screen 2 — Records / history (`.card--records`)
Same card shell (sadu top edge, `sec-head` heading "سجلّ العناصر المُفهرَسة"). Purpose: see today's work, find a record, retry a failure, export. Built/rendered in JS from a `DATA` array (newest first) + a `CONTENT` map (full field text per record id).

**Data columns (the real DB fields — do not invent others):** `created_at` (timestamp → readable Arabic date/time, shown as relative "اليوم/أمس" + time, else date), `title` (Arabic, long), `author`, `midad_record_id` (mono, LTR; **nullable** → "—"), `status` (`extracted` | `submitted` | `failed`), `error` (nullable; failed only).

- **Summary strip** (`.rec-summary` / `.stat`): pill counts — اليوم / بانتظار الإرسال (gold) / فشل (red) / مُرسَل (green), computed from `DATA`.
- **Toolbar** (`.rec-toolbar`): search input (`.rec-search`, styled exactly like review-form inputs — field bg, 1.5px border, r-field, gold hover, green focus ring) matching title OR author; quick-filter chips (`.chip`: all / today / extracted / submitted / failed) — active chip uses its soft tone (subtle, not loud); **«تصدير CSV»** ghost button (`[data-export]`) that builds a real UTF-8 CSV (BOM + CRLF, quoted cells) and downloads it.
- **Table** (`.rec-table`, RTL, `min-width:680px` inside an `overflow-x:auto` wrap): columns التاريخ / العنوان (widest; `.ttl` ellipsis + native `title` tooltip for full text) / المؤلف / رقم مداد / الحالة. Rows have a calm `--page-2` hover (failed rows hover `--red-soft`); whole row is clickable (cursor pointer).
- **Status badges** (`.badge--extracted|submitted|failed`): pill + leading dot, soft-tone bg + colored text + border. `extracted`=gold ("مُستخرَج"), `submitted`=green ("مُرسَل"), `failed`=red ("فشل").
- **Retry** (`.retry-btn`): shown in the last cell **for failed rows only**; ghost pill with refresh icon; hover turns red. In the prototype it flips the record to `extracted` and clears the error (real app re-runs extraction). Failed rows also show the `error` as a small red sub-line under the title.
- **Empty state** (`.rec-empty`): calm centered inbox icon + message. Two variants driven by JS — truly empty (`لا توجد عناصر مُفهرَسة بعد` + a "فهرسة جديدة" button) vs. filtered-empty (`لا توجد عناصر مطابقة`, button hidden via `.is-empty-filter`). Toggled with `.is-empty` on the records card.

### Record detail modal (`.rec-modal`) — opens on row click
Centered dialog (sadu top edge, `--card`, max-width 560, max-height 88vh, `rmPop`/`rmFade` entrance), dim overlay (click or Esc closes; body scroll locked). Populated by `openDetail(id)`:
- **Header:** status badge + "تفاصيل العملية" title + round close button.
- **Body (metadata rows, `.rm-row`):** العنوان, التاريخ, رقم مداد (mono or muted "لم يُرسل بعد"), and سبب الفشل (failed only, red).
- **Full content toggle** (`.rm-more`, chevron rotates): reveals `.rm-content` — the **7 bibliographic fields** (العنوان الكامل, المؤلف, المشرف, السنة, الكلية, القسم, الملخّص) each with a value and a `.rm-copy` copy button (copies from `contentMap`, flashes green). This is the "open the operation's content" affordance. NOTE: `.rec-modal__body` must be `flex:1 1 auto; min-height:0; overflow-y:auto` so long content scrolls inside the dialog.
- **Footer actions** (status-dependent): failed → «إعادة المحاولة»; extracted → «إرسال إلى Midad» (assigns a new mono id); submitted → «نسخ رقم مداد»; always → «إغلاق». Actions mutate `DATA`, re-render the table, and refresh the open modal.

## Duplicate caution banner (`.dup-banner`) — on the review screen
A calm **amber/gold** (NOT red — caution, not failure) inline banner placed **right after the `sec-head`/`sec-sub` and before the thumbnail rail** — the natural notices zone: noticed early, not alarming. Warning-triangle icon (gold), bold title "عنصر مشابه موجود مسبقًا في السجل" + sub-line, and a «عرض في السجل» link that switches to the records view and searches for the match. Gold-tint bg, gold `border-inline-start` accent (4px). Shown only in `data-state="review"` (hidden in `done`); in production, toggle its visibility when a `title`+`author` match is detected in code — **detection is code-side, this is only the component + placement.**

## Design Tokens

### Light theme (`:root`)
| Token | Value | Use |
|---|---|---|
| `--gold` | `rgb(193,136,53)` | primary accent, button gradient end |
| `--gold-light` / `--gold-dark` / `--gold-deep` | `rgb(208,158,86)` / `rgb(166,113,38)` / `rgb(120,80,24)` | gradients, active text |
| `--gold-tint` | `#f4ead6` | icon backgrounds |
| `--gold-line` | `rgba(166,113,38,.32)` | hover borders |
| `--green` | `rgb(34,67,41)` | deep headings/labels |
| `--green-bright` | `rgb(27,131,84)` | success, focus, filled state |
| `--green-soft` / `--green-line` | `#ecf4ee` / `rgba(27,131,84,.36)` | success surfaces/borders |
| `--red` / `--red-soft` | `rgb(148,38,40)` / `#f7ece9` | section titles, error |
| `--page` / `--page-2` | `#f7f3e8` / `#fdfbf3` | canvas / slot surfaces |
| `--card` / `--field` | `#fffefb` / `#fffdf8` | card / inputs |
| `--ink` / `--ink-700` / `--ink-600` / `--ink-400` | `rgb(38,40,44)` / `rgb(64,66,70)` / `rgb(96,94,86)` / `rgb(150,144,130)` | text scale |
| `--line` / `--line-soft` | `#e4ddca` / `#ece6d6` | borders |
| `--r-card` / `--r-field` / `--r-pill` | `18px` / `11px` / `999px` | radii |
| `--sh-card` | `0 1px 2px rgba(60,44,16,.05), 0 18px 48px -22px rgba(70,52,20,.30)` | card elevation |
| `--sh-btn` | `0 8px 20px -10px rgba(166,113,38,.7), inset 0 1px 0 rgba(255,255,255,.25)` | primary button |
| `--sh-field-focus` | `0 0 0 3px rgba(27,131,84,.13)` | input focus ring |

### Dark theme (`html[data-theme="dark"]` overrides)
Modern warm-charcoal ladder (NOT muddy brown) with brighter accents. Headings go **white**; rose/red is reserved for the error state only.
| Token | Value |
|---|---|
| `--page` / `--page-2` / `--card` / `--field` | `#1e1b18` / `#262320` / `#2f2b26` / `#3a352e` |
| `--line` / `--line-soft` | `#4a443b` / `#3d382f` |
| `--ink` / `--ink-700` / `--ink-600` / `--ink-400` | `rgb(244,239,229)` / `rgb(224,217,204)` / `rgb(206,199,186)` / `rgb(170,162,148)` |
| `--gold-dark` (text/labels) | `rgb(233,191,126)` (brightened so gold text stays legible) |
| `--gold-tint` / `--gold-line` | `rgba(216,168,98,.16)` / `rgba(233,191,126,.32)` |
| `--green-bright` | `rgb(83,206,145)` |
| `--green-soft` / `--green-line` | `rgba(83,206,145,.14)` / `rgba(83,206,145,.42)` |
| `--red-soft` | `rgba(232,152,146,.16)` |
| `--sh-card` | `0 1px 2px rgba(0,0,0,.35), 0 24px 64px -26px rgba(0,0,0,.66)` |
| `--sh-field-focus` | `0 0 0 3px rgba(83,206,145,.22)` |

Dark-only element overrides (see end of `brand-refined.css`):
- **Section headings → near-white** `rgb(245,240,230)` (no rose tint).
- **Error title / icon → rose** `rgb(233,153,147)` (semantic error color, kept).
- Topbar gradient `rgb(92,71,40) → rgb(62,47,26)`; stepper bg `#211e1b`; step number chip `#3a352e`; progress/spinner track `#3a352e`; input placeholder `#6f675a`; success banner & filled-thumb gradients re-tinted; copy toast `#14301f` / `#d7ffe8`.

### Records / detail / nav tokens (reuse existing tokens)
No new color system — these components reuse the tokens above:
- **Sub-nav:** `.subnav` on `--page-2`; active `.navtab` = `--gold-dark` + gold underline; `.nav-count` = gold-tint / gold-when-active.
- **Badges & chips:** `extracted`=gold-tint/`--gold-dark`/`--gold-line`; `submitted`=green-soft/`--green-bright`/`--green-line`; `failed`=red-soft/`--red`/`rgba(148,38,40,.28)`.
- **Table:** header `--page-2`, row hover `--page-2` (failed hover `--red-soft`), borders `--line`/`--line-soft`; `.mid`=mono `--green-bright` LTR.
- **Modal:** dialog `--card` + `--r-card`, overlay `rgba(30,20,6,.5)` (dark `rgba(0,0,0,.62)`), footer `--page-2`.
- **Dup banner:** gold-tint bg, `--gold-line` border, 4px `--gold` `border-inline-start`; title `--gold-deep` (dark: `--gold-dark`).
Dark overrides for all of the above live at the end of `brand-refined.css` (nav/stat/table/badge-failed/chip-red/retry/dup/modal), keyed on `html[data-theme="dark"]`; red usages shift to the rose `rgb(233,153,147)`.

## Interactions & Behavior
- **Theme toggle:** flips `data-theme`, persists to `localStorage`, updates `aria-label`; pre-paint inline script prevents flash.
- **Slots:** prototype toggles `.filled` on click; production = file drop / file picker, then show thumbnail + check.
- **Extract:** → `extracting`; after ~3.4s branch to `review` (all 3 filled) or `error`.
- **Status rotation:** 6 strings every 900ms during extracting; cleared on leave.
- **Copy buttons:** `navigator.clipboard.writeText(value)`, `.copied` class for ~1.3s shows toast.
- **Stepper tabs:** clickable to navigate (step 1 → upload, step 2 → review).
- **Nav / views:** `setView('catalog'|'records')` toggles `html[data-view]`, syncs tabs, persists to `localStorage["libtool-view"]`.
- **Records:** live `search` (title/author) + single-select `filter` chip re-render the table; empty result → empty state.
- **Row click** → `openDetail(id)` modal; **retry** (row or modal) mutates status → `extracted`; **CSV export** builds a BOM’d UTF-8 file and downloads via Blob; **field copy** in the modal copies from `contentMap`.
- **Modal close:** overlay click, close buttons, or Esc; body scroll is locked while open.
- `window.scrollTo(0,0)` smooth on state change.
- **Reduced motion / print:** spinner & progress animations are decorative; ensure content (not pre-animation hidden state) shows under `prefers-reduced-motion`.

## State Management
- `theme`: `'light' | 'dark'` (persisted, `libtool-theme`).
- `view`: `'catalog' | 'records'` (persisted, `libtool-view`).
- `workflowState`: `'upload' | 'extracting' | 'error' | 'review' | 'done'`.
- `slots[3]`: each `{ filled, file, thumbnailUrl }`.
- `fields`: the 7 bibliographic values (title, author, supervisor, year, college, dept, abstract) — editable.
- `records[]`: `{ created_at, title, author, midad_record_id, status, error }` (+ full field content per record for the detail modal).
- `filter` / `query`: records list view state. `duplicate`: boolean driving the review banner (detected code-side on title+author).
- `recordId`: returned on submit.
- `ownerName`: footer/copyright owner (config).
- Async: image upload, OCR/extraction (prototype fakes with a timeout), submit to Midad, records fetch, CSV export.

## Assets
- **No raster images.** All ornament (sadu, book glyph, thumbnails, icons) is CSS/inline-SVG. Recreate the sadu band and book glyph with CSS gradients.
- **Logos** are user-supplied via `<image-slot>` placeholders (owner logo + university logo) — wire to real assets/upload in production.
- Inline SVG icons: camera, check-circle, copy, send, refresh, language, warning-triangle, envelope, sun, moon, download-arrow, doc-plus, list, search, chevron, close, inbox.
- Google Fonts: IBM Plex Sans Arabic, IBM Plex Mono, Aref Ruqaa Ink.

## Files
- `Library Tool - Refined.html` — markup: top bar, secondary nav, catalog view (`.card`) + records view (`.card--records`), footer, detail modal, head theme/view script.
- `brand-refined.css` — all tokens, components (catalog + records + modal + dup banner), light theme, and the dark-theme block (bottom).
- `brand-refined.js` — IIFE 1: slot/form builders, catalog state machine, theme toggle, copy buttons, status rotation. IIFE 2: view switching, records `DATA`/`CONTENT`, table render + filter/search, CSV export, retry, detail modal.
- `image-slot.js` — the drag-drop logo placeholder web component (replace in production).
