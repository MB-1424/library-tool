"""
AppTest coverage for the Step 23 auth gate (app.py).

Drives the real app headlessly against a TEMPORARY database and asserts the
rendered element tree, so a regression that "looks implemented" but does not
actually render is caught. No model server is needed: the GPU warm-up is skipped
by seeding `warm_done`.

The security-shaped assertions here are the important ones:
  - before a session exists, the top bar / sub-nav / footer are NOT rendered;
  - a wrong login says only that the pair is wrong, never which half;
  - the typed password appears nowhere in the rendered output.
"""

import inspect
import re

import pytest
from streamlit.testing.v1 import AppTest

import config
from core import database

APP = str(__import__("pathlib").Path(__file__).resolve().parent.parent / "app.py")

# Marker strings that only appear once the post-gate chrome renders. They are
# written in their MARKUP form (class="...") so they cannot accidentally match
# the same names appearing as selectors inside the injected stylesheet.
TOPBAR_MARKER = 'class="lt-brand"'
SUBNAV_LABELS = {"فهرسة جديدة", "السجلّات"}
FOOTER_MARKER = 'class="lt-foot-bar"'

# The app injects its whole design system through st.markdown, so the raw
# markdown stream contains the stylesheet as well as the page copy. Anything
# asserting about what the OPERATOR can actually read must strip that first —
# a CSS selector or an English code comment is not user-visible text.
_STYLE_BLOCK = re.compile(r"<style>.*?</style>", re.DOTALL)


@pytest.fixture()
def temp_db(tmp_path, monkeypatch):
    """Point config.DB_PATH at a throwaway database (never the real one)."""
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "gate_test.db")
    database.init_db()
    return config.DB_PATH


def make_app(theme="light"):
    """Build an AppTest with the GPU warm-up skipped and a known theme."""
    at = AppTest.from_file(APP, default_timeout=60)
    at.session_state["warm_done"] = True
    at.session_state["warm_error"] = None
    at.session_state["theme"] = theme
    return at


def all_markdown(at):
    """Every markdown delta, stylesheet included (use for markup-shaped checks)."""
    return "\n".join(m.value for m in at.markdown)


def visible_markdown(at):
    """Only what the operator can actually read — stylesheets stripped out."""
    return _STYLE_BLOCK.sub("", all_markdown(at))


def button_labels(at):
    return [b.label for b in at.button]


# ---------------------------------------------------------------------------
# First run — no account yet
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("theme", ["light", "dark"])
def test_first_run_shows_account_creation(temp_db, theme):
    """With an empty users table the gate shows account creation, not login."""
    at = make_app(theme)
    at.run()
    assert not at.exception
    md = all_markdown(at)
    assert "لنُجهّز حسابك" in md
    assert "أهلًا بعودتك" not in md
    assert "إنشاء الحساب والدخول" in button_labels(at)


def test_gate_hides_all_app_chrome(temp_db):
    """Pre-session, no top bar / sub-nav / footer is rendered at all."""
    at = make_app()
    at.run()
    md = visible_markdown(at)
    assert TOPBAR_MARKER not in md
    assert FOOTER_MARKER not in md
    assert not SUBNAV_LABELS & set(button_labels(at))


def test_no_signup_or_recovery_affordances(temp_db):
    """Single account, no self-service recovery: neither gate offers a way in."""
    at = make_app()
    at.run()
    labels = button_labels(at)
    # No "create account" link on login, no SSO, no forgot-password button.
    assert not any("نسيت" in l for l in labels)
    assert not any("Google" in l or "SSO" in l for l in labels)


def test_create_account_validation_errors(temp_db):
    """Submitting an empty form flags the fields instead of creating anything."""
    at = make_app()
    at.run()
    [b for b in at.button if b.label == "إنشاء الحساب والدخول"][0].click()
    at.run()
    md = all_markdown(at)
    assert "أدخل الاسم الظاهر." in md
    assert "اختر اسم مستخدم." in md
    assert database.account_exists() is False


def test_create_account_signs_straight_in(temp_db):
    """First run creates the account and enters the app with no login step."""
    at = make_app()
    at.run()
    at.session_state["a_c_name"] = "أمل القحطاني"
    at.session_state["a_c_user"] = "amal.q"
    at.session_state["a_c_pass"] = "secret123"
    at.session_state["a_c_pass2"] = "secret123"
    [b for b in at.button if b.label == "إنشاء الحساب والدخول"][0].click()
    at.run()

    assert not at.exception
    assert database.account_exists() is True
    # Signed in: the session carries the account and the app chrome is now drawn.
    assert at.session_state["auth_user"]["username"] == "amal.q"
    assert TOPBAR_MARKER in all_markdown(at)


