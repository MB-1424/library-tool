# Handoff: أداة فهرسة الكتب والرسائل العلمية — التصميم أ (تدفّق موسّط)
# Handoff: Library Cataloging Tool — Direction A (Centered Flow)

## Overview
A **local desktop web tool** for university library staff in Saudi Arabia. Staff
photograph a book or academic thesis (3 photos), an on-device AI extracts the
bibliographic data, staff review/edit 7 fields, then submit the record to **Midad**
(the institutional cataloging system). Interface is **Arabic, RTL** throughout.

The whole tool is **one screen** with a two-step sequential workflow:
**Step 1 — upload & extract** → **Step 2 — review & submit**.

## About the Design Files
The files in this bundle are **design references created in HTML** — a low-fidelity
wireframe prototype showing intended **layout, flow, copy, and states**. They are
**not production code to copy directly**.

Your task is to **recreate this design in the target codebase's environment** (React,
Vue, Svelte, etc.) using its established components, patterns, and styling. If no
codebase exists yet, choose an appropriate stack for a local desktop web tool (e.g.
React + Vite, or Electron/Tauri if it must be packaged as a desktop app) and build it there.

## Fidelity
**Low-fidelity (lofi) wireframe.** Use it as the source of truth for **structure,
flow, field list, copy, and state behavior**. Do NOT treat the sketchy borders,
hand-drawn look, or exact green as final visual design — apply the project's real
design system for color, typography, and spacing. The *measurements below* describe
the wireframe and are good defaults, but visual polish should follow your design system.

---

## The Single Screen — Layout

A centered app window, **max-width ≈ 1180px**, on a calm paper-toned background.
Top to bottom:

1. **App header** (`.app-head`)
   - University **logo slot** (left edge in RTL = visual start), ~42×42 circle.
   - **Title block**: bold tool name "نظام فهرسة المكتبة" + thin subtitle
     "إدخال الكتب والرسائل العلمية بالذكاء الاصطناعي".
   - **User chip** pinned to the far side: "أمل · قسم الفهرسة" + avatar dot.
2. **Step indicator** (`.steps`): two steps connected by a dotted line —
   `١ رفع الصور` and `٢ مراجعة البيانات`. Active step highlighted with accent;
   completed step shows accent outline.
3. **Body** — swaps between 3 states (see below). Centered, generous whitespace.

### State machine
One state at a time: `upload` → `extracting` → `review` → `done`.
- `upload`: show the 3 upload slots + primary "استخراج البيانات" button.
- `extracting`: hide upload, show centered spinner + live status (~90s real runtime).
- `review`: show photo thumbnails + the 7-field form + submit/reset buttons.
- `done`: same as review, plus a green success bar at the top with the Midad record ID.

---

## STEP 1 — Image Upload

**Three upload slots in a horizontal row** (`.slots`), centered, equal width
(flex `1 1 0`, min 210 / max 300px each, portrait aspect ~3:3.4), gap 22px.
Each slot in **empty state** shows:
- A simple photo placeholder icon (rectangle + circle lens + "+" badge).
- Bold label + thin hint:
  1. **صورة الغلاف** — hint "الوجه الأمامي للكتاب" (front cover)
  2. **الصفحة الداخلية الأولى** — hint "صفحة العنوان" (first inner / title page)
  3. **صفحة الملخّص** — hint "ملخّص الرسالة" (abstract page)
- Dashed border, faint diagonal hatch fill.

**Filled (success) state**: solid accent border, light accent fill, a thumbnail
of the photo, and a circular accent **✓ checkmark** badge in the corner. (In the
real app, clicking a slot opens a file/camera picker; filling it shows this success state.)

Below the slots (`.cta-row`, centered):
- Primary button **"استخراج البيانات"** (Extract Data).
- Helper note under it: **"تستغرق المعالجة على الجهاز نحو ٩٠ ثانية"**.

(Wireframe lets all 3 slots be optional; product rule TBD — recommend enabling
Extract only when all 3 are filled, or warn if any is missing.)

---

## Extracting state (~90 seconds)

Centered column (`.extract-wrap`):
- **Large spinner** — 96px circle, accent arc, continuous rotation.
- Title: **"جارٍ استخراج البيانات الببليوغرافية"**.
- **Live status line** that ROTATES through these messages so it feels alive
  (the wireframe cycles ~every 0.85s for demo; pace it to the real ~90s job):
  1. جارٍ قراءة صورة الغلاف…
  2. تحليل الصفحة الداخلية الأولى…
  3. استخراج اسم المؤلف والمشرف…
  4. قراءة صفحة الملخّص…
  5. التحقق من البيانات الببليوغرافية…
  6. اللمسات الأخيرة…
- An indeterminate **progress bar** beneath the status.
- Sub-note: **"تتم المعالجة محليًا على هذا الجهاز للحفاظ على خصوصية البيانات — يُرجى عدم إغلاق النافذة."**

Prefer a **determinate** bar if the backend can report progress; otherwise keep
the indeterminate crawl + rotating messages. Handle an **error/timeout** state
(not in wireframe) — see Edge cases.

---

## STEP 2 — Review Extracted Fields

Two parts, stacked & centered (`.review-layout`, max-width ~860px):

### a) Photo thumbnails (stay visible)
A horizontal **thumbnail strip** of the 3 photos, each captioned
(الغلاف / صفحة العنوان / الملخص), under the heading "الصور المرفقة".
Staff glance at the book while editing. Keep them visible the whole review step.

### b) The 7-field form (`.form-grid`)
**Two-column grid** for short fields; **full-width** for title and abstract.
Each field: numbered label + input + a **subtle copy-to-clipboard icon button
inside the field** (top corner). Fields in order:

