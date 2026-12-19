import allure
import pytest
from pytest_playwright_visual_snapshot.plugin import AssertSnapshot

from src.pages.account.account_edit_account_details_page import AccountEditAccountDetailsPage
# NOTE FOR ME: Fixture `account_edit_page` importujemy z `test_edit_account_details.py` (wersja plain), bo fixture
# z innego modułu testowego nie jest widoczny bez importu. Fixture'y `original_account_details`,
# `new_account_details` i `restore_account_details` celowo NIE są importowane: te testy niczego nie zapisują,
# więc nie potrzebują sprzątania.
from tests.plain_playwright.functional.test_edit_account_details import account_edit_page  # noqa: F401

# NOTE FOR ME: Odpowiednik `tests/features/visual/edit_account_details_visual.feature` + `tests/steps/visual/
# test_edit_account_details_visual.py` bez BDD. Nazwa pliku i nazwy funkcji są takie same jak w BDD, więc wzorce
# (baseline'y) w `tests/snapshots/test_edit_account_details_visual/` są wspólne.

# ==========================================================================================================
# region TEST DATA
# ==========================================================================================================

# NOTE FOR ME: Formularz jest wypełniany stałymi wartościami i NIGDY nie zapisywany (przy błędach walidacji sklep
# nic nie zapisuje). Dzięki temu screeny nie zależą od danych konta z .env i nie trzeba sprzątać.
# Login name (tekst tylko do odczytu z .env) jest zakryty maską w page object (LOGIN_NAME_MASK_SELECTOR).
FIXED_ACCOUNT_DETAILS = {
    "first_name": "VisualTest",
    "last_name": "Customer",
    "email": "visual.test@example.com",
    "telephone": "+1 212 555 0100",
    "fax": "+1 212 555 0101",
}


# endregion
# ==========================================================================================================

@pytest.fixture
def opened_account_edit(account_edit_page: AccountEditAccountDetailsPage) -> None:
    """Given the customer is logged in and opens Edit account details."""
    account_edit_page.open()
    account_edit_page.expect_loaded()


# ==========================================================================================================
# region TESTS
# ==========================================================================================================

@pytest.mark.visual
@pytest.mark.usefixtures("opened_account_edit")
def test_the_edit_account_details_form_looks_as_expected(
        account_edit_page: AccountEditAccountDetailsPage, assert_snapshot: AssertSnapshot) -> None:
    with allure.step("When: the customer fills the account details form with fixed values"):
        account_edit_page.fill_form(**FIXED_ACCOUNT_DETAILS)

    with allure.step("Then: the Edit account details form matches the visual snapshot"):
        account_edit_page.expect_form_matches_snapshot(assert_snapshot, "edit_account_details_form_filled")


@pytest.mark.visual
@pytest.mark.usefixtures("opened_account_edit")
def test_the_validation_errors_look_as_expected(
        account_edit_page: AccountEditAccountDetailsPage, assert_snapshot: AssertSnapshot) -> None:
    with allure.step("When: the customer fills the account details form with fixed values"):
        account_edit_page.fill_form(**FIXED_ACCOUNT_DETAILS)
    with allure.step("And: breaks the first name, last name and e-mail"):
        # NOTE FOR ME: Puste imię i nazwisko oraz e-mail bez "@" = trzy błędy walidacji naraz w jednym screenie.
        account_edit_page.fill_form(first_name="", last_name="", email="invalid.example.com")
    with allure.step("And: submits the account details form"):
        account_edit_page.click_continue()

    with allure.step("Then: the account details error alert matches the visual snapshot"):
        account_edit_page.expect_error_alert_matches_snapshot(assert_snapshot, "edit_account_details_error_alert")
    with allure.step("And: the Edit account details form with the validation errors matches the visual snapshot"):
        account_edit_page.expect_form_matches_snapshot(assert_snapshot, "edit_account_details_form_errors")

# endregion
# ==========================================================================================================
