"""Shared fixtures: test users, logged-in page, and the accessibility report hook."""
from __future__ import annotations

import os

import pytest
from playwright.sync_api import Page, Playwright

from pages.shop import InventoryPage, LoginPage

# Sauce Demo's public practice accounts (shown on its login page). Override via env vars.
STANDARD_USER = os.getenv("SHOP_USER", "standard_user")
LOCKED_USER = os.getenv("SHOP_LOCKED_USER", "locked_out_user")
PASSWORD = os.getenv("SHOP_PASSWORD", "secret_sauce")


@pytest.fixture(scope="session", autouse=True)
def _use_data_test_ids(playwright: Playwright) -> None:
    playwright.selectors.set_test_id_attribute("data-test")


@pytest.fixture
def credentials() -> dict[str, str]:
    return {"standard": STANDARD_USER, "locked": LOCKED_USER, "password": PASSWORD}


@pytest.fixture
def logged_in(page: Page, credentials: dict[str, str]) -> InventoryPage:
    LoginPage(page).open().login(credentials["standard"], credentials["password"])
    inventory = InventoryPage(page)
    inventory.expect_loaded()
    return inventory


def pytest_sessionfinish(session: pytest.Session, exitstatus: int) -> None:
    """Write the accessibility audit report once all a11y tests have run."""
    from tests.a11y_report import write_report

    write_report()
