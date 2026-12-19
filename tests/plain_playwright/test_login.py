import re
from typing import Callable, Union

import allure
import pytest
from playwright.sync_api import Dialog, Page, expect

from src.configuration.config import get_account_login_name, get_account_password
from src.pages.login_page import LoginPage

# NOTE FOR ME: Odpowiednik `tests/features/login.feature` + `tests/steps/test_login.py` bez BDD.
# Scenario -> funkcja testowa, Scenario Outline + Examples -> `parametrize`, Background -> fixture `login_page` (conftest.py),
# Given/When/Then -> bloki `with allure.step("When: ...")` w ciele testu (widoczne jako kroki w raporcie Allure), tagi -> markery pytest.

# ==========================================================================================================
# region HELPERS & FIXTURES
# ==========================================================================================================

ACCOUNT_PATH = "/index.php?rt=account/account"
LONG_VALUE = "a" * 1000
LOGIN_ERROR_TEXT = "Incorrect login or password provided"

# NOTE FOR ME: Dane z `.env` podajemy do `parametrize` jako FUNKCJĘ (bez nawiasów), a nie jako wartość. Gdybyśmy
# wywołali `get_account_password()` od razu, `.env` byłby czytany już przy zbieraniu testów (collection), i brak pliku
# wywaliłby cały moduł. Funkcja wywoła się dopiero w teście przez `resolve()`. To zastępuje tokeny `__VALID_PASSWORD__`
# z pliku `.feature`.
Value = Union[str, Callable[[], str]]


def resolve(value: Value) -> str:
    return value() if callable(value) else value


def password_with_changed_case() -> str:
    password = get_account_password()
    # Without lowercase letters the "changed" password would be the valid one -> the test would be meaningless
    if password.upper() == password:
        pytest.skip("Configured password has no lowercase letters - case sensitivity cannot be checked")
    return password.upper()


@pytest.fixture
def captured_dialogs(page: Page) -> list[str]:
    """Collects messages of JS dialogs (alert/confirm/prompt) - used by the XSS checks."""
    captured: list[str] = []

    def on_dialog(dialog: Dialog) -> None:
        captured.append(dialog.message)
        dialog.dismiss()

    page.on("dialog", on_dialog)
    return captured


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region POSITIVE
# ==========================================================================================================


@pytest.mark.positive
@pytest.mark.smoke
def test_login_with_valid_credentials(login_page: LoginPage, page: Page) -> None:
    with allure.step("When: the user logs in with valid credentials"):
        login_page.login(get_account_login_name(), get_account_password())

    with allure.step("Then: the customer account page is displayed"):
        expect(page).to_have_url(re.compile(r"rt=account/account(?:&|$)"))
        expect(page.locator("h1.heading1 .maintext")).to_contain_text("My Account")
    with allure.step("And: the logoff link is available (proof that a session was really created)"):
        expect(page.get_by_role("link", name="Logoff").first).to_be_visible()


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region NEGATIVE: wrong credentials
# ==========================================================================================================

# NOTE: lines with the valid login name + a bad password may count towards the login attempt limit
# on a real test account. If the store enforces it, use a separate account.
WRONG_CREDENTIALS = [
    pytest.param("wrong_login_name", get_account_password, id="wrong-login__valid-password"),
    pytest.param(get_account_login_name, "wrong_password", id="valid-login__wrong-password"),
    pytest.param("wrong_login_name", "wrong_password", id="wrong-login__wrong-password"),
    pytest.param("user@invalid.example", "wrong_password", id="email-like-login__wrong-password"),
    pytest.param(get_account_login_name, password_with_changed_case, id="valid-login__password-with-changed-case"),
]


@pytest.mark.negative
@pytest.mark.parametrize(("login_name", "password"), WRONG_CREDENTIALS)
def test_login_is_rejected_for_wrong_credentials(login_page: LoginPage, login_name: Value, password: Value) -> None:
    with allure.step("When: the user logs in with the given credentials"):
        login_page.login(resolve(login_name), resolve(password))

    with allure.step("Then: the login error is displayed and the login page stays open"):
        login_page.expect_error_visible()
        login_page.expect_error_contains(LOGIN_ERROR_TEXT)
        login_page.expect_loaded()


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region NEGATIVE: missing / blank input
# ==========================================================================================================

EMPTY_FIELDS = [
    pytest.param("", get_account_password, id="empty-login__valid-password"),
    pytest.param(get_account_login_name, "", id="valid-login__empty-password"),
    pytest.param("", "", id="empty-login__empty-password"),
]

SPACES_ONLY_FIELDS = [
    pytest.param("   ", get_account_password, id="spaces-login__valid-password"),
    pytest.param(get_account_login_name, "   ", id="valid-login__spaces-password"),
    pytest.param("   ", "   ", id="spaces-login__spaces-password"),
]


