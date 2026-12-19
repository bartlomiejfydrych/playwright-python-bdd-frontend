import allure
import pytest
from pytest_playwright_visual_snapshot.plugin import AssertSnapshot

from src.pages.account.account_change_password_page import AccountChangePasswordPage
# NOTE FOR ME: Fixture z `test_change_password.py` (wersja plain) importujemy, bo fixture z innego modułu testowego
# nie jest widoczny bez importu. Importowany fixture działa tak samo jak własny.
from tests.plain_playwright.functional.test_change_password import change_password_page  # noqa: F401


# NOTE FOR ME: Odpowiednik `tests/features/visual/change_password_visual.feature` + `tests/steps/visual/
# test_change_password_visual.py` bez BDD. Nazwa pliku i nazwy funkcji są takie same jak w BDD, więc wzorce
# (baseline'y) w `tests/snapshots/test_change_password_visual/` są wspólne.
# Testy nie zmieniają hasła, więc nie potrzebują sprzątania (restore_original_password).


@pytest.fixture
def opened_change_password(change_password_page: AccountChangePasswordPage) -> None:
    """Given the customer is logged in and opens Change password."""
    change_password_page.open()
    change_password_page.expect_loaded()


# ==========================================================================================================
# region TESTS
# ==========================================================================================================

@pytest.mark.visual
@pytest.mark.usefixtures("opened_change_password")
def test_the_change_password_form_looks_as_expected(
        change_password_page: AccountChangePasswordPage, assert_snapshot: AssertSnapshot) -> None:
    with allure.step("Then: the Change password form matches the visual snapshot"):
        change_password_page.expect_form_matches_snapshot(assert_snapshot, "change_password_form_new")


@pytest.mark.visual
@pytest.mark.usefixtures("opened_change_password")
def test_the_validation_errors_look_as_expected(
        change_password_page: AccountChangePasswordPage, assert_snapshot: AssertSnapshot) -> None:
    with allure.step("When: the customer submits the empty Change password form"):
        # NOTE FOR ME: Puste pola = nie zależymy od hasła z .env ani od liczby kropek w polach, więc wygląd jest stały.
        change_password_page.click_continue()

    with allure.step("Then: the password change error alert matches the visual snapshot"):
        change_password_page.expect_error_alert_matches_snapshot(assert_snapshot, "change_password_error_alert")
    with allure.step("And: the Change password form with the validation errors matches the visual snapshot"):
        change_password_page.expect_form_matches_snapshot(assert_snapshot, "change_password_form_errors")

# endregion
# ==========================================================================================================
