import time
import warnings
from collections.abc import Iterator

import allure
import pytest
from playwright.sync_api import Page

from src.configuration.config import (
    get_account_e_mail,
    get_account_fax,
    get_account_first_name,
    get_account_last_name,
    get_account_login_name,
    get_account_telephone,
)
from src.pages.account.account_dashboard_page import AccountDashboardPage
from src.pages.account.account_edit_account_details_page import AccountEditAccountDetailsPage

# NOTE FOR ME: Odpowiednik `tests/features/edit_account_details.feature` + `tests/steps/test_edit_account_details.py`
# bez BDD. Given -> kroki na początku testu (każdy jest użyty w 1-3 testach, więc bez osobnych fixture'ów),
# Scenario Outline -> `parametrize`, a tokeny `__EMPTY__`, `__LONG_33__` -> zwykłe wartości ("" i "a" * 33).

# ==========================================================================================================
# region TEST DATA
# ==========================================================================================================

LONG_VALUE = "a" * 33

INVALID_FIRST_NAMES = [
    pytest.param("", id="empty"),
    pytest.param(LONG_VALUE, id="longer-than-32-chars"),
]

INVALID_LAST_NAMES = [
    pytest.param("", id="empty"),
    pytest.param(LONG_VALUE, id="longer-than-32-chars"),
]

INVALID_EMAILS = [
    pytest.param("", id="empty"),
    pytest.param("invalid.example.com", id="missing-at-sign"),
    pytest.param("invalid@", id="missing-domain"),
    pytest.param("@example.com", id="missing-username"),
]


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region FIXTURES
# ==========================================================================================================

@pytest.fixture
def account_edit_page(logged_in_page: Page) -> AccountEditAccountDetailsPage:
    return AccountEditAccountDetailsPage(logged_in_page)


@pytest.fixture
def account_dashboard_page(logged_in_page: Page) -> AccountDashboardPage:
    return AccountDashboardPage(logged_in_page)


@pytest.fixture
def original_account_details() -> dict[str, str]:
    """Account data from .env, i.e. the state the account should have before and after every test."""
    return {
        "firstname": get_account_first_name(),
        "lastname": get_account_last_name(),
        "email": get_account_e_mail(),
        "telephone": get_account_telephone(),
        "fax": get_account_fax(),
    }


@pytest.fixture
def new_account_details() -> dict[str, str]:
    """
    New values for the positive test (one source of truth for both filling and verifying the form).

    NOTE FOR ME: E-mail jest unikalny (timestamp), bo sklep sprawdza, czy adres nie należy do innego konta.
    Bez znaku "+" w adresie, bo walidacja sklepu uznaje go za niepoprawny.
    """
    return {
        "firstname": "Milhouse",
        "lastname": "Van Houten",
        "email": f"milhouse.vanhouten{int(time.time())}@example.com",
        "telephone": "+1 212 555 0147",
        "fax": "+1 212 555 0188",
    }


@pytest.fixture
def restore_account_details(
        account_edit_page: AccountEditAccountDetailsPage,
        account_dashboard_page: AccountDashboardPage,
        original_account_details: dict[str, str],
) -> Iterator[None]:
    """
    [CLEANUP] Restores the .env account details after the test.

    NOTE FOR ME: Używana tylko w testach pozytywnych (negatywne nic nie zapisują). Błąd sprzątania nie może
    zamaskować błędu testu, więc zamiast wyjątku jest ostrzeżenie widoczne w podsumowaniu pytesta.
    """
    yield

    try:
        account_edit_page.open()
        account_edit_page.expect_loaded()
        account_edit_page.fill_form(
            first_name=original_account_details["firstname"],
            last_name=original_account_details["lastname"],
            email=original_account_details["email"],
            telephone=original_account_details["telephone"],
            fax=original_account_details["fax"],
        )
        account_edit_page.click_continue()
        account_dashboard_page.expect_loaded()
        account_dashboard_page.expect_account_updated_alert()
    except Exception as exc:  # noqa: BLE001 - teardown must not mask a test failure
        warnings.warn(f"Account-details cleanup was incomplete: {exc}", stacklevel=2)


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region HELPERS
# ==========================================================================================================

def expect_details_rejected(
        account_edit_page: AccountEditAccountDetailsPage,
        original_account_details: dict[str, str],
        field: str,
) -> None:
    """Shared "Then" steps of all the validation tests."""
    with allure.step("Then: the form displays a validation error for the field"):
        account_edit_page.expect_field_validation_error(field)
    with allure.step("And: the form stays open with an error alert"):
        account_edit_page.expect_loaded()
        account_edit_page.expect_error_alert()
    with allure.step("And: the account details were not saved"):
        # NOTE FOR ME: Otwieramy formularz od nowa (z serwera), bo po błędzie strona potrafi pokazać wpisane,
        # niezapisane wartości. Jeśli ten krok pada, sprawdź czy poprzednie sprzątanie nie zostawiło brudnych danych.
        account_edit_page.open()
        account_edit_page.expect_loaded()
        account_edit_page.expect_field_values(original_account_details)


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region POSITIVE
# ==========================================================================================================