# ---------------------------------------------------------------------------
# Later runs — account exists
# ---------------------------------------------------------------------------
@pytest.fixture()
def account(temp_db):
    """An existing account, as every run after the first one would find."""
    return database.create_account("amal.q", "secret123", "أمل القحطاني")


@pytest.mark.parametrize("theme", ["light", "dark"])
def test_existing_account_shows_login(account, theme):
    at = make_app(theme)
    at.run()
    assert not at.exception
    md = all_markdown(at)
    assert "أهلًا بعودتك" in md
    assert "لنُجهّز حسابك" not in md
    assert "تسجيل الدخول" in button_labels(at)


def test_wrong_password_shows_one_combined_error(account):
    """A failed login never says WHICH half was wrong, and clears the password."""
    at = make_app()
    at.run()
    at.session_state["a_l_user"] = "amal.q"
    at.session_state["a_l_pass_0"] = "wrongpass"
    [b for b in at.button if b.label == "تسجيل الدخول"][0].click()
    at.run()

    md = visible_markdown(at)
    assert "تعذّر تسجيل الدخول." in md
    assert "اسم المستخدم أو كلمة المرور غير صحيحة" in md
    # Still on the gate, still unauthenticated.
    assert at.session_state["auth_user"] is None
    assert TOPBAR_MARKER not in md
    # The password field was re-keyed (nonce bumped), so the wrong value is gone
    # while the typed username is deliberately preserved.
    assert at.session_state["auth_nonce"] == 1
    assert at.session_state["a_l_pass_1"] == ""
    assert at.session_state["a_l_user"] == "amal.q"


def test_unknown_username_fails_identically(account):
    """An unknown username produces the same message as a wrong password."""
    at = make_app()
    at.run()
    at.session_state["a_l_user"] = "nobody.here"
    at.session_state["a_l_pass_0"] = "secret123"
    [b for b in at.button if b.label == "تسجيل الدخول"][0].click()
    at.run()
    assert "تعذّر تسجيل الدخول." in all_markdown(at)
    assert at.session_state["auth_user"] is None


def test_correct_credentials_enter_the_app(account):
    at = make_app()
    at.run()
    at.session_state["a_l_user"] = "amal.q"
    at.session_state["a_l_pass_0"] = "secret123"
    [b for b in at.button if b.label == "تسجيل الدخول"][0].click()
    at.run()

    assert not at.exception
    assert at.session_state["auth_user"]["username"] == "amal.q"
    md = all_markdown(at)
    assert TOPBAR_MARKER in md
    assert FOOTER_MARKER in md
    assert SUBNAV_LABELS & set(button_labels(at))


def test_password_never_appears_in_rendered_output(account):
    """The typed password shows up nowhere in the rendered page."""
    at = make_app()
    at.run()
    at.session_state["a_l_user"] = "amal.q"
    at.session_state["a_l_pass_0"] = "secret123"
    [b for b in at.button if b.label == "تسجيل الدخول"][0].click()
    at.run()
    rendered = all_markdown(at) + "\n".join(button_labels(at))
    assert "secret123" not in rendered


# ---------------------------------------------------------------------------
# Authenticated app + settings
# ---------------------------------------------------------------------------
def signed_in(account, theme="light"):
    """An AppTest already past the gate."""
    at = make_app(theme)
    at.session_state["auth_user"] = account
    return at


@pytest.mark.parametrize("theme", ["light", "dark"])
def test_topbar_chip_shows_the_real_display_name(account, theme):
    """The Step 6 'مستخدم غير مسجّل' placeholder is replaced by the real name."""
    at = signed_in(account, theme)
    at.run()
    assert not at.exception
    assert "أمل القحطاني" in button_labels(at)
    assert "مستخدم غير مسجّل" not in all_markdown(at)


def test_catalog_workflow_still_renders_after_auth(account):
    """Step 22's workflow is unchanged once past the gate."""
    at = signed_in(account)
    at.run()
    assert not at.exception
    assert "استخراج البيانات" in button_labels(at)


def test_records_view_still_renders_after_auth(account):
    at = signed_in(account)
    at.session_state["view"] = "records"
    at.run()
    assert not at.exception


