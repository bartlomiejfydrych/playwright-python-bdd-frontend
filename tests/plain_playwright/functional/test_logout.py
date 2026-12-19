from collections.abc import Callable, Iterator
from typing import NamedTuple

import allure
import pytest
from playwright.sync_api import Page, Playwright

from src.api.auth import login_via_api
from src.configuration.config import get_account_login_name, get_account_password
from src.pages.account.account_dashboard_page import AccountDashboardPage
from src.pages.cart_page import CartPage
from src.pages.home_page import HomePage
from src.pages.login_page import LoginPage
from src.pages.logout_page import LogoutPage
from src.pages.product_page import ProductPage

# NOTE FOR ME: Odpowiednik `tests/features/logout.feature` + `tests/steps/test_logout.py` bez BDD.
# Scenario Outline -> `parametrize`, tabelki z produktami (datatable) -> zwykła lista słowników,
# Given -> fixture albo kroki na początku testu.

# ==========================================================================================================
# region TEST DATA
# ==========================================================================================================

# Ways of logging out: label -> action on the (logged-in) Account Dashboard
LOGOUT_METHODS: dict[str, Callable[[AccountDashboardPage], None]] = {
    "Account Dashboard side menu: Logoff": lambda page: page.click_logoff(),
    "ACCOUNT menu: LOGOUT": lambda page: page.click_logout_from_account_menu(),
    "welcome message menu: Logoff": lambda page: page.click_logoff_from_welcome_menu(),
    "footer: Logoff": lambda page: page.click_logoff_from_footer(),
}


class BasketItem(NamedTuple):
    product: str
    quantity: int


# One source of truth for adding the products and for verifying the basket afterwards
BASKET_PRODUCTS = [
    BasketItem("Skinsheen Bronzer Stick", 3),
    BasketItem("Benefit Bella Bamba", 2),
]


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region FIXTURES
# ==========================================================================================================

@pytest.fixture
def own_session_page(playwright: Playwright, base_url: str, new_context, auth_session) -> Iterator[Page]:
    """
    A page logged in with its OWN session (a separate API login for every test).

    NOTE FOR ME: NIE używamy tu `logged_in_page`, bo ten korzysta z sesji współdzielonej przez wszystkie testy
    (`auth_session`). Wylogowanie kończy sesję po stronie serwera, więc mogłoby wylogować kolejne testy.
    """
    state = login_via_api(playwright, base_url)
    yield new_context(storage_state=state).new_page()

    # Safeguard: if the server ended ALL sessions of the account, refresh the shared one for the following tests
    # (when it did not, this is just one extra API request)
    auth_session.refresh()


@pytest.fixture
def account_dashboard_page(own_session_page: Page) -> AccountDashboardPage:
    return AccountDashboardPage(own_session_page)


@pytest.fixture
def logout_page(own_session_page: Page) -> LogoutPage:
    return LogoutPage(own_session_page)


@pytest.fixture
def home_page(own_session_page: Page) -> HomePage:
    return HomePage(own_session_page)


@pytest.fixture
def login_page(own_session_page: Page) -> LoginPage:
    return LoginPage(own_session_page)


@pytest.fixture
def product_page(own_session_page: Page) -> ProductPage:
    return ProductPage(own_session_page)


@pytest.fixture
def cart_page(own_session_page: Page) -> CartPage:
    return CartPage(own_session_page)


@pytest.fixture
def opened_account_dashboard(account_dashboard_page: AccountDashboardPage) -> AccountDashboardPage:
    """Given the customer is logged in and is on the Account Dashboard."""
    account_dashboard_page.open()
    account_dashboard_page.expect_loaded()
    account_dashboard_page.expect_logged_in()
    return account_dashboard_page


@pytest.fixture
def basket_cleanup(
        own_session_page: Page, playwright: Playwright, base_url: str, new_context
) -> Iterator[None]:
    """
    Empties the basket after the test, even when it failed halfway (e.g. while logged out).

    NOTE FOR ME: Sprzątamy przez NOWE logowanie API, bo `own_session_page` może być w tym momencie wylogowana.
    Zależność od `own_session_page` gwarantuje, że ta fixture kończy się PRZED jej `auth_session.refresh()`.
    """
    yield
    state = login_via_api(playwright, base_url)
    cart = CartPage(new_context(storage_state=state).new_page())
    cart.open()
    if cart.cart_rows.count():
        cart.remove_all_products()
    cart.expect_empty_cart()


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region HELPERS
# ==========================================================================================================

def expect_basket_contains(cart_page: CartPage, products: list[BasketItem]) -> None:
    cart_page.expect_loaded()
    cart_page.expect_products_count(len(products))
    for row in products:
        cart_page.expect_product_in_cart(row.product)
        cart_page.expect_quantity(row.product, row.quantity)


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region POSITIVE
# ==========================================================================================================

