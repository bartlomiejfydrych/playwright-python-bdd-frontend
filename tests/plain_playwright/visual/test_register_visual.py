import allure
import pytest
from pytest_playwright_visual_snapshot.plugin import AssertSnapshot

from src.pages.account.account_success_page import AccountSuccessPage
from src.pages.register_page import RegisterPage
# NOTE FOR ME: Z `test_register.py` (wersja plain) importujemy fixture `register_page` (otwiera stronę rejestracji)
# i helper `fill_required_fields`. `valid_user` celowo NIE jest importowany, bo niżej mamy dane stałe (patrz TEST DATA).
from tests.plain_playwright.functional.test_register import (  # noqa: F401
    fill_required_fields,
    register_page,
)

# NOTE FOR ME: Odpowiednik `tests/features/visual/register_visual.feature` + `tests/steps/visual/test_register_visual.py`
# bez BDD. Nazwa pliku i nazwy funkcji są takie same jak w BDD, więc wzorce (baseline'y) w
# `tests/snapshots/test_register_visual/` są wspólne.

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


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region FIXTURES
# ==========================================================================================================

@pytest.fixture
def fixed_user() -> dict[str, str]:
    return FIXED_USER


@pytest.fixture
def unique_user() -> dict[str, str]:
    # NOTE FOR ME: Test ze stroną sukcesu naprawdę zakłada konto (tak samo jak zwykły test rejestracji), więc
    # e-mail i login muszą być unikalne. Strona sukcesu nie pokazuje tych danych, więc screen jest zawsze taki sam.
    return {
        **FIXED_USER,
        "email": RegisterPage.generate_email(),
        "login_name": RegisterPage.generate_login_name(),
    }


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region HELPERS
# ==========================================================================================================

def fill_whole_form(register_page: RegisterPage, user: dict[str, str]) -> None:
    """Fills in every field (also the optional ones), subscribes to the newsletter and accepts the privacy policy."""
    register_page.fill_personal_details(
        user["first_name"], user["last_name"], user["email"],
        telephone=user["telephone"], fax=user["fax"],
    )
    register_page.fill_address(
        user["address_1"], user["city"], user["postcode"],
        user["country"], user["region"],
        company=user["company"], address_2=user["address_2"],
    )
    register_page.fill_login_details(user["login_name"], user["password"])
    register_page.subscribe_newsletter(True)
    register_page.accept_privacy_policy()


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region TESTS
# ==========================================================================================================

@pytest.mark.visual
def test_the_registration_form_looks_as_expected(register_page: RegisterPage, assert_snapshot: AssertSnapshot) -> None:
    with allure.step("Then: the registration form matches the visual snapshot"):
        register_page.expect_form_matches_snapshot(assert_snapshot, "register_form")


@pytest.mark.visual
def test_the_filled_registration_form_looks_as_expected(
        register_page: RegisterPage, fixed_user: dict[str, str], assert_snapshot: AssertSnapshot) -> None:
    with allure.step("When: the customer fills in the whole registration form with fixed data"):
        fill_whole_form(register_page, fixed_user)

    with allure.step("Then: the registration form matches the visual snapshot"):
        # NOTE FOR ME: Ta sama nazwa screena co w teście pustego formularza nie koliduje, bo plugin zapisuje screeny
        # w katalogu o nazwie testu: tests/snapshots/test_register_visual/<nazwa testu>/<nazwa>.png
        register_page.expect_form_matches_snapshot(assert_snapshot, "register_form")


@pytest.mark.visual
def test_the_validation_errors_look_as_expected(register_page: RegisterPage, assert_snapshot: AssertSnapshot) -> None:
    with allure.step("When: the customer accepts the privacy policy"):
        register_page.accept_privacy_policy()
    with allure.step("And: submits the registration form"):
        register_page.click_continue()

    with allure.step("Then: the validation errors alert matches the visual snapshot"):
        register_page.expect_required_field_errors()
        register_page.expect_error_alert_matches_snapshot(assert_snapshot, "register_error_alert")
    with allure.step("And: the registration form with the validation errors matches the visual snapshot"):
        register_page.expect_form_matches_snapshot(assert_snapshot, "register_form_errors")


@pytest.mark.visual
def test_the_privacy_policy_error_looks_as_expected(
        register_page: RegisterPage, fixed_user: dict[str, str], assert_snapshot: AssertSnapshot) -> None:
    with allure.step("When: the customer fills in the whole registration form with fixed data"):
        fill_whole_form(register_page, fixed_user)
    with allure.step("And: clears the privacy policy consent"):
        # NOTE FOR ME: Formularz jest w pełni wypełniony (łącznie ze zgodą), więc zgodę trzeba odznaczyć, żeby dostać
        # sam błąd polityki prywatności bez błędów pól.
        register_page.agree_checkbox.uncheck()
    with allure.step("And: submits the registration form"):
        register_page.click_continue()

    with allure.step("Then: the privacy policy error alert matches the visual snapshot"):
        register_page.expect_privacy_policy_error()
        register_page.expect_no_field_errors()
        register_page.expect_error_alert_matches_snapshot(assert_snapshot, "register_privacy_policy_error_alert")


@pytest.mark.visual
def test_the_account_created_page_looks_as_expected(
        register_page: RegisterPage, unique_user: dict[str, str], assert_snapshot: AssertSnapshot) -> None:
    with allure.step("When: the customer fills in the required fields with fixed names and a unique e-mail and login"):
        fill_required_fields(register_page, unique_user)
    with allure.step("And: accepts the privacy policy"):
        register_page.accept_privacy_policy()
    with allure.step("And: submits the registration form"):
        register_page.click_continue()

    with allure.step("Then: the account created page matches the visual snapshot"):
        AccountSuccessPage(register_page.page).expect_page_matches_snapshot(assert_snapshot, "register_account_created")

# endregion
# ==========================================================================================================
