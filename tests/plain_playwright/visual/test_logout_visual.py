import allure
import pytest
from pytest_playwright_visual_snapshot.plugin import AssertSnapshot

from src.pages.account.account_dashboard_page import AccountDashboardPage
from src.pages.home_page import HomePage
from src.pages.logout_page import LogoutPage
# NOTE FOR ME: Fixture'y z `test_logout.py` (wersja plain) importujemy, bo fixture z innego modułu testowego nie jest
# widoczny bez importu. Ważne: `own_session_page` ma własną sesję i po teście odświeża współdzieloną (auth_session).
# Dzięki temu wylogowanie w testach wizualnych nie wylogowuje kolejnych testów. NIE używamy `logged_in_page`.
# `opened_account_dashboard` to odpowiednik kroku "Given the customer is logged in and is on the Account Dashboard".
from tests.plain_playwright.functional.test_logout import (  # noqa: F401
    account_dashboard_page,
    home_page,
    logout_page,
    opened_account_dashboard,
    own_session_page,
)


# NOTE FOR ME: Odpowiednik `tests/features/visual/logout_visual.feature` + `tests/steps/visual/test_logout_visual.py`
# bez BDD. Nazwa pliku i nazwy funkcji są takie same jak w BDD, więc wzorce (baseline'y) w
# `tests/snapshots/test_logout_visual/` są wspólne.

# ==========================================================================================================
# region TESTS
# ==========================================================================================================

@pytest.mark.visual
def test_the_account_logout_page_looks_as_expected(
        opened_account_dashboard: AccountDashboardPage, logout_page: LogoutPage,
        assert_snapshot: AssertSnapshot) -> None:
    with allure.step("When: the customer logs out using the Account Dashboard side menu"):
        opened_account_dashboard.click_logoff()

    with allure.step("Then: the Account Logout heading matches the visual snapshot"):
        logout_page.expect_heading_matches_snapshot(assert_snapshot, "logout_heading")
    with allure.step("And: the Account Logout messages with the Continue button match the visual snapshot"):
        logout_page.expect_content_matches_snapshot(assert_snapshot, "logout_content")


@pytest.mark.visual
def test_the_account_menu_of_a_loggedout_customer_looks_as_expected(
        opened_account_dashboard: AccountDashboardPage,
        logout_page: LogoutPage,
        home_page: HomePage,
        assert_snapshot: AssertSnapshot,
) -> None:
    with allure.step("When: the customer logs out using the Account Dashboard side menu"):
        opened_account_dashboard.click_logoff()
    with allure.step("And: clicks Continue on the Account Logout page"):
        logout_page.expect_loaded()
        logout_page.click_continue()
    with allure.step("And: hovers over the ACCOUNT menu"):
        # NOTE FOR ME: Czekamy na stronę główną w stanie wylogowanym, dopiero potem hover (inaczej menu bywa nieotwarte)
        home_page.expect_loaded()
        home_page.expect_logged_out()
        home_page.hover_account_menu()

    with allure.step("Then: the ACCOUNT menu matches the visual snapshot"):
        home_page.expect_account_menu_matches_snapshot(assert_snapshot, "logout_account_menu_logged_out")

# endregion
# ==========================================================================================================
