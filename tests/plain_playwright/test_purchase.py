from typing import NamedTuple

import pytest
from playwright.sync_api import Page

from src.pages.cart_page import CartPage
from src.pages.checkout_confirmation_page import CheckoutConfirmationPage
from src.pages.home_page import HomePage
from src.pages.order_success_page import OrderSuccessPage
from src.pages.product_page import ProductPage

# NOTE FOR ME: Odpowiednik `tests/features/purchase.feature` + `tests/steps/test_purchase.py` bez BDD.
# To jeden długi scenariusz E2E, więc to także jeden test. Tabelki (datatable) -> listy NamedTuple (każde pole ma
# swój typ, więc IDE nie narzeka), powtarzające się sprawdzenia koszyka -> helper `expect_basket`.

# ==========================================================================================================
# region TEST DATA
# ==========================================================================================================

BRONZER = "Skinsheen Bronzer Stick"
GIRL_MEETS_PEARL = "BeneFit Girl Meets Pearl"
BELLA_BAMBA = "Benefit Bella Bamba"


class BasketRow(NamedTuple):
    product: str
    quantity: int
    line_total: str


class ConfirmationRow(NamedTuple):
    product: str
    unit_price: str
    quantity: int
    line_total: str


class SummaryRow(NamedTuple):
    product: str
    unit_price: str
    quantity: int


class Totals(NamedTuple):
    sub_total: str
    shipping: str
    total: str


# Basket after adding the first, the second and the third product, and after removing the second one
BASKET_1 = [BasketRow(BRONZER, 3, "83.07€")]
TOTALS_1 = Totals("83.07€", "1.88€", "84.95€")

BASKET_2 = [BasketRow(BRONZER, 3, "83.07€"), BasketRow(GIRL_MEETS_PEARL, 1, "17.83€")]
TOTALS_2 = Totals("100.90€", "1.88€", "102.78€")

BASKET_3 = [
    BasketRow(BRONZER, 3, "83.07€"),
    BasketRow(GIRL_MEETS_PEARL, 1, "17.83€"),
    BasketRow(BELLA_BAMBA, 2, "52.56€"),
]
TOTALS_3 = Totals("153.46€", "1.88€", "155.34€")

BASKET_FINAL = [BasketRow(BRONZER, 3, "83.07€"), BasketRow(BELLA_BAMBA, 2, "52.56€")]
TOTALS_FINAL = Totals("135.63€", "1.88€", "137.51€")

CONFIRMATION_PRODUCTS = [
    ConfirmationRow(BRONZER, "27.69€", 3, "83.07€"),
    ConfirmationRow(BELLA_BAMBA, "26.28€", 2, "52.56€"),
]
ORDER_SUMMARY_PRODUCTS = [
    SummaryRow(BRONZER, "27.69€", 3),
    SummaryRow(BELLA_BAMBA, "26.28€", 2),
]


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region FIXTURES
# ==========================================================================================================

@pytest.fixture
def home_page(logged_in_page: Page) -> HomePage:
    return HomePage(logged_in_page)


@pytest.fixture
def product_page(logged_in_page: Page) -> ProductPage:
    return ProductPage(logged_in_page)


@pytest.fixture
def cart_page(logged_in_page: Page) -> CartPage:
    return CartPage(logged_in_page)


@pytest.fixture
def checkout_confirmation_page(logged_in_page: Page) -> CheckoutConfirmationPage:
    return CheckoutConfirmationPage(logged_in_page)


@pytest.fixture
def order_success_page(logged_in_page: Page) -> OrderSuccessPage:
    return OrderSuccessPage(logged_in_page)


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region HELPERS
# ==========================================================================================================

def open_featured_product(home_page: HomePage, product_page: ProductPage, product_name: str) -> None:
    home_page.open()
    home_page.expect_loaded()
    home_page.open_product("featured", product_name)
    product_page.expect_product_name(product_name)


def expect_basket(cart_page: CartPage, products: list[BasketRow], totals: Totals) -> None:
    """The basket contains exactly these products and the expected totals."""
    cart_page.expect_loaded()
    cart_page.expect_products_count(len(products))
    for row in products:
        cart_page.expect_product_row(row.product, row.quantity, row.line_total)
    cart_page.expect_totals(totals.sub_total, totals.shipping, totals.total)


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region POSITIVE
# ==========================================================================================================