@pytest.mark.parametrize("theme", ["light", "dark"])
def test_settings_dialog_opens_from_the_chip(account, theme):
    """Clicking the chip opens the settings modal with the account's details."""
    at = signed_in(account, theme)
    at.run()
    [b for b in at.button if b.key == "user_chip_btn"][0].click()
    at.run()

    assert not at.exception
    assert at.session_state["settings_open"] is True
    md = all_markdown(at)
    # Username is display-only, and the padlock copy says "cannot be changed" —
    # it must NOT claim anything about encryption.
    assert "amal.q" in md
    assert "غير قابل للتغيير" in md
    assert "لا تُعرَض كلمة المرور في أي مكان" in md


def test_settings_has_no_password_display(account):
    """Settings offers change-password only — never a stored-value reveal."""
    at = signed_in(account)
    at.session_state["settings_open"] = True
    at.run()
    md = all_markdown(at)
    assert "secret123" not in md
    assert "تغيير كلمة المرور" in button_labels(at) or "تغيير كلمة المرور" in md
    # No "show stored password" affordance of any kind.
    assert not any("إظهار كلمة المرور" in l for l in button_labels(at))


def test_display_name_change_persists(account):
    """Saving a new display name updates the DB and the chip."""
    at = signed_in(account)
    at.session_state["settings_open"] = True
    at.run()
    at.session_state["a_s_name"] = "أمل ع. القحطاني"
    [b for b in at.button if b.key == "a_s_name_save"][0].click()
    at.run()

    assert not at.exception
    assert database.get_account()["display_name"] == "أمل ع. القحطاني"
    assert at.session_state["auth_user"]["display_name"] == "أمل ع. القحطاني"


def test_native_dismiss_clears_the_open_flag(account):
    """Regression: dismissing the dialog natively must clear `settings_open`.

    st.dialog's on_dismiss defaults to "ignore", so an ✕ / Escape / click-outside
    close happens only in the browser. Without a dismiss handler the flag stayed
    True and the NEXT rerun from any unrelated action (the theme toggle) re-opened
    the modal by itself. The dialog is wired to _on_settings_dismiss, so the flag
    and the visible state stay in sync however the user closes it.
    """
    import app  # noqa: PLC0415 - imported lazily so AppTest owns module setup

    # The dialog must actually be wired to the handler; without this the rest of
    # the test would pass while the running app stayed broken.
    source = inspect.getsource(app._settings_dialog)
    assert "on_dismiss=_on_settings_dismiss" in source

    # Drive the handler against a stand-in session_state. monkeypatch restores the
    # real one afterwards — mutating the shared streamlit module without cleanup
    # leaks into every later test in the file.
    class FakeState(dict):
        __getattr__ = dict.get

        def __setattr__(self, key, value):
            self[key] = value

    fake = FakeState(settings_open=True, set_pw_open=True, set_pw_nonce=0, auth_errors={})
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(app.st, "session_state", fake)
        app._on_settings_dismiss()

    assert fake["settings_open"] is False
    # The change-password form is collapsed too, so it can't reappear half-open.
    assert fake["set_pw_open"] is False


def test_theme_toggle_does_not_open_settings(account):
    """The theme toggle and the settings modal are independent actions."""
    at = signed_in(account)
    at.run()
    assert at.session_state["settings_open"] is False
    [b for b in at.button if b.key == "theme_toggle"][0].click()
    at.run()
    assert not at.exception
    assert at.session_state["theme"] == "dark"      # the toggle did its own job
    assert at.session_state["settings_open"] is False  # and nothing else


def test_sign_out_returns_to_the_login_gate(account):
    """Sign-out ends the session (it does not switch users) and re-shows login."""
    at = signed_in(account)
    at.session_state["settings_open"] = True
    at.run()
    [b for b in at.button if b.key == "a_s_signout"][0].click()
    at.run()

    assert not at.exception
    assert at.session_state["auth_user"] is None
    md = visible_markdown(at)
    assert "أهلًا بعودتك" in md          # back at the login gate
    assert TOPBAR_MARKER not in md       # chrome is gone again
    # The account itself still exists — signing out is not deleting it.
    assert database.account_exists() is True


def test_no_security_overclaim_anywhere(account):
    """No screen claims the catalogued data is encrypted or protected.

    Checks the VISIBLE copy only: the source comments deliberately discuss
    encryption in order to forbid claiming it, and a code comment is not
    something the operator can read.
    """
    forbidden = ["مشفّرة", "مشفرة", "محمية", "تشفير", "encrypted"]
    # gate (login)
    at = make_app()
    at.run()
    gate_md = visible_markdown(at)
    # signed-in app + settings
    at2 = signed_in(account)
    at2.session_state["settings_open"] = True
    at2.run()
    app_md = visible_markdown(at2)

    for word in forbidden:
        assert word not in gate_md, f"gate overclaims security: {word}"
        assert word not in app_md, f"app overclaims security: {word}"
