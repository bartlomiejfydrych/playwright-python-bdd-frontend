import re

import allure
import pytest
from faker import Faker
from playwright.sync_api import Page, expect

from src.configuration import config
from src.pages.account.account_success_page import AccountSuccessPage
from src.pages.register_page import RegisterPage

# NOTE FOR ME: Odpowiednik `tests/features/register.feature` + `tests/steps/test_register.py` bez BDD.
# Background -> fixture `register_page`, Scenario Outline -> `parametrize`. W pliku .feature pola były nazwane
# etykietami ("First Name") i tłumaczone słownikiem LABEL_TO_FIELD. Tu parametry mają od razu nazwy pól
# (id formularza to AccountFrm_<nazwa>), a czytelność w raporcie dają `id=` w `pytest.param`.
# Trzy outline'y z błędnymi wartościami (e-mail, długości, znaki w loginie) są jedną parametryzacją `INVALID_VALUES`.

fake = Faker("en_GB")

# ==========================================================================================================
# region TEST DATA
# ==========================================================================================================

REQUIRED_FIELDS = [
    pytest.param("firstname", id="first-name"),
    pytest.param("lastname", id="last-name"),
    pytest.param("email", id="e-mail"),
    pytest.param("address_1", id="address-1"),
    pytest.param("city", id="city"),
    pytest.param("zone_id", id="region"),  # "zone_id" = the region dropdown
    pytest.param("postcode", id="zip-code"),
    pytest.param("loginname", id="login-name"),
    pytest.param("password", id="password"),
]

# (field, value): invalid e-mails, values outside the allowed length ("a" * N) and forbidden login name characters
INVALID_VALUES = [
    # e-mail format
    pytest.param("email", "plainaddress", id="email-plainaddress"),
    pytest.param("email", "user@", id="email-missing-domain"),
    pytest.param("email", "@example.com", id="email-missing-local-part"),
    pytest.param("email", "user@@example.com", id="email-double-at"),
    pytest.param("email", "user@example,com", id="email-comma-instead-of-dot"),
    # length limits
    pytest.param("firstname", "a" * 33, id="first-name-33-chars"),
    pytest.param("lastname", "a" * 33, id="last-name-33-chars"),
    pytest.param("address_1", "a" * 2, id="address-1-2-chars"),
    pytest.param("address_1", "a" * 129, id="address-1-129-chars"),
    pytest.param("city", "a" * 2, id="city-2-chars"),
    pytest.param("city", "a" * 129, id="city-129-chars"),
    pytest.param("postcode", "a" * 2, id="zip-code-2-chars"),
    pytest.param("loginname", "a" * 4, id="login-name-4-chars"),
    pytest.param("loginname", "a" * 65, id="login-name-65-chars"),
    pytest.param("password", "a" * 3, id="password-3-chars"),
    pytest.param("password", "a" * 21, id="password-21-chars"),
    # forbidden characters in the login name
    pytest.param("loginname", "user name", id="login-name-space"),
    pytest.param("loginname", "user@name", id="login-name-at-sign"),
    pytest.param("loginname", "user!name", id="login-name-exclamation-mark"),
    pytest.param("loginname", "użytkownik", id="login-name-polish-letters"),
]


def build_valid_user() -> dict[str, str]:
    """Random, valid data of a new customer (e-mail, login and password come from RegisterPage generators)."""
    return {
        "first_name": fake.first_name(),
        "last_name": fake.last_name(),
        "email": RegisterPage.generate_email(),
        "telephone": fake.phone_number(),
        "fax": fake.phone_number(),
        "company": fake.company(),
        "address_1": fake.street_address(),
        "address_2": fake.secondary_address(),
        "city": fake.city(),
        "postcode": fake.postcode(),
        "country": "United Kingdom",
        "region": "Greater London",
        "login_name": RegisterPage.generate_login_name(),
        "password": RegisterPage.generate_password(),
    }


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region FIXTURES
# ==========================================================================================================

@pytest.fixture
def register_page(page: Page) -> RegisterPage:
    """Odpowiednik `Background: Given the registration page is open`."""
    register_page = RegisterPage(page)
    register_page.goto()
    register_page.expect_loaded()
    return register_page


@pytest.fixture
def valid_user() -> dict[str, str]:
    return build_valid_user()


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region HELPERS
# ==========================================================================================================

