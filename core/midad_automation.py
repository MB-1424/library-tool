"""
core/midad_automation.py — Stage 5 of the pipeline: data entry into Midad.

Drives the Midad web application with Playwright (sync API) to fill the record
form with the operator-approved data and save it. This stage is reached ONLY
after the human review gate (Stage 4) — there is no auto-submit path.

IMPORTANT — the real Midad field selectors are NOT known yet. Every selector
below is a clearly marked placeholder to be filled in after inspecting the live
Midad site with browser DevTools. See the "HOW TO FIND" note for guidance.

STATUS: Skeleton only — implemented LAST (build Step 6) once selectors exist.
"""

from __future__ import annotations

import config

# ===========================================================================
# MIDAD SELECTORS — FILL THESE IN AFTER INSPECTING THE LIVE SITE
# ===========================================================================
# HOW TO FIND each selector:
#   1. Open Midad in Chrome and log in.
#   2. Open the record-creation form for the right template (Arabic/English).
#   3. Right-click a field → "Inspect".
#   4. Copy a STABLE selector — prefer the element's id  ->  "#elementId"
#      or an ARIA label                                  ->  '[aria-label="..."]'.
#   5. Do NOT use brittle position-based XPath; it breaks on any layout change.
# Replace each "TODO_INSPECT_MIDAD" string with the real selector.
# ===========================================================================

# --- Bibliographic field inputs --------------------------------------------
SELECTOR_TITLE = "TODO_INSPECT_MIDAD"
SELECTOR_AUTHOR = "TODO_INSPECT_MIDAD"
SELECTOR_SUPERVISOR = "TODO_INSPECT_MIDAD"
SELECTOR_YEAR = "TODO_INSPECT_MIDAD"
SELECTOR_COLLEGE = "TODO_INSPECT_MIDAD"
SELECTOR_DEPARTMENT = "TODO_INSPECT_MIDAD"
SELECTOR_ABSTRACT = "TODO_INSPECT_MIDAD"

# --- Login controls --------------------------------------------------------
SELECTOR_LOGIN_USERNAME = "TODO_INSPECT_MIDAD"
SELECTOR_LOGIN_PASSWORD = "TODO_INSPECT_MIDAD"
SELECTOR_LOGIN_SUBMIT = "TODO_INSPECT_MIDAD"

# --- Template selection (decided by the item's language) -------------------
SELECTOR_TEMPLATE_ARABIC = "TODO_INSPECT_MIDAD"
SELECTOR_TEMPLATE_ENGLISH = "TODO_INSPECT_MIDAD"

# --- Save action + resulting record id -------------------------------------
SELECTOR_SAVE_BUTTON = "TODO_INSPECT_MIDAD"
SELECTOR_RECORD_ID = "TODO_INSPECT_MIDAD"


def submit_to_midad(data: dict, language: str) -> dict:
    """Fill the Midad form with approved data, save it, and report the result.

    Args:
        data: The operator-approved bibliographic dict (schema in §4).
        language: "arabic" | "english" | "mixed" — selects the template.

    Returns:
        A structured result dict:
            {
                "success": bool,
                "midad_record_id": str | None,
                "error": str | None,
                "screenshot_path": str | None,
            }
        On any failure a screenshot is captured and the error is returned —
        the function never raises into the UI and never silently skips an item.
    """
    raise NotImplementedError("Implemented in build Step 6.")


def health_check() -> bool:
    """Verify the key selectors still resolve before a batch run.

    Guards against silent breakage when the Midad UI changes.

    Returns:
        True if the critical fields are present, False otherwise.
    """
    raise NotImplementedError("Implemented in build Step 6.")


def _login(page) -> None:
    """Log into Midad using credentials from config (env-sourced, never hardcoded)."""
    raise NotImplementedError("Implemented in build Step 6.")


def _select_template(page, language: str) -> None:
    """Choose the Arabic or English record template based on the item language."""
    raise NotImplementedError("Implemented in build Step 6.")