@pytest.mark.purchase
@pytest.mark.e2e
@pytest.mark.positive
def test_purchase_multiple_products_remove_one_confirm_the_order_and_verify_the_empty_basket(
        home_page: HomePage,
        product_page: ProductPage,
        cart_page: CartPage,
        checkout_confirmation_page: CheckoutConfirmationPage,
        order_success_page: OrderSuccessPage,
) -> None:
    # Given: the customer is logged in and has an empty basket
    # NOTE FOR ME: Waluta jest trzymana w sesji, a świeże logowanie przez API zaczyna od domyślnej waluty sklepu,
    # więc euro wybieramy jawnie (tym samym linkiem, którego używa menu walut w sklepie).
    home_page.goto("/?currency=EUR")
    home_page.expect_loaded()
    home_page.expect_logged_in()
    home_page.expect_currency("€")
    # A basket left over from a previous run would break all the sums below
    cart_page.open()
    if cart_page.cart_rows.count():
        cart_page.remove_all_products()
    cart_page.expect_empty_cart()

    # ---- First product: 3 x Skinsheen Bronzer Stick ----
    # When
    open_featured_product(home_page, product_page, BRONZER)
    product_page.set_quantity(3)
    # Then
    product_page.expect_price("27.69€")
    product_page.expect_total_price("83.07€")
    # When
    product_page.add_to_cart()
    cart_page.expect_loaded()
    # Then
    expect_basket(cart_page, BASKET_1, TOTALS_1)

    # ---- Second product: 1 x BeneFit Girl Meets Pearl ----
    # When
    open_featured_product(home_page, product_page, GIRL_MEETS_PEARL)
    product_page.add_to_cart()
    cart_page.expect_loaded()
    # Then
    expect_basket(cart_page, BASKET_2, TOTALS_2)

    # ---- Third product: 2 x Benefit Bella Bamba ----
    # When
    open_featured_product(home_page, product_page, BELLA_BAMBA)
    product_page.set_quantity(2)
    # Then
    product_page.expect_price("26.28€")
    product_page.expect_total_price("52.56€")
    # When
    product_page.add_to_cart()
    cart_page.expect_loaded()
    # Then
    expect_basket(cart_page, BASKET_3, TOTALS_3)

    # ---- Remove the second product ----
    # When
    cart_page.remove_product(GIRL_MEETS_PEARL)
    cart_page.expect_product_not_in_cart(GIRL_MEETS_PEARL)
    # Then
    expect_basket(cart_page, BASKET_FINAL, TOTALS_FINAL)

    # ---- Checkout ----
    # When
    cart_page.click_checkout_bottom()

    # Then: the checkout confirmation contains the expected shipping and payment details
    checkout_confirmation_page.expect_loaded()
    checkout_confirmation_page.expect_shipping_and_payment()
    # And: the checkout confirmation contains these products
    checkout_confirmation_page.expect_products_count(len(CONFIRMATION_PRODUCTS))
    for row in CONFIRMATION_PRODUCTS:
        checkout_confirmation_page.expect_product(row.product, row.unit_price, row.quantity, row.line_total)
    # And: the checkout confirmation totals are correct
    checkout_confirmation_page.expect_totals(*TOTALS_FINAL)
    # And: the order summary contains these products
    checkout_confirmation_page.expect_order_summary_products_count(len(ORDER_SUMMARY_PRODUCTS))
    for row in ORDER_SUMMARY_PRODUCTS:
        checkout_confirmation_page.expect_order_summary_product(row.product, row.quantity, row.unit_price)
    # And: the order summary totals are correct
    checkout_confirmation_page.expect_order_summary_totals(*TOTALS_FINAL)

    # ---- Confirm the order ----
    # When
    checkout_confirmation_page.confirm_order()
    # Then
    order_success_page.expect_order_processed()

    # When
    order_success_page.continue_shopping()
    # Then: the home page is displayed
    home_page.expect_loaded()
    home_page.expect_root_url()
    # When
    home_page.click_cart()
    cart_page.expect_loaded()
    # Then: the basket is empty
    cart_page.expect_empty_cart()

# endregion
# ==========================================================================================================
