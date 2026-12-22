"""
evals/ds_v2/markup.py — the comparison page's Arabic copy and its HTML helpers (CLAUDE_V3 §9 S-12, "The page").

COPY is the page's one copy table (R-09's copy catalog binds the staff-facing app, S-25; this page is the owner's).
Every element is built by `tag` or `void`, which escape every attribute; content is escaped by `esc`, which also writes
each invisible character (a format or control character, a space other than U+0020) as its code point, so two values
that look alike show where they differ (every value escaped: AC-8). `marked` marks, word by word and space by space,
what one value has that another lacks at its place; tashkeel never shows as a difference, since the comparison removed
it (field-contract@v1), while tatweel, spaces and punctuation do.
"""

import difflib
import html
import re
import unicodedata
from typing import Any

COPY = {
    "app": "مراجعة مراجع ds@v2",
    "index": "الفهرس",
    "metadata": "البيانات الوصفية",
    "page_section": "صفحة الملخص",
    "title": "العنوان",
    "author": "المؤلف",
    "supervisors": "المشرفون",
    "year": "السنة",
    "college": "الكلية",
    "department": "القسم",
    "language": "اللغة (قالب مداد)",
    "header": "رأس الصفحة",
    "keywords": "الكلمات المفتاحية",
    "text": "مقطع مختلف من النص",
    "page": "قراءة الصفحة كاملة",
    "title_main": "العنوان الرئيس",
    "title_separator": "الفاصل",
    "title_subtitle": "العنوان الفرعي",
    "title_parallel": "العنوان الموازي",
    "composed": "العنوان كما يركب في حقل مداد",
    "fable": "D-F · Fable",
    "opus": "D-O · Opus",
    "ds-v1": "ds@v1",
    "owner": "اختيار المالك",
    "drafts": "النسختان مختلفتان",
    "reason-ds-v1": "ds@v1 يخالف",
    "forms": "أكثر من صيغة في {source}",
    "forced": "يحسمه المالك دائما (I-05)",
    "open": "للحسم",
    "decided": "محسوم",
    "agreed": "متفق عليه",
    "choose": "اعتمد هذه",
    "typed": "احفظ ما كتبت",
    "typed_label": "أو اكتب القيمة الصحيحة",
    "supervisors_hint": "اسم واحد في كل سطر",
    "null": "غير مطبوع",
    "no_words": "بلا كلمات",
    "by_char": "حرفا بحرف",
    "nothing": "لا شيء",
    "keep_agreed": "أبق المتفق عليه",
    "correct_agreed": "صحح هذه القيمة إن كان فيها خطأ مشترك",
    "current": "القرار الحالي",
    "null_value": "لا قيمة",
    "date_printed": "التاريخ كما طبع",
    "forms_label": "الصيغ المطبوعة",
    "form": "الصيغة {n}",
    "before": "قبله",
    "after": "بعده",
    "whole": "الصفحة كاملة",
    "top": "النصف الأعلى",
    "bottom": "النصف الأسفل",
    "open_full": "افتح الصورة بحجمها الكامل",
    "sample_badge": "من العينة",
    "sample_title": "العينة: ثلاث صفحات تقرأ كاملة مقابل صورها",
    "sample_wait": "احسم الوحدات المفتوحة في هذه الصفحة أولا: {n}",
    "full_text": "النص كما سيحفظ",
    "confirm": "قرأتها كاملة ولا خطأ فيها",
    "save_correction": "احفظ التصحيح",
    "withdraw": "ألغ التصحيح واعتمد النص كما نسخ",
    "confirmed": "قرئت كاملة ولا خطأ",
    "corrected": "صححها المالك",
    "stale_read": "تغيرت الصفحة بعد قراءتها: اقرأها مرة أخرى",
    "file": "ملف القرارات",
    "file_note": "كل نقرة تحفظ فورا في هذا الملف ومنه تقرأ خطوة write. أوقف الخادم متى شئت وتابع لاحقا.",
    "in_file": "أسطر في الملف: {n} · القرارات الحالية: {current}",
    "stale": "قرارات على مقارنة سابقة لا تحتسب: {n}",
    "unreadable": "أسطر لا تقرأ في الملف: {n}",
    "reopened": "أعيد فتحها",
    "reopened_title": "وحدات أعيد فتحها لتحسم من جديد",
    "reopened_note": "احسمها من الصورة وحدها. كل قرار سابق عليها باق في الملف ولا يحتسب ولا يعرض هنا.",
    "progress": "حسم {done} من {total}",
    "item_counts": "للحسم {open} · محسوم {done} · متفق عليه {agreed}",
    "all_done": "حسمت كل وحدات هذا العنصر",
    "next": "التالي",
    "previous": "السابق",
    "status": "حالة الصفحة",
    "transcribed": "منسوخة",
    "partly_illegible": "غير مقروءة جزئيا",
    "no_text": "بلا نص",
    "arabic": "عربي",
    "english": "إنجليزي",
    "refused": "رفض الطلب",
    "choice_drafts": "قيمة النسختين",
    "quick_title": "حين تتفق النسختان ويخالفهما ds@v1 وحده",
    "quick_counts": "تفسرها القواعد {a} (مفتوحة {a_open}) · يحسمها المالك {b} (مفتوحة {b_open})",
    "bulk_button": "اعتمد الفروق التي تفسرها القواعد",
    "bulk_title": "اعتماد الفروق التي تفسرها القواعد",
    "bulk_intro": "اتفقت النسختان على كل وحدة هنا، وخالفهما ds@v1 بفرق تفسره قاعدة من field-contract@v1 وحدها. "
    "تعتمد قيمة النسختين في كل وحدة وتحفظ قرارا عاديا موسوما بقاعدته، ويبقى تغييره ممكنا من بطاقة الوحدة.",
    "bulk_count": "عدد الوحدات التي ستعتمد: {n}",
    "bulk_confirm": "أكد اعتماد الوحدات ({n})",
    "bulk_none": "لا وحدة مفتوحة تفسرها القواعد",
    "bulk_mark": "اعتماد جماعي: {rule}",
    "rule": "القاعدة",
    "rule-year-marker": "علامة التقويم كما طبعت",
    "rule-title-separator": "فاصل العنوان كما طبع",
    "rule-parallel-title": "العنوان الموازي خارج العنوان",
    "review_title": "فروق يحسمها المالك",
    "review_intro": "اتفقت النسختان وخالفهما ds@v1 في حرف أو كلمة أو رقم أو اسم، أو في قيمة ينقصها أحدهما. "
    "العينة لا تقرأ إلا صفحات الملخص، فخلاف ds@v1 هنا هو ما ينبه إلى خطأ تشترك فيه النسختان: قابل كل صف بصورته.",
    "review_link": "جدول ما يحسمه المالك (مفتوح {n})",
    "review_open": "مفتوح {open} من {total}",
    "unit": "الوحدة",
    "field": "الحقل",
    "drafts_value": "قيمة النسختين",
    "photo": "الصورة",
    "decision": "القرار",
    "accept_drafts": "اعتمد قيمة النسختين",
    "choose_v1": "اعتمد ds@v1",
    "v1_no_parts": "لا يختار: ds@v1 لا يحفظ أجزاء العنوان",
    "type_on_card": "اكتب العنوان بأجزائه في بطاقته",
    "card": "البطاقة",
}
_TOKENS = re.compile(r"\s+|\S+")
_INVISIBLE = frozenset({"Cf", "Cc", "Zl", "Zp"})


