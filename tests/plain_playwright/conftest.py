import pytest
from playwright.sync_api import Page

from src.pages.login_page import LoginPage


# NOTE FOR ME: Ten conftest działa tylko dla testów z katalogu `tests/plain_playwright`. Fixture'y z `tests/conftest.py`
# (logged_in_page, auth_session, Allure, known_bug) są dostępne tu automatycznie.


@pytest.fixture
def login_page(page: Page) -> LoginPage:
    """Odpowiednik `Background: Given the user opens the login page` z `login.feature`."""
    login_page = LoginPage(page)
    login_page.open()
    login_page.expect_loaded()
    return login_page
