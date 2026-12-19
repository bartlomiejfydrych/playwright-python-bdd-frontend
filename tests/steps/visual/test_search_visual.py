from pathlib import Path

from playwright.sync_api import Page
from pytest_bdd import given, parsers, scenarios, then, when
from pytest_playwright_visual_snapshot.plugin import AssertSnapshot

from src.pages.home_page import HomePage
from src.pages.search_results_page import SearchResultsPage
# NOTE FOR ME: Fixture z test_search.py importujemy, bo w pytest-bdd fixture z innego modułu nie jest widoczny.
# Kroki (Given/When/Then) definiujemy tu od nowa, bo kroki z innego modułu też nie są widoczne.
from tests.steps.functional.test_search import search_results_page  # noqa: F401

scenarios(str(Path(__file__).resolve().parents[2] / "features" / "visual" / "search_visual.feature"))


# ==========================================================================================================
# region GIVEN
# ==========================================================================================================

@given("the user opens the home page", target_fixture="home_page")
def open_home_page(page: Page) -> HomePage:
    home_page = HomePage(page)
    home_page.open()
    home_page.expect_loaded()
    return home_page


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region WHEN
# ==========================================================================================================

@when(parsers.parse('the user searches for "{phrase}"'))
def search_without_category(home_page: HomePage, phrase: str) -> None:
    home_page.search(phrase)


@when(parsers.parse('the user searches for "{phrase}" in category "{category}"'))
def search_with_category(home_page: HomePage, phrase: str, category: str) -> None:
    home_page.search(phrase, category)


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region THEN
# ==========================================================================================================

@then("the search criteria match the visual snapshot")
def search_criteria_snapshot(search_results_page: SearchResultsPage, assert_snapshot: AssertSnapshot) -> None:
    search_results_page.expect_search_criteria_matches_snapshot(assert_snapshot, "search_criteria")


@then("the search results grid matches the visual snapshot")
def search_results_grid_snapshot(search_results_page: SearchResultsPage, assert_snapshot: AssertSnapshot) -> None:
    search_results_page.expect_results_grid_matches_snapshot(assert_snapshot, "search_results")


@then("the no results page matches the visual snapshot")
def no_results_snapshot(search_results_page: SearchResultsPage, assert_snapshot: AssertSnapshot) -> None:
    search_results_page.expect_no_results_matches_snapshot(assert_snapshot, "search_no_results")

# endregion
# ==========================================================================================================
