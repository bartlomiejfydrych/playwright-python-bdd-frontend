import allure
import pytest
from pytest_playwright_visual_snapshot.plugin import AssertSnapshot

from src.pages.login_page import LoginPage

# NOTE FOR ME: Odpowiednik `tests/features/visual/login_visual.feature` + `tests/steps/visual/test_login_visual.py`
# bez BDD.
#
# WSPÓLNE WZORCE (baseline'y): plugin zapisuje je w `tests/snapshots/<nazwa pliku>/<nazwa funkcji testowej>/<nazwa>.png`
# (sama nazwa pliku, bez ścieżki). Ten plik i nazwy funkcji poniżej są IDENTYCZNE jak w wersji BDD (nazwa funkcji
# w BDD powstaje z tytułu scenariusza), więc oba zestawy porównują się z tymi samymi obrazkami i nie trzeba
# generować nowych. Zmiana nazwy pliku albo funkcji = nowy katalog wzorców (pierwszy przebieg je utworzy).
#
# `login_page` to fixture z `tests/plain_playwright/conftest.py` (otwiera stronę logowania i sprawdza, że się załadowała).

# ==========================================================================================================
# region TEST DATA
# ==========================================================================================================

# NOTE FOR ME: Celowo NIE używamy prawdziwego loginu z .env. Błędne dane nie zwiększają licznika nieudanych prób
# logowania na prawdziwym koncie, a komunikat błędu jest zawsze ten sam, więc screeny się zgadzają.
FIXED_WRONG_LOGIN_NAME = "wrong_login_name"
FIXED_WRONG_PASSWORD = "wrong_password"


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region TESTS
# ==========================================================================================================

@pytest.mark.visual
def test_the_login_page_looks_as_expected(login_page: LoginPage, assert_snapshot: AssertSnapshot) -> None:
    with allure.step("Then: the returning customer section matches the visual snapshot"):
        login_page.expect_returning_customer_matches_snapshot(assert_snapshot, "login_returning_customer")
    with allure.step("And: the new customer section matches the visual snapshot"):
        login_page.expect_new_customer_matches_snapshot(assert_snapshot, "login_new_customer")


@pytest.mark.visual
def test_the_login_error_looks_as_expected(login_page: LoginPage, assert_snapshot: AssertSnapshot) -> None:
    with allure.step("When: the user submits the fixed wrong credentials"):
        login_page.login(FIXED_WRONG_LOGIN_NAME, FIXED_WRONG_PASSWORD)

    with allure.step("Then: the login error alert matches the visual snapshot"):
        login_page.expect_error_alert_matches_snapshot(assert_snapshot, "login_error_alert")
    with allure.step("And: the returning customer section with the login error matches the visual snapshot"):
        login_page.expect_returning_customer_matches_snapshot(assert_snapshot, "login_returning_customer_error")

# endregion
# ==========================================================================================================
