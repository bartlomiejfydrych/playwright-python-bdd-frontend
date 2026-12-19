import dataclasses
import uuid
import warnings
from collections.abc import Iterator

import allure
import pytest
from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import Page

from src.pages.account.account_dashboard_page import AccountDashboardPage
from src.pages.account.account_manage_address_book_edit_address_page import AccountManageAddressBookEditAddressPage
from src.pages.account.account_manage_address_book_page import AccountManageAddressBookPage

# NOTE FOR ME: Odpowiednik `tests/features/address_book.feature` + `tests/steps/test_address_book.py` bez BDD.
# - kroki Given -> fixture'y (użyte przez `@pytest.mark.usefixtures`, gdy test nie potrzebuje ich wartości),
# - kroki When/Then, które się powtarzają -> zwykłe funkcje w regionie HELPERS,
# - Scenario Outline -> `parametrize`, a tokeny `__EMPTY__`, `__LONG_33__` -> zwykłe wartości.

# ==========================================================================================================
# region TEST DATA
# ==========================================================================================================

# NOTE FOR ME: Imię tymczasowego adresu = unikalny znacznik (temporary_address_marker). Po nim znajdujemy nasz adres
# na liście i po nim sprzątamy. Limit imienia to 32 znaki: "AddrTest" + 8 znaków + "Updated" = 23.
VALID_ADDRESS = {
    "firstname": "AddressTest",
    "lastname": "Customer",
    "company": "Automation QA",
    "address_1": "742 Evergreen Terrace",
    "address_2": "Apartment 2",
    "city": "Springfield",
    "postcode": "90210",
    "country": "United States",
    "region": "California",
}
# Every field differs from VALID_ADDRESS (also country and region)
UPDATED_ADDRESS = {
    "firstname": "UpdatedAddress",
    "lastname": "TestCustomer",
    "company": "Updated QA Ltd",
    "address_1": "Unter den Linden 77",
    "address_2": "Suite 10",
    "city": "Berlin",
    "postcode": "10117",
    "country": "Germany",
    "region": "Berlin",
}

UPDATED_SUFFIX = "Updated"

# (case, field, value): the same rows as in the Examples tables of the feature file
INVALID_ADDRESS_VALUES = [
    pytest.param("firstname", "", id="empty first name"),
    pytest.param("firstname", "a" * 33, id="first name too long"),
    pytest.param("lastname", "", id="empty last name"),
    pytest.param("lastname", "a" * 33, id="last name too long"),
    pytest.param("address_1", "", id="empty address line"),
    pytest.param("address_1", "ab", id="address line too short"),
    pytest.param("address_1", "a" * 129, id="address line too long"),
    pytest.param("city", "", id="empty city"),
    pytest.param("city", "ab", id="city too short"),
    pytest.param("city", "a" * 129, id="city too long"),
    pytest.param("postcode", "", id="empty postcode"),
    pytest.param("postcode", "1", id="postcode too short"),
    pytest.param("postcode", "1" * 11, id="postcode too long"),
    pytest.param("zone_id", "", id="region not selected"),  # "zone_id" = the region dropdown
]

# Subset used when EDITING an address (the same as in the feature file)
INVALID_ADDRESS_EDIT_VALUES = [
    pytest.param("firstname", "", id="empty first name"),
    pytest.param("lastname", "a" * 33, id="last name too long"),
    pytest.param("address_1", "ab", id="address line too short"),
    pytest.param("city", "a" * 129, id="city too long"),
    pytest.param("postcode", "1", id="postcode too short"),
    pytest.param("zone_id", "", id="region not selected"),
]


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region STATE AND FIXTURES
# ==========================================================================================================

@dataclasses.dataclass
class AddressBookState:
    """What the test remembered about the address book before it changed anything."""
    originals: dict[str, list[str]] = dataclasses.field(default_factory=dict)  # first line (name) -> all lines
    default_marker: str | None = None  # first line of the original default address
    count_before: int = 0


