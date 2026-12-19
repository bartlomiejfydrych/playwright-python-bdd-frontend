import warnings
from collections.abc import Iterator

import allure
import pytest
from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import Page
from pytest_playwright_visual_snapshot.plugin import AssertSnapshot

from src.pages.cart_page import CartPage
from src.pages.home_page import HomePage
from src.pages.product_page import ProductPage


# NOTE FOR ME: Odpowiednik `tests/features/visual/base_page_visual.feature` + `tests/steps/visual/
# test_base_page_visual.py` bez BDD. Elementy wspólne (BasePage) sprawdzamy raz, na stronie głównej.
#
# WSPÓLNE WZORCE: nazwa pliku i nazwy funkcji są takie same jak w BDD, więc testy porównują się z tymi samymi
# obrazkami z `tests/snapshots/test_base_page_visual/`. Nazwy funkcji w BDD powstają z tytułów scenariuszy,
# a myślniki z tytułu znikają ("logged-out" -> "loggedout", "mini-basket" -> "minibasket"), stąd takie nazwy.

# ==========================================================================================================
# region FIXTURES
# ==========================================================================================================

# NOTE FOR ME: Dwa rodzaje strony głównej: `visitor_home_page` (wylogowany gość, świeży kontekst bez ciasteczek)
# i `member_home_page` (zalogowany klient, sesja współdzielona jak w test_purchase).
# Waluta siedzi w sesji, więc euro wybieramy jawnie (tak jak w purchase), żeby screeny nie zależały od domyślnej.

@pytest.fixture
def visitor_home_page(page: Page) -> HomePage:
    """Given the visitor opens the home page."""
    home_page = HomePage(page)
    home_page.goto("/?currency=EUR")
    home_page.expect_loaded()
    home_page.expect_logged_out()
    home_page.expect_currency("€")
    return home_page


@pytest.fixture
def member_home_page(logged_in_page: Page) -> HomePage:
    """Given the customer is logged in and is on the home page."""
    home_page = HomePage(logged_in_page)
    home_page.goto("/?currency=EUR")
    home_page.expect_loaded()
    home_page.expect_logged_in()
    home_page.expect_currency("€")
    return home_page


@pytest.fixture
def product_page(logged_in_page: Page) -> ProductPage:
    return ProductPage(logged_in_page)


@pytest.fixture
def cart_page(logged_in_page: Page) -> CartPage:
    return CartPage(logged_in_page)


