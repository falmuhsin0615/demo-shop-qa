import pytest
from playwright.sync_api import Page, expect

from pages.shop import InventoryPage, LoginPage


@pytest.mark.smoke
def test_standard_user_can_log_in(page: Page, credentials) -> None:
    LoginPage(page).open().login(credentials["standard"], credentials["password"])
    InventoryPage(page).expect_loaded()


def test_wrong_password_shows_error(page: Page, credentials) -> None:
    login = LoginPage(page).open()
    login.login(credentials["standard"], "not-the-password")
    expect(login.error).to_contain_text("Username and password do not match")
    expect(page).to_have_url("/")


def test_locked_out_user_is_blocked(page: Page, credentials) -> None:
    login = LoginPage(page).open()
    login.login(credentials["locked"], credentials["password"])
    expect(login.error).to_contain_text("this user has been locked out")


def test_empty_username_is_rejected(page: Page) -> None:
    login = LoginPage(page).open()
    login.submit.click()
    expect(login.error).to_contain_text("Username is required")


def test_logout_returns_to_login(logged_in: InventoryPage, page: Page) -> None:
    logged_in.logout()
    expect(LoginPage(page).submit).to_be_visible()
    # Protected pages must not be reachable after logout
    page.goto("/inventory.html")
    expect(LoginPage(page).error).to_contain_text("You can only access")
