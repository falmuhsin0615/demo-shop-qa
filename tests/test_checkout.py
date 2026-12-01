import pytest
from playwright.sync_api import Page, expect

from pages.shop import CartPage, CheckoutPage, InventoryPage


@pytest.fixture
def checkout(logged_in: InventoryPage, page: Page) -> CheckoutPage:
    logged_in.add_to_cart("Sauce Labs Backpack")  # $29.99
    logged_in.add_to_cart("Sauce Labs Onesie")  # $7.99
    logged_in.open_cart()
    CartPage(page).checkout()
    return CheckoutPage(page)


@pytest.mark.smoke
def test_complete_purchase(checkout: CheckoutPage, page: Page) -> None:
    checkout.fill_details("Test", "Buyer", "10001")
    expect(checkout.subtotal).to_have_text("Item total: $37.98")
    checkout.finish()
    expect(checkout.complete_header).to_have_text("Thank you for your order!")
    expect(page).to_have_url("/checkout-complete.html")


@pytest.mark.parametrize(
    "first, last, postal, message",
    [
        ("", "Buyer", "10001", "First Name is required"),
        ("Test", "", "10001", "Last Name is required"),
        ("Test", "Buyer", "", "Postal Code is required"),
    ],
    ids=["missing-first-name", "missing-last-name", "missing-postal-code"],
)
def test_checkout_requires_all_details(
    checkout: CheckoutPage, first: str, last: str, postal: str, message: str
) -> None:
    checkout.fill_details(first, last, postal)
    expect(checkout.error).to_contain_text(message)
