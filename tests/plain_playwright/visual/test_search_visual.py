import allure
import pytest
from pytest_playwright_visual_snapshot.plugin import AssertSnapshot

from src.pages.home_page import HomePage
from src.pages.search_results_page import SearchResultsPage
# NOTE FOR ME: Fixture'y z `test_search.py` (wersja plain) importujemy, bo fixture z innego modułu testowego
# nie jest widoczny bez importu. `home_page` to odpowiednik `Background: Given the user opens the home page`.
from tests.plain_playwright.functional.test_search import (  # noqa: F401
    home_page,
    search_results_page,
)


# NOTE FOR ME: Odpowiednik `tests/features/visual/search_visual.feature` + `tests/steps/visual/test_search_visual.py`
# bez BDD. Nazwa pliku i nazwy funkcji są takie same jak w BDD, więc wzorce (baseline'y) w
# `tests/snapshots/test_search_visual/` są wspólne.

# ==========================================================================================================
# region TESTS
# ==========================================================================================================

@pytest.mark.visual
def test_the_search_results_for_a_keyword_look_as_expected(
        home_page: HomePage, search_results_page: SearchResultsPage, assert_snapshot: AssertSnapshot) -> None:
    with allure.step("When: the user searches for \"Shampoo\""):
        home_page.search("Shampoo")

    with allure.step("Then: the search criteria match the visual snapshot"):
        search_results_page.expect_search_criteria_matches_snapshot(assert_snapshot, "search_criteria")
    with allure.step("And: the search results grid matches the visual snapshot"):
        search_results_page.expect_results_grid_matches_snapshot(assert_snapshot, "search_results")


@pytest.mark.visual
def test_the_search_criteria_show_the_selected_category(
        home_page: HomePage, search_results_page: SearchResultsPage, assert_snapshot: AssertSnapshot) -> None:
    with allure.step("When: the user searches for \"Curls to straight Shampoo\" in category \"Makeup\""):
        home_page.search("Curls to straight Shampoo", "Makeup")

    with allure.step("Then: the search criteria match the visual snapshot"):
        search_results_page.expect_search_criteria_matches_snapshot(assert_snapshot, "search_criteria")


@pytest.mark.visual
def test_the_page_without_results_looks_as_expected(
        home_page: HomePage, search_results_page: SearchResultsPage, assert_snapshot: AssertSnapshot) -> None:
    with allure.step("When: the user searches for \"NonexistentProduct123456\""):
        home_page.search("NonexistentProduct123456")

    with allure.step("Then: the no results page matches the visual snapshot"):
        search_results_page.expect_no_results_matches_snapshot(assert_snapshot, "search_no_results")

# endregion
# ==========================================================================================================
