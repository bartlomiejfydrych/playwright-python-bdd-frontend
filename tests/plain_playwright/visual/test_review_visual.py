import allure
import pytest
from pytest_playwright_visual_snapshot.plugin import AssertSnapshot

from src.pages.product_page import ProductPage
# NOTE FOR ME: Fixture `product_page` z `test_review.py` (wersja plain) importujemy, bo fixture z innego modułu
# testowego nie jest widoczny bez importu. Importowany działa tak samo jak własny.
from tests.plain_playwright.functional.test_review import product_page  # noqa: F401

# NOTE FOR ME: Odpowiednik `tests/features/visual/review_visual.feature` + `tests/steps/visual/test_review_visual.py`
# bez BDD. Nazwa pliku i nazwy funkcji są takie same jak w BDD, więc wzorce (baseline'y) w
# `tests/snapshots/test_review_visual/` są wspólne.

# ==========================================================================================================
# region TEST DATA
# ==========================================================================================================

# NOTE FOR ME: Wchodzimy bezpośrednio na stronę produktu (bez strony głównej): tu testujemy wygląd, nie nawigację.
# Product ID zweryfikowany w ProductPage (Skinsheen Bronzer Stick = 50).
PRODUCT_NAME = "Skinsheen Bronzer Stick"
PRODUCT_ID = 50


# endregion
# ==========================================================================================================

@pytest.fixture
def opened_product_page(product_page: ProductPage) -> None:
    """Given the user is on the page of the product "Skinsheen Bronzer Stick"."""
    product_page.goto_product(PRODUCT_ID)
    product_page.expect_product_name(PRODUCT_NAME)


# ==========================================================================================================
# region TESTS
# ==========================================================================================================

@pytest.mark.visual
@pytest.mark.usefixtures("opened_product_page")
def test_the_reviews_tab_looks_as_expected(product_page: ProductPage, assert_snapshot: AssertSnapshot) -> None:
    with allure.step("When: the user opens the reviews tab"):
        product_page.open_reviews_tab()

    with allure.step("Then: the empty review form matches the visual snapshot"):
        product_page.expect_review_form_matches_snapshot(assert_snapshot, "review_form_empty")


@pytest.mark.visual
@pytest.mark.usefixtures("opened_product_page")
def test_the_captcha_error_after_an_empty_submit_looks_as_expected(
        product_page: ProductPage, assert_snapshot: AssertSnapshot) -> None:
    with allure.step("When: the user opens the reviews tab"):
        product_page.open_reviews_tab()
    with allure.step("And: submits the review form"):
        product_page.submit_review()

    with allure.step("Then: the review error alert matches the visual snapshot"):
        product_page.expect_review_error_matches_snapshot(assert_snapshot, "review_error_alert")


@pytest.mark.visual
@pytest.mark.usefixtures("opened_product_page")
def test_the_review_form_with_a_wrong_captcha_code_looks_as_expected(
        product_page: ProductPage, assert_snapshot: AssertSnapshot) -> None:
    with allure.step("When: the user opens the reviews tab"):
        product_page.open_reviews_tab()
    with allure.step("And: fills in the review form with a name, rating, text and a wrong CAPTCHA code"):
        product_page.write_review("Test User", "This is a long enough review text for the validation.", 5, "xxxxx")
    with allure.step("And: submits the review form"):
        product_page.submit_review()

    with allure.step("Then: the review form with the CAPTCHA error matches the visual snapshot"):
        product_page.expect_review_error()  # wait for the alert, otherwise the screenshot may be taken without it
        product_page.expect_review_form_matches_snapshot(assert_snapshot, "review_form_captcha_error")

# endregion
# ==========================================================================================================