@pytest.mark.logout
@pytest.mark.positive
@pytest.mark.smoke
@pytest.mark.parametrize("method", list(LOGOUT_METHODS))
def test_log_out_using_every_available_method(
        opened_account_dashboard: AccountDashboardPage,
        logout_page: LogoutPage,
        home_page: HomePage,
        method: str,
) -> None:
    with allure.step("When: the customer logs out using the given method"):
        LOGOUT_METHODS[method](opened_account_dashboard)

    with allure.step("Then: the Account Logout page is displayed with the confirmation messages"):
        logout_page.expect_logout_confirmed()

    with allure.step("When: the customer clicks Continue on the Account Logout page"):
        logout_page.click_continue()

    with allure.step("Then: the home page is displayed in the logged-out state (Continue leads to the store root)"):
        home_page.expect_root_url()
        home_page.expect_loaded()
        home_page.expect_logged_out()

    with allure.step("When: the customer hovers over the ACCOUNT menu"):
        home_page.hover_account_menu()

    with allure.step("Then: the LOGIN option is displayed and the LOGOUT option is not"):
        home_page.expect_login_link_visible()
        home_page.expect_logout_link_absent()


@pytest.mark.logout
@pytest.mark.positive
@pytest.mark.cart
@pytest.mark.usefixtures("basket_cleanup")
def test_basket_contents_are_restored_after_logging_out_and_logging_back_in(
        home_page: HomePage,
        product_page: ProductPage,
        cart_page: CartPage,
        account_dashboard_page: AccountDashboardPage,
        logout_page: LogoutPage,
        login_page: LoginPage,
) -> None:
    with allure.step("Given: the customer is logged in and has an empty basket"):
        home_page.open()
        home_page.expect_loaded()
        home_page.expect_logged_in()
        # A basket left over from a previous run would break the checks below
        cart_page.open()
        if cart_page.cart_rows.count():
            cart_page.remove_all_products()
        cart_page.expect_empty_cart()

    with allure.step("When: the customer adds the featured products to the basket"):
        for row in BASKET_PRODUCTS:
            home_page.open()
            home_page.expect_loaded()
            home_page.open_product("featured", row.product)
            product_page.expect_product_name(row.product)
            product_page.add_to_cart(row.quantity)
            cart_page.expect_loaded()

    with allure.step("Then: the basket contains these products"):
        expect_basket_contains(cart_page, BASKET_PRODUCTS)

    with allure.step("When: the customer logs out using the ACCOUNT menu"):
        LOGOUT_METHODS["ACCOUNT menu: LOGOUT"](account_dashboard_page)

    with allure.step("Then: the Account Logout page is displayed with the confirmation messages"):
        logout_page.expect_logout_confirmed()

    with allure.step("When: the customer logs in again with the configured credentials"):
        login_page.open()
        login_page.login(get_account_login_name(), get_account_password())

    with allure.step("Then: the customer is logged in"):
        login_page.expect_logged_in()

    with allure.step("When: the customer opens the basket"):
        cart_page.click_cart()
        cart_page.expect_loaded()

    with allure.step("Then: the basket contains the same products"):
        expect_basket_contains(cart_page, BASKET_PRODUCTS)


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region SECURITY
# ==========================================================================================================

@pytest.mark.logout
@pytest.mark.security
def test_account_pages_are_not_accessible_after_logging_out(
        opened_account_dashboard: AccountDashboardPage,
        logout_page: LogoutPage,
        login_page: LoginPage,
) -> None:
    with allure.step("When: the customer logs out using the Account Dashboard side menu"):
        LOGOUT_METHODS["Account Dashboard side menu: Logoff"](opened_account_dashboard)

    with allure.step("Then: the Account Logout page is displayed with the confirmation messages"):
        logout_page.expect_logout_confirmed()

    with allure.step("When: the customer opens the Account Dashboard directly"):
        opened_account_dashboard.open()

    with allure.step("Then: the Login page is displayed"):
        login_page.expect_loaded()


@pytest.mark.logout
@pytest.mark.security
def test_browser_back_button_does_not_bring_back_the_account_after_logging_out(
        opened_account_dashboard: AccountDashboardPage,
        logout_page: LogoutPage,
        login_page: LoginPage,
) -> None:
    with allure.step("When: the customer logs out using the Account Dashboard side menu"):
        LOGOUT_METHODS["Account Dashboard side menu: Logoff"](opened_account_dashboard)

    with allure.step("Then: the Account Logout page is displayed with the confirmation messages"):
        logout_page.expect_logout_confirmed()

    with allure.step("When: the customer goes back in the browser"):
        logout_page.go_back()

    with allure.step("Then: the Login page is displayed and the customer is not logged in"):
        login_page.expect_loaded()
        login_page.expect_logged_out()

# endregion
# ==========================================================================================================