| # | Label (Arabic)            | Type          | Width      | Sample value |
|---|---------------------------|---------------|------------|--------------|
| 1 | العنوان الكامل            | textarea (2-row) | full     | أثر استخدام التعلّم الإلكتروني في تنمية مهارات البحث العلمي لدى طلاب الدراسات العليا |
| 2 | اسم الطالب / المؤلف       | text          | half       | نورة بنت عبدالله القحطاني |
| 3 | اسم المشرف                | text          | half       | د. خالد بن سعد العتيبي |
| 4 | السنة (هجري)              | text          | half       | ١٤٤٥هـ |
| 5 | الكلية                    | text          | half       | كلية التربية |
| 6 | القسم                     | text          | half       | قسم المناهج وطرق التدريس |
| 7 | الملخّص                   | textarea (tall, ~150px) | full | (paragraph) |

**Copy buttons are critical**: they are the manual fallback for when the automated
Midad submission fails — staff copy each value and paste it into Midad by hand.
On click: copy the field's current (possibly edited) value to clipboard and show a
brief **"تم النسخ ✓"** confirmation tooltip (~1.3s). Copy the LIVE value, not the
original extracted one.

Fields must feel **fast and easy to edit** — large hit areas, clear focus ring
(accent outline + soft glow), comfortable line-height for Arabic, `resize: vertical`
on textareas.

### c) Actions (`.form-foot`)
- Primary **"إرسال إلى Midad"** (Submit to Midad).
- Secondary/ghost **"تفريغ والبدء من جديد"** (Reset — clears slots & form, returns to upload).

### Success (`done`) state
A green **success bar** appears at the top of the form:
**"تم الإرسال إلى Midad بنجاح وحُفظ السجل."** + the **Midad record ID** shown in a
monospace, LTR chip, e.g. `MIDAD-2026-04417`.

---

## Interactions & Behavior
- **Slot click** → opens file/camera picker (wireframe just toggles a filled state).
- **استخراج البيانات** → enter `extracting`; call on-device AI; on success populate
  the 7 fields and enter `review`.
- **Status messages** rotate during extraction; never let the UI look frozen.
- **Per-field copy** → clipboard + transient "تم النسخ ✓" tooltip.
- **إرسال إلى Midad** → submit record; on success enter `done` and show record ID.
- **تفريغ والبدء من جديد** → clear everything, back to `upload`.
- **RTL**: full right-to-left layout; use logical CSS properties
  (`margin-inline`, `inset-inline`, `padding-inline-end`) so it mirrors correctly.
- Numerals shown in the wireframe use Arabic-Indic digits (١٤٤٥) — confirm preferred
  numeral style with stakeholders; keep year field free-text to allow "هـ".

## State Management
- `screenState`: `'upload' | 'extracting' | 'review' | 'done'`
- `photos`: `{ cover, title, abstract }` — each File/blob + filled flag + thumbnail URL
- `fields`: object of the 7 values (editable; copy reads from here)
- `recordId`: string set on successful Midad submit
- `error`: optional, for extraction/submit failures
- Triggers: extract button → extracting; AI result → review; submit → done; reset → upload.
- Data needs: (1) on-device AI extraction call, (2) Midad submit API returning a record ID.

## Edge cases to design/handle (not in the wireframe — confirm with stakeholders)
- Extraction **error / timeout** → show retry, keep photos.
- Missing/blurry photo → validation before extract.
- **Midad submit failure** → this is exactly why per-field copy exists; surface a
  clear failure message and keep the form + copy buttons available.
- Low-confidence extracted fields → consider flagging for review.

---

## Design Tokens (from the wireframe — replace with your system as needed)
- **Paper bg**: `#f4f3ee` / secondary `#eceae2` · **Card**: `#fbfaf6`
- **Ink (text)**: `#2b2a26` · soft `#6f6d65` · faint `#a6a39a`
- **Lines**: `#cbc8be` / `#ded9cd`
- **Accent (actions + success)** — a single calm green:
  - base `oklch(0.56 0.105 158)` · strong `oklch(0.48 0.11 158)`
  - soft fill `oklch(0.95 0.035 158)` · line `oklch(0.78 0.07 158)`
- **Font**: IBM Plex Sans Arabic (300–700). Field text ~14.5px, labels 13px,
  title 16px, step/notes 12–13px.
- **Radius**: inputs 8px, buttons pill-ish. (Wireframe uses irregular "hand-drawn"
  radii purely for the sketch look — DROP those; use your system's radii.)
- **Spacing**: slot gap 22px, form grid gap 18×20px, panel padding ~30–40px.

## Assets
- **University logo** — placeholder only; drop in the real institutional logo.
- **Icons** (photo placeholder, copy glyph, checkmark, spinner) are drawn with
  plain CSS in the wireframe — replace with your icon library
  (camera, copy, check-circle, spinner).
- No photographic assets shipped; the 3 photos are user-captured at runtime.

## Files in this bundle
- `Design A - Centered Flow.html` — the chosen wireframe (clean, single flow).
  The `.state-pills` row at the top is a **dev-only state previewer** — remove it.
- `wireframes.css` — all wireframe styles (shared; Direction A uses the centered/`.slots`/
  `.review-layout`/`.form-grid` rules).
- `wireframes.js` — builds the slots & 7 fields, runs the state machine, status
  rotation, copy-to-clipboard, submit/reset. Read it for the exact copy & logic.

> Open `Design A - Centered Flow.html` in a browser and click through the state
> pills (upload → extracting → review → done) to see every state.
