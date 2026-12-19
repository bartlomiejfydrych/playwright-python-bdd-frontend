import secrets
import warnings
from collections.abc import Callable
from collections.abc import Iterator
from typing import Union

import allure
import pytest
from playwright.sync_api import Playwright, Page

from src.api.auth import login_via_api
from src.configuration.config import get_account_password
from src.pages.account.account_change_password_page import AccountChangePasswordPage
from src.pages.account.account_dashboard_page import AccountDashboardPage

# NOTE FOR ME: Odpowiednik `tests/features/change_password.feature` + `tests/steps/test_change_password.py` bez BDD.
# Given -> kroki na początku testu (każdy Given jest użyty tylko raz, więc nie ma sensu robić z nich fixture'ów),
# Scenario Outline -> `parametrize`, a tokeny `__CURRENT__`, `__WRONG__`, `__EMPTY__` -> zwykłe wartości.

# ==========================================================================================================
# region TEST DATA
# ==========================================================================================================

LONG_PASSWORD = "P" * 21
WRONG_PASSWORD = "DefinitelyWrong123!"

# NOTE FOR ME: Hasło z `.env` (__CURRENT__) podajemy jako FUNKCJĘ (bez nawiasów), żeby `.env` nie był czytany
# już przy zbieraniu testów. Funkcja wywoła się dopiero w teście przez `resolve()` (tak samo jak w test_login.py).
Value = Union[str, Callable[[], str]]

# (current, new, confirm, field, message), the same rows as in the Examples table of the feature file
INVALID_PASSWORD_CHANGES = [
    pytest.param(
        WRONG_PASSWORD, "ValidPass123", "ValidPass123",
        "current_password", "Your current password is incorrect! Please try again.",
        id="incorrect current password"),
    pytest.param(
        "", "ValidPass123", "ValidPass123",
        "current_password", "Your current password is incorrect! Please try again.",
        id="empty current password"),
    pytest.param(
        get_account_password, "abc", "abc",
        "password", "Password must be between 4 and 20 characters!",
        id="new password too short"),
    pytest.param(
        get_account_password, LONG_PASSWORD, LONG_PASSWORD,
        "password", "Password must be between 4 and 20 characters!",
        id="new password too long"),
    pytest.param(
        get_account_password, "", "",
        "password", "Password must be between 4 and 20 characters!",
        id="empty new password"),
    pytest.param(
        get_account_password, "ValidPass123", "DifferentPass123",
        "confirm", "Password confirmation does not match password!",
        id="confirmation does not match"),
]


def resolve(value: Value) -> str:
    return value() if callable(value) else value


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region FIXTURES
# ==========================================================================================================

@pytest.fixture
def account_dashboard_page(logged_in_page: Page) -> AccountDashboardPage:
    return AccountDashboardPage(logged_in_page)


@pytest.fixture
def change_password_page(logged_in_page: Page) -> AccountChangePasswordPage:
    return AccountChangePasswordPage(logged_in_page)


@pytest.fixture
def original_password() -> str:
    """The password from .env, i.e. the state the account should have before and after every test."""
    return get_account_password()


@pytest.fixture
def generated_password() -> str:
    """
    New password for the positive test (the site accepts 4-20 characters).
    Generated once per test, so the test and the cleanup fixture use the same value.
    """
    return "Qa@" + secrets.token_hex(5)


