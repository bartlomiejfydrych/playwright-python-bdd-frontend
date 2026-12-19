from pathlib import Path

from pytest_bdd import given, scenarios, then, when
from pytest_playwright_visual_snapshot.plugin import AssertSnapshot

from src.pages.account.account_dashboard_page import AccountDashboardPage
from src.pages.account.account_my_wish_list_page import AccountMyWishListPage
from src.pages.home_page import HomePage
from src.pages.product_page import ProductPage
# NOTE FOR ME: Fixtures z test_wishlist.py i test_purchase.py importujemy, bo w pytest-bdd fixture z innego modułu
# nie jest widoczny. `selected_wishlist_products` sprząta wishlistę i koszyk po teście (też po błędzie).
# Kroki (Given/When/Then) definiujemy tu od nowa, bo kroki z innego modułu też nie są widoczne.
from tests.steps.functional.test_purchase import _table_rows  # noqa: F401
from tests.steps.functional.test_wishlist import (  # noqa: F401
    account_page,
    cart_page,
    home_page,
    logged_in_home_page,
    product_page,
    selected_wishlist_products,
    wish_list_page,
)

scenarios(str(Path(__file__).resolve().parents[2] / "features" / "visual" / "wishlist_visual.feature"))


# ==========================================================================================================
# region GIVEN
# ==========================================================================================================

@given("the customer is logged in and has an empty wish list")
def customer_logged_in_with_empty_wish_list(
        home_page: HomePage,
        wish_list_page: AccountMyWishListPage,
        selected_wishlist_products: list[str],
) -> None:
    # NOTE FOR ME: Waluta siedzi w sesji, więc euro wybieramy jawnie, inaczej ceny na screenach zależałyby
    # od domyślnej waluty sklepu. `selected_wishlist_products` jest tu tylko po to, by uruchomić sprzątanie po teście.
    home_page.goto("/?currency=EUR")
    home_page.expect_loaded()
    home_page.expect_logged_in()
    home_page.expect_currency("€")

    wish_list_page.open()
    wish_list_page.remove_all_products()
    wish_list_page.expect_wish_list_empty()


@given("the customer has added these featured products to the wish list:")
def customer_has_added_products(
        home_page: HomePage,
        product_page: ProductPage,
        selected_wishlist_products: list[str],
        datatable,
) -> None:
    # NOTE FOR ME: Stałe produkty z tabelki (a nie "pierwsze 3 z home page"), żeby screeny zawsze pokazywały to samo
    for row in _table_rows(datatable):
        name = row["product"]
        home_page.open()
        home_page.expect_loaded()
        home_page.open_product("featured", name)
        product_page.expect_product_name(name)
        product_page.add_to_wish_list()
        product_page.expect_added_to_wish_list()
        selected_wishlist_products.append(name)


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region WHEN
# ==========================================================================================================

@when("the customer opens the wish list")
def open_wish_list(wish_list_page: AccountMyWishListPage) -> None:
    wish_list_page.open()
    wish_list_page.expect_loaded()


@when("the customer goes to My Account")
def go_to_my_account(account_page: AccountDashboardPage) -> None:
    account_page.open()
    account_page.expect_loaded()


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region THEN
# ==========================================================================================================

@then("the empty wish list matches the visual snapshot")
def empty_wish_list_snapshot(wish_list_page: AccountMyWishListPage, assert_snapshot: AssertSnapshot) -> None:
    wish_list_page.expect_empty_wish_list_matches_snapshot(assert_snapshot, "wish_list_empty")


@then("the wish list with products matches the visual snapshot")
def wish_list_with_products_snapshot(wish_list_page: AccountMyWishListPage, assert_snapshot: AssertSnapshot) -> None:
    wish_list_page.expect_wish_list_matches_snapshot(assert_snapshot, "wish_list_products")


@then("the wish list quick link matches the visual snapshot")
def wish_list_quick_link_snapshot(account_page: AccountDashboardPage, assert_snapshot: AssertSnapshot) -> None:
    account_page.expect_quick_link_matches_snapshot(assert_snapshot, "dashboard_wish_list_link", "My wish list")

# endregion
# ==========================================================================================================
