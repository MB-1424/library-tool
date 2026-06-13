"""
core/midad_automation.py — Stage 5 of the pipeline: data entry into Midad.

Drives the Midad web application with Playwright (sync API) to fill the record
form with the operator-approved data and save it. This stage is reached ONLY
after the human review gate (Stage 4) — there is no auto-submit path.

IMPORTANT — the real Midad field selectors are NOT known yet (no site access /
credentials). Every selector below is a clearly marked placeholder to be filled
in after inspecting the live Midad site with browser DevTools. Until they are
filled in (and MIDAD_USERNAME / MIDAD_PASSWORD are set), submit_to_midad() and
health_check() detect the unconfigured state and return a clear error instead of
running against placeholders. The UI keeps the "Submit to Midad" button DISABLED
until this module is activated.

STATUS: Fully structured with placeholder selectors (build Step 6). Activation
is pending Midad site access. Before activating, also run once:
    playwright install chromium

NOTE: error strings returned to the caller are in Arabic because they surface in
the operator-facing UI; code and comments stay in English per project standards.
"""

from __future__ import annotations

from datetime import datetime

from playwright.sync_api import Page
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import sync_playwright

import config

# Default timeout (ms) for navigation / element actions. This is a Playwright
# tuning detail rather than an environment setting, so it lives here.
_NAV_TIMEOUT_MS = 30_000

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

# Sentinel used to detect selectors that have not been filled in yet.
_PLACEHOLDER = "TODO_INSPECT_MIDAD"

# --- Convenience groupings used by the functions below ---------------------
# Every selector that must be filled in before this module can run.
_ALL_SELECTORS = (
    SELECTOR_TITLE, SELECTOR_AUTHOR, SELECTOR_SUPERVISOR, SELECTOR_YEAR,
    SELECTOR_COLLEGE, SELECTOR_DEPARTMENT, SELECTOR_ABSTRACT,
    SELECTOR_LOGIN_USERNAME, SELECTOR_LOGIN_PASSWORD, SELECTOR_LOGIN_SUBMIT,
    SELECTOR_TEMPLATE_ARABIC, SELECTOR_TEMPLATE_ENGLISH,
    SELECTOR_SAVE_BUTTON, SELECTOR_RECORD_ID,
)
# schema-key -> selector, in the order fields are filled on the form.
_FIELD_SELECTORS = (
    ("title", SELECTOR_TITLE),
    ("author", SELECTOR_AUTHOR),
    ("supervisor", SELECTOR_SUPERVISOR),
    ("year", SELECTOR_YEAR),
    ("college", SELECTOR_COLLEGE),
    ("department", SELECTOR_DEPARTMENT),
    ("abstract", SELECTOR_ABSTRACT),
)
# The selectors health_check verifies are present on the form after login.
_REQUIRED_SELECTORS = (SELECTOR_TITLE, SELECTOR_AUTHOR, SELECTOR_SAVE_BUTTON)


def submit_to_midad(data: dict, language: str) -> dict:
    """Fill the Midad form with approved data, save it, and report the result.

    Args:
        data: The operator-approved bibliographic dict (schema in CLAUDE.md §4).
        language: "arabic" | "english" | "mixed" — selects the template.

    Returns:
        A structured result dict:
            {
                "success": bool,
                "midad_record_id": str | None,
                "error": str | None,
                "screenshot_path": str | None,
            }
        On any failure a screenshot is captured and the error is returned — the
        function never raises into the UI and never silently skips an item.
    """
    result: dict = {
        "success": False,
        "midad_record_id": None,
        "error": None,
        "screenshot_path": None,
    }

    # Guard: refuse to run with placeholder selectors or missing credentials.
    config_error = _configuration_error()
    if config_error:
        result["error"] = config_error
        return result

    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=config.MIDAD_HEADLESS)
            context = browser.new_context()
            page = context.new_page()
            page.set_default_timeout(_NAV_TIMEOUT_MS)
            try:
                # Open Midad, log in, choose the template, fill, and save.
                page.goto(config.MIDAD_URL, timeout=_NAV_TIMEOUT_MS)
                _login(page)
                _select_template(page, language)
                _fill_fields(page, data)
                record_id = _save_and_get_id(page)
                result["success"] = True
                result["midad_record_id"] = record_id
            except Exception as exc:  # noqa: BLE001 — capture context, never crash caller
                # On ANY failure, screenshot the page for diagnosis and report.
                result["screenshot_path"] = _capture_screenshot(page)
                result["error"] = f"فشل إدخال السجل في Midad: {exc}"
            finally:
                context.close()
                browser.close()
    except Exception as exc:  # noqa: BLE001 — browser / Playwright failed to start
        result["error"] = f"تعذّر تشغيل متصفّح Midad: {exc}"

    return result


