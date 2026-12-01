"""Page objects for the Sauce Demo shop (https://www.saucedemo.com).

Locators use the site's `data-test` attributes via Playwright's get_by_test_id,
which stay stable when styling or copy changes.
"""
from __future__ import annotations

from playwright.sync_api import Locator, Page, expect


class LoginPage:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.username = page.get_by_test_id("username")
        self.password = page.get_by_test_id("password")
        self.submit = page.get_by_test_id("login-button")
        self.error = page.get_by_test_id("error")

    def open(self) -> "LoginPage":
        self.page.goto("/")
        return self

    def login(self, username: str, password: str) -> None:
        self.username.fill(username)
        self.password.fill(password)
        self.submit.click()


class InventoryPage:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.title = page.get_by_test_id("title")
        self.items = page.get_by_test_id("inventory-item")
        self.prices = page.get_by_test_id("inventory-item-price")
        self.names = page.get_by_test_id("inventory-item-name")
        self.sort = page.get_by_test_id("product-sort-container")
        self.cart_badge = page.get_by_test_id("shopping-cart-badge")
        self.cart_link = page.get_by_test_id("shopping-cart-link")
        self.menu_button = page.get_by_role("button", name="Open Menu")
        self.logout_link = page.get_by_test_id("logout-sidebar-link")

    def expect_loaded(self) -> None:
        expect(self.page).to_have_url("/inventory.html")
        expect(self.title).to_have_text("Products")

    def add_to_cart(self, product_name: str) -> None:
        item = self.items.filter(has_text=product_name)
        item.get_by_role("button", name="Add to cart").click()

    def remove_from_cart(self, product_name: str) -> None:
        item = self.items.filter(has_text=product_name)
        item.get_by_role("button", name="Remove").click()

    def sort_by(self, option_value: str) -> None:
        """option_value: az | za | lohi | hilo"""
        self.sort.select_option(option_value)

    def price_values(self) -> list[float]:
        return [float(text.replace("$", "")) for text in self.prices.all_inner_texts()]

    def open_cart(self) -> None:
        self.cart_link.click()

    def logout(self) -> None:
        self.menu_button.click()
        self.logout_link.click()


class CartPage:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.items: Locator = page.get_by_test_id("inventory-item")
        self.checkout_button = page.get_by_test_id("checkout")

    def checkout(self) -> None:
        self.checkout_button.click()


class CheckoutPage:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.first_name = page.get_by_test_id("firstName")
        self.last_name = page.get_by_test_id("lastName")
        self.postal_code = page.get_by_test_id("postalCode")
        self.continue_button = page.get_by_test_id("continue")
        self.error = page.get_by_test_id("error")
        self.subtotal = page.get_by_test_id("subtotal-label")
        self.finish_button = page.get_by_test_id("finish")
        self.complete_header = page.get_by_test_id("complete-header")

    def fill_details(self, first: str, last: str, postal: str) -> None:
        self.first_name.fill(first)
        self.last_name.fill(last)
        self.postal_code.fill(postal)
        self.continue_button.click()

    def finish(self) -> None:
        self.finish_button.click()
