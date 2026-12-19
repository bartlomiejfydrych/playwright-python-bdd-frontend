from pathlib import Path

from pytest_bdd import given, parsers, scenarios, then, when
from pytest_playwright_visual_snapshot.plugin import AssertSnapshot

from src.pages.product_page import ProductPage
# NOTE FOR ME: Fixture z test_review.py importujemy, bo w pytest-bdd fixture z innego modułu nie jest widoczny.
# Kroki (Given/When/Then) definiujemy tu od nowa, bo kroki z innego modułu też nie są widoczne.
from tests.steps.functional.test_review import product_page  # noqa: F401

scenarios(str(Path(__file__).resolve().parents[2] / "features" / "visual" / "review_visual.feature"))

# ==========================================================================================================
# region TEST DATA
# ==========================================================================================================

# NOTE FOR ME: Wchodzimy bezpośrednio na stronę produktu (bez strony głównej): tu testujemy wygląd, nie nawigację.
# Product ID zweryfikowany w ProductPage (Skinsheen Bronzer Stick = 50).
PRODUCT_IDS = {
    "Skinsheen Bronzer Stick": 50,
}


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region GIVEN
# ==========================================================================================================

@given(parsers.parse('the user is on the page of the product "{product_name}"'))
def user_is_on_product_page(product_page: ProductPage, product_name: str) -> None:
    product_page.goto_product(PRODUCT_IDS[product_name])
    product_page.expect_product_name(product_name)


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region WHEN
# ==========================================================================================================

@when("the user opens the reviews tab")
def open_reviews_tab(product_page: ProductPage) -> None:
    product_page.open_reviews_tab()


@when(parsers.parse(
    'the user fills in the review form with name "{name}", rating {rating:d}, '
    'text "{text}" and CAPTCHA code "{captcha}"'
))
def fill_review_form(product_page: ProductPage, name: str, rating: int, text: str, captcha: str) -> None:
    product_page.write_review(name, text, rating, captcha)


@when("the user submits the review form")
def submit_review_form(product_page: ProductPage) -> None:
    product_page.submit_review()


# endregion
# ==========================================================================================================

# ==========================================================================================================
# region THEN
# ==========================================================================================================

@then("the empty review form matches the visual snapshot")
def empty_review_form_snapshot(product_page: ProductPage, assert_snapshot: AssertSnapshot) -> None:
    product_page.expect_review_form_matches_snapshot(assert_snapshot, "review_form_empty")


@then("the review error alert matches the visual snapshot")
def review_error_alert_snapshot(product_page: ProductPage, assert_snapshot: AssertSnapshot) -> None:
    product_page.expect_review_error_matches_snapshot(assert_snapshot, "review_error_alert")


@then("the review form with the CAPTCHA error matches the visual snapshot")
def review_form_with_error_snapshot(product_page: ProductPage, assert_snapshot: AssertSnapshot) -> None:
    product_page.expect_review_error()  # wait for the alert, otherwise the screenshot may be taken without it
    product_page.expect_review_form_matches_snapshot(assert_snapshot, "review_form_captcha_error")

# endregion
# ==========================================================================================================
