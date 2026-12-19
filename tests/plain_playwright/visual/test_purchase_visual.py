import warnings
from collections.abc import Iterator
from typing import NamedTuple

import allure
import pytest
from playwright.sync_api import Error as PlaywrightError
from pytest_playwright_visual_snapshot.plugin import AssertSnapshot

from src.pages.cart_page import CartPage
from src.pages.checkout_confirmation_page import CheckoutConfirmationPage
from src.pages.home_page import HomePage
from src.pages.order_success_page import OrderSuccessPage
from src.pages.product_page import ProductPage
# NOTE FOR ME: Fixture'y (i helper `open_featured_product`) z `test_purchase.py` (wersja plain) importujemy, bo fixture
# z innego modułu testowego nie jest widoczny bez importu. Importowane działają tak samo jak własne.
from tests.plain_playwright.functional.test_purchase import (  # noqa: F401
    cart_page,
    checkout_confirmation_page,
    home_page,
    open_featured_product,
    order_success_page,
    product_page,
)

# NOTE FOR ME: Odpowiednik `tests/features/visual/purchase_visual.feature` + `tests/steps/visual/test_purchase_visual.py`
# bez BDD. Nazwa pliku i nazwy funkcji są takie same jak w BDD, więc wzorce (baseline'y) w
# `tests/snapshots/test_purchase_visual/` są wspólne. Tabelki (datatable) -> lista NamedTuple.

# ==========================================================================================================
# region TEST DATA
# ==========================================================================================================

BRONZER = "Skinsheen Bronzer Stick"
BELLA_BAMBA = "Benefit Bella Bamba"


class BasketItem(NamedTuple):
    product: str
    quantity: int


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region FIXTURES
# ==========================================================================================================