@pytest.fixture
def restore_original_password(
        playwright: Playwright,
        base_url: str,
        new_context,
        original_password: str,
        generated_password: str,
) -> Iterator[None]:
    """
    [CLEANUP] Safety net: guarantees that the account ends with the .env password, even when the test
    failed between "change" and "restore" (otherwise every later test would fail on API login).

    NOTE FOR ME: Sprawdzamy stan przez API, a nie przez UI - to działa niezależnie od tego, w którym kroku
    padł test. Błąd sprzątania nie może zamaskować błędu testu, więc zamiast wyjątku jest ostrzeżenie.
    """
    yield

    try:
        login_via_api(playwright, base_url)  # original password works -> nothing to restore
        return
    except RuntimeError:
        pass

    try:
        state = login_via_api(playwright, base_url, password=generated_password)
        page = new_context(storage_state=state).new_page()
        change_password_page = AccountChangePasswordPage(page)
        change_password_page.open()
        change_password_page.expect_loaded()
        change_password_page.change_password(generated_password, original_password)
        AccountDashboardPage(page).expect_password_updated_alert()
    except Exception as exc:  # noqa: BLE001 - teardown must not mask a test failure
        warnings.warn(
            f"Password cleanup FAILED: {exc}. The account may still have the generated password "
            f"'{generated_password}' - restore it manually to the .env value.",
            stacklevel=2,
        )


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region POSITIVE
# ==========================================================================================================

# NOTE: `usefixtures` only switches the cleanup on (the fixture returns nothing).
@pytest.mark.account_password
@pytest.mark.positive
@pytest.mark.security
@pytest.mark.usefixtures("restore_original_password")
def test_change_password_and_restore_the_original_password(
        playwright: Playwright,
        base_url: str,
        account_dashboard_page: AccountDashboardPage,
        change_password_page: AccountChangePasswordPage,
        original_password: str,
        generated_password: str,
) -> None:
    with allure.step("Given: the customer is logged in and opens Change password from the account dashboard"):
        account_dashboard_page.open()
        account_dashboard_page.expect_loaded()
        account_dashboard_page.click_quick_link("Change password")
        change_password_page.expect_loaded()

    with allure.step("When: the customer changes the password to a generated new password"):
        change_password_page.change_password(original_password, generated_password)

    with allure.step("Then: the account dashboard confirms the password was successfully updated"):
        account_dashboard_page.expect_loaded()
        account_dashboard_page.expect_password_updated_alert()
    with allure.step("And: the customer can log in with the new password"):
        # NOTE FOR ME: Nowy kontekst API (bez cookies przeglądarki) - raise RuntimeError, jeśli logowanie się nie uda.
        login_via_api(playwright, base_url, password=generated_password)

        # [CLEANUP]
    with allure.step("When: the customer opens Change password again"):
        account_dashboard_page.expect_loaded()
        account_dashboard_page.click_quick_link("Change password")
        change_password_page.expect_loaded()
    with allure.step("And: restores the original password from the environment"):
        change_password_page.change_password(generated_password, original_password)

    with allure.step("Then: the account dashboard confirms the password was successfully updated"):
        account_dashboard_page.expect_loaded()
        account_dashboard_page.expect_password_updated_alert()
    with allure.step("And: the customer can log in with the original password"):
        login_via_api(playwright, base_url)


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region NEGATIVE
# ==========================================================================================================

@pytest.mark.account_password
@pytest.mark.negative
@pytest.mark.validation
@pytest.mark.parametrize(("current", "new", "confirm", "field", "message"), INVALID_PASSWORD_CHANGES)
def test_password_change_is_rejected_for_invalid_input(
        playwright: Playwright,
        base_url: str,
        change_password_page: AccountChangePasswordPage,
        current: Value,
        new: Value,
        confirm: Value,
        field: str,
        message: str,
) -> None:
    with allure.step("Given: the customer is logged in and opens Change password"):
        change_password_page.open()
        change_password_page.expect_loaded()

    with allure.step("When: the customer submits the password change with invalid input"):
        change_password_page.change_password(resolve(current), resolve(new), resolve(confirm))

    with allure.step("Then: the password change form stays open with an error alert"):
        change_password_page.expect_loaded()
        change_password_page.expect_error_alert()
    with allure.step("And: the form displays the expected error for the field"):
        change_password_page.expect_field_error(field, message)
    with allure.step("And: the customer can still log in with the original password"):
        login_via_api(playwright, base_url)

# endregion
# ==========================================================================================================
