import allure
import pytest
from playwright.sync_api import Page

from src.pages.home_page import HomePage
from src.pages.product_page import ProductPage
from src.pages.search_results_page import SearchResultsPage


# NOTE FOR ME: Odpowiednik `tests/features/product_tags.feature` + `tests/steps/test_product_tags.py` bez BDD.
# Background -> fixture `home_page`, tabelka (datatable) z produktami -> zwykła lista.
# Ten test nie wymaga logowania, dlatego używa fixture'a `page` z pytest-playwright (a nie `logged_in_page`).

# ==========================================================================================================
# region FIXTURES
# ==========================================================================================================

@pytest.fixture
def home_page(page: Page) -> HomePage:
    """Odpowiednik `Background: Given the user opens the home page`."""
    home_page = HomePage(page)
    home_page.open()
    home_page.expect_loaded()
    return home_page


@pytest.fixture
def product_page(page: Page) -> ProductPage:
    return ProductPage(page)


@pytest.fixture
def search_results_page(page: Page) -> SearchResultsPage:
    return SearchResultsPage(page)


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region POSITIVE
# ==========================================================================================================

@pytest.mark.product_tags
@pytest.mark.positive
@pytest.mark.navigation
def test_clicking_a_product_tag_shows_the_products_assigned_to_that_tag(
        home_page: HomePage,
        product_page: ProductPage,
        search_results_page: SearchResultsPage,
) -> None:
    with allure.step("When: the user opens the featured product and its tags tab"):
        home_page.open_product("featured", "Skinsheen Bronzer Stick")
        product_page.expect_product_name("Skinsheen Bronzer Stick")
        product_page.open_tags_tab()

    with allure.step("And: clicks the tag"):
        product_page.click_tag("cheeks")

    with allure.step("Then: the search criteria contain the tag"):
        search_results_page.expect_keyword("cheeks")
    with allure.step("And: only the products assigned to this tag are displayed in the search results"):
        search_results_page.expect_only_products(["Skinsheen Bronzer Stick", "BeneFit Girl Meets Pearl"])

# endregion
# ==========================================================================================================