def fill_required_fields(register_page: RegisterPage, user: dict[str, str]) -> None:
    register_page.fill_personal_details(user["first_name"], user["last_name"], user["email"])
    register_page.fill_address(
        user["address_1"], user["city"], user["postcode"], user["country"], user["region"],
    )
    register_page.fill_login_details(user["login_name"], user["password"])


def fill_optional_fields(register_page: RegisterPage, user: dict[str, str]) -> None:
    register_page.telephone_input.fill(user["telephone"])
    register_page.fax_input.fill(user["fax"])
    register_page.company_input.fill(user["company"])
    register_page.address_2_input.fill(user["address_2"])


def set_field(register_page: RegisterPage, name: str, value: str) -> None:
    if name == "zone_id":
        # "--- Please Select ---" has value FALSE
        if value == "":
            register_page.region_select.select_option(value="FALSE")
        else:
            register_page.select_region(value)
    else:
        register_page.field(name).fill(value)
        # Changing the password alone would also trigger the "confirm" error - keep both in sync
        if name == "password":
            register_page.password_confirm_input.fill(value)


def submit_with_privacy_policy_accepted(register_page: RegisterPage) -> None:
    register_page.accept_privacy_policy()
    register_page.click_continue()


def expect_registration_page_still_open(register_page: RegisterPage) -> None:
    expect(register_page.page).to_have_url(re.compile(r"rt=account/create"))
    register_page.expect_loaded()


def expect_errors_under_all_required_fields(register_page: RegisterPage) -> None:
    for name, message in RegisterPage.ERRORS.items():
        register_page.expect_field_error(name, message)
    expect(register_page.invalid_form_groups).to_have_count(len(RegisterPage.ERRORS))


def expect_only_field_rejected(register_page: RegisterPage, name: str) -> None:
    """Shared "Then" steps of the tests that break exactly one field."""
    expect_registration_page_still_open(register_page)
    register_page.expect_field_error(name, RegisterPage.ERRORS[name])
    assert register_page.fields_with_errors() == [name]


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region POSITIVE
# ==========================================================================================================

@pytest.mark.positive
def test_register_a_new_account_with_the_whole_form_filled_in(
        register_page: RegisterPage, valid_user: dict[str, str]) -> None:
    with allure.step("When: the user fills in all registration fields and subscribes to the newsletter"):
        fill_required_fields(register_page, valid_user)
        fill_optional_fields(register_page, valid_user)
        register_page.subscribe_newsletter(True)
        submit_with_privacy_policy_accepted(register_page)

    with allure.step("Then: the account created page is displayed"):
        AccountSuccessPage(register_page.page).expect_loaded()


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region NEGATIVE: empty form / privacy policy
# ==========================================================================================================

@pytest.mark.negative
@pytest.mark.validation
def test_submit_an_empty_form_with_the_privacy_policy_accepted(register_page: RegisterPage) -> None:
    with allure.step("When: the user submits the form with the privacy policy accepted"):
        submit_with_privacy_policy_accepted(register_page)

    with allure.step("Then: the registration page stays open with errors under all required fields"):
        expect_registration_page_still_open(register_page)
        expect_errors_under_all_required_fields(register_page)
    with allure.step("And: all required field errors are also listed in the alert"):
        for message in RegisterPage.ERRORS.values():
            register_page.expect_error_alert(message)


@pytest.mark.negative
@pytest.mark.validation
def test_submit_an_empty_form_without_accepting_the_privacy_policy(register_page: RegisterPage) -> None:
    with allure.step("When: the user submits the empty form"):
        register_page.click_continue()

    with allure.step("Then: the registration page stays open with the privacy policy error and errors under all required fields"):
        expect_registration_page_still_open(register_page)
        register_page.expect_privacy_policy_error()
        expect_errors_under_all_required_fields(register_page)


@pytest.mark.negative
@pytest.mark.validation
def test_submit_a_valid_form_without_accepting_the_privacy_policy(
        register_page: RegisterPage, valid_user: dict[str, str]) -> None:
    with allure.step("When: the user fills in the required fields and submits without accepting the privacy policy"):
        fill_required_fields(register_page, valid_user)
        register_page.click_continue()

    with allure.step("Then: the registration page stays open with the privacy policy error only"):
        expect_registration_page_still_open(register_page)
        register_page.expect_privacy_policy_error()
        register_page.expect_no_field_errors()


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region NEGATIVE: required fields and invalid values
# ==========================================================================================================

