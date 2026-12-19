from pathlib import Path

import pytest
from pytest_bdd import given, scenarios, then, when
from pytest_playwright_visual_snapshot.plugin import AssertSnapshot

from src.pages.account.account_success_page import AccountSuccessPage
from src.pages.register_page import RegisterPage
# NOTE FOR ME: Z test_register.py importujemy tylko fixture `register_page`. Kroki (given/when/then) trzeba
# zdefiniować w tym pliku od nowa, bo pytest-bdd rejestruje krok w module, w którym stoi dekorator, a zaimportowana
# funkcja kroku nie jest widoczna jako krok. `valid_user` celowo NIE jest importowany, bo niżej mamy dane stałe
# (patrz TEST DATA).
from tests.steps.functional.test_register import register_page  # noqa: F401

scenarios(str(Path(__file__).resolve().parents[2] / "features" / "visual" / "register_visual.feature"))

# ==========================================================================================================
# region TEST DATA
# ==========================================================================================================

# NOTE FOR ME: W zwykłych testach dane są losowe (Faker), ale wtedy formularz wyglądałby inaczej przy każdym
# uruchomieniu i screeny nigdy by się nie zgadzały. Tu dane są stałe. Formularz nie jest wysyłany, więc e-mail
# i login nie muszą być unikalne. Hasło na screenie jest zamaskowane kropkami przez przeglądarkę.
FIXED_USER = {
    "first_name": "VisualTest",
    "last_name": "Registration",
    "email": "visual.register@example.com",
    "telephone": "+44 20 7946 0000",
    "fax": "+44 20 7946 0001",
    "company": "Visual Test Ltd",
    "address_1": "1 Visual Street",
    "address_2": "Flat 2",
    "city": "London",
    "postcode": "SW1A 1AA",
    "country": "United Kingdom",
    "region": "Greater London",
    "login_name": "visualregister",
    "password": "Visual1234!",
}


@pytest.fixture
def fixed_user() -> dict[str, str]:
    return FIXED_USER


@pytest.fixture
def unique_user() -> dict[str, str]:
    # NOTE FOR ME: Scenariusz ze stroną sukcesu naprawdę zakłada konto (tak samo jak zwykły test rejestracji), więc
    # e-mail i login muszą być unikalne. Strona sukcesu nie pokazuje tych danych, więc screen jest zawsze taki sam.
    return {
        **FIXED_USER,
        "email": RegisterPage.generate_email(),
        "login_name": RegisterPage.generate_login_name(),
    }


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region GIVEN
# ==========================================================================================================

@given("the registration page is open")
def registration_page_open(register_page: RegisterPage) -> None:
    register_page.goto()
    register_page.expect_loaded()


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region WHEN
# ==========================================================================================================

@when("the customer fills in the whole registration form with fixed data")
def fill_whole_form_with_fixed_data(register_page: RegisterPage, fixed_user: dict[str, str]) -> None:
    register_page.fill_personal_details(
        fixed_user["first_name"], fixed_user["last_name"], fixed_user["email"],
        telephone=fixed_user["telephone"], fax=fixed_user["fax"],
    )
    register_page.fill_address(
        fixed_user["address_1"], fixed_user["city"], fixed_user["postcode"],
        fixed_user["country"], fixed_user["region"],
        company=fixed_user["company"], address_2=fixed_user["address_2"],
    )
    register_page.fill_login_details(fixed_user["login_name"], fixed_user["password"])
    register_page.subscribe_newsletter(True)
    register_page.accept_privacy_policy()


@when("the customer fills in the required fields with fixed names and a unique e-mail and login name")
def fill_required_fields_with_unique_user(register_page: RegisterPage, unique_user: dict[str, str]) -> None:
    register_page.fill_personal_details(unique_user["first_name"], unique_user["last_name"], unique_user["email"])
    register_page.fill_address(
        unique_user["address_1"], unique_user["city"], unique_user["postcode"],
        unique_user["country"], unique_user["region"],
    )
    register_page.fill_login_details(unique_user["login_name"], unique_user["password"])


@when("the customer accepts the privacy policy")
def accept_privacy_policy(register_page: RegisterPage) -> None:
    register_page.accept_privacy_policy()


@when("the customer clears the privacy policy consent")
def clear_privacy_policy_consent(register_page: RegisterPage) -> None:
    # NOTE FOR ME: Formularz jest w pełni wypełniony (łącznie ze zgodą), więc zgodę trzeba odznaczyć, żeby dostać
    # sam błąd polityki prywatności bez błędów pól.
    register_page.agree_checkbox.uncheck()


@when("the customer submits the registration form")
def submit_registration_form(register_page: RegisterPage) -> None:
    register_page.click_continue()


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region THEN
# ==========================================================================================================

@then("the registration form matches the visual snapshot")
def registration_form_snapshot(register_page: RegisterPage, assert_snapshot: AssertSnapshot) -> None:
    # NOTE FOR ME: Ten sam krok służy dla pustego i wypełnionego formularza. To nie koliduje, bo plugin zapisuje
    # screeny w katalogu o nazwie testu (scenariusza): tests/snapshots/test_register_visual/<scenariusz>/<nazwa>.png
    register_page.expect_form_matches_snapshot(assert_snapshot, "register_form")


@then("the validation errors alert matches the visual snapshot")
def validation_errors_alert_snapshot(register_page: RegisterPage, assert_snapshot: AssertSnapshot) -> None:
    register_page.expect_required_field_errors()
    register_page.expect_error_alert_matches_snapshot(assert_snapshot, "register_error_alert")


@then("the registration form with the validation errors matches the visual snapshot")
def registration_form_with_errors_snapshot(register_page: RegisterPage, assert_snapshot: AssertSnapshot) -> None:
    register_page.expect_form_matches_snapshot(assert_snapshot, "register_form_errors")


@then("the privacy policy error alert matches the visual snapshot")
def privacy_policy_error_alert_snapshot(register_page: RegisterPage, assert_snapshot: AssertSnapshot) -> None:
    register_page.expect_privacy_policy_error()
    register_page.expect_no_field_errors()
    register_page.expect_error_alert_matches_snapshot(assert_snapshot, "register_privacy_policy_error_alert")


@then("the account created page matches the visual snapshot")
def account_created_page_snapshot(register_page: RegisterPage, assert_snapshot: AssertSnapshot) -> None:
    AccountSuccessPage(register_page.page).expect_page_matches_snapshot(assert_snapshot, "register_account_created")

# endregion
# ==========================================================================================================
