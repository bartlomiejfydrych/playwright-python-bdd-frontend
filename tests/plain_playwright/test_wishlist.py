import warnings
from collections.abc import Iterator

import allure
import pytest
from playwright.sync_api import Page

from src.pages.account.account_dashboard_page import AccountDashboardPage
from src.pages.account.account_my_wish_list_page import AccountMyWishListPage
from src.pages.cart_page import CartPage
from src.pages.home_page import HomePage
from src.pages.product_page import ProductPage


# NOTE FOR ME: Odpowiednik `tests/features/wishlist.feature` + `tests/steps/test_wishlist.py` bez BDD.
# To jeden długi scenariusz, więc także jeden test. Lista wybranych produktów (w BDD fixture `selected_wishlist_products`
# współdzielony między krokami) jest tu zwykłą zmienną lokalną testu: `first`, `second`, `third`.

# ==========================================================================================================
# region FIXTURES
# ==========================================================================================================

@pytest.fixture
def logged_in_home_page(logged_in_page: Page) -> Page:
    """A logged-in page (authenticated storage state) opened on the home page."""
    logged_in_page.goto("/")
    return logged_in_page


@pytest.fixture
def home_page(logged_in_home_page: Page) -> HomePage:
    return HomePage(logged_in_home_page)


@pytest.fixture
def product_page(logged_in_home_page: Page) -> ProductPage:
    return ProductPage(logged_in_home_page)


@pytest.fixture
def account_page(logged_in_home_page: Page) -> AccountDashboardPage:
    return AccountDashboardPage(logged_in_home_page)


@pytest.fixture
def wish_list_page(logged_in_home_page: Page) -> AccountMyWishListPage:
    return AccountMyWishListPage(logged_in_home_page)


@pytest.fixture
def cart_page(logged_in_home_page: Page) -> CartPage:
    return CartPage(logged_in_home_page)


@pytest.fixture
def wish_list_and_cart_cleanup(wish_list_page: AccountMyWishListPage, cart_page: CartPage) -> Iterator[None]:
    """
    [CLEANUP] Empties the cart and the wish list after the test.

    NOTE FOR ME: Po teście zawsze czyścimy wishlistę i koszyk (konto jest dedykowane do testów), żeby kolejny
    przebieg nie zaczynał z brudnym stanem. Błąd sprzątania nie może zamaskować błędu testu, więc zamiast
    wyjątku jest ostrzeżenie widoczne w podsumowaniu pytesta.
    """
    yield

    try:
        cart_page.open()
        cart_page.remove_all_products()

        wish_list_page.open()
        wish_list_page.remove_all_products()
        wish_list_page.expect_wish_list_empty()
    except Exception as exc:  # noqa: BLE001 - teardown must not mask a test failure
        warnings.warn(f"Wish-list test cleanup was incomplete: {exc}", stacklevel=2)


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region HELPERS
# ==========================================================================================================

def expect_wish_list_contains_exactly(wish_list_page: AccountMyWishListPage, expected: list[str]) -> None:
    wish_list_page.expect_products_count(len(expected))
    assert sorted(wish_list_page.product_names()) == sorted(expected), (
        f"Expected wish-list products {expected}, got {wish_list_page.product_names()}"
    )


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region POSITIVE
# ==========================================================================================================

@pytest.mark.wishlist
@pytest.mark.positive
@pytest.mark.usefixtures("wish_list_and_cart_cleanup")
def test_manage_the_wish_list_and_move_a_product_to_the_cart(
        home_page: HomePage,
        product_page: ProductPage,
        account_page: AccountDashboardPage,
        wish_list_page: AccountMyWishListPage,
        cart_page: CartPage,
) -> None:
    with allure.step("Given: the customer is logged in and opens the home page"):
        home_page.expect_logged_in()
        home_page.expect_loaded()

    with allure.step("And: the wish list and the shopping cart are empty"):
        # NOTE FOR ME: Konto jest dedykowane do testów, więc zamiast padać na brudnym stanie (po przerwanym
        # przebiegu) czyścimy go na starcie. Nie uruchamiaj tych testów równolegle na tym samym koncie.
        wish_list_page.open()
        wish_list_page.remove_all_products()
        wish_list_page.expect_wish_list_empty()

        cart_page.open()
        cart_page.remove_all_products()
        cart_page.expect_empty_cart()

        account_page.open()
        account_page.expect_loaded()
        account_page.expect_quick_link_badge("My wish list", "0")

        home_page.open()

    with allure.step("When: the customer adds the first 3 featured products to the wish list"):
        names = home_page.product_names_in("featured")[:3]
        assert len(names) == 3, f"Expected at least 3 featured products, found: {names}"
        assert len(set(names)) == 3, f"Featured product names are not unique: {names}"
        first, second, third = names

        for name in names:
            home_page.open()
            home_page.open_product("featured", name)
            product_page.expect_product_name(name)
            product_page.add_to_wish_list()
            product_page.expect_added_to_wish_list()

    with allure.step("And: goes to My Account"):
        account_page.open()
        account_page.expect_loaded()

    with allure.step("Then: the wish list counter is 3"):
        account_page.expect_quick_link_badge("My wish list", "3")

    with allure.step("When: the customer opens the wish list"):
        account_page.click_quick_link("My wish list")
        wish_list_page.expect_loaded()

    with allure.step("Then: the wish list contains all 3 selected products"):
        expect_wish_list_contains_exactly(wish_list_page, [first, second, third])

    with allure.step("When: the customer removes the first selected product from the wish list"):
        wish_list_page.remove_from_wish_list(first)

    with allure.step("Then: the first product is not in the wish list, the 2 remaining ones are"):
        wish_list_page.expect_product_not_listed(first)
        expect_wish_list_contains_exactly(wish_list_page, [second, third])

    with allure.step("When: the customer adds the second selected product to the shopping cart from the wish list"):
        wish_list_page.add_to_cart(second)

    with allure.step("Then: the shopping cart page is displayed and contains the second product"):
        cart_page.expect_loaded()
        cart_page.expect_product_in_cart(second)
        cart_page.expect_products_count(1)

    with allure.step("When: the customer removes the second product from the shopping cart and goes to My Account"):
        cart_page.remove_product(second)
        cart_page.expect_product_not_in_cart(second)
        account_page.open()
        account_page.expect_loaded()

    with allure.step("Then: the wish list counter is 2 (adding to the cart does not remove the product from the wish list)"):
        account_page.expect_quick_link_badge("My wish list", "2")

    with allure.step("When: the customer opens the wish list"):
        account_page.click_quick_link("My wish list")
        wish_list_page.expect_loaded()

    with allure.step("Then: the wish list contains the 2 remaining products"):
        expect_wish_list_contains_exactly(wish_list_page, [second, third])

    with allure.step("When: the customer removes the 2 remaining products from the wish list"):
        for name in (second, third):
            wish_list_page.remove_from_wish_list(name)
            wish_list_page.expect_product_not_listed(name)

    with allure.step("Then: the wish list table is empty"):
        wish_list_page.expect_wish_list_table_empty()

    with allure.step("When: the customer reloads the page"):
        wish_list_page.reload()

    with allure.step("Then: the wish list is empty"):
        wish_list_page.expect_wish_list_empty()

# endregion
# ==========================================================================================================
