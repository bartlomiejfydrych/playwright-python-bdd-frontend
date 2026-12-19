import allure
import pytest
from faker import Faker
from playwright.sync_api import Page

from src.pages.contact_us_page import ContactUsPage

# NOTE FOR ME: Odpowiednik `tests/features/contact_us.feature` + `tests/steps/test_contact_us.py` bez BDD.
# Background -> fixture `contact_us_page` (otwiera stronę), Scenario Outline -> `parametrize`.
# Scenariusze @known_bug są wierszami tych samych `parametrize` co zwykłe przypadki, tylko z `marks=pytest.mark.known_bug`
# (hook w `tests/conftest.py` zamienia ten marker na xfail, więc działa tak samo jak tag w pliku .feature).

fake = Faker("en_GB")

# ==========================================================================================================
# region TEST DATA
# ==========================================================================================================

REQUIRED_FIELDS = ["First name", "Email", "Enquiry"]

INVALID_EMAILS = [
    pytest.param("plainaddress", id="plainaddress"),
    pytest.param("user@", id="missing-domain"),
    pytest.param("@example.com", id="missing-local-part"),
    pytest.param("user@@example.com", id="double-at"),
    # Known bug: the store accepts this value and sends the enquiry (success page)
    pytest.param("user@example,com", id="comma-instead-of-dot", marks=pytest.mark.known_bug),
]

# (label, length) - values of "a" * length
INVALID_LENGTHS = [
    pytest.param("First name", 2, id="first-name-2-chars"),
    pytest.param("Enquiry", 3001, id="enquiry-3001-chars"),
    # Known bugs: the store accepts these values and sends the enquiry (success page)
    pytest.param("First name", 33, id="first-name-33-chars", marks=pytest.mark.known_bug),
    pytest.param("Enquiry", 9, id="enquiry-9-chars", marks=pytest.mark.known_bug),
]


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region FIXTURES
# ==========================================================================================================

@pytest.fixture
def contact_us_page(logged_in_page: Page) -> ContactUsPage:
    """Odpowiednik `Background: Given the customer is logged in and opens the Contact Us page`."""
    contact_us_page = ContactUsPage(logged_in_page)
    contact_us_page.open()
    contact_us_page.expect_logged_in()
    contact_us_page.expect_loaded()
    return contact_us_page


@pytest.fixture
def valid_enquiry() -> dict[str, str]:
    return {
        "first_name": fake.first_name(),
        "email": "contact.us.automation@example.com",
        "enquiry": "This is an automated test enquiry. Please disregard this message.",
    }


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region POSITIVE
# ==========================================================================================================

@pytest.mark.contact_us
@pytest.mark.positive
@pytest.mark.smoke
def test_send_an_enquiry_with_all_fields_filled_in_correctly(
        contact_us_page: ContactUsPage, valid_enquiry: dict[str, str]) -> None:
    with allure.step("Then: the store address and telephone number are correct"):
        contact_us_page.expect_store_contact_details()

    with allure.step("When: the customer fills in the form with valid data and submits the enquiry"):
        contact_us_page.fill_form(**valid_enquiry)
        contact_us_page.click_submit()

    with allure.step("Then: the enquiry success page is displayed"):
        contact_us_page.expect_success_loaded()


@pytest.mark.contact_us
@pytest.mark.positive
def test_reset_a_filled_in_contact_us_form(contact_us_page: ContactUsPage, valid_enquiry: dict[str, str]) -> None:
    with allure.step("Then: the store address and telephone number are correct"):
        contact_us_page.expect_store_contact_details()

    with allure.step("When: the customer fills in the form with valid data"):
        contact_us_page.fill_form(**valid_enquiry)

    with allure.step("Then: the form contains the entered data"):
        contact_us_page.expect_field_values(**valid_enquiry)

    with allure.step("When: the customer resets the form"):
        contact_us_page.click_reset()

    with allure.step("Then: all form fields are empty"):
        contact_us_page.expect_fields_empty()


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region NEGATIVE: required fields
# ==========================================================================================================

@pytest.mark.contact_us
@pytest.mark.negative
@pytest.mark.validation
def test_submit_the_form_with_all_fields_empty(contact_us_page: ContactUsPage) -> None:
    with allure.step("When: the customer submits the form"):
        contact_us_page.click_submit()

    with allure.step("Then: the form remains open and validation errors are displayed for all fields"):
        contact_us_page.expect_form_page_still_open()
        contact_us_page.expect_empty_form_errors()


@pytest.mark.contact_us
@pytest.mark.negative
@pytest.mark.validation
@pytest.mark.parametrize("label", REQUIRED_FIELDS)
def test_submit_the_form_with_one_required_field_empty(
        contact_us_page: ContactUsPage, valid_enquiry: dict[str, str], label: str) -> None:
    field = ContactUsPage.FIELD_BY_LABEL[label]

    with allure.step("When: the form is valid, except one cleared field"):
        contact_us_page.fill_form(**valid_enquiry)
        contact_us_page.fill_field(field, "")
        contact_us_page.click_submit()

    with allure.step("Then: the form remains open and only this field shows the required field error"):
        contact_us_page.expect_form_page_still_open()
        contact_us_page.expect_only_field_error(field, ContactUsPage.EMPTY_FORM_ERRORS[field])


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region NEGATIVE: invalid formats and length limits
# ==========================================================================================================

@pytest.mark.contact_us
@pytest.mark.negative
@pytest.mark.validation
@pytest.mark.parametrize("email", INVALID_EMAILS)
def test_submit_the_form_with_an_invalid_email_address(
        contact_us_page: ContactUsPage, valid_enquiry: dict[str, str], email: str) -> None:
    field = ContactUsPage.FIELD_BY_LABEL["Email"]

    with allure.step("When: the customer fills in the form with an invalid email address and submits it"):
        contact_us_page.fill_form(**valid_enquiry)
        contact_us_page.fill_field(field, email)
        contact_us_page.click_submit()

    with allure.step("Then: the form remains open and only the Email field shows the invalid value error"):
        contact_us_page.expect_form_page_still_open()
        contact_us_page.expect_only_field_error(field, ContactUsPage.INVALID_VALUE_ERRORS[field])


@pytest.mark.contact_us
@pytest.mark.negative
@pytest.mark.validation
@pytest.mark.parametrize(("label", "length"), INVALID_LENGTHS)
def test_submit_the_form_with_a_value_outside_the_allowed_length(
        contact_us_page: ContactUsPage, valid_enquiry: dict[str, str], label: str, length: int) -> None:
    field = ContactUsPage.FIELD_BY_LABEL[label]

    with allure.step("When: the customer fills in the form with a value outside the allowed length and submits it"):
        contact_us_page.fill_form(**valid_enquiry)
        contact_us_page.fill_field(field, "a" * length)
        contact_us_page.click_submit()

    with allure.step("Then: the form remains open and only this field shows the invalid value error"):
        contact_us_page.expect_form_page_still_open()
        contact_us_page.expect_only_field_error(field, ContactUsPage.INVALID_VALUE_ERRORS[field])

# endregion
# ==========================================================================================================