@pytest.fixture
def address_book_state() -> AddressBookState:
    return AddressBookState()


@pytest.fixture
def temporary_address_marker() -> str:
    return f"AddrTest{uuid.uuid4().hex[:8]}"


@pytest.fixture
def address_book_page(logged_in_page: Page) -> AccountManageAddressBookPage:
    return AccountManageAddressBookPage(logged_in_page)


@pytest.fixture
def address_form_page(logged_in_page: Page) -> AccountManageAddressBookEditAddressPage:
    return AccountManageAddressBookEditAddressPage(logged_in_page)


@pytest.fixture
def account_dashboard_page(logged_in_page: Page) -> AccountDashboardPage:
    return AccountDashboardPage(logged_in_page)


@pytest.fixture
def address_cleanup(
        address_book_page: AccountManageAddressBookPage,
        address_form_page: AccountManageAddressBookEditAddressPage,
        address_book_state: AddressBookState,
        temporary_address_marker: str,
) -> Iterator[None]:
    """
    [CLEANUP] Safety net for tests that failed halfway:
    1. makes the original default address default again (otherwise the temporary default can't be deleted),
    2. deletes the temporary address (its name starts with the marker both before and after the edit).
    Only browser/assertion errors are reported as warnings; programming errors (AttributeError etc.) are raised.
    """
    yield
    marker = temporary_address_marker
    default_marker = address_book_state.default_marker
    try:
        address_book_page.open()
        address_book_page.expect_loaded()

        if (default_marker
                and address_book_page.entry_containing(default_marker).count() == 1
                and address_book_page.has_delete_button_containing(default_marker)):
            address_book_page.click_edit_address_containing(default_marker)
            address_form_page.expect_loaded_for_edit()
            address_form_page.fill_form(default=True)
            address_form_page.click_continue()
            address_book_page.expect_loaded()

        for _ in range(3):
            if address_book_page.entry_containing(marker).count() == 0:
                break
            if not address_book_page.has_delete_button_containing(marker):
                warnings.warn(f"Address-book cleanup: '{marker}' is still the default address", stacklevel=2)
                break
            address_book_page.click_delete_address_containing(marker)
            address_book_page.expect_loaded()
    except (PlaywrightError, AssertionError) as exc:
        warnings.warn(f"Address-book cleanup was incomplete: {exc}", stacklevel=2)


# --------------------------------------------------------------------
# Preconditions (Given). Each next one builds on the previous fixture.
# --------------------------------------------------------------------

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
def remembered_addresses(
        opened_address_book: None,
        address_book_page: AccountManageAddressBookPage,
        address_book_state: AddressBookState,
) -> None:
    """And the original address book entries are remembered."""
    state = address_book_state
    state.count_before = address_book_page.addresses_count()
    for index in range(state.count_before):
        lines = address_book_page.address_lines(index)
        assert lines, f"Address #{index} has no text lines"
        name = lines[0]
        assert name not in state.originals, f"Two addresses share the name '{name}' - they can't be told apart"
        state.originals[name] = lines
        # The default address is the one without the Delete button
        if not address_book_page.entry_delete_button(index).count():
            state.default_marker = name


@pytest.fixture
def temporary_address(
        remembered_addresses: None,
        address_book_page: AccountManageAddressBookPage,
        address_form_page: AccountManageAddressBookEditAddressPage,
        temporary_address_marker: str,
) -> str:
    """And the customer has a temporary non-default address. Returns its marker (the first name)."""
    add_address(address_book_page, address_form_page, with_marker(temporary_address_marker, VALID_ADDRESS))
    address_book_page.expect_loaded()
    address_book_page.expect_address_inserted_alert()
    return temporary_address_marker


