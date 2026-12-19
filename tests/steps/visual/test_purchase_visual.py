import warnings
from collections.abc import Iterator
from pathlib import Path

import pytest
from playwright.sync_api import Error as PlaywrightError
from pytest_bdd import given, scenarios, then, when
from pytest_playwright_visual_snapshot.plugin import AssertSnapshot

from src.pages.cart_page import CartPage
from src.pages.checkout_confirmation_page import CheckoutConfirmationPage
from src.pages.home_page import HomePage
from src.pages.order_success_page import OrderSuccessPage
from src.pages.product_page import ProductPage
# NOTE FOR ME: Fixtures z test_purchase.py importujemy, bo w pytest-bdd fixture z innego modułu nie jest widoczny.
# Kroki (Given/When/Then) definiujemy tu od nowa, bo kroki z innego modułu też nie są widoczne.
from tests.steps.functional.test_purchase import (  # noqa: F401
    _table_rows,
    cart_page,
    checkout_confirmation_page,
    home_page,
    order_success_page,
    product_page,
)

scenarios(str(Path(__file__).resolve().parents[2] / "features" / "visual" / "purchase_visual.feature"))


# ==========================================================================================================
# region FIXTURES
# ==========================================================================================================

@pytest.fixture
def basket_cleanup(cart_page: CartPage) -> Iterator[None]:
    """
    [CLEANUP] The basket belongs to the account, so products left in it by a scenario that does not place the order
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


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region GIVEN
# ==========================================================================================================

@given("the customer is logged in and has an empty basket")
def customer_logged_in_with_empty_basket(
        home_page: HomePage,
        cart_page: CartPage,
        basket_cleanup: None,
) -> None:
    # NOTE FOR ME: To samo co w test_purchase.py. Waluta siedzi w sesji, więc euro wybieramy jawnie,
    # inaczej ceny na screenach zależałyby od domyślnej waluty sklepu.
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


@given("the customer has added these featured products to the basket:")
def customer_has_added_products(
        home_page: HomePage,
        product_page: ProductPage,
        cart_page: CartPage,
        datatable,
) -> None:
    for row in _table_rows(datatable):
        home_page.open()
        home_page.expect_loaded()
        home_page.open_product("featured", row["product"])
        product_page.expect_product_name(row["product"])
        product_page.add_to_cart(int(row["quantity"]))
        cart_page.expect_loaded()


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region WHEN
# ==========================================================================================================

@when("the customer opens the basket")
def customer_opens_basket(home_page: HomePage, cart_page: CartPage) -> None:
    home_page.click_cart()
    cart_page.expect_loaded()


@when("the customer proceeds to checkout")
def customer_proceeds_to_checkout(cart_page: CartPage, checkout_confirmation_page: CheckoutConfirmationPage) -> None:
    cart_page.click_checkout_bottom()
    checkout_confirmation_page.expect_loaded()


@when("the customer confirms the order")
def customer_confirms_order(checkout_confirmation_page: CheckoutConfirmationPage) -> None:
    checkout_confirmation_page.confirm_order()


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region THEN
# ==========================================================================================================

# ------
# Basket
# ------

@then("the empty basket matches the visual snapshot")
def empty_basket_snapshot(cart_page: CartPage, assert_snapshot: AssertSnapshot) -> None:
    cart_page.expect_empty_cart_matches_snapshot(assert_snapshot, "purchase_cart_empty")


@then("the basket product list matches the visual snapshot")
def basket_product_list_snapshot(cart_page: CartPage, assert_snapshot: AssertSnapshot) -> None:
    cart_page.expect_product_list_matches_snapshot(assert_snapshot, "purchase_cart_products")


@then("the basket totals match the visual snapshot")
def basket_totals_snapshot(cart_page: CartPage, assert_snapshot: AssertSnapshot) -> None:
    cart_page.expect_totals_match_snapshot(assert_snapshot, "purchase_cart_totals")


# ---------------------
# Checkout confirmation
# ---------------------

# NOTE FOR ME: Dane kontaktowe i adres (z .env) są zakryte maską w page object (CONTACT_MASK_SELECTORS),
# więc w screenach widać układ tabeli i metodę dostawy/płatności, ale nie prawdziwe dane.
@then("the checkout shipping details match the visual snapshot")
def checkout_shipping_snapshot(
        checkout_confirmation_page: CheckoutConfirmationPage, assert_snapshot: AssertSnapshot
) -> None:
    checkout_confirmation_page.expect_shipping_matches_snapshot(assert_snapshot, "purchase_checkout_shipping")


@then("the checkout payment details match the visual snapshot")
def checkout_payment_snapshot(
        checkout_confirmation_page: CheckoutConfirmationPage, assert_snapshot: AssertSnapshot
) -> None:
    checkout_confirmation_page.expect_payment_matches_snapshot(assert_snapshot, "purchase_checkout_payment")


@then("the checkout product list matches the visual snapshot")
def checkout_products_snapshot(
        checkout_confirmation_page: CheckoutConfirmationPage, assert_snapshot: AssertSnapshot
) -> None:
    checkout_confirmation_page.expect_products_matches_snapshot(assert_snapshot, "purchase_checkout_products")


@then("the checkout totals match the visual snapshot")
def checkout_totals_snapshot(
        checkout_confirmation_page: CheckoutConfirmationPage, assert_snapshot: AssertSnapshot
) -> None:
    checkout_confirmation_page.expect_totals_matches_snapshot(assert_snapshot, "purchase_checkout_totals")


@then("the order summary matches the visual snapshot")
def order_summary_snapshot(
        checkout_confirmation_page: CheckoutConfirmationPage, assert_snapshot: AssertSnapshot
) -> None:
    checkout_confirmation_page.expect_order_summary_matches_snapshot(assert_snapshot, "purchase_checkout_order_summary")


# -------------
# Order success
# -------------

# NOTE FOR ME: Numer zamówienia jest za każdym razem inny, więc cały akapit "Your order #... has been created!"
# jest zakryty maską w page object (ORDER_NUMBER_MASK_SELECTOR).
@then("the order success page matches the visual snapshot")
def order_success_snapshot(order_success_page: OrderSuccessPage, assert_snapshot: AssertSnapshot) -> None:
    order_success_page.expect_page_matches_snapshot(assert_snapshot, "purchase_order_success")

# endregion
# ==========================================================================================================
