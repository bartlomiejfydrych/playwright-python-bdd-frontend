import allure
import pytest
from pytest_playwright_visual_snapshot.plugin import AssertSnapshot

from src.pages.account.account_dashboard_page import AccountDashboardPage
from src.pages.account.account_my_wish_list_page import AccountMyWishListPage
from src.pages.home_page import HomePage
from src.pages.product_page import ProductPage
# NOTE FOR ME: Fixture'y z `test_wishlist.py` (wersja plain) importujemy, bo fixture z innego modułu testowego
# nie jest widoczny bez importu. `wish_list_and_cart_cleanup` sprząta wishlistę i koszyk po teście (też po błędzie).
from tests.plain_playwright.functional.test_wishlist import (  # noqa: F401
    account_page,
    cart_page,
    home_page,
    logged_in_home_page,
    product_page,
    wish_list_and_cart_cleanup,
    wish_list_page,
)

# NOTE FOR ME: Odpowiednik `tests/features/visual/wishlist_visual.feature` + `tests/steps/visual/test_wishlist_visual.py`
# bez BDD. Nazwa pliku i nazwy funkcji są takie same jak w BDD, więc wzorce (baseline'y) w
# `tests/snapshots/test_wishlist_visual/` są wspólne.

# ==========================================================================================================
# region TEST DATA
# ==========================================================================================================

# NOTE FOR ME: Stałe produkty (a nie "pierwsze 3 z home page"), żeby screeny zawsze pokazywały to samo.
WISH_LIST_PRODUCTS = ["Skinsheen Bronzer Stick", "Benefit Bella Bamba"]


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region FIXTURES
# ==========================================================================================================

@pytest.fixture
def empty_wish_list(
        home_page: HomePage, wish_list_page: AccountMyWishListPage, wish_list_and_cart_cleanup: None) -> None:
    """Given the customer is logged in and has an empty wish list."""
    # NOTE FOR ME: Waluta siedzi w sesji, więc euro wybieramy jawnie, inaczej ceny na screenach zależałyby od domyślnej
    # waluty sklepu. `wish_list_and_cart_cleanup` jest tu po to, by uruchomić sprzątanie po teście.
    home_page.goto("/?currency=EUR")
    home_page.expect_loaded()
    home_page.expect_logged_in()
    home_page.expect_currency("€")

    wish_list_page.open()
    wish_list_page.remove_all_products()
    wish_list_page.expect_wish_list_empty()


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region HELPERS
# ==========================================================================================================

def add_featured_products_to_wish_list(home_page: HomePage, product_page: ProductPage, names: list[str]) -> None:
    for name in names:
        home_page.open()
        home_page.expect_loaded()
        home_page.open_product("featured", name)
        product_page.expect_product_name(name)
        product_page.add_to_wish_list()
        product_page.expect_added_to_wish_list()


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region TESTS
# ==========================================================================================================

@pytest.mark.visual
@pytest.mark.usefixtures("empty_wish_list")
def test_the_empty_wish_list_looks_as_expected(
        wish_list_page: AccountMyWishListPage, assert_snapshot: AssertSnapshot) -> None:
    with allure.step("When: the customer opens the wish list"):
        wish_list_page.open()
        wish_list_page.expect_loaded()

    with allure.step("Then: the empty wish list matches the visual snapshot"):
        wish_list_page.expect_empty_wish_list_matches_snapshot(assert_snapshot, "wish_list_empty")


@pytest.mark.visual
@pytest.mark.usefixtures("empty_wish_list")
def test_the_wish_list_with_products_looks_as_expected(
        home_page: HomePage,
        product_page: ProductPage,
        wish_list_page: AccountMyWishListPage,
        assert_snapshot: AssertSnapshot,
) -> None:
    with allure.step("Given: the customer has added these featured products to the wish list"):
        add_featured_products_to_wish_list(home_page, product_page, WISH_LIST_PRODUCTS)

    with allure.step("When: the customer opens the wish list"):
        wish_list_page.open()
        wish_list_page.expect_loaded()

    with allure.step("Then: the wish list with products matches the visual snapshot"):
        wish_list_page.expect_wish_list_matches_snapshot(assert_snapshot, "wish_list_products")


@pytest.mark.visual
@pytest.mark.usefixtures("empty_wish_list")
def test_the_wish_list_counter_on_the_account_dashboard_looks_as_expected(
        home_page: HomePage,
        product_page: ProductPage,
        account_page: AccountDashboardPage,
        assert_snapshot: AssertSnapshot,
) -> None:
    with allure.step("Given: the customer has added these featured products to the wish list"):
        add_featured_products_to_wish_list(home_page, product_page, WISH_LIST_PRODUCTS)

    with allure.step("When: the customer goes to My Account"):
        account_page.open()
        account_page.expect_loaded()

    with allure.step("Then: the wish list quick link matches the visual snapshot"):
        account_page.expect_quick_link_matches_snapshot(assert_snapshot, "dashboard_wish_list_link", "My wish list")

# endregion
# ==========================================================================================================