def health_check(language: str = "arabic") -> bool:
    """Verify the key form selectors still resolve before a batch run.

    Mirrors submit_to_midad's navigation UP TO the point where the new-record
    form is open — login -> select template (the template click opens the blank
    form) — and ONLY THEN checks that the critical selectors resolve.

    This ordering is the whole point of the fix: SELECTOR_TITLE / SELECTOR_AUTHOR
    / SELECTOR_SAVE_BUTTON do not exist on the page until the template form is
    open. A naive version that checked them right after login would ALWAYS report
    "unhealthy" even when Midad is perfectly fine — a false alarm that trains
    operators to ignore the warning, so a real outage later goes unnoticed.

    Strictly READ-ONLY: it logs in and opens a blank new-record form but never
    fills or saves anything, so it cannot create a record.

    Args:
        language: Which template's form to verify — "arabic" (default) or
            "english". Matches submit_to_midad's template choice so the check
            exercises the same path a real submit will take.

    Returns:
        True if the module is configured and the critical fields are present on
        the open form; False otherwise (unconfigured, login failed, the template
        form did not open, or a selector is missing).
    """
    if _configuration_error():
        return False

    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=config.MIDAD_HEADLESS)
            context = browser.new_context()
            page = context.new_page()
            page.set_default_timeout(_NAV_TIMEOUT_MS)
            try:
                # Same navigation as submit_to_midad, up to an OPEN new-record form
                # (login -> select template). Do NOT fill or save — read-only.
                page.goto(config.MIDAD_URL, timeout=_NAV_TIMEOUT_MS)
                _login(page)
                _select_template(page, language)  # opens the blank new-record form
                # The form is open now, so its field selectors should resolve.
                # locator().count() only READS the DOM — it changes nothing.
                for selector in _REQUIRED_SELECTORS:
                    if page.locator(selector).count() == 0:
                        return False
                return True
            finally:
                context.close()
                browser.close()
    except Exception:  # noqa: BLE001 — any failure means "not healthy"
        return False


def _configuration_error() -> str | None:
    """Return an Arabic error if the module is not ready to run, else None."""
    # Selectors must be inspected and filled in before anything can run.
    if any(selector == _PLACEHOLDER for selector in _ALL_SELECTORS):
        return (
            "لم تُضبط محدِّدات Midad بعد. يجب فحص موقع Midad وتعبئة المحدِّدات في "
            "ملف core/midad_automation.py قبل تفعيل الإرسال التلقائي."
        )
    # Credentials come from the environment, never hardcoded.
    if not config.MIDAD_USERNAME or not config.MIDAD_PASSWORD:
        return (
            "بيانات الدخول إلى Midad غير متوفرة. اضبط متغيّري البيئة "
            "MIDAD_USERNAME و MIDAD_PASSWORD."
        )
    return None


def _login(page: Page) -> None:
    """Log into Midad using credentials from config (env-sourced, never hardcoded)."""
    page.fill(SELECTOR_LOGIN_USERNAME, config.MIDAD_USERNAME or "")
    page.fill(SELECTOR_LOGIN_PASSWORD, config.MIDAD_PASSWORD or "")
    page.click(SELECTOR_LOGIN_SUBMIT)
    # Wait for the post-login navigation to settle before continuing.
    page.wait_for_load_state("networkidle", timeout=_NAV_TIMEOUT_MS)


def _select_template(page: Page, language: str) -> None:
    """Choose the Arabic or English record template based on the item language.

    "mixed" records are primarily Arabic at this university, so they use the
    Arabic template.
    """
    if language == "english":
        page.click(SELECTOR_TEMPLATE_ENGLISH)
    else:
        page.click(SELECTOR_TEMPLATE_ARABIC)


def _fill_fields(page: Page, data: dict) -> None:
    """Fill each bibliographic field with fill() (handles Arabic / RTL safely)."""
    for key, selector in _FIELD_SELECTORS:
        value = data.get(key)
        # Skip empty/None fields so we never overwrite a field with a blank.
        if value is None or value == "":
            continue
        # fill() sets the value directly — correct for Arabic/RTL (no keystrokes).
        page.fill(selector, str(value))


def _save_and_get_id(page: Page) -> str | None:
    """Click save and return the Midad record id if the page surfaces one."""
    page.click(SELECTOR_SAVE_BUTTON)
    try:
        page.wait_for_selector(SELECTOR_RECORD_ID, timeout=_NAV_TIMEOUT_MS)
        text = page.text_content(SELECTOR_RECORD_ID)
        return text.strip() if text else None
    except PlaywrightTimeoutError:
        # Saved, but no id element appeared — report success without an id.
        return None


def _capture_screenshot(page: Page) -> str | None:
    """Save a full-page screenshot to the screenshots dir; return its path."""
    try:
        config.SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = config.SCREENSHOTS_DIR / f"midad_error_{stamp}.png"
        page.screenshot(path=str(path), full_page=True)
        return str(path)
    except Exception:  # noqa: BLE001 — screenshot is best-effort, never fatal
        return None
