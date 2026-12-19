import allure
import pytest
from pytest_playwright_visual_snapshot.plugin import AssertSnapshot

from src.pages.product_page import ProductPage
from src.pages.search_results_page import SearchResultsPage
# NOTE FOR ME: Fixture'y z `test_product_tags.py` (wersja plain) importujemy, bo fixture z innego modułu testowego
# nie jest widoczny bez importu. Importowane działają tak samo jak własne.
from tests.plain_playwright.functional.test_product_tags import (  # noqa: F401
    product_page,
    search_results_page,
)

# NOTE FOR ME: Odpowiednik `tests/features/visual/product_tags_visual.feature` + `tests/steps/visual/
# test_product_tags_visual.py` bez BDD. Nazwa pliku i nazwy funkcji są takie same jak w BDD, więc wzorce
# (baseline'y) w `tests/snapshots/test_product_tags_visual/` są wspólne.

# ==========================================================================================================
# region TEST DATA
# ==========================================================================================================

# NOTE FOR ME: Wchodzimy bezpośrednio na stronę produktu (bez strony głównej): tu testujemy wygląd, nie nawigację.
# Product ID zweryfikowany w ProductPage (Skinsheen Bronzer Stick = 50).
PRODUCT_NAME = "Skinsheen Bronzer Stick"
PRODUCT_ID = 50


# endregion
# ==========================================================================================================

@pytest.fixture
def opened_product_page(product_page: ProductPage) -> None:
    """Given the user is on the page of the product "Skinsheen Bronzer Stick"."""
    product_page.goto_product(PRODUCT_ID)
    product_page.expect_product_name(PRODUCT_NAME)


# ==========================================================================================================
# region TESTS
# ==========================================================================================================

@pytest.mark.visual
@pytest.mark.usefixtures("opened_product_page")
def test_the_tags_tab_looks_as_expected(product_page: ProductPage, assert_snapshot: AssertSnapshot) -> None:
    with allure.step("When: the user opens the tags tab"):
        product_page.open_tags_tab()

    with allure.step("Then: the tags tab matches the visual snapshot"):
        product_page.expect_tags_matches_snapshot(assert_snapshot, "product_tags_tab")


@pytest.mark.visual
@pytest.mark.usefixtures("opened_product_page")
def test_the_search_results_for_a_tag_look_as_expected(
        product_page: ProductPage, search_results_page: SearchResultsPage, assert_snapshot: AssertSnapshot) -> None:
    with allure.step("When: the user opens the tags tab"):
        product_page.open_tags_tab()
    with allure.step("And: clicks the tag \"cheeks\""):
        product_page.click_tag("cheeks")

    with allure.step("Then: the search criteria match the visual snapshot"):
        search_results_page.expect_search_criteria_matches_snapshot(assert_snapshot, "product_tags_search_criteria")
    with allure.step("And: the search results grid matches the visual snapshot"):
        search_results_page.expect_results_grid_matches_snapshot(assert_snapshot, "product_tags_search_results")

# endregion
# ==========================================================================================================