@pytest.mark.negative
@pytest.mark.validation
@pytest.mark.parametrize(("login_name", "password"), EMPTY_FIELDS)
def test_login_is_rejected_when_a_required_field_is_empty(login_page: LoginPage, login_name: Value,
                                                          password: Value) -> None:
    with allure.step("When: the user logs in with the given credentials"):
        login_page.login(resolve(login_name), resolve(password))

    with allure.step("Then: the login error is displayed and the login page stays open"):
        login_page.expect_error_visible()
        login_page.expect_loaded()


@pytest.mark.negative
@pytest.mark.validation
@pytest.mark.parametrize(("login_name", "password"), SPACES_ONLY_FIELDS)
def test_login_is_rejected_when_a_field_contains_only_spaces(login_page: LoginPage, login_name: Value,
                                                             password: Value) -> None:
    with allure.step("When: the user logs in with the given credentials"):
        login_page.login(resolve(login_name), resolve(password))

    with allure.step("Then: the login error is displayed and the login page stays open"):
        login_page.expect_error_visible()
        login_page.expect_loaded()


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region NEGATIVE: special characters, unicode, very long values
# ==========================================================================================================

SPECIAL_VALUES = [
    pytest.param("!@#$%^&*()", "wrong_password", id="special-login__wrong-password"),
    pytest.param("wrong_login_name", "!@#$%^&*()", id="wrong-login__special-password"),
    pytest.param("zażółć_gęślą", "jaźń_123", id="unicode-login__unicode-password"),
    pytest.param(LONG_VALUE, "wrong_password", id="long-login__wrong-password"),
    pytest.param("wrong_login_name", LONG_VALUE, id="wrong-login__long-password"),
    pytest.param(LONG_VALUE, LONG_VALUE, id="long-login__long-password"),
]


@pytest.mark.negative
@pytest.mark.validation
@pytest.mark.parametrize(("login_name", "password"), SPECIAL_VALUES)
def test_login_is_rejected_for_special_characters_unicode_and_very_long_values(login_page: LoginPage, login_name: str,
                                                                               password: str) -> None:
    with allure.step("When: the user logs in with the given credentials"):
        login_page.login(login_name, password)

    with allure.step("Then: the login error is displayed and the login page stays open"):
        login_page.expect_error_visible()
        login_page.expect_loaded()


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region NEGATIVE: security
# ==========================================================================================================

INJECTION_PAYLOADS = [
    pytest.param("' OR '1'='1", "' OR '1'='1", id="sql-or-1-1__sql-or-1-1"),
    pytest.param("admin'--", "wrong_password", id="sql-comment-login__wrong-password"),
    pytest.param("<script>alert(1)</script>", "wrong_password", id="xss-script-login__wrong-password"),
    pytest.param("wrong_login_name", "<script>alert(1)</script>", id="wrong-login__xss-script-password"),
    pytest.param("<img src=x onerror=alert(1)>", "wrong_password", id="xss-img-login__wrong-password"),
]


@pytest.mark.negative
@pytest.mark.security
@pytest.mark.parametrize(("login_name", "password"), INJECTION_PAYLOADS)
def test_login_is_not_vulnerable_to_injection_payloads(login_page: LoginPage, captured_dialogs: list[str],
                                                       login_name: str, password: str) -> None:
    # NOTE FOR ME: Listener dialogów (fixture `captured_dialogs`) jest rejestrowany przed testem, a więc przed
    # `login()`, które dopiero wysyła payload. Otwarcie strony logowania żadnego payloadu nie zawiera.
    with allure.step("When: the user logs in with the given credentials"):
        login_page.login(login_name, password)

    with allure.step("Then: the login error is displayed and the login page stays open"):
        login_page.expect_error_visible()
        login_page.expect_loaded()
    with allure.step("And: no JavaScript dialog was triggered"):
        assert captured_dialogs == [], f"Unexpected JS dialog(s): {captured_dialogs}"


@pytest.mark.negative
@pytest.mark.security
def test_credentials_are_not_exposed_in_the_url_after_a_failed_login(login_page: LoginPage, page: Page) -> None:
    with allure.step("When: the user logs in with wrong credentials"):
        login_page.login("secret_login", "secret_password_123")

    with allure.step("Then: the login error is displayed and the credentials are not in the URL"):
        login_page.expect_error_visible()
        assert "secret_login" not in page.url, f"'secret_login' found in URL: {page.url}"
        assert "secret_password_123" not in page.url, f"'secret_password_123' found in URL: {page.url}"


@pytest.mark.negative
@pytest.mark.security
def test_failed_login_does_not_grant_access_to_my_account(login_page: LoginPage) -> None:
    with allure.step("When: the user fails to log in and opens the account page directly"):
        login_page.login("wrong_login_name", "wrong_password")
        login_page.goto(ACCOUNT_PATH)

    with allure.step("Then: the login page is displayed"):
        login_page.expect_loaded()