# NOTE: `usefixtures` only switches the cleanup on (the fixture returns nothing).
@pytest.mark.account_edit
@pytest.mark.positive
@pytest.mark.usefixtures("restore_account_details")
def test_update_all_editable_account_details_and_restore_the_original_data(
        account_dashboard_page: AccountDashboardPage,
        account_edit_page: AccountEditAccountDetailsPage,
        new_account_details: dict[str, str],
) -> None:
    with allure.step("Given: the customer is logged in and opens Edit account details from the account dashboard"):
        account_dashboard_page.open()
        account_dashboard_page.expect_loaded()
        account_dashboard_page.click_quick_link("Edit account details")
        account_edit_page.expect_loaded()

    with allure.step("When: the customer changes all editable account details to new values and submits the form"):
        account_edit_page.fill_form(
            first_name=new_account_details["firstname"],
            last_name=new_account_details["lastname"],
            email=new_account_details["email"],
            telephone=new_account_details["telephone"],
            fax=new_account_details["fax"],
        )
        account_edit_page.click_continue()

    with allure.step("Then: the account dashboard confirms the account was successfully updated"):
        account_dashboard_page.expect_loaded()
        account_dashboard_page.expect_account_updated_alert()

    with allure.step("When: the customer opens Edit account details again"):
        account_dashboard_page.click_quick_link("Edit account details")
        account_edit_page.expect_loaded()

    with allure.step("Then: the updated account details are displayed"):
        account_edit_page.expect_field_values(new_account_details)
    with allure.step("And: the login name remains unchanged"):
        account_edit_page.expect_login_name(get_account_login_name())


@pytest.mark.account_edit
@pytest.mark.positive
@pytest.mark.usefixtures("restore_account_details")
def test_clear_the_optional_telephone_and_fax_and_restore_the_original_data(
        account_dashboard_page: AccountDashboardPage,
        account_edit_page: AccountEditAccountDetailsPage,
        original_account_details: dict[str, str],
) -> None:
    with allure.step("Given: the customer is logged in and opens Edit account details from the account dashboard"):
        account_dashboard_page.open()
        account_dashboard_page.expect_loaded()
        account_dashboard_page.click_quick_link("Edit account details")
        account_edit_page.expect_loaded()

    with allure.step("When: the customer clears the optional telephone and fax and submits the form"):
        account_edit_page.fill_form(telephone="", fax="")
        account_edit_page.click_continue()

    with allure.step("Then: the account dashboard confirms the account was successfully updated"):
        account_dashboard_page.expect_loaded()
        account_dashboard_page.expect_account_updated_alert()

    with allure.step("When: the customer opens Edit account details again"):
        account_dashboard_page.click_quick_link("Edit account details")
        account_edit_page.expect_loaded()

    with allure.step("Then: the telephone and fax fields are empty"):
        account_edit_page.expect_field_values({"telephone": "", "fax": ""})
    with allure.step("And: the first name, last name and e-mail are unchanged"):
        account_edit_page.expect_field_values({
            field: original_account_details[field] for field in account_edit_page.REQUIRED_FIELDS
        })


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region NEGATIVE
# ==========================================================================================================

@pytest.mark.account_edit
@pytest.mark.negative
@pytest.mark.validation
@pytest.mark.parametrize("value", INVALID_FIRST_NAMES)
def test_reject_an_invalid_first_name(
        account_edit_page: AccountEditAccountDetailsPage,
        original_account_details: dict[str, str],
        value: str,
) -> None:
    with allure.step("Given: the customer is logged in and opens Edit account details"):
        account_edit_page.open()
        account_edit_page.expect_loaded()

    with allure.step("When: the customer sets the first name to an invalid value and submits the form"):
        account_edit_page.set_first_name(value)
        account_edit_page.click_continue()

    with allure.step("Then: the first name is rejected and the account details are unchanged"):
        expect_details_rejected(account_edit_page, original_account_details, "firstname")


@pytest.mark.account_edit
@pytest.mark.negative
@pytest.mark.validation
@pytest.mark.parametrize("value", INVALID_LAST_NAMES)
def test_reject_an_invalid_last_name(
        account_edit_page: AccountEditAccountDetailsPage,
        original_account_details: dict[str, str],
        value: str,
) -> None:
    with allure.step("Given: the customer is logged in and opens Edit account details"):
        account_edit_page.open()
        account_edit_page.expect_loaded()

    with allure.step("When: the customer sets the last name to an invalid value and submits the form"):
        account_edit_page.set_last_name(value)
        account_edit_page.click_continue()

    with allure.step("Then: the last name is rejected and the account details are unchanged"):
        expect_details_rejected(account_edit_page, original_account_details, "lastname")


@pytest.mark.account_edit
@pytest.mark.negative
@pytest.mark.validation
@pytest.mark.parametrize("value", INVALID_EMAILS)
def test_reject_an_invalid_email_address(
        account_edit_page: AccountEditAccountDetailsPage,
        original_account_details: dict[str, str],
        value: str,
) -> None:
    with allure.step("Given: the customer is logged in and opens Edit account details"):
        account_edit_page.open()
        account_edit_page.expect_loaded()

    with allure.step("When: the customer sets the e-mail to an invalid value and submits the form"):
        account_edit_page.set_email(value)
        account_edit_page.click_continue()

    with allure.step("Then: the email is rejected and the account details are unchanged"):
        expect_details_rejected(account_edit_page, original_account_details, "email")

# endregion
# ==========================================================================================================
