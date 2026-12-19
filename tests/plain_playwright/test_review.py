import allure
import pytest
from playwright.sync_api import Page

from src.pages.home_page import HomePage
from src.pages.product_page import ProductPage

# NOTE FOR ME: Odpowiednik `tests/features/review.feature` + `tests/steps/test_review.py` bez BDD.
# Background -> fixture `home_page`. Oba testy nie wymagają logowania (zwykły `page` z pytest-playwright).

PRODUCT_NAME = "Skinsheen Bronzer Stick"
CAPTCHA_ERROR = "Human verification has failed! Please try again."


# ==========================================================================================================
# region FIXTURES
# ==========================================================================================================

@pytest.fixture
def home_page(page: Page) -> HomePage:
    """Odpowiednik `Background: Given the user opens the home page`."""
    home_page = HomePage(page)
    home_page.open()
    home_page.expect_loaded()
    return home_page


@pytest.fixture
def product_page(page: Page) -> ProductPage:
    return ProductPage(page)


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region NEGATIVE: CAPTCHA verification
# ==========================================================================================================

@pytest.mark.review
@pytest.mark.negative
@pytest.mark.captcha
def test_do_not_submit_an_empty_review_form(home_page: HomePage, product_page: ProductPage) -> None:
    with allure.step("When: the user opens the featured product and its reviews tab"):
        home_page.open_product("featured", PRODUCT_NAME)
        product_page.expect_product_name(PRODUCT_NAME)
        product_page.open_reviews_tab()

    with allure.step("And: submits the empty review form"):
        product_page.submit_review()

    with allure.step("Then: the review form shows the CAPTCHA error"):
        product_page.expect_review_error(CAPTCHA_ERROR)
    with allure.step("And: the product still has no reviews"):
        product_page.expect_no_reviews()


@pytest.mark.review
@pytest.mark.negative
@pytest.mark.captcha
def test_do_not_submit_a_review_with_valid_data_and_a_wrong_captcha_code(
        home_page: HomePage, product_page: ProductPage) -> None:
    with allure.step("When: the user opens the featured product and its reviews tab"):
        home_page.open_product("featured", PRODUCT_NAME)
        product_page.expect_product_name(PRODUCT_NAME)
        product_page.open_reviews_tab()

    with allure.step("And: fills in the review form with valid data and a wrong CAPTCHA code"):
        product_page.write_review(
            "Test User", "This is a long enough review text for the validation.", 5, "xxxxx"
        )
    with allure.step("And: submits the review form"):
        product_page.submit_review()

    with allure.step("Then: the review form shows the CAPTCHA error"):
        product_page.expect_review_error(CAPTCHA_ERROR)
    with allure.step("And: the product still has no reviews"):
        product_page.expect_no_reviews()

# endregion
# ==========================================================================================================
