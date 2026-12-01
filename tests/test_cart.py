import pytest
from playwright.sync_api import Page, expect

from pages.shop import CartPage, InventoryPage

BACKPACK = "Sauce Labs Backpack"
BIKE_LIGHT = "Sauce Labs Bike Light"


@pytest.mark.smoke
def test_add_two_items_updates_badge_and_cart(logged_in: InventoryPage, page: Page) -> None:
    logged_in.add_to_cart(BACKPACK)
    logged_in.add_to_cart(BIKE_LIGHT)
    expect(logged_in.cart_badge).to_have_text("2")

    logged_in.open_cart()
    cart = CartPage(page)
    expect(cart.items).to_have_count(2)
    expect(cart.items.filter(has_text=BACKPACK)).to_be_visible()
    expect(cart.items.filter(has_text=BIKE_LIGHT)).to_be_visible()


def test_remove_item_clears_badge(logged_in: InventoryPage) -> None:
    logged_in.add_to_cart(BACKPACK)
    expect(logged_in.cart_badge).to_have_text("1")
    logged_in.remove_from_cart(BACKPACK)
    expect(logged_in.cart_badge).to_be_hidden()


@pytest.mark.parametrize(
    "option, descending",
    [("lohi", False), ("hilo", True)],
    ids=["price-low-to-high", "price-high-to-low"],
)
def test_sort_by_price(logged_in: InventoryPage, option: str, descending: bool) -> None:
    logged_in.sort_by(option)
    prices = logged_in.price_values()
    assert prices == sorted(prices, reverse=descending), f"Prices not sorted: {prices}"


def test_sort_by_name_z_to_a(logged_in: InventoryPage) -> None:
    logged_in.sort_by("za")
    names = logged_in.names.all_inner_texts()
    assert names == sorted(names, reverse=True), f"Names not sorted Z-A: {names}"