def tag(element: str, content: str = "", /, **attrs: str) -> str:
    """An element whose attributes are escaped here (`class_` is class, `data_x` is data-x) and whose content is
    already HTML."""
    return f"<{element}{_attributes(attrs)}>{content}</{element}>"


def void(element: str, /, **attrs: str) -> str:
    """An element without content (input, img, link, meta), its attributes escaped."""
    return f"<{element}{_attributes(attrs)}>"


def esc(text: str) -> str:
    """Escaped for HTML; each invisible character shown as its code point."""
    shown = []
    for char in text:
        category = unicodedata.category(char)
        hidden = category in _INVISIBLE or (category == "Zs" and char != " ")
        if hidden and char != "\n":
            shown.append(tag("span", f"U+{ord(char):04X}", class_="code"))
        else:
            shown.append(html.escape(char))
    return "".join(shown)


def marked(text: str | None, other: str | None) -> str:
    """`text`, every word or space that `other` lacks at its place marked; a null shown as such."""
    if text is None:
        return null()
    mine, theirs = _TOKENS.findall(text), _TOKENS.findall(other or "")
    out = []
    for kind, i1, i2, _, _ in difflib.SequenceMatcher(None, mine, theirs, autojunk=False).get_opcodes():
        for token in mine[i1:i2]:
            if kind == "equal":
                out.append(" " if token.isspace() else esc(token))
            else:
                out.append(tag("mark", " ", class_="sp") if token.isspace() else tag("mark", esc(token)))
    return "".join(out)


def null() -> str:
    return tag("span", COPY["null_value"], class_="null")


def plain(value: Any) -> str:
    """A value on one line, for a summary or a decision: a title by its parts, a list by its entries."""
    if value is None:
        return null()
    if isinstance(value, dict):
        parts = ("title_main", "title_separator", "title_subtitle", "title_parallel")
        return " | ".join(esc(str(value[part])) for part in parts if value.get(part))
    if isinstance(value, list):
        return " | ".join(esc(str(entry)) for entry in value) or null()
    return esc(COPY[value]) if value in ("arabic", "english") else esc(str(value))


def chip(text: str, css: str) -> str:
    return tag("span", text, class_=f"chip {css}")


def anchor(unit_id: str) -> str:
    """A unit's element id, which the page returns to after a decision."""
    return "u-" + re.sub(r"[^A-Za-z0-9]+", "-", unit_id)


def _attributes(attrs: dict[str, str]) -> str:
    names = (key.removesuffix("_").replace("_", "-") for key in attrs)
    pairs = zip(names, attrs.values(), strict=True)
    return "".join(f' {name}="{html.escape(value, quote=True)}"' for name, value in pairs)