@pytest.mark.negative
@pytest.mark.validation
@pytest.mark.parametrize("name", REQUIRED_FIELDS)
def test_submit_the_form_with_one_required_field_left_empty(
        register_page: RegisterPage, valid_user: dict[str, str], name: str) -> None:
    with allure.step("When: the user clears one required field and submits the form"):
        fill_required_fields(register_page, valid_user)
        set_field(register_page, name, "")
        submit_with_privacy_policy_accepted(register_page)

    with allure.step("Then: only this field is rejected"):
        expect_only_field_rejected(register_page, name)


@pytest.mark.negative
@pytest.mark.validation
@pytest.mark.parametrize(("name", "value"), INVALID_VALUES)
def test_submit_the_form_with_an_invalid_value(
        register_page: RegisterPage, valid_user: dict[str, str], name: str, value: str) -> None:
    with allure.step("When: the user enters an invalid value in one field and submits the form"):
        fill_required_fields(register_page, valid_user)
        set_field(register_page, name, value)
        submit_with_privacy_policy_accepted(register_page)

    with allure.step("Then: only this field is rejected"):
        expect_only_field_rejected(register_page, name)


@pytest.mark.negative
@pytest.mark.validation
def test_submit_the_form_with_a_password_confirmation_that_does_not_match(
        register_page: RegisterPage, valid_user: dict[str, str]) -> None:
    with allure.step("When: the user enters a different password confirmation and submits the form"):
        fill_required_fields(register_page, valid_user)
        register_page.field("confirm").fill("DifferentPass1")
        submit_with_privacy_policy_accepted(register_page)

    with allure.step("Then: the password confirmation error is displayed for the confirm field only"):
        expect_registration_page_still_open(register_page)
        register_page.expect_error_alert("Password confirmation does not match password!")
        assert register_page.fields_with_errors() == ["confirm"]


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region NEGATIVE: data already used by another account
# ==========================================================================================================

# NOTE: The existing account is the one from .env (ACCOUNT_E_MAIL / ACCOUNT_LOGIN_NAME).

@pytest.mark.negative
def test_register_with_an_email_address_that_is_already_registered(
        register_page: RegisterPage, valid_user: dict[str, str]) -> None:
    with allure.step("When: the user enters an already registered email and submits the form"):
        fill_required_fields(register_page, valid_user)
        register_page.email_input.fill(config.get_account_e_mail())
        submit_with_privacy_policy_accepted(register_page)

    with allure.step("Then: the already registered error is displayed"):
        expect_registration_page_still_open(register_page)
        register_page.expect_error_alert("already registered")


@pytest.mark.negative
def test_register_with_a_login_name_that_is_already_taken(
        register_page: RegisterPage, valid_user: dict[str, str]) -> None:
    with allure.step("When: the user enters an already used login name and submits the form"):
        fill_required_fields(register_page, valid_user)
        register_page.login_name_input.fill(config.get_account_login_name())
        submit_with_privacy_policy_accepted(register_page)

    with allure.step("Then: the login name not available error is displayed"):
        expect_registration_page_still_open(register_page)
        register_page.expect_error_alert("not available")


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region FORM BEHAVIOUR (no submit)
# ==========================================================================================================

@pytest.mark.ui
def test_open_and_close_the_privacy_policy_window(register_page: RegisterPage) -> None:
    with allure.step("When: the user opens the privacy policy"):
        register_page.open_privacy_policy()
    with allure.step("Then: the privacy policy is displayed"):
        register_page.expect_privacy_policy_visible()

    with allure.step("When: the user closes the privacy policy"):
        register_page.close_privacy_policy()
    with allure.step("Then: the privacy policy is hidden"):
        expect(register_page.privacy_policy_modal).not_to_be_visible()


@pytest.mark.navigation
def test_go_to_the_login_page_from_the_registration_page(register_page: RegisterPage) -> None:
    with allure.step("When: the user clicks the login page link"):
        register_page.click_login_page_link()

    with allure.step("Then: the login page is displayed"):
        expect(register_page.page).to_have_url(re.compile(r"rt=account/login"))


@pytest.mark.ui
def test_regions_are_reloaded_after_changing_the_country(register_page: RegisterPage) -> None:
    with allure.step("When: the user selects the United Kingdom"):
        register_page.select_country("United Kingdom")
    with allure.step("Then: the Greater London region is available"):
        expect(register_page.region_select.locator("option", has_text="Greater London")).to_have_count(1)

    with allure.step("When: the user selects Poland"):
        register_page.select_country("Poland")
    with allure.step("Then: the Greater London region is not available"):
        expect(register_page.region_select.locator("option", has_text="Greater London")).to_have_count(0)

# endregion
# ==========================================================================================================
