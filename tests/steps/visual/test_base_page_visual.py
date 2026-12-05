import warnings
from collections.abc import Iterator
from pathlib import Path

import pytest
from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import Page
from pytest_bdd import given, parsers, scenarios, then, when
from pytest_playwright_visual_snapshot.plugin import AssertSnapshot

from src.pages.cart_page import CartPage
from src.pages.home_page import HomePage
from src.pages.product_page import ProductPage

scenarios(str(Path(__file__).resolve().parents[2] / "features" / "visual" / "base_page_visual.feature"))


# ==========================================================================================================
# region FIXTURES
# ==========================================================================================================

# NOTE FOR ME: Dwa rodzaje strony głównej: `home_page` (wylogowany gość, świeży kontekst bez ciasteczek)
# i `member_home_page` (zalogowany klient, sesja współdzielona jak w test_purchase).

@pytest.fixture
def home_page(page: Page) -> HomePage:
    return HomePage(page)


@pytest.fixture
def member_home_page(logged_in_page: Page) -> HomePage:
    return HomePage(logged_in_page)


@pytest.fixture
def product_page(logged_in_page: Page) -> ProductPage:
    return ProductPage(logged_in_page)


@pytest.fixture
def cart_page(logged_in_page: Page) -> CartPage:
    return CartPage(logged_in_page)


@pytest.fixture
def basket_cleanup(cart_page: CartPage) -> Iterator[None]:
    """
    [CLEANUP] The basket belongs to the account, so a product left in it by a scenario (or by one that failed halfway)
    would end up in the next test. Only browser/assertion errors are reported as warnings; programming errors are raised.
    """
    yield
    try:
        cart_page.open()
        if cart_page.cart_rows.count():
            cart_page.remove_all_products()
        cart_page.expect_empty_cart()
    except (PlaywrightError, AssertionError) as exc:
        warnings.warn(f"Basket cleanup failed: {exc}", stacklevel=2)


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region HELPERS
# ==========================================================================================================

def _table_rows(datatable) -> list[dict[str, str]]:
    # datatable: first row = header, the rest = data rows
    return [dict(zip(datatable[0], row)) for row in datatable[1:]]


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region GIVEN
# ==========================================================================================================

@given("the visitor opens the home page")
def visitor_opens_home_page(home_page: HomePage) -> None:
    # NOTE FOR ME: Waluta siedzi w sesji, więc euro wybieramy jawnie (tak jak w purchase), żeby screeny nie zależały od domyślnej
    home_page.goto("/?currency=EUR")
    home_page.expect_loaded()
    home_page.expect_logged_out()
    home_page.expect_currency("€")


@given("the customer is logged in and is on the home page")
def customer_logged_in_on_home_page(member_home_page: HomePage) -> None:
    member_home_page.goto("/?currency=EUR")
    member_home_page.expect_loaded()
    member_home_page.expect_logged_in()
    member_home_page.expect_currency("€")


@given("the customer is logged in and has an empty basket")
def customer_logged_in_with_empty_basket(
        member_home_page: HomePage,
        cart_page: CartPage,
        basket_cleanup: None,
) -> None:
    # The same as in test_purchase_visual.py
    member_home_page.goto("/?currency=EUR")
    member_home_page.expect_loaded()
    member_home_page.expect_logged_in()
    member_home_page.expect_currency("€")

    cart_page.open()
    if cart_page.cart_rows.count():
        cart_page.remove_all_products()
    cart_page.expect_empty_cart()

    member_home_page.open()
    member_home_page.expect_loaded()


@given("the customer has added these featured products to the basket:")
def customer_has_added_products(
        member_home_page: HomePage,
        product_page: ProductPage,
        cart_page: CartPage,
        datatable,
) -> None:
    for row in _table_rows(datatable):
        member_home_page.open()
        member_home_page.expect_loaded()
        member_home_page.open_product("featured", row["product"])
        product_page.expect_product_name(row["product"])
        product_page.add_to_cart(int(row["quantity"]))
        cart_page.expect_loaded()


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region WHEN
# ==========================================================================================================

@when("the customer returns to the home page")
def customer_returns_to_home_page(member_home_page: HomePage) -> None:
    member_home_page.open()
    member_home_page.expect_loaded()


@when("the customer hovers over the ACCOUNT menu")
def customer_hovers_over_account_menu(member_home_page: HomePage) -> None:
    member_home_page.hover_account_menu()


