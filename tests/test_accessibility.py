"""Accessibility audit: scans key pages with axe-core and records findings for the report.

By default this runs in *audit mode*: findings go into reports/accessibility-report.html
and the tests pass. Set A11Y_FAIL_ON to make them a quality gate, e.g.
    A11Y_FAIL_ON=critical          fail on critical issues only
    A11Y_FAIL_ON=critical,serious  fail on critical or serious issues
"""
from __future__ import annotations

import os

import pytest
from axe_playwright_python.sync_playwright import Axe
from playwright.sync_api import Page

from pages.shop import CartPage, InventoryPage, LoginPage
from tests import a11y_report

AXE = Axe()
WCAG_TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa", "best-practice"]
FAIL_ON = {level.strip() for level in os.getenv("A11Y_FAIL_ON", "").split(",") if level.strip()}


def scan(page: Page, page_name: str) -> None:
    results = AXE.run(page, options={"runOnly": {"type": "tag", "values": WCAG_TAGS}})
    violations = results.response["violations"]
    a11y_report.record(page_name, page.url, violations)
    blocking = [v for v in violations if v.get("impact") in FAIL_ON]
    assert not blocking, f"{page_name}: blocking accessibility issues\n" + results.generate_report()


pytestmark = pytest.mark.a11y


def test_login_page(page: Page) -> None:
    LoginPage(page).open()
    scan(page, "Login")


def test_product_list(logged_in: InventoryPage, page: Page) -> None:
    scan(page, "Product list")


def test_product_detail(logged_in: InventoryPage, page: Page) -> None:
    logged_in.names.first.click()
    page.wait_for_url("**/inventory-item.html**")
    scan(page, "Product detail")


def test_cart(logged_in: InventoryPage, page: Page) -> None:
    logged_in.add_to_cart("Sauce Labs Backpack")
    logged_in.open_cart()
    scan(page, "Cart")


def test_checkout_form(logged_in: InventoryPage, page: Page) -> None:
    logged_in.add_to_cart("Sauce Labs Backpack")
    logged_in.open_cart()
    CartPage(page).checkout()
    scan(page, "Checkout: your information")