@pytest.fixture
def basket_cleanup(cart_page: CartPage) -> Iterator[None]:
    """
    [CLEANUP] The basket belongs to the account, so products left in it by a test that does not place the order
    (or by one that failed halfway) would end up in the next test. Only browser/assertion errors are reported
    as warnings; programming errors (AttributeError etc.) are raised.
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
def empty_basket(home_page: HomePage, cart_page: CartPage, basket_cleanup: None) -> None:
    """Given the customer is logged in and has an empty basket."""
    # NOTE FOR ME: Waluta siedzi w sesji, więc euro wybieramy jawnie, inaczej ceny na screenach zależałyby od domyślnej
    # waluty sklepu.
    home_page.goto("/?currency=EUR")
    home_page.expect_loaded()
    home_page.expect_logged_in()
    home_page.expect_currency("€")

    cart_page.open()
    if cart_page.cart_rows.count():
        cart_page.remove_all_products()
    cart_page.expect_empty_cart()

    home_page.open()
    home_page.expect_loaded()


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region HELPERS
# ==========================================================================================================

def add_featured_products_to_basket(
        home_page: HomePage, product_page: ProductPage, cart_page: CartPage, items: list[BasketItem]) -> None:
    for item in items:
        open_featured_product(home_page, product_page, item.product)
        product_page.add_to_cart(item.quantity)
        cart_page.expect_loaded()


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region TESTS
# ==========================================================================================================

@pytest.mark.visual
@pytest.mark.usefixtures("empty_basket")
def test_the_empty_basket_looks_as_expected(
        home_page: HomePage, cart_page: CartPage, assert_snapshot: AssertSnapshot) -> None:
    with allure.step("When: the customer opens the basket"):
        home_page.click_cart()
        cart_page.expect_loaded()

    with allure.step("Then: the empty basket matches the visual snapshot"):
        cart_page.expect_empty_cart_matches_snapshot(assert_snapshot, "purchase_cart_empty")


@pytest.mark.visual
@pytest.mark.usefixtures("empty_basket")
def test_the_basket_with_products_looks_as_expected(
        home_page: HomePage, product_page: ProductPage, cart_page: CartPage, assert_snapshot: AssertSnapshot) -> None:
    with allure.step("Given: the customer has added these featured products to the basket"):
        add_featured_products_to_basket(
            home_page, product_page, cart_page, [BasketItem(BRONZER, 3), BasketItem(BELLA_BAMBA, 2)]
        )

    with allure.step("When: the customer opens the basket"):
        home_page.click_cart()
        cart_page.expect_loaded()

    with allure.step("Then: the basket product list matches the visual snapshot"):
        cart_page.expect_product_list_matches_snapshot(assert_snapshot, "purchase_cart_products")
    with allure.step("And: the basket totals match the visual snapshot"):
        cart_page.expect_totals_match_snapshot(assert_snapshot, "purchase_cart_totals")


@pytest.mark.visual
@pytest.mark.usefixtures("empty_basket")
def test_the_checkout_confirmation_looks_as_expected(
        home_page: HomePage,
        product_page: ProductPage,
        cart_page: CartPage,
        checkout_confirmation_page: CheckoutConfirmationPage,
        assert_snapshot: AssertSnapshot,
) -> None:
    with allure.step("Given: the customer has added these featured products to the basket"):
        add_featured_products_to_basket(
            home_page, product_page, cart_page, [BasketItem(BRONZER, 3), BasketItem(BELLA_BAMBA, 2)]
        )

    with allure.step("When: the customer opens the basket"):
        home_page.click_cart()
        cart_page.expect_loaded()
    with allure.step("And: proceeds to checkout"):
        cart_page.click_checkout_bottom()
        checkout_confirmation_page.expect_loaded()

    # NOTE FOR ME: Dane kontaktowe i adres (z .env) są zakryte maską w page object (CONTACT_MASK_SELECTORS),
    # więc w screenach widać układ tabeli i metodę dostawy/płatności, ale nie prawdziwe dane.
    with allure.step("Then: the checkout shipping details match the visual snapshot"):
        checkout_confirmation_page.expect_shipping_matches_snapshot(assert_snapshot, "purchase_checkout_shipping")
    with allure.step("And: the checkout payment details match the visual snapshot"):
        checkout_confirmation_page.expect_payment_matches_snapshot(assert_snapshot, "purchase_checkout_payment")
    with allure.step("And: the checkout product list matches the visual snapshot"):
        checkout_confirmation_page.expect_products_matches_snapshot(assert_snapshot, "purchase_checkout_products")
    with allure.step("And: the checkout totals match the visual snapshot"):
        checkout_confirmation_page.expect_totals_matches_snapshot(assert_snapshot, "purchase_checkout_totals")
    with allure.step("And: the order summary matches the visual snapshot"):
        checkout_confirmation_page.expect_order_summary_matches_snapshot(
            assert_snapshot, "purchase_checkout_order_summary"
        )


@pytest.mark.visual
@pytest.mark.usefixtures("empty_basket")
def test_the_order_success_page_looks_as_expected(
        home_page: HomePage,
        product_page: ProductPage,
        cart_page: CartPage,
        checkout_confirmation_page: CheckoutConfirmationPage,
        order_success_page: OrderSuccessPage,
        assert_snapshot: AssertSnapshot,
) -> None:
    with allure.step("Given: the customer has added these featured products to the basket"):
        add_featured_products_to_basket(home_page, product_page, cart_page, [BasketItem(BRONZER, 1)])

    with allure.step("When: the customer opens the basket"):
        home_page.click_cart()
        cart_page.expect_loaded()
    with allure.step("And: proceeds to checkout"):
        cart_page.click_checkout_bottom()
        checkout_confirmation_page.expect_loaded()
    with allure.step("And: confirms the order"):
        checkout_confirmation_page.confirm_order()

    # NOTE FOR ME: Numer zamówienia jest za każdym razem inny, więc cały akapit "Your order #... has been created!"
    # jest zakryty maską w page object (ORDER_NUMBER_MASK_SELECTOR).
    with allure.step("Then: the order success page matches the visual snapshot"):
        order_success_page.expect_page_matches_snapshot(assert_snapshot, "purchase_order_success")

# endregion
# ==========================================================================================================