@pytest.fixture
def new_address_form(
        address_book_page: AccountManageAddressBookPage,
        address_form_page: AccountManageAddressBookEditAddressPage,
        address_book_state: AddressBookState,
        address_cleanup: None,
) -> None:
    """Given the customer is logged in and opens a new address form."""
    address_book_page.open()
    address_book_page.expect_loaded()
    address_book_state.count_before = address_book_page.addresses_count()
    address_book_page.click_new_address()
    address_form_page.expect_loaded()


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region HELPERS
# ==========================================================================================================

def with_marker(marker: str, base: dict[str, str], suffix: str = "") -> dict[str, str]:
    return {**base, "firstname": marker + suffix}


def expected_values(values: dict[str, str]) -> list[str]:
    """Texts that must appear in the listed address (order-agnostic, see expect_address_contains)."""
    return [
        f"{values['firstname']} {values['lastname']}", values["company"], values["address_1"],
        values["address_2"], values["city"], values["region"], values["postcode"], values["country"],
    ]


def fill_valid_form(
        form: AccountManageAddressBookEditAddressPage,
        values: dict[str, str],
        default: bool = False,
) -> None:
    form.fill_form(
        first_name=values["firstname"], last_name=values["lastname"], company=values["company"],
        address_1=values["address_1"], address_2=values["address_2"], city=values["city"],
        postcode=values["postcode"], country=values["country"], region=values["region"], default=default,
    )


def set_field(form: AccountManageAddressBookEditAddressPage, field: str, value: str) -> None:
    if field == "zone_id":
        form.clear_region()
    else:
        form.fill_field(field, value)


def add_address(
        book: AccountManageAddressBookPage,
        form: AccountManageAddressBookEditAddressPage,
        values: dict[str, str],
        default: bool = False,
) -> None:
    book.click_new_address()
    form.expect_loaded()
    fill_valid_form(form, values, default=default)
    form.click_continue()


def edit_address(
        book: AccountManageAddressBookPage,
        form: AccountManageAddressBookEditAddressPage,
        marker: str,
        values: dict[str, str],
) -> None:
    book.click_edit_address_containing(marker)
    form.expect_loaded_for_edit()
    fill_valid_form(form, values, default=False)
    form.click_continue()


def original_default_marker(state: AddressBookState) -> str:
    assert state.default_marker, "The original default address was not captured."
    return state.default_marker


def restore_original_default(
        book: AccountManageAddressBookPage,
        form: AccountManageAddressBookEditAddressPage,
        state: AddressBookState,
) -> None:
    book.click_edit_address_containing(original_default_marker(state))
    form.expect_loaded_for_edit()
    form.fill_form(default=True)
    form.click_continue()
    book.expect_loaded()


def expect_original_addresses_unchanged(book: AccountManageAddressBookPage, state: AddressBookState) -> None:
    assert state.originals, "The original addresses were not captured."
    for name, lines in state.originals.items():
        book.expect_address_listed(name)
        book.expect_address_lines_containing(name, lines)


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region POSITIVE
# ==========================================================================================================