@pytest.fixture
def basket_cleanup(cart_page: CartPage) -> Iterator[None]:
    """
    [CLEANUP] The basket belongs to the account, so a product left in it by a test (or by one that failed halfway)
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


@pytest.fixture
def empty_basket(member_home_page: HomePage, cart_page: CartPage, basket_cleanup: None) -> None:
    """Given the customer is logged in and has an empty basket (the same as in test_purchase_visual.py)."""
    cart_page.open()
    if cart_page.cart_rows.count():
        cart_page.remove_all_products()
    cart_page.expect_empty_cart()

    member_home_page.open()
    member_home_page.expect_loaded()


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region TESTS: header, ACCOUNT menu
# ==========================================================================================================

@pytest.mark.visual
def test_the_header_of_a_loggedout_visitor_looks_as_expected(
        visitor_home_page: HomePage, assert_snapshot: AssertSnapshot) -> None:
    visitor_home_page.expect_header_matches_snapshot(assert_snapshot, "base_page_header_logged_out")


# NOTE FOR ME: Imię z .env w komunikacie "Welcome back ..." jest zakryte maską w page object (WELCOME_NAME_MASK_SELECTOR)
@pytest.mark.visual
def test_the_header_of_a_loggedin_customer_looks_as_expected(
        member_home_page: HomePage, assert_snapshot: AssertSnapshot) -> None:
    member_home_page.expect_header_matches_snapshot(
        assert_snapshot, "base_page_header_logged_in", mask_welcome_name=True
    )


@pytest.mark.visual
def test_the_account_menu_of_a_loggedin_customer_looks_as_expected(
        member_home_page: HomePage, assert_snapshot: AssertSnapshot) -> None:
    with allure.step("When: the customer hovers over the ACCOUNT menu"):
        member_home_page.hover_account_menu()

    with allure.step("Then: the ACCOUNT menu of the logged-in customer matches the visual snapshot"):
        member_home_page.expect_account_menu_matches_snapshot(assert_snapshot, "base_page_account_menu_logged_in")


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region TESTS: search engine, currency, mini-basket
# ==========================================================================================================

@pytest.mark.visual
def test_the_search_category_list_looks_as_expected(
        visitor_home_page: HomePage, assert_snapshot: AssertSnapshot) -> None:
    with allure.step("When: the visitor focuses the search box"):
        visitor_home_page.focus_search_box()

    with allure.step("Then: the search category list matches the visual snapshot"):
        visitor_home_page.expect_search_categories_match_snapshot(assert_snapshot, "base_page_search_categories")


@pytest.mark.visual
def test_the_currency_list_looks_as_expected(visitor_home_page: HomePage, assert_snapshot: AssertSnapshot) -> None:
    with allure.step("When: the visitor hovers over the currency selector"):
        visitor_home_page.open_currency_menu()

    with allure.step("Then: the currency list matches the visual snapshot"):
        visitor_home_page.expect_currency_dropdown_matches_snapshot(assert_snapshot, "base_page_currency_list")


@pytest.mark.visual
@pytest.mark.usefixtures("empty_basket")
def test_the_empty_minibasket_looks_as_expected(member_home_page: HomePage, assert_snapshot: AssertSnapshot) -> None:
    with allure.step("When: the customer hovers over the mini-basket"):
        member_home_page.open_mini_cart()

    with allure.step("Then: the mini-basket matches the visual snapshot as empty"):
        member_home_page.expect_mini_cart_matches_snapshot(assert_snapshot, "base_page_mini_cart_empty")


@pytest.mark.visual
@pytest.mark.usefixtures("empty_basket")
def test_the_minibasket_with_a_product_looks_as_expected(
        member_home_page: HomePage,
        product_page: ProductPage,
        cart_page: CartPage,
        assert_snapshot: AssertSnapshot,
) -> None:
    with allure.step("Given: the customer has added a featured product to the basket"):
        member_home_page.open()
        member_home_page.expect_loaded()
        member_home_page.open_product("featured", "Skinsheen Bronzer Stick")
        product_page.expect_product_name("Skinsheen Bronzer Stick")
        product_page.add_to_cart(1)
        cart_page.expect_loaded()

    with allure.step("When: the customer returns to the home page and hovers over the mini-basket"):
        member_home_page.open()
        member_home_page.expect_loaded()
        member_home_page.open_mini_cart()

    with allure.step("Then: the mini-basket matches the visual snapshot with the product"):
        member_home_page.expect_mini_cart_matches_snapshot(assert_snapshot, "base_page_mini_cart_product")


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region TESTS: category menu, footer
# ==========================================================================================================

@pytest.mark.visual
def test_the_category_menu_looks_as_expected(visitor_home_page: HomePage, assert_snapshot: AssertSnapshot) -> None:
    with allure.step("Then: the category menu matches the visual snapshot"):
        visitor_home_page.expect_category_menu_matches_snapshot(assert_snapshot, "base_page_category_menu")

    with allure.step("When: the visitor hovers over the \"Makeup\" category"):
        visitor_home_page.hover_category("Makeup")

    with allure.step("Then: the subcategories of the \"Makeup\" category match the visual snapshot"):
        visitor_home_page.expect_subcategories_match_snapshot(assert_snapshot, "Makeup",
                                                              "base_page_subcategories_makeup")


# NOTE FOR ME: Testimonials to karuzela, więc są zakryte maską w page object (TESTIMONIALS_MASK_SELECTOR)
@pytest.mark.visual
def test_the_footer_looks_as_expected(visitor_home_page: HomePage, assert_snapshot: AssertSnapshot) -> None:
    with allure.step("Then: the footer matches the visual snapshot"):
        visitor_home_page.expect_footer_matches_snapshot(assert_snapshot, "base_page_footer")
    with allure.step("And: the newsletter section matches the visual snapshot"):
        visitor_home_page.expect_newsletter_matches_snapshot(assert_snapshot, "base_page_newsletter")

# endregion
# ==========================================================================================================
