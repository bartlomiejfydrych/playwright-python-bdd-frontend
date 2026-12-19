import allure
import pytest
from pytest_playwright_visual_snapshot.plugin import AssertSnapshot

from src.pages.contact_us_page import ContactUsPage
# NOTE FOR ME: Fixture `contact_us_page` importujemy z `test_contact_us.py` (wersja plain), bo fixture z innego modułu
# testowego nie jest widoczny bez importu. Ten fixture sam otwiera stronę Contact Us (jako zalogowany klient)
# i sprawdza, że się załadowała, więc kroku "Given" nie trzeba tu powtarzać. `valid_enquiry` celowo NIE jest
# importowany, bo zamiast niego używamy stałych danych (patrz TEST DATA).
from tests.plain_playwright.functional.test_contact_us import contact_us_page  # noqa: F401

# NOTE FOR ME: Odpowiednik `tests/features/visual/contact_us_visual.feature` + `tests/steps/visual/
# test_contact_us_visual.py` bez BDD. Nazwa pliku i nazwy funkcji są takie same jak w BDD, więc wzorce
# (baseline'y) w `tests/snapshots/test_contact_us_visual/` są wspólne.

# ==========================================================================================================
# region TEST DATA
# ==========================================================================================================

# NOTE FOR ME: W zwykłych testach imię jest losowe (Faker), ale wtedy strona sukcesu/formularz wyglądałyby inaczej
# przy każdym uruchomieniu. Tu dane są stałe, więc screeny zawsze się zgadzają.
FIXED_ENQUIRY = {
    "first_name": "VisualTest",
    "email": "contact.us.automation@example.com",
    "enquiry": "This is an automated visual test enquiry. Please disregard this message.",
}


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region TESTS
# ==========================================================================================================

@pytest.mark.visual
def test_the_contact_us_form_looks_as_expected(
        contact_us_page: ContactUsPage, assert_snapshot: AssertSnapshot) -> None:
    with allure.step("Then: the Contact Us form matches the visual snapshot"):
        contact_us_page.expect_form_matches_snapshot(assert_snapshot, "contact_us_form_new")


@pytest.mark.visual
def test_the_validation_errors_look_as_expected(
        contact_us_page: ContactUsPage, assert_snapshot: AssertSnapshot) -> None:
    with allure.step("When: the customer submits the empty enquiry"):
        contact_us_page.click_submit()

    with allure.step("Then: the Contact Us form with the validation errors matches the visual snapshot"):
        contact_us_page.expect_empty_form_errors()
        contact_us_page.expect_form_matches_snapshot(assert_snapshot, "contact_us_form_errors")


@pytest.mark.visual
def test_the_enquiry_success_page_looks_as_expected(
        contact_us_page: ContactUsPage, assert_snapshot: AssertSnapshot) -> None:
    with allure.step("When: the customer fills in the Contact Us form with fixed data and submits the enquiry"):
        contact_us_page.fill_form(**FIXED_ENQUIRY)
        contact_us_page.click_submit()

    with allure.step("Then: the enquiry success page matches the visual snapshot"):
        contact_us_page.expect_success_matches_snapshot(assert_snapshot, "contact_us_success")

# endregion
# ==========================================================================================================
