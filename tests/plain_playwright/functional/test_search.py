import allure
import pytest
from playwright.sync_api import Page

from src.pages.home_page import HomePage
from src.pages.product_page import ProductPage
from src.pages.search_results_page import SearchResultsPage

# NOTE FOR ME: Odpowiednik `tests/features/search.feature` + `tests/steps/test_search.py` bez BDD.
# Background -> fixture `home_page`, Scenario Outline -> `parametrize`. Trzy scenariusze "szukam i trafiam na stronę
# produktu" różnią się tylko frazą i kategorią, więc są jednym testem z `parametrize`.
# Testy nie wymagają logowania (zwykły `page` z pytest-playwright).

PRODUCT_NAME = "Curls to straight Shampoo"

# ==========================================================================================================
# region TEST DATA
# ==========================================================================================================

# (phrase, category): category None = "no category selected"
SEARCHES_WITH_A_SINGLE_HIT = [
    pytest.param("Curls to straight Shampoo", None, id="full-name-without-category"),
    pytest.param("Curls to straight Shampoo", "Hair Care", id="full-name-within-its-category"),
    pytest.param("Curls to straight", None, id="partial-name"),
]

OTHER_CATEGORIES = [
    pytest.param("Makeup", id="makeup"),
    pytest.param("Skincare", id="skincare"),
    pytest.param("Men", id="men"),
    pytest.param("Books", id="books"),
]


# endregion
# ==========================================================================================================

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

@pytest.mark.positive
@pytest.mark.parametrize(("phrase", "category"), SEARCHES_WITH_A_SINGLE_HIT)
def test_search_with_a_single_hit_opens_the_product_page(
        home_page: HomePage, product_page: ProductPage, phrase: str, category: str | None) -> None:
    with allure.step("When: the customer searches for the phrase"):
        home_page.search(phrase, category)

    with allure.step("Then: the user is taken to the page of the product"):
        # NOTE: The store skips the results list and opens the product directly when the search has exactly one hit
        product_page.expect_product_name(PRODUCT_NAME)


@pytest.mark.positive
@pytest.mark.smoke
def test_find_a_product_using_the_enter_key(home_page: HomePage, product_page: ProductPage) -> None:
    with allure.step("When: the customer searches using the Enter key"):
        home_page.search_with_enter(PRODUCT_NAME)

    with allure.step("Then: the user is taken to the page of the product"):
        product_page.expect_product_name(PRODUCT_NAME)


@pytest.mark.positive
def test_find_products_by_a_common_keyword(home_page: HomePage, search_results_page: SearchResultsPage) -> None:
    with allure.step("When: the customer searches for Shampoo"):
        home_page.search("Shampoo")

    with allure.step("Then: at least 2 products are displayed, including the expected one"):
        search_results_page.expect_at_least_products(2)
        search_results_page.expect_product_displayed(PRODUCT_NAME)


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region NEGATIVE
# ==========================================================================================================

@pytest.mark.negative
@pytest.mark.parametrize("category", OTHER_CATEGORIES)
def test_do_not_find_a_product_outside_the_selected_category(
        home_page: HomePage, search_results_page: SearchResultsPage, category: str) -> None:
    with allure.step("When: the customer searches in the selected category"):
        home_page.search(PRODUCT_NAME, category)

    with allure.step("Then: the product is not displayed"):
        search_results_page.expect_product_not_displayed(PRODUCT_NAME)


@pytest.mark.negative
def test_no_products_are_found_for_a_nonexistent_product_name(
        home_page: HomePage, search_results_page: SearchResultsPage) -> None:
    with allure.step("When: the customer searches for a nonexistent product"):
        home_page.search("NonexistentProduct123456")

    with allure.step("Then: no products are displayed and the no results message is shown"):
        search_results_page.expect_no_products()
        search_results_page.expect_message("There is no product that matches the search criteria.")

# endregion
# ==========================================================================================================