@pytest.mark.address_book
@pytest.mark.positive
@pytest.mark.usefixtures("remembered_addresses")
def test_add_edit_and_delete_a_non_default_address(
        address_book_page: AccountManageAddressBookPage,
        address_form_page: AccountManageAddressBookEditAddressPage,
        address_book_state: AddressBookState,
        temporary_address_marker: str,
) -> None:
    marker = temporary_address_marker
    state = address_book_state

    with allure.step("When: the customer adds a valid non-default address"):
        added = with_marker(marker, VALID_ADDRESS)
        add_address(address_book_page, address_form_page, added)

    with allure.step("Then: the address book shows the inserted alert and the original addresses are unchanged"):
        address_book_page.expect_loaded()
        address_book_page.expect_address_inserted_alert()
        expect_original_addresses_unchanged(address_book_page, state)
        address_book_page.expect_addresses_count(state.count_before + 1)
        address_book_page.expect_address_listed(marker)
        address_book_page.expect_address_contains(marker, expected_values(added))

    with allure.step("When: the customer edits the new address with different valid details"):
        updated = with_marker(marker, UPDATED_ADDRESS, UPDATED_SUFFIX)
        edit_address(address_book_page, address_form_page, marker, updated)

    with allure.step("Then: the address book shows the updated alert and the original addresses are unchanged"):
        address_book_page.expect_loaded()
        address_book_page.expect_address_updated_alert()
        expect_original_addresses_unchanged(address_book_page, state)
        address_book_page.expect_addresses_count(state.count_before + 1)
        address_book_page.expect_address_listed(marker + UPDATED_SUFFIX)
        address_book_page.expect_address_contains(marker, expected_values(updated))
        # None of the old details may be left behind
        address_book_page.expect_address_not_listed(VALID_ADDRESS["address_1"])

        # The store makes an edited address the default one (see the known_bug test), so the original
        # default address has to be restored before the temporary address can be deleted
    with allure.step("When: the original default address is restored and the temporary address is deleted"):
        restore_original_default(address_book_page, address_form_page, state)
        # [CLEANUP] Remove the temporary address
        address_book_page.click_delete_address_containing(marker)

    with allure.step("Then: the address book shows the deleted alert and the original addresses are unchanged"):
        address_book_page.expect_loaded()
        address_book_page.expect_address_deleted_alert()
        expect_original_addresses_unchanged(address_book_page, state)
        address_book_page.expect_addresses_count(state.count_before)
        # The marker is a prefix of the name both before and after the edit
        address_book_page.expect_address_not_listed(marker)


@pytest.mark.address_book
@pytest.mark.positive
@pytest.mark.usefixtures("remembered_addresses")
def test_the_only_saved_address_remains_default_when_edited_to_no(
        address_book_page: AccountManageAddressBookPage,
        address_form_page: AccountManageAddressBookEditAddressPage,
) -> None:
    with allure.step("Given: the account has exactly one address"):
        assert address_book_page.addresses_count() == 1, (
            "This test requires an account with exactly one saved address (is there a leftover from another test?)."
        )

    with allure.step("When: the customer edits the only address and sets Default Address to \"No\""):
        address_book_page.click_edit_address(0)
        address_form_page.expect_loaded_for_edit()
        address_form_page.fill_form(default=False)
        address_form_page.click_continue()
        address_book_page.expect_loaded()
    with allure.step("And: opens the only address for editing again"):
        address_book_page.click_edit_address(0)
        address_form_page.expect_loaded()

    with allure.step("Then: Default Address is still set to \"Yes\""):
        address_form_page.expect_default_address(True)


@pytest.mark.address_book
@pytest.mark.positive
@pytest.mark.usefixtures("remembered_addresses")
def test_a_default_address_cannot_be_deleted(
        address_book_page: AccountManageAddressBookPage,
        address_form_page: AccountManageAddressBookEditAddressPage,
        address_book_state: AddressBookState,
        temporary_address_marker: str,
) -> None:
    marker = temporary_address_marker
    state = address_book_state

    with allure.step("When: the customer adds a valid default address"):
        add_address(address_book_page, address_form_page, with_marker(marker, VALID_ADDRESS), default=True)

    with allure.step("Then: the address book shows the inserted alert"):
        address_book_page.expect_loaded()
        address_book_page.expect_address_inserted_alert()
    with allure.step("And: the new address has no Delete button"):
        address_book_page.expect_address_listed(marker)
        address_book_page.expect_no_delete_button(marker)
    with allure.step("And: the original default address has a Delete button"):
        address_book_page.expect_delete_button_visible(original_default_marker(state))

        # [CLEANUP] Restore the original address as default and remove the temporary address
        restore_original_default(address_book_page, address_form_page, state)
        address_book_page.click_delete_address_containing(marker)

    with allure.step("Then: the address book shows the deleted alert and the address is no longer listed"):
        address_book_page.expect_loaded()
        address_book_page.expect_address_deleted_alert()
        address_book_page.expect_address_not_listed(marker)
        expect_original_addresses_unchanged(address_book_page, state)
        address_book_page.expect_addresses_count(state.count_before)


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region NEGATIVE
# ==========================================================================================================

