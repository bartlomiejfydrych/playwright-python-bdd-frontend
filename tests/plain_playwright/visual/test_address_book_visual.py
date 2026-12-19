import allure
import pytest
from pytest_playwright_visual_snapshot.plugin import AssertSnapshot

from src.pages.account.account_dashboard_page import AccountDashboardPage
from src.pages.account.account_manage_address_book_edit_address_page import AccountManageAddressBookEditAddressPage
from src.pages.account.account_manage_address_book_page import AccountManageAddressBookPage

# NOTE FOR ME: Fixture'y i funkcje pomocnicze z `test_address_book.py` (wersja plain) importujemy, bo fixture z innego
# modułu testowego nie jest widoczny bez importu (importowane działają tak samo jak własne). `temporary_address_marker`
# celowo NIE jest importowany, bo niżej mamy jego wersję ze stałą wartością (patrz TEST DATA). `address_cleanup`
# korzysta z fixture'a o tej nazwie, więc automatycznie dostaje wersję ze stałą wartością.
from tests.plain_playwright.functional.test_address_book import (  # noqa: F401
    VALID_ADDRESS,
    account_dashboard_page,
    add_address,
    address_book_page,
    address_book_state,
    address_cleanup,
    address_form_page,
    fill_valid_form,
    with_marker,
)

# NOTE FOR ME: Odpowiednik `tests/features/visual/address_book_visual.feature` + `tests/steps/visual/
# test_address_book_visual.py` bez BDD. Nazwa pliku i nazwy funkcji są takie same jak w BDD, więc wzorce
# (baseline'y) w `tests/snapshots/test_address_book_visual/` są wspólne.

# ==========================================================================================================
# region TEST DATA
# ==========================================================================================================

# NOTE FOR ME: Normalnie marker jest losowy (uuid), ale wtedy imię w adresie zmieniałoby się przy każdym uruchomieniu
# i screeny nigdy by się nie zgadzały. Tu marker jest stały, dzięki temu wygląd wpisu jest zawsze taki sam.
# Limit imienia to 32 znaki.
VISUAL_ADDRESS_MARKER = "VisualAddress"


@pytest.fixture
def temporary_address_marker() -> str:
    return VISUAL_ADDRESS_MARKER


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region FIXTURES (Given)
# ==========================================================================================================

@pytest.fixture
def opened_address_book(
        address_book_page: AccountManageAddressBookPage,
        account_dashboard_page: AccountDashboardPage,
        address_cleanup: None,
) -> None:
    """Given the customer is logged in and opens Manage Address Book from the account dashboard."""
    account_dashboard_page.open()
    account_dashboard_page.expect_loaded()
    account_dashboard_page.open_side_menu_item("Manage Address Book")
    address_book_page.expect_loaded()


@pytest.fixture
def opened_new_address_form(
        address_book_page: AccountManageAddressBookPage,
        address_form_page: AccountManageAddressBookEditAddressPage,
        address_cleanup: None,
) -> None:
    """Given the customer is logged in and opens a new address form."""
    address_book_page.open()
    address_book_page.expect_loaded()
    address_book_page.click_new_address()
    address_form_page.expect_loaded()


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region TESTS
# ==========================================================================================================

@pytest.mark.visual
@pytest.mark.usefixtures("opened_new_address_form")
def test_the_new_address_form_looks_as_expected(
        address_form_page: AccountManageAddressBookEditAddressPage, assert_snapshot: AssertSnapshot) -> None:
    with allure.step("Then: the new address form matches the visual snapshot"):
        address_form_page.expect_form_matches_snapshot(assert_snapshot, "address_form_new")


@pytest.mark.visual
@pytest.mark.usefixtures("opened_new_address_form")
def test_the_validation_error_looks_as_expected(
        address_form_page: AccountManageAddressBookEditAddressPage, assert_snapshot: AssertSnapshot) -> None:
    with allure.step("When: the customer submits the address form with an empty first name"):
        # NOTE FOR ME: Pusty firstname = w formularzu po błędzie nie ma markera, więc wygląd formularza jest stały
        fill_valid_form(address_form_page, {**VALID_ADDRESS, "firstname": ""}, default=False)
        address_form_page.click_continue()

    with allure.step("Then: the validation error alert matches the visual snapshot"):
        address_form_page.expect_error_alert_matches_snapshot(assert_snapshot, "address_form_error_alert")
    with allure.step("And: the address form with the validation error matches the visual snapshot"):
        address_form_page.expect_form_matches_snapshot(assert_snapshot, "address_form_error_first_name")


@pytest.mark.visual
@pytest.mark.usefixtures("opened_address_book")
def test_a_new_address_entry_looks_as_expected(
        address_book_page: AccountManageAddressBookPage,
        address_form_page: AccountManageAddressBookEditAddressPage,
        temporary_address_marker: str,
        assert_snapshot: AssertSnapshot,
) -> None:
    marker = temporary_address_marker

    with allure.step("When: the customer adds a valid non-default address"):
        add_address(address_book_page, address_form_page, with_marker(marker, VALID_ADDRESS))

    with allure.step("Then: the address book confirms the address was successfully inserted"):
        address_book_page.expect_loaded()
        address_book_page.expect_address_inserted_alert()
    with allure.step("And: the new address entry matches the visual snapshot"):
        address_book_page.expect_entry_matches_snapshot(assert_snapshot, marker, "address_entry_new")

        # [CLEANUP] Remove the temporary address
    with allure.step("When: the customer deletes the temporary address"):
        address_book_page.click_delete_address_containing(marker)
    with allure.step("Then: the address book shows the deleted alert"):
        address_book_page.expect_loaded()
        address_book_page.expect_address_deleted_alert()

# endregion
# ==========================================================================================================