@pytest.mark.negative
@pytest.mark.security
def test_guest_is_redirected_to_the_login_page_when_opening_my_account(login_page: LoginPage) -> None:
    with allure.step("When: the user opens the account page directly"):
        login_page.goto(ACCOUNT_PATH)

    with allure.step("Then: the login page is displayed"):
        login_page.expect_loaded()


@pytest.mark.negative
@pytest.mark.usability
def test_pressing_enter_in_the_password_field_submits_the_login_form(login_page: LoginPage) -> None:
    with allure.step("When: the user logs in with wrong credentials using the Enter key"):
        login_page.login_with_enter("wrong_login_name", "wrong_password")

    with allure.step("Then: the login error is displayed and the login page stays open"):
        login_page.expect_error_visible()
        login_page.expect_loaded()


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region UI
# ==========================================================================================================


@pytest.mark.ui
def test_login_page_displays_the_expected_form_elements(login_page: LoginPage) -> None:
    with allure.step("Then: the login page is displayed (already checked by the `login_page` fixture)"):
        login_page.expect_loaded()

    with allure.step("And: the returning customer form is visible"):
        expect(login_page.returning_customer_heading).to_contain_text("Returning Customer")
        expect(login_page.login_form).to_be_visible()

    with allure.step("And: the login name and password fields are visible"):
        expect(login_page.login_name_input).to_be_visible()
        expect(login_page.password_input).to_be_visible()
        expect(login_page.login_name_input).to_have_attribute("name", "loginname")
        expect(login_page.password_input).to_have_attribute("name", "password")
        # Password must be masked
        expect(login_page.password_input).to_have_attribute("type", "password")

    with allure.step("And: the login fields are empty"):
        expect(login_page.login_name_input).to_have_value("")
        expect(login_page.password_input).to_have_value("")

    with allure.step("And: the login button is visible"):
        expect(login_page.login_button).to_be_visible()
        expect(login_page.login_button).to_have_attribute("type", "submit")

    with allure.step("And: the login form uses POST and contains a CSRF token"):
        expect(login_page.login_form).to_have_attribute("method", "post")
        expect(login_page.login_csrf_input).to_have_value(re.compile(r".+"))

    with allure.step("And: the password recovery links are visible"):
        expect(login_page.forgot_password_link).to_be_visible()
        expect(login_page.forgot_password_link).to_contain_text("Forgot your password?")
        expect(login_page.forgot_login_link).to_be_visible()
        expect(login_page.forgot_login_link).to_contain_text("Forgot your login?")

    with allure.step("And: the new customer registration form is visible"):
        expect(login_page.new_customer_heading).to_contain_text("I am a new customer.")
        expect(login_page.register_form).to_be_visible()
        expect(login_page.register_account_radio).to_be_visible()
        expect(login_page.continue_button).to_be_visible()

    with allure.step("And: the register account option is selected by default"):
        expect(login_page.register_account_radio).to_be_checked()


@pytest.mark.ui
def test_breadcrumb_shows_the_path_to_the_login_page(login_page: LoginPage) -> None:
    expect(login_page.breadcrumb_links).to_have_text(["Home", "Register Account", "Login"])


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region NAVIGATION
# ==========================================================================================================


@pytest.mark.navigation
def test_user_can_open_password_recovery(login_page: LoginPage, page: Page) -> None:
    with allure.step("When: the user clicks the forgot password link"):
        login_page.click_forgot_password()

    with allure.step("Then: the forgot password page is displayed"):
        expect(page).to_have_url(re.compile(r"rt=account/forgotten/password"))


@pytest.mark.navigation
def test_user_can_open_login_name_recovery(login_page: LoginPage, page: Page) -> None:
    with allure.step("When: the user clicks the forgot login link"):
        login_page.click_forgot_login()

    with allure.step("Then: the forgot login page is displayed"):
        expect(page).to_have_url(re.compile(r"rt=account/forgotten/loginname"))


@pytest.mark.navigation
def test_user_can_start_account_registration(login_page: LoginPage, page: Page) -> None:
    with allure.step("When: the user starts the registration"):
        login_page.start_registration()

    with allure.step("Then: the registration page is displayed"):
        expect(page).to_have_url(re.compile(r"rt=account/create"))


@pytest.mark.navigation
def test_home_breadcrumb_leads_to_the_home_page(login_page: LoginPage, page: Page) -> None:
    with allure.step("When: the user clicks the first breadcrumb link"):
        login_page.breadcrumb_links.first.click()

    with allure.step("Then: Home has no \"rt=\" route in the URL"):
        expect(page).not_to_have_url(re.compile(r"rt="))

# endregion
# ==========================================================================================================