@when("the customer hovers over the mini-basket")
def customer_hovers_over_mini_basket(member_home_page: HomePage) -> None:
    member_home_page.open_mini_cart()


@when("the visitor focuses the search box")
def visitor_focuses_search_box(home_page: HomePage) -> None:
    home_page.focus_search_box()


@when("the visitor hovers over the currency selector")
def visitor_hovers_over_currency_selector(home_page: HomePage) -> None:
    home_page.open_currency_menu()


@when(parsers.parse('the visitor hovers over the "{category}" category'))
def visitor_hovers_over_category(home_page: HomePage, category: str) -> None:
    home_page.hover_category(category)


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region THEN
# ==========================================================================================================

# ------
# Header
# ------

@then("the header matches the visual snapshot")
def header_snapshot(home_page: HomePage, assert_snapshot: AssertSnapshot) -> None:
    home_page.expect_header_matches_snapshot(assert_snapshot, "base_page_header_logged_out")


# NOTE FOR ME: Imię z .env w komunikacie "Welcome back ..." jest zakryte maską w page object (WELCOME_NAME_MASK_SELECTOR)
@then("the header with the welcome name masked matches the visual snapshot")
def header_logged_in_snapshot(member_home_page: HomePage, assert_snapshot: AssertSnapshot) -> None:
    member_home_page.expect_header_matches_snapshot(
        assert_snapshot, "base_page_header_logged_in", mask_welcome_name=True
    )


@then("the ACCOUNT menu of the logged-in customer matches the visual snapshot")
def account_menu_logged_in_snapshot(member_home_page: HomePage, assert_snapshot: AssertSnapshot) -> None:
    member_home_page.expect_account_menu_matches_snapshot(assert_snapshot, "base_page_account_menu_logged_in")


# ----------------------------------------
# Search engine, currency and mini-basket
# ----------------------------------------

@then("the search category list matches the visual snapshot")
def search_category_list_snapshot(home_page: HomePage, assert_snapshot: AssertSnapshot) -> None:
    home_page.expect_search_categories_match_snapshot(assert_snapshot, "base_page_search_categories")


@then("the currency list matches the visual snapshot")
def currency_list_snapshot(home_page: HomePage, assert_snapshot: AssertSnapshot) -> None:
    home_page.expect_currency_dropdown_matches_snapshot(assert_snapshot, "base_page_currency_list")


@then("the mini-basket matches the visual snapshot as empty")
def empty_mini_basket_snapshot(member_home_page: HomePage, assert_snapshot: AssertSnapshot) -> None:
    member_home_page.expect_mini_cart_matches_snapshot(assert_snapshot, "base_page_mini_cart_empty")


@then("the mini-basket matches the visual snapshot with the product")
def mini_basket_with_product_snapshot(member_home_page: HomePage, assert_snapshot: AssertSnapshot) -> None:
    member_home_page.expect_mini_cart_matches_snapshot(assert_snapshot, "base_page_mini_cart_product")


# -------------
# Category menu
# -------------

@then("the category menu matches the visual snapshot")
def category_menu_snapshot(home_page: HomePage, assert_snapshot: AssertSnapshot) -> None:
    home_page.expect_category_menu_matches_snapshot(assert_snapshot, "base_page_category_menu")


@then(parsers.parse('the subcategories of the "{category}" category match the visual snapshot'))
def subcategories_snapshot(home_page: HomePage, assert_snapshot: AssertSnapshot, category: str) -> None:
    home_page.expect_subcategories_match_snapshot(assert_snapshot, category, "base_page_subcategories_makeup")


# ------
# Footer
# ------

# NOTE FOR ME: Testimonials to karuzela, więc są zakryte maską w page object (TESTIMONIALS_MASK_SELECTOR)
@then("the footer matches the visual snapshot")
def footer_snapshot(home_page: HomePage, assert_snapshot: AssertSnapshot) -> None:
    home_page.expect_footer_matches_snapshot(assert_snapshot, "base_page_footer")


@then("the newsletter section matches the visual snapshot")
def newsletter_snapshot(home_page: HomePage, assert_snapshot: AssertSnapshot) -> None:
    home_page.expect_newsletter_matches_snapshot(assert_snapshot, "base_page_newsletter")

# endregion
# ==========================================================================================================