@pytest.mark.address_book
@pytest.mark.negative
@pytest.mark.known_bug
def test_editing_a_non_default_address_keeps_it_non_default(
        temporary_address: str,
        address_book_page: AccountManageAddressBookPage,
        address_form_page: AccountManageAddressBookEditAddressPage,
        address_book_state: AddressBookState,
) -> None:
    marker = temporary_address

    with allure.step("When: the customer edits only the first name of the temporary address"):
        address_book_page.click_edit_address_containing(marker)
        address_form_page.expect_loaded_for_edit()
        address_form_page.fill_form(first_name=marker + "Edited", default=False)
        address_form_page.click_continue()

    with allure.step("Then: the address book shows the updated alert"):
        address_book_page.expect_loaded()
        address_book_page.expect_address_updated_alert()
    with allure.step("And: the new address has a Delete button"):
        address_book_page.expect_delete_button_visible(marker)
    with allure.step("And: the original default address has no Delete button"):
        address_book_page.expect_no_delete_button(original_default_marker(address_book_state))


@pytest.mark.address_book
@pytest.mark.negative
@pytest.mark.validation
@pytest.mark.usefixtures("new_address_form")
@pytest.mark.parametrize(("field", "value"), INVALID_ADDRESS_VALUES)
def test_invalid_values_are_rejected_when_adding_an_address(
        address_book_page: AccountManageAddressBookPage,
        address_form_page: AccountManageAddressBookEditAddressPage,
        address_book_state: AddressBookState,
        temporary_address_marker: str,
        field: str,
        value: str,
) -> None:
    with allure.step("When: all required fields are valid except one, and the form is submitted"):
        fill_valid_form(address_form_page, with_marker(temporary_address_marker, VALID_ADDRESS), default=False)
        set_field(address_form_page, field, value)
        address_form_page.click_continue()

    with allure.step("Then: the address form stays open with an error alert"):
        address_form_page.expect_loaded()
        address_form_page.expect_error_alert()
    with allure.step("And: it displays the validation error for the field"):
        address_form_page.expect_field_validation_error(field)
    with allure.step("And: the address was not saved"):
        address_book_page.open()
        address_book_page.expect_loaded()
        address_book_page.expect_addresses_count(address_book_state.count_before)


@pytest.mark.address_book
@pytest.mark.negative
@pytest.mark.validation
@pytest.mark.parametrize(("field", "value"), INVALID_ADDRESS_EDIT_VALUES)
def test_invalid_values_are_rejected_when_editing_an_address(
        temporary_address: str,
        address_book_page: AccountManageAddressBookPage,
        address_form_page: AccountManageAddressBookEditAddressPage,
        address_book_state: AddressBookState,
        field: str,
        value: str,
) -> None:
    marker = temporary_address

    with allure.step("When: the customer opens the temporary address, changes only one field and submits the form"):
        address_book_page.click_edit_address_containing(marker)
        address_form_page.expect_loaded_for_edit()
        set_field(address_form_page, field, value)
        address_form_page.click_continue()

    with allure.step("Then: the address form stays open with an error alert"):
        address_form_page.expect_loaded()
        address_form_page.expect_error_alert()
    with allure.step("And: it displays the validation error for the field"):
        address_form_page.expect_field_validation_error(field)
    with allure.step("And: the temporary address keeps its original details"):
        address_book_page.open()
        address_book_page.expect_loaded()
        address_book_page.expect_address_contains(marker, expected_values(with_marker(marker, VALID_ADDRESS)))
    with allure.step("And: the original addresses are unchanged"):
        expect_original_addresses_unchanged(address_book_page, address_book_state)

# endregion
# ==========================================================================================================
